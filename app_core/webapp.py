import os
import secrets
import socket
import subprocess
import sys
import threading
import time
import webbrowser
import ipaddress

from flask import Flask, abort, redirect, render_template_string, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from .audit import db_hazirla, log_yaz
from .gui import durum_guncelle, gui_baslat
from .network_ops import admin_mi, ag_kur, ip_gecerli_mi, subnet_gecerli_mi, komut_calistir
from .settings_store import ayar_kaydet, ayar_yukle
from .templates import HTML, LOGIN_HTML

app = Flask(__name__)
AYAR = {}
SONUC_MESAJI = ""
FAILED_LOGINS = {}
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_SECONDS = 300


def istemci_ip():
    xff = request.headers.get("X-Forwarded-For", "").strip()
    if xff:
        return xff.split(",")[0].strip()
    return request.remote_addr or "unknown"


def kilitli_mi(ip):
    bilgi = FAILED_LOGINS.get(ip)
    if not bilgi:
        return False, 0
    kalan = int(bilgi.get("until", 0) - time.time())
    if kalan > 0:
        return True, kalan
    FAILED_LOGINS.pop(ip, None)
    return False, 0


def dhcp_cakisiyor_mu(ip_text):
    try:
        ip_obj = ipaddress.IPv4Address(ip_text)
    except ValueError:
        return False

    alt = ipaddress.IPv4Address("192.168.2.100")
    ust = ipaddress.IPv4Address("192.168.2.200")
    return alt <= ip_obj <= ust


def paylasim_adi():
    return AYAR["paylasim"]


def csrf_token():
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(24)
        session["csrf_token"] = token
    return token


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def guvenlik_kontrolu():
    izinli = {"login", "static"}
    if request.endpoint not in izinli and not session.get("oturum_acik"):
        return redirect("/login")

    if request.method == "POST":
        token = request.form.get("csrf_token", "")
        if token != session.get("csrf_token"):
            abort(400, "CSRF dogrulamasi basarisiz")


@app.route("/login", methods=["GET", "POST"])
def login():
    hata = ""
    if request.method == "POST":
        ip = istemci_ip()
        kilit, kalan = kilitli_mi(ip)
        if kilit:
            hata = f"Cok fazla deneme. {kalan} sn sonra tekrar dene."
            log_yaz("Login kilitli istemci denemesi", "WARN", detay=f"ip={ip}")
            return render_template_string(LOGIN_HTML, hata=hata)

        girilen = request.form.get("sifre", "")
        sifre_hash = AYAR.get("panel_sifre_hash", "")
        if sifre_hash and check_password_hash(sifre_hash, girilen):
            session["oturum_acik"] = True
            session["csrf_token"] = secrets.token_urlsafe(24)
            FAILED_LOGINS.pop(ip, None)
            log_yaz("Panel girisi basarili", detay=f"ip={ip}")
            return redirect("/")

        bilgi = FAILED_LOGINS.get(ip, {"count": 0, "until": 0})
        bilgi["count"] += 1
        if bilgi["count"] >= MAX_LOGIN_ATTEMPTS:
            bilgi["until"] = time.time() + LOCKOUT_SECONDS
            bilgi["count"] = 0
        FAILED_LOGINS[ip] = bilgi

        hata = "Sifre hatali"
        log_yaz("Panel giris denemesi basarisiz", "WARN", detay=f"ip={ip}")

    return render_template_string(LOGIN_HTML, hata=hata)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/")
def index():
    paylasim = subprocess.getoutput("net share")
    durum_sinifi = "error" if "hata" in SONUC_MESAJI.lower() else ""

    return render_template_string(
        HTML,
        paylasim=paylasim,
        mesaj=SONUC_MESAJI or "Hazir",
        ayar=AYAR,
        durum_sinifi=durum_sinifi,
    )


@app.route("/ayar", methods=["POST"])
def ayar_guncelle():
    global SONUC_MESAJI

    yeni = {
        "paylasim": request.form.get("paylasim", "").strip(),
        "ip": request.form.get("ip", "").strip(),
        "subnet": request.form.get("subnet", "").strip(),
        "adapter": request.form.get("adapter", "").strip(),
    }
    aksiyon = request.form.get("aksiyon", "kaydet").strip().lower()

    if not all(yeni.values()):
        SONUC_MESAJI = "Ayar alanlari bos birakilamaz."
        return redirect("/")

    if not ip_gecerli_mi(yeni["ip"]):
        SONUC_MESAJI = f"Gecersiz IP adresi: {yeni['ip']}"
        return redirect("/")

    if dhcp_cakisiyor_mu(yeni["ip"]):
        SONUC_MESAJI = (
            "IP adresi modem DHCP araligi (192.168.2.100-192.168.2.200) icinde. "
            "192.168.2.2-99 veya 201-254 araligindan sec."
        )
        return redirect("/")

    if not subnet_gecerli_mi(yeni["subnet"]):
        SONUC_MESAJI = f"Gecersiz subnet mask: {yeni['subnet']}"
        return redirect("/")

    AYAR.update(yeni)
    ayar_kaydet(AYAR)
    log_yaz("Ayar kaydedildi", detay=str(yeni))

    if aksiyon == "uygula":
        try:
            ag_kur(AYAR)
            SONUC_MESAJI = "Ayarlar kaydedildi ve ag konfigrasyonu uygulandi."
            log_yaz(SONUC_MESAJI)
        except Exception as e:
            SONUC_MESAJI = f"Ag ayari hatasi: {e}"
            log_yaz(SONUC_MESAJI, "ERROR")
    else:
        SONUC_MESAJI = "Ayarlar kaydedildi. Ag ayari uygulanmadi."

    return redirect("/")


