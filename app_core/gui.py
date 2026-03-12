import sys
import threading
import traceback
import tkinter as tk
import webbrowser
from tkinter import messagebox


_pencere: tk.Tk | None = None
_durum_etiketi: tk.Label | None = None
_kapat_callback = None


def hata_goster(baslik: str, mesaj: str) -> None:
    """Hata mesajini tkinter messagebox ile goster ve programi kapat."""
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror(baslik, mesaj)
    root.destroy()


def _pencere_olustur(kapat_fn) -> tuple[tk.Tk, tk.Label]:
    pencere = tk.Tk()
    pencere.title("Ortak Ag Kurucu")
    pencere.resizable(False, False)
    pencere.protocol("WM_DELETE_WINDOW", kapat_fn)

    try:
        pencere.iconbitmap("assets/logo.ico")
    except Exception:
        pass

    cerceve = tk.Frame(pencere, padx=20, pady=16)
    cerceve.pack()

    baslik = tk.Label(cerceve, text="Ortak Ag Kurucu", font=("Segoe UI", 14, "bold"))
    baslik.pack(pady=(0, 8))

    durum = tk.Label(cerceve, text="Baslatiliyor...", font=("Segoe UI", 10), fg="#555555", wraplength=320)
    durum.pack(pady=(0, 12))

    butonlar = tk.Frame(cerceve)
    butonlar.pack()

    panel_btn = tk.Button(
        butonlar,
        text="Paneli Ac",
        width=14,
        command=lambda: webbrowser.open("http://localhost:5000/login"),
    )
    panel_btn.pack(side="left", padx=6)

    cikis_btn = tk.Button(butonlar, text="Cikis", width=10, command=kapat_fn)
    cikis_btn.pack(side="left", padx=6)

    pencere.update_idletasks()
    genislik = pencere.winfo_reqwidth()
    yukseklik = pencere.winfo_reqheight()
    ekran_g = pencere.winfo_screenwidth()
    ekran_y = pencere.winfo_screenheight()
    x = (ekran_g - genislik) // 2
    y = (ekran_y - yukseklik) // 2
    pencere.geometry(f"+{x}+{y}")

    return pencere, durum


def durum_guncelle(mesaj: str) -> None:
    """Durum etiketini guncelle (herhangi bir thread'den cagrilabilir)."""
    global _durum_etiketi, _pencere
    if _durum_etiketi is not None and _pencere is not None:
        try:
            _pencere.after(0, lambda: _durum_etiketi.config(text=mesaj))  # type: ignore[union-attr]
        except Exception:
            pass


def gui_baslat(kapat_fn) -> None:
    """Tkinter penceresini olustur ve event loop'u calistir (main thread'de cagrilmali)."""
    global _pencere, _durum_etiketi, _kapat_callback
    _kapat_callback = kapat_fn
    _pencere, _durum_etiketi = _pencere_olustur(kapat_fn)
    _pencere.mainloop()


def excepthook_yukle() -> None:
    """Yakalanmayan tum exception'lari messagebox ile goster."""
    def _hook(exc_type, exc_value, exc_tb):
        metin = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        try:
            hata_goster("Beklenmeyen Hata", metin)
        except Exception:
            pass
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _hook

    def _thread_hook(args):
        metin = "".join(traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback))
        try:
            hata_goster("Beklenmeyen Hata (Thread)", metin)
        except Exception:
            pass

    threading.excepthook = _thread_hook
