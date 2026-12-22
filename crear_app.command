#!/bin/bash
# macOS: crea dist/DJMonkey.app para usar el mono sin Python. Doble click en Finder.
cd "$(dirname "$0")" || exit 1

fallo() {
    echo
    echo "Something went wrong, the app was NOT created. Check the messages above."
    read -n 1 -s -r -p "Press any key to close."
    exit 1
}

command -v python3 >/dev/null 2>&1 || { echo "Python 3 is not installed (https://www.python.org/downloads/)."; fallo; }
[ -x .venv/bin/python ] || python3 -m venv .venv || fallo
.venv/bin/python -m pip install -q -r requirements.txt pyinstaller || fallo
# si el mono esta abierto se cierra primero, para poder reemplazar la app
pkill -x DJMonkey >/dev/null 2>&1 && sleep 1
# DJMonkey.spec deja fuera las partes de Qt que no se usan (la app pesa menos)
.venv/bin/python -m PyInstaller --noconfirm DJMonkey.spec || fallo

echo
echo "Done: $(pwd)/dist/DJMonkey.app"
open dist
