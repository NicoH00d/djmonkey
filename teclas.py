"""Teclas globales (Windows y macOS) y la ventana para asignarlas."""
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (QCheckBox, QDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                               QVBoxLayout)

import config

ACCIONES = [("menu", "Open menu"), ("prev", "Previous song"),
            ("playpause", "Play / Pause"), ("next", "Next song"),
            ("song", "Show song playing")]

_MODS_QT = [(Qt.AltModifier, 0x1), (Qt.ControlModifier, 0x2), (Qt.ShiftModifier, 0x4), (Qt.MetaModifier, 0x8)]
_SOLO_MODIFICADOR = {Qt.Key_Shift, Qt.Key_Control, Qt.Key_Alt, Qt.Key_Meta, Qt.Key_AltGr, Qt.Key_CapsLock}


def texto(atajo):
    if not atajo:
        return "None"
    return atajo["nombre"] + ("  x2" if atajo.get("doble") else "")


# ---------------------------------------------------------------- registro en el sistema
class Atajos:
    """Registra las teclas globales y dice que tecla llego.

    Windows: RegisterHotKey; la tecla llega como mensaje a la ventana `hwnd`.
    macOS:   Carbon (ver mac.py); la tecla llega llamando a `al_presionar((vk, mods))`.
    """

    def __init__(self, hwnd, al_presionar=None):
        self.hwnd = hwnd
        self.ids = {}            # id -> (vk, mods)
        self.mac = None
        if sys.platform == "darwin":
            import mac
            self.mac = mac.TeclasGlobales(al_presionar)

    def registrar(self, atajos):
        """Registra cada tecla una vez. Devuelve los nombres que otra app ya tenia."""
        self.quitar()
        fallaron, vistas = [], set()
        if self.mac:
            for atajo in atajos.values():
                if not atajo or (atajo["vk"], atajo["mods"]) in vistas:
                    continue
                vistas.add((atajo["vk"], atajo["mods"]))
                if not self.mac.registrar(atajo["vk"], atajo["mods"]):
                    fallaron.append(atajo["nombre"])
            return fallaron
        if not sys.platform.startswith("win"):
            return []
        import ctypes
        for atajo in atajos.values():
            if not atajo:
                continue
            tecla = (atajo["vk"], atajo["mods"])
            if tecla in vistas:
                continue
            vistas.add(tecla)
            nuevo = len(self.ids) + 1
            if ctypes.windll.user32.RegisterHotKey(self.hwnd, nuevo, atajo["mods"] | 0x4000, atajo["vk"]):
                self.ids[nuevo] = tecla
            else:
                fallaron.append(atajo["nombre"])
        return fallaron

    def quitar(self):
        if self.mac:
            self.mac.quitar()
        if sys.platform.startswith("win"):
            import ctypes
            for i in self.ids:
                ctypes.windll.user32.UnregisterHotKey(self.hwnd, i)
        self.ids = {}

    def tecla(self, id_):
        return self.ids.get(id_)


# ---------------------------------------------------------------- ventana
ESTILO = """
* { font-family: '%s'; }
QDialog { background: #1b1b1b; }
QLabel, QCheckBox { color: white; font-size: 20px; }
QLabel#titulo { font-size: 32px; }
QLabel#aviso { color: #ff8a7a; font-size: 17px; }
QLabel#nota { color: #9a9a9a; font-size: 16px; }
QPushButton { color: white; background: #111; border: 2px solid white; border-radius: 9px;
              padding: 4px 12px; font-size: 19px; }
QPushButton:hover { color: #d8a067; border-color: #d8a067; }
QPushButton#tecla { min-width: 130px; font-family: 'Segoe UI', 'Helvetica Neue', 'Arial';
                    font-size: 15px; font-weight: bold; }
QPushButton#tecla:checked { color: #1b1b1b; background: #d8a067; border-color: #d8a067; }
QPushButton#quitar { border: none; padding: 2px 6px; }
QCheckBox::indicator { width: 16px; height: 16px; border: 2px solid white; border-radius: 4px; }
QCheckBox::indicator:checked { background: #d8a067; border-color: #d8a067; }
"""


