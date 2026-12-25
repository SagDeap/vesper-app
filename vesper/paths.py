"""Где программа хранит файлы.

Из исходников всё лежит в папке проекта. Собранный файл (PyInstaller, один файл) распаковывает код
во временную папку, поэтому всё изменяемое - план, кеш иконок, обновлённая база - хранится рядом
с ним (переносной режим), а если туда писать нельзя (например, Program Files) - в папке данных
пользователя: %APPDATA%\\Vesper в Windows, Application Support в macOS, XDG_DATA_HOME в Linux.
Вшитая в сборку база используется, пока её не обновили.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

FROZEN = bool(getattr(sys, "frozen", False))
PACKAGE_DIR = Path(__file__).resolve().parent
BUNDLED_DATA_DIR = PACKAGE_DIR / "data"
INSTALL_DIR = Path(sys.executable).resolve().parent if FROZEN else PACKAGE_DIR.parent


def _writable(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=path):
            pass
        return True
    except OSError:
        return False


def _fallback_dir(platform: str, env: dict[str, str], home: Path) -> Path:
    """Папка данных, если рядом с программой писать нельзя."""
    if platform == "darwin":
        return home / "Library" / "Application Support" / "Vesper"
    if platform == "win32":
        return Path(env.get("APPDATA") or home) / "Vesper"
    return Path(env.get("XDG_DATA_HOME") or home / ".local" / "share") / "vesper"


def _app_dir() -> Path:
    if not FROZEN:
        return INSTALL_DIR
    # Внутрь .app на macOS не пишем: бандл могут сделать доступным только для чтения, а при переустановке
    # он заменяется целиком.
    if sys.platform != "darwin" and _writable(INSTALL_DIR):
        return INSTALL_DIR
    return _fallback_dir(sys.platform, dict(os.environ), Path.home())


APP_DIR = _app_dir()
DATA_DIR = APP_DIR / "data" if FROZEN else BUNDLED_DATA_DIR  # сюда пишет «Обновить базу»
STATE_FILE = APP_DIR / "user_data.json"
CACHE_DIR = APP_DIR / "cache"


def data_file(name: str) -> Path:
    """Обновлённый файл базы, если он есть, иначе вшитый."""
    updated = DATA_DIR / name
    return updated if updated.exists() else BUNDLED_DATA_DIR / name
