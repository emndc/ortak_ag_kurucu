import ctypes
import ipaddress
import subprocess


def komut_calistir(args):
    sonuc = subprocess.run(args, capture_output=True, text=True, shell=False)
    if sonuc.returncode != 0:
        hata = (sonuc.stderr or sonuc.stdout or "Bilinmeyen hata").strip()
        raise RuntimeError(hata)
    return (sonuc.stdout or "").strip()


def admin_mi() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def ip_gecerli_mi(deger: str) -> bool:
    try:
        ipaddress.IPv4Address(deger)
        return True
    except ValueError:
        return False


def subnet_gecerli_mi(mask: str) -> bool:
    try:
        network = ipaddress.IPv4Network(f"0.0.0.0/{mask}")
        return str(network.netmask) == mask
    except ValueError:
        return False


def ag_kur(ayar):
    komut_calistir(["netsh", "advfirewall", "firewall", "set", "rule", "group=Network Discovery", "new", "enable=Yes"])
    komut_calistir(["netsh", "advfirewall", "firewall", "set", "rule", "group=File and Printer Sharing", "new", "enable=Yes"])
    komut_calistir([
        "netsh",
        "interface",
        "ip",
        "set",
        "address",
        f"name={ayar['adapter']}",
        "static",
        ayar["ip"],
        ayar["subnet"],
    ])