@app.route("/sifre", methods=["POST"])
def sifre_guncelle():
    global SONUC_MESAJI

    eski = request.form.get("eski_sifre", "")
    yeni = request.form.get("yeni_sifre", "")

    if not check_password_hash(AYAR.get("panel_sifre_hash", ""), eski):
        SONUC_MESAJI = "Mevcut sifre hatali."
        return redirect("/")

    if len(yeni) < 6:
        SONUC_MESAJI = "Yeni sifre en az 6 karakter olmali."
        return redirect("/")

    AYAR["panel_sifre_hash"] = generate_password_hash(yeni)
    ayar_kaydet(AYAR)
    log_yaz("Panel sifresi guncellendi", "WARN")
    SONUC_MESAJI = "Panel sifresi guncellendi."
    return redirect("/")


@app.route("/klasor", methods=["POST"])
def klasor():
    global SONUC_MESAJI

    klasor_secim = request.form.get("klasor", "").strip().strip('"')
    if not klasor_secim:
        SONUC_MESAJI = "Klasor yolu bos birakilamaz."
        return redirect("/")

    if not os.path.isdir(klasor_secim):
        SONUC_MESAJI = f"Klasor bulunamadi: {klasor_secim}"
        return redirect("/")

    try:
        ad = paylasim_adi()
        subprocess.run(["net", "share", ad, "/delete", "/y"], capture_output=True, text=True, shell=False)
        komut_calistir(["net", "share", f"{ad}={klasor_secim}", "/grant:Everyone,READ"])
        SONUC_MESAJI = f"Paylasim guncellendi: {ad} -> {klasor_secim}"
        log_yaz(SONUC_MESAJI)
    except Exception as e:
        SONUC_MESAJI = f"Paylasim hatasi: {e}"
        log_yaz(SONUC_MESAJI, "ERROR")

    return redirect("/")


@app.route("/yetki", methods=["POST"])
def yetki():
    global SONUC_MESAJI
    kullanici = request.form["kullanici"]
    yetki_turu = request.form["yetki"]

    if not kullanici.strip():
        SONUC_MESAJI = "Kullanici alani bos birakilamaz."
        return redirect("/")

    try:
        ad = paylasim_adi()
        komut_calistir(["net", "share", ad, f"/grant:{kullanici},{yetki_turu}"])
        SONUC_MESAJI = f"Yetki verildi: {kullanici} -> {yetki_turu} ({ad})"
        log_yaz(SONUC_MESAJI)
    except Exception as e:
        SONUC_MESAJI = f"Yetki hatasi: {e}"
        log_yaz(SONUC_MESAJI, "ERROR")

    return redirect("/")


def run_panel():
    global SONUC_MESAJI

    if os.name != "nt":
        raise SystemExit("Bu program yalnizca Windows uzerinde calisir.")

    if not admin_mi():
        raise SystemExit("Programi Yonetici olarak calistirman gerekiyor.")

    db_hazirla()
    AYAR.update(ayar_yukle())
    ayar_kaydet(AYAR)

    app.secret_key = AYAR["secret_key"]

    SONUC_MESAJI = "Panel hazir. Ag ayarini otomatik uygulamaz; istersen panelden uygula."
    log_yaz("Uygulama baslatildi")

    def flask_calistir():
        app.run(host="0.0.0.0", port=5000, use_reloader=False)

    flask_thread = threading.Thread(target=flask_calistir, daemon=True)
    flask_thread.start()

    # Flask sunucusunun ayaga kalkmasini bekle
    for _ in range(20):
        try:
            with socket.create_connection(("localhost", 5000), timeout=0.5):
                break
        except OSError:
            time.sleep(0.5)
    webbrowser.open("http://localhost:5000/login")
    durum_guncelle("Panel hazir – http://localhost:5000")

    def kapat():
        log_yaz("Uygulama kapatildi")
        sys.exit(0)

    gui_baslat(kapat)
