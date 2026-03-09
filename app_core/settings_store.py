import json
import os
import secrets
from typing import Dict
from werkzeug.security import generate_password_hash

CONFIG_DOSYASI = "ayarlar.json"

VARSAYILAN_AYAR = {
    "paylasim": "ORTAK",
    "ip": "192.168.2.10",
    "subnet": "255.255.255.0",
    "adapter": "Ethernet",
    "panel_sifre": "admin123",
    "panel_sifre_hash": "",
    "secret_key": "",
}


def ayar_yukle() -> Dict[str, str]:
    ayar = VARSAYILAN_AYAR.copy()
    if not os.path.exists(CONFIG_DOSYASI):
        return ayar

    try:
        with open(CONFIG_DOSYASI, "r", encoding="utf-8") as f:
            dosya_ayar = json.load(f)
        if isinstance(dosya_ayar, dict):
            for anahtar in VARSAYILAN_AYAR:
                if dosya_ayar.get(anahtar) is not None:
                    ayar[anahtar] = str(dosya_ayar[anahtar]).strip()
    except Exception:
        pass

    if not ayar.get("panel_sifre_hash"):
        varsayilan_sifre = ayar.get("panel_sifre") or "admin123"
        ayar["panel_sifre_hash"] = generate_password_hash(varsayilan_sifre)

    if not ayar.get("secret_key"):
        ayar["secret_key"] = secrets.token_urlsafe(32)
    return ayar


def ayar_kaydet(ayar: Dict[str, str]) -> None:
    # Eski duz metin sifre alanini diske yazma.
    ayar_kopya = dict(ayar)
    ayar_kopya.pop("panel_sifre", None)
    with open(CONFIG_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(ayar_kopya, f, ensure_ascii=True, indent=2)
