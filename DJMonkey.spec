# Receta de PyInstaller para crear DJMonkey.exe (Windows) o DJMonkey.app (macOS)
# lo mas ligero posible.
# Uso: python -m PyInstaller --noconfirm DJMonkey.spec
import os
import sys

from PyInstaller.utils.hooks import collect_submodules

MAC = sys.platform == "darwin"

# Partes de Qt que el mono no usa (se quitan del .exe).
SOBRA = [
    "opengl32sw", "d3dcompiler",                     # OpenGL por software (~20 MB)
    "qt6pdf", "qt6network", "qt6svg", "qt6qml", "qt6quick", "qt6opengl",
    "qt6virtualkeyboard",
    "translations",                                  # traducciones de Qt
    "imageformats", "iconengines", "networkinformation", "/tls/", "\\tls\\",
    "qoffscreen", "qminimal", "qdirect2d", "qwebgl",
]

a = Analysis(
    ["main.py"],
    hiddenimports=[] if MAC else collect_submodules("winrt"),
    datas=[("fuentes/GochiHand-Regular.ttf", "fuentes"), ("fuentes/OFL.txt", "fuentes")]
          + ([(os.path.join("sonidos", f), "sonidos") for f in sorted(os.listdir("sonidos")) if f.endswith(".wav")]
             if os.path.isdir("sonidos") else []),
    excludes=["tkinter", "unittest", "pydoc", "doctest", "lib2to3", "test",
              "PySide6.QtNetwork", "PySide6.QtOpenGL", "PySide6.QtQml", "PySide6.QtSvg"],
    noarchive=False,
)


def sirve(entrada):
    nombre = (entrada[0] + "|" + entrada[1]).lower().replace("\\", "/")
    return not any(s.replace("\\", "/") in nombre for s in SOBRA)


a.binaries = [b for b in a.binaries if sirve(b)]
a.datas = [d for d in a.datas if sirve(d)]

pyz = PYZ(a.pure)
if MAC:
    # carpeta dentro de DJMonkey.app (abre mas rapido que un solo archivo)
    exe = EXE(pyz, a.scripts, exclude_binaries=True, name="DJMonkey", console=False, upx=False)
    todo = COLLECT(exe, a.binaries, a.datas, name="DJMonkey", upx=False)
    app = BUNDLE(
        todo,
        name="DJMonkey.app",
        icon="icono.icns",
        bundle_identifier="com.djmonkey.mascota",
        info_plist={
            "LSUIElement": True,          # sin icono en el Dock: vive en la barra de menus
            "NSHighResolutionCapable": True,
            "NSAppleEventsUsageDescription": "DJ Monkey controls Spotify (play, pause, next, previous).",
        },
    )
else:
    exe = EXE(
        pyz, a.scripts, a.binaries, a.datas,
        name="DJMonkey",
        icon="icono.ico",
        console=False,
        upx=False,          # UPX lo haria mas chico pero los antivirus lo marcan mas
    )
