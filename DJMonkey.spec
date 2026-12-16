# Receta de PyInstaller para crear DJMonkey.exe lo mas ligero posible.
# Uso: python -m PyInstaller --noconfirm DJMonkey.spec
from PyInstaller.utils.hooks import collect_submodules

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
    hiddenimports=collect_submodules("winrt"),
    datas=[("fuentes/GochiHand-Regular.ttf", "fuentes"), ("fuentes/OFL.txt", "fuentes")],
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
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas,
    name="DJMonkey",
    icon="icono.ico",
    console=False,
    upx=False,          # UPX lo haria mas chico pero los antivirus lo marcan mas
)