class BotonTecla(QPushButton):
    """Boton que al picarlo espera a que presiones la tecla nueva."""

    def __init__(self, ventana, accion):
        super().__init__()
        self.setObjectName("tecla")
        self.setCheckable(True)
        self.ventana, self.accion = ventana, accion
        self.toggled.connect(self._escuchar)

    def _escuchar(self, si):
        if si:
            self.setText("Press a key...")
            self.grabKeyboard()
        else:
            self.releaseKeyboard()
            self.ventana.refrescar()

    def keyPressEvent(self, e):
        if not self.isChecked():
            return super().keyPressEvent(e)
        if e.key() in _SOLO_MODIFICADOR:
            return
        if e.key() == Qt.Key_Escape:
            self.setChecked(False)
            return
        mods = 0
        for q, w in _MODS_QT:
            if e.modifiers() & q:
                mods |= w
        anterior = self.ventana.atajos.get(self.accion)
        self.ventana.atajos[self.accion] = {
            "vk": e.nativeVirtualKey(),
            "mods": mods,
            "doble": bool(anterior and anterior.get("doble")),
            "nombre": QKeySequence(e.keyCombination()).toString(QKeySequence.NativeText),
        }
        self.setChecked(False)


class VentanaTeclas(QDialog):
    def __init__(self, atajos, letra="Comic Sans MS"):
        super().__init__(None, Qt.WindowStaysOnTopHint)
        self.setWindowTitle("DJ Monkey - Key bindings")
        self.setStyleSheet(ESTILO % letra)    # misma letra de plumon que la notificacion
        self.atajos = {k: (dict(v) if v else None) for k, v in atajos.items()}

        titulo = QLabel("Key bindings")
        titulo.setObjectName("titulo")
        nota = QLabel("Click a key button, then press the key you want (Esc cancels).\n"
                      "x2 = press it twice quickly. These keys work anywhere.")
        nota.setObjectName("nota")

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        self.botones, self.dobles = {}, {}
        for fila, (accion, nombre) in enumerate(ACCIONES):
            grid.addWidget(QLabel(nombre), fila, 0)
            b = BotonTecla(self, accion)
            grid.addWidget(b, fila, 1)
            d = QCheckBox("x2")
            d.toggled.connect(lambda si, a=accion: self._doble(a, si))
            grid.addWidget(d, fila, 2)
            q = QPushButton("Clear")
            q.setObjectName("quitar")
            q.setToolTip("No key")
            q.clicked.connect(lambda _=False, a=accion: self._quitar(a))
            grid.addWidget(q, fila, 3)
            self.botones[accion], self.dobles[accion] = b, d

        self.aviso = QLabel("")
        self.aviso.setObjectName("aviso")

        reset = QPushButton("Reset")
        reset.clicked.connect(self._reset)
        cancelar = QPushButton("Cancel")
        cancelar.clicked.connect(self.reject)
        self.guardar = QPushButton("Save")
        self.guardar.clicked.connect(self.accept)
        abajo = QHBoxLayout()
        abajo.addWidget(reset)
        abajo.addStretch()
        abajo.addWidget(cancelar)
        abajo.addWidget(self.guardar)

        caja = QVBoxLayout(self)
        caja.setContentsMargins(22, 18, 22, 18)
        caja.setSpacing(12)
        caja.addWidget(titulo)
        caja.addWidget(nota)
        caja.addLayout(grid)
        caja.addWidget(self.aviso)
        caja.addLayout(abajo)
        self.refrescar()

    def _doble(self, accion, si):
        if self.atajos.get(accion):
            self.atajos[accion]["doble"] = si
        self.refrescar()

    def _quitar(self, accion):
        self.atajos[accion] = None
        self.refrescar()

    def _reset(self):
        self.atajos = {k: (dict(v) if v else None) for k, v in config.DEFAULT["atajos"].items()}
        self.refrescar()

    def refrescar(self):
        usados = {}
        choque = None
        for accion, nombre in ACCIONES:
            a = self.atajos.get(accion)
            b, d = self.botones[accion], self.dobles[accion]
            if not b.isChecked():
                b.setText(texto(a))
            d.blockSignals(True)
            d.setChecked(bool(a and a.get("doble")))
            d.setEnabled(bool(a))
            d.blockSignals(False)
            if a:
                clave = (a["vk"], a["mods"], bool(a.get("doble")))
                if clave in usados and not choque:
                    choque = f"{texto(a)} is used for both \"{usados[clave]}\" and \"{nombre}\"."
                usados[clave] = nombre
        self.aviso.setText(choque or "")
        self.guardar.setEnabled(not choque)
