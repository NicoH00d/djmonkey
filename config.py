"""Configuracion guardada entre usos (teclas y notificaciones).

Se guarda en un JSON en la carpeta de datos del usuario:
- Windows: %APPDATA%\\DJMonkey\\config.json
- macOS:   ~/Library/Application Support/DJMonkey/config.json
- Linux:   ~/.config/djmonkey/config.json
"""
import copy
import json
import os
import sys

# codigo de la tecla F9: en macOS es otro (kVK_F9)
F9 = 0x65 if sys.platform == "darwin" else 0x78

# Cada atajo: {"vk": codigo de la tecla (el de Windows o el de macOS), "mods": modificadores, "doble": True/False,
#              "nombre": texto para mostrar}  o None si no tiene tecla.
DEFAULT = {
    "notificaciones": True,
    "record": 0,                          # mejor tiro en el basketball
    "sonidos": True,                      # sonido del mono al esconderse, mostrarse y jugar
    "atajos": {
        "menu": {"vk": F9, "mods": 0, "doble": False, "nombre": "F9"},
        "prev": None,
        "playpause": None,
        "next": {"vk": F9, "mods": 0, "doble": True, "nombre": "F9"},
        "song": None,                     # mostrar la notificacion con la cancion actual
    },
}


def _carpeta():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(base, "DJMonkey")
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/DJMonkey")
    return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "djmonkey")


RUTA = os.path.join(_carpeta(), "config.json")


def cargar():
    datos = copy.deepcopy(DEFAULT)
    try:
        with open(RUTA, encoding="utf-8") as f:
            guardado = json.load(f)
        datos["notificaciones"] = bool(guardado.get("notificaciones", datos["notificaciones"]))
        datos["record"] = int(guardado.get("record", 0))
        datos["sonidos"] = bool(guardado.get("sonidos", True))
        for accion in datos["atajos"]:
            if accion in guardado.get("atajos", {}):
                datos["atajos"][accion] = guardado["atajos"][accion]
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    return datos


def guardar(datos):
    try:
        os.makedirs(os.path.dirname(RUTA), exist_ok=True)
        with open(RUTA, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=2)
    except OSError:
        pass
