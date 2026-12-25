# -*- mode: python ; coding: utf-8 -*-
# Сборка одного Vesper.exe (обычно через python tools/build.py, он же собирает установщик).
# Внутрь кладётся только релизная база (released.json); бета скачивается кнопкой «Обновить базу».
# Помощник импорта из игры (capture/, собирает tools/build.py) тоже едет внутри: так переносная
# версия остаётся одним файлом. Установщик дополнительно кладёт его рядом с Vesper.exe.
import os
import re
import sys

HELPER = "capture/target/release/vesper-capture.exe"
helper = [(HELPER, "."), ("capture/THIRD_PARTY_LICENSES.txt", ".")] if sys.platform == "win32" and os.path.exists(HELPER) else []

# Название и версия в свойствах exe. У всех exe одной сборки версия продукта одна,
# помощник берёт её оттуда же (capture/build.rs).
with open("vesper/__init__.py", encoding="utf-8") as f:
    VERSION = re.search(r'^__version__ = "([^"]+)"', f.read(), re.M).group(1)
version_info = None
if sys.platform == "win32":
    from PyInstaller.utils.win32.versioninfo import (FixedFileInfo, StringFileInfo, StringStruct, StringTable,
                                                     VarFileInfo, VarStruct, VSVersionInfo)

    numbers = (tuple(int(n) for n in VERSION.split(".")) + (0, 0, 0, 0))[:4]
    version_info = VSVersionInfo(
        ffi=FixedFileInfo(filevers=numbers, prodvers=numbers),
        kids=[
            StringFileInfo([StringTable("040904B0", [
                StringStruct("FileDescription", "Vesper"),
                StringStruct("FileVersion", VERSION),
                StringStruct("ProductName", "Vesper"),
                StringStruct("ProductVersion", VERSION),
                StringStruct("LegalCopyright", "MIT, github.com/SagDeap/vesper-app"),
                StringStruct("OriginalFilename", "Vesper.exe"),
            ])]),
            VarFileInfo([VarStruct("Translation", [0x0409, 1200])]),
        ],
    )

icon = "assets/icon.ico" if sys.platform == "win32" else (
    "assets/icon.icns" if sys.platform == "darwin" and os.path.exists("assets/icon.icns") else
    "assets/icon.png" if sys.platform != "darwin" and os.path.exists("assets/icon.png") else None)

a = Analysis(
    ["main.py"],
    binaries=helper[:1],
    datas=[("vesper/data/released.json", "vesper/data")] + helper[1:],
    excludes=["tkinter"],
)
pyz = PYZ(a.pure)
if sys.platform == "darwin":
    # В macOS .app - это папка, поэтому onedir: так советует PyInstaller и это спокойнее для Gatekeeper.
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name="Vesper",
        console=False,
        upx=False,
        icon=icon,
        version=version_info,
    )
    coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="Vesper")
    app = BUNDLE(
        coll,
        name="Vesper.app",
        icon=icon,
        bundle_identifier="ru.vesper-app.vesper",
        info_plist={
            "CFBundleDisplayName": "Vesper",
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "NSHighResolutionCapable": True,
        },
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name="Vesper",
        console=False,
        upx=False,
        icon=icon,
        version=version_info,
    )
