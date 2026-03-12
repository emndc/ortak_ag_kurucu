import sys
import traceback
from app_core import run_panel
from app_core.gui import excepthook_yukle, hata_goster


if __name__ == "__main__":
    excepthook_yukle()
    try:
        run_panel()
    except SystemExit as e:
        if str(e):
            hata_goster("Baslatilamadi", str(e))
        sys.exit(1)
    except Exception:
        hata_goster("Beklenmeyen Hata", traceback.format_exc())
        sys.exit(1)
