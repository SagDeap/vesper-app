"""Рисует иконку приложения из того же логотипа, что и в окне.

Windows - assets/icon.ico, macOS - assets/icon.icns (через iconutil), остальные - assets/icon.png.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PySide6.QtGui import QGuiApplication  # noqa: E402

from vesper.ui.icons import logo_pixmap  # noqa: E402

def make_icns(out: Path) -> None:
    iconutil = shutil.which("iconutil")
    if not iconutil:
        sys.exit("iconutil не найден: собрать .icns можно только на macOS")
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / "Vesper.iconset"
        iconset.mkdir()
        for px in (16, 32, 128, 256, 512):
            if not logo_pixmap(px).toImage().save(str(iconset / f"icon_{px}x{px}.png"), "PNG"):
                sys.exit(f"не удалось сохранить {px}x{px}")
            if not logo_pixmap(px).toImage().save(str(iconset / f"icon_{px}x{px}@2x.png"), "PNG"):
                sys.exit(f"не удалось сохранить {px}x{px}@2x")
        if not logo_pixmap(512).toImage().save(str(iconset / "icon_512x512@2x.png"), "PNG"):
            sys.exit("не удалось сохранить 512x512@2x")
        subprocess.run([iconutil, "-c", "icns", str(iconset), "-o", str(out)], check=True)


if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    if sys.platform == "win32":
        out = ROOT / "assets" / "icon.ico"
        out.parent.mkdir(exist_ok=True)
        if not logo_pixmap(256).toImage().save(str(out), "ICO"):
            sys.exit(f"не удалось сохранить {out}")
    elif sys.platform == "darwin":
        out = ROOT / "assets" / "icon.icns"
        out.parent.mkdir(exist_ok=True)
        make_icns(out)
    else:
        out = ROOT / "assets" / "icon.png"
        out.parent.mkdir(exist_ok=True)
        if not logo_pixmap(256).toImage().save(str(out), "PNG"):
            sys.exit(f"не удалось сохранить {out}")
    print(out)
