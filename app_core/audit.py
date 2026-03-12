import datetime
import logging
import os
import sqlite3

LOG_DIZINI = "logs"
LOG_DOSYASI = os.path.join(LOG_DIZINI, "ortak_ag.log")
DB_DOSYASI = "ortak_ag.db"


def _logger_hazirla():
    os.makedirs(LOG_DIZINI, exist_ok=True)
    logger = logging.getLogger("ortak_ag")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(LOG_DOSYASI, encoding="utf-8")
    fmt = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S")
    handler.setFormatter(fmt)
    logger.addHandler(handler)
    return logger


def db_hazirla() -> None:
    conn = sqlite3.connect(DB_DOSYASI)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                level TEXT NOT NULL,
                event TEXT NOT NULL,
                details TEXT
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def son_kayitlar(limit: int = 20) -> list:
    """Son audit kayitlarini yeni-eskiye sirali dondurur."""
    try:
        conn = sqlite3.connect(DB_DOSYASI)
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute(
                "SELECT ts, level, event, details FROM audit_log ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()
    except Exception:
        return []


def log_yaz(mesaj: str, seviye: str = "INFO", detay: str = "") -> None:
    logger = _logger_hazirla()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if seviye == "ERROR":
        logger.error(mesaj)
    elif seviye == "WARN":
        logger.warning(mesaj)
    else:
        logger.info(mesaj)

    conn = sqlite3.connect(DB_DOSYASI)
    try:
        conn.execute(
            "INSERT INTO audit_log(ts, level, event, details) VALUES(?, ?, ?, ?)",
            (now, seviye, mesaj, detay),
        )
        conn.commit()
    finally:
        conn.close()
