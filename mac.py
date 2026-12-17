"""Cosas que solo existen en macOS, sin instalar nada extra (ctypes directo al sistema).

- teclas globales (Carbon RegisterEventHotKey: no pide permiso de Accesibilidad)
- saber si hay un boton del mouse presionado en cualquier parte
- quitar el icono del Dock y dejar al mono en todos los escritorios (Spaces)
- abrir el mono al iniciar sesion (LaunchAgent)
"""
import ctypes
import os
import plistlib
import sys

from PySide6.QtCore import QTimer

# ---------------------------------------------------------------- mouse
_cg = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")
_cg.CGEventSourceButtonState.restype = ctypes.c_bool
_cg.CGEventSourceButtonState.argtypes = [ctypes.c_int32, ctypes.c_uint32]


def mouse_presionado():
    """True si el boton izquierdo, derecho o central esta presionado en cualquier parte."""
    return any(_cg.CGEventSourceButtonState(0, boton) for boton in (0, 1, 2))


# ---------------------------------------------------------------- Objective-C minimo
_objc = ctypes.CDLL("/usr/lib/libobjc.A.dylib")
_objc.objc_getClass.restype = ctypes.c_void_p
_objc.objc_getClass.argtypes = [ctypes.c_char_p]
_objc.sel_registerName.restype = ctypes.c_void_p
_objc.sel_registerName.argtypes = [ctypes.c_char_p]


def _msg(obj, selector, *args, argtypes=(), restype=ctypes.c_void_p):
    """[obj selector:args]"""
    tipo = ctypes.CFUNCTYPE(restype, ctypes.c_void_p, ctypes.c_void_p, *argtypes)
    enviar = ctypes.cast(_objc.objc_msgSend, tipo)
    return enviar(obj, _objc.sel_registerName(selector.encode()), *args)


def sin_dock():
    """Que no salga icono en el Dock (el mono vive en la barra de menus)."""
    app = _msg(_objc.objc_getClass(b"NSApplication"), "sharedApplication")
    _msg(app, "setActivationPolicy:", 1, argtypes=(ctypes.c_long,))   # Accessory


# canJoinAllSpaces | stationary | fullScreenAuxiliary
_EN_TODOS_LADOS = (1 << 0) | (1 << 4) | (1 << 8)


def en_todos_los_espacios(widget):
    """La ventana se ve en todos los escritorios y encima de apps en pantalla completa."""
    ventana = _msg(ctypes.c_void_p(int(widget.winId())), "window")
    if ventana:
        _msg(ctypes.c_void_p(ventana), "setCollectionBehavior:", _EN_TODOS_LADOS,
             argtypes=(ctypes.c_ulong,))


# ---------------------------------------------------------------- teclas globales
# Los modificadores se guardan igual que en Windows (como los da Qt) y aqui se traducen.
# En macOS Qt llama "Control" a la tecla Command y "Meta" a la tecla Control.
_MODS = [(0x1, 0x0800),   # Alt     -> Option
         (0x2, 0x0100),   # Control -> Command
         (0x4, 0x0200),   # Shift
         (0x8, 0x1000)]   # Meta    -> Control

_TECLADO = 0x6B657962     # 'keyb'
_TECLA_ABAJO = 5          # kEventHotKeyPressed
_OBJETO = 0x2D2D2D2D      # '----' (kEventParamDirectObject)
_TIPO_ID = 0x686B6964     # 'hkid' (typeEventHotKeyID)
_FIRMA = 0x444A4D4B       # 'DJMK'


class _TipoEvento(ctypes.Structure):
    _fields_ = [("clase", ctypes.c_uint32), ("tipo", ctypes.c_uint32)]


class _IdTecla(ctypes.Structure):
    _fields_ = [("firma", ctypes.c_uint32), ("id", ctypes.c_uint32)]


_Manejador = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)


class TeclasGlobales:
    """Registra teclas que funcionan en cualquier app y avisa con al_presionar((vk, mods))."""

    def __init__(self, al_presionar):
        self.al_presionar = al_presionar
        self.registradas = {}       # id -> ((vk, mods), referencia de Carbon)
        c = ctypes.CDLL("/System/Library/Frameworks/Carbon.framework/Carbon")
        c.GetApplicationEventTarget.restype = ctypes.c_void_p
        c.InstallEventHandler.argtypes = [ctypes.c_void_p, _Manejador, ctypes.c_ulong,
                                          ctypes.POINTER(_TipoEvento), ctypes.c_void_p,
                                          ctypes.POINTER(ctypes.c_void_p)]
        c.GetEventParameter.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32,
                                        ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p,
                                        ctypes.c_void_p]
        c.RegisterEventHotKey.argtypes = [ctypes.c_uint32, ctypes.c_uint32, _IdTecla,
                                          ctypes.c_void_p, ctypes.c_uint32,
                                          ctypes.POINTER(ctypes.c_void_p)]
        c.UnregisterEventHotKey.argtypes = [ctypes.c_void_p]
        self.carbon = c
        self.destino = c.GetApplicationEventTarget()
        self._manejador = _Manejador(self._llego)     # se guarda para que Python no lo borre
        tipos = (_TipoEvento * 1)(_TipoEvento(_TECLADO, _TECLA_ABAJO))
        c.InstallEventHandler(self.destino, self._manejador, 1, tipos, None, None)

    def _llego(self, _siguiente, evento, _datos):
        try:
            ident = _IdTecla()
            self.carbon.GetEventParameter(evento, _OBJETO, _TIPO_ID, None, ctypes.sizeof(ident),
                                          None, ctypes.byref(ident))
            registro = self.registradas.get(ident.id)
            if registro and ident.firma == _FIRMA:
                tecla = registro[0]
                # se atiende despues, ya fuera del aviso del sistema
                QTimer.singleShot(0, lambda: self.al_presionar(tecla))
        except Exception:
            pass                                      # un error aqui no debe tumbar la app
        return 0

    def registrar(self, vk, mods):
        """True si la tecla quedo registrada (False si otra app ya la tenia)."""
        mods_mac = sum(mac for win, mac in _MODS if mods & win)
        nuevo = len(self.registradas) + 1
        ref = ctypes.c_void_p()
        error = self.carbon.RegisterEventHotKey(vk, mods_mac, _IdTecla(_FIRMA, nuevo),
                                                self.destino, 0, ctypes.byref(ref))
        if error or not ref:
            return False
        self.registradas[nuevo] = ((vk, mods), ref)
        return True

    def quitar(self):
        for _tecla, ref in self.registradas.values():
            self.carbon.UnregisterEventHotKey(ref)
        self.registradas = {}


# ---------------------------------------------------------------- abrir al iniciar sesion
_AGENTE = os.path.expanduser("~/Library/LaunchAgents/com.djmonkey.mascota.plist")


def _comando_inicio(principal):
    if getattr(sys, "frozen", False):                 # DJMonkey.app hecha con PyInstaller
        return [sys.executable]
    return [sys.executable, os.path.abspath(principal)]


def inicio_activo():
    return os.path.exists(_AGENTE)


def poner_inicio(activar, principal):
    """Crea o borra el LaunchAgent que abre el mono al iniciar sesion."""
    try:
        if not activar:
            if os.path.exists(_AGENTE):
                os.remove(_AGENTE)
            return
        os.makedirs(os.path.dirname(_AGENTE), exist_ok=True)
        with open(_AGENTE, "wb") as f:
            plistlib.dump({"Label": "com.djmonkey.mascota",
                           "ProgramArguments": _comando_inicio(principal),
                           "RunAtLoad": True,
                           "ProcessType": "Interactive"}, f)
    except OSError:
        pass
