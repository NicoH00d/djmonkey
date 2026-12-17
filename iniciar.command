#!/bin/bash
# macOS: instala lo necesario (en .venv) y abre el mono. Doble click en Finder.
cd "$(dirname "$0")" || exit 1

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 is not installed. Get it from https://www.python.org/downloads/ and try again."
    read -n 1 -s -r -p "Press any key to close."
    exit 1
fi

if [ ! -x .venv/bin/python ]; then
    python3 -m venv .venv || { echo "Could not create .venv"; read -n 1 -s -r; exit 1; }
fi
if ! .venv/bin/python -m pip install -q -r requirements.txt; then
    echo
    echo "Something went wrong installing. Check the messages above."
    read -n 1 -s -r -p "Press any key to close."
    exit 1
fi

# se queda corriendo aunque cierres esta ventana
nohup .venv/bin/python main.py >/dev/null 2>&1 &
echo "DJ Monkey is running. Look for the monkey at the bottom of your screen and in the menu bar."
