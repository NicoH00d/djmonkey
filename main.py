"""Mascota de escritorio que camina por los bordes de la pantalla.
Click izquierdo: abre/cierra el mini menu de Spotify.
Arrastrar: mueve la mascota (cerca de un borde se pega; si no, se cae o sale volando
hasta agarrarse del borde con el que choque).
Click derecho: opciones (quedarse quieto, salir).
"""
import math
import os
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import (QAction, QColor, QCursor, QFont, QFontDatabase, QFontMetrics, QIcon, QPainter, QPainterPath, QPen, QPixmap,
                           QPolygonF, QTransform)
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QToolTip, QWidget

import config
from sonido import Sonido, SonidoAlAzar
import canasta
import spotify
import teclas
from mascotas import MASCOTA_DEFAULT, MASCOTAS
from notificacion import Notificacion

# carpeta del programa (dentro del .exe, PyInstaller la descomprime en _MEIPASS)
BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))

ESCALA = 3          # tamano de cada pixel del sprite en pantalla
FPS = 62            # veces por segundo que se mueve (monitores de 60 Hz); no cambia la velocidad
RITMO = 21          # cuadros por segundo de las animaciones, las pausas y el azar
VELOCIDAD = 32      # pixeles de pantalla por segundo
PROB_TREPAR = 0.6   # al llegar a una esquina: trepar o darse la vuelta
PROB_ANIMACION = 0.0012   # por cuadro caminando: bailar o cabecear (~cada 30 s)
GIRADAS = ("baile", "dj", "agachado", "perreo")  # poses dibujadas para el piso que se giran segun el borde
DOBLE = 0.4         # segundos para contar como doble click / doble tecla
PERREO_BPM = 95     # Surprise!: tempo del perreo (4/4, al ritmo del dembow)
PERREO_COMPASES = 4 # cuantos compases dura
DEMBOW = (3, 6, 11, 14)   # semicorcheas del compas donde pega el "pa" del dembow
EN_AIRE = ("arrastre", "caida")  # modos en los que no esta pegada a ningun borde
GRAVEDAD = 1800     # pixeles por segundo, por segundo
REBOTA_DESDE = 2100  # pixeles por segundo: si choca mas lento se agarra (caer de todo lo alto da ~1880)
REBOTE = 0.2        # velocidad que conserva al rebotar
FRENADO = 10        # que tan rapido frena al deslizarse en el piso
PARA = 150          # pixeles por segundo: mas lento que esto en el piso se queda
AGACHADO = 6        # cuadros que se queda agachado al aterrizar
PEGARSE = 80        # si la sueltas asi de cerca de un borde (y despacio) se pega
DESPACIO = 240      # pixeles por segundo: mas rapido que esto es lanzarla
PROB_RESBALAR = 0.0008    # por cuadro caminando en el techo: se cae (~cada minuto)
# basketball (Show net): el mono hecho bolita rebota en todo y solo se queda en el piso
REB_PARED = 0.6     # velocidad que conserva al rebotar en paredes, techo y tablero
REB_PISO = 0.45     # y al botar en el piso
BOTA_DESDE = 260    # pixeles por segundo: mas lento que esto ya no bota
REB_ARO = 0.5       # al pegar en el aro

# Spotify se controla en un hilo aparte para que la ventana nunca se trabe.
_trabajador = ThreadPoolExecutor(max_workers=1)


def en_fondo(func):
    _trabajador.submit(func)


TECLAS_GLOBALES = sys.platform.startswith("win") or sys.platform == "darwin"


def mouse_presionado():
    """True si algun boton del mouse esta presionado en cualquier parte (Windows y macOS)."""
    if sys.platform == "darwin":
        import mac
        return mac.mouse_presionado()
    if not sys.platform.startswith("win"):
        return False
    import ctypes
    g = ctypes.windll.user32.GetAsyncKeyState
    return bool((g(0x01) | g(0x02) | g(0x04)) & 0x8000)

BLANCO = QColor("#ffffff")
NEGRO = QColor("#111111")
RESALTE = QColor("#d8a067")


def pixmap_de_filas(filas, paleta, escala):
    w, h = max(len(f) for f in filas), len(filas)
    pm = QPixmap(w * escala, h * escala)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    for y, fila in enumerate(filas):
        for x, ch in enumerate(fila):
            if ch in paleta:
                p.fillRect(x * escala, y * escala, escala, escala, QColor(paleta[ch]))
    p.end()
    return pm


# ---------------------------------------------------------------- inicio Windows
_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_RUN_NOMBRE = "MascotaSpotify"


def _comando_inicio():
    if getattr(sys, "frozen", False):          # .exe hecho con PyInstaller
        return f'"{sys.executable}"'
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    if not os.path.exists(pyw):
        pyw = sys.executable
    return f'"{pyw}" "{os.path.abspath(__file__)}"'


def inicio_windows_activo():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _RUN_KEY) as k:
            winreg.QueryValueEx(k, _RUN_NOMBRE)
            return True
    except OSError:
        return False


def poner_inicio_windows(activar):
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
        if activar:
            winreg.SetValueEx(k, _RUN_NOMBRE, 0, winreg.REG_SZ, _comando_inicio())
        else:
            try:
                winreg.DeleteValue(k, _RUN_NOMBRE)
            except OSError:
                pass


# ---------------------------------------------------------------- menu dibujado
# Globo estilo dibujado a mano: contorno blanco grueso, fondo negro, iconos gordos.
TAMANO_MENU = 0.8                    # 1.0 = tamano original del globo
U = ESCALA / 3 * TAMANO_MENU         # el globo escala junto con la mascota
CUERPO_W, CUERPO_H = 128 * U, 50 * U
COLA_H = 13 * U                      # alto del piquito
MARGEN = 6 * U                       # aire para el trazo
EXTRA = 8 * U                        # espacio arriba/izquierda para el circulito de ayuda
TRAZO = 3.8 * U
ICONO = 25 * U


def _a_mano(path, semilla, amp=1.1 * U, paso=3.0):
    """Le da un temblor de trazo a mano a cada contorno (determinista por semilla)."""
    res = QPainterPath()
    for k, poly in enumerate(path.toFillPolygons()):
        res.addPath(_temblar(poly, semilla + k * 31, amp, paso))
    return res


def _temblar(poly, semilla, amp, paso):
    pts = [QPointF(p) for p in poly]
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts.pop()
    n = len(pts)
    # remuestrear el contorno cada `paso` pixeles
    muestras, dist = [], 0.0
    for k in range(n):
        a, b = pts[k], pts[(k + 1) % n]
        largo = math.hypot(b.x() - a.x(), b.y() - a.y())
        pasos = max(1, int(largo / paso))
        for s in range(pasos):
            t = s / pasos
            muestras.append((QPointF(a.x() + (b.x() - a.x()) * t, a.y() + (b.y() - a.y()) * t),
                             dist + largo * t))
        dist += largo
    rnd = random.Random(semilla)
    f = [rnd.uniform(0, 2 * math.pi) for _ in range(3)]
    m = len(muestras)
    puntos = []
    for k, (p, d) in enumerate(muestras):
        a, b = muestras[k - 1][0], muestras[(k + 1) % m][0]
        nx, ny = b.y() - a.y(), a.x() - b.x()
        ln = math.hypot(nx, ny) or 1
        off = amp * (0.55 * math.sin(d / 11 + f[0]) + 0.3 * math.sin(d / 5.3 + f[1])
                     + 0.15 * math.sin(d / 2.1 + f[2]))
        puntos.append(QPointF(p.x() + nx / ln * off, p.y() + ny / ln * off))
    # curva suave por los puntos medios
    res = QPainterPath()
    mid = lambda p, q: QPointF((p.x() + q.x()) / 2, (p.y() + q.y()) / 2)
    res.moveTo(mid(puntos[-1], puntos[0]))
    for k in range(m):
        res.quadTo(puntos[k], mid(puntos[k], puntos[(k + 1) % m]))
    res.closeSubpath()
    return res


def _icono(nombre, cx, cy, s, semilla):
    """Formas de los iconos, chuecas a proposito como dibujadas a mano."""
    rnd = random.Random(semilla)
    giro = math.radians(rnd.uniform(-5, 5))
    cos_g, sin_g = math.cos(giro), math.sin(giro)

    def figura(puntos, chueco=0.06):
        """Poligono con esquinas movidas al azar y todo el icono un poco girado."""
        pts = []
        for x, y in puntos:
            x += rnd.uniform(-chueco, chueco)
            y += rnd.uniform(-chueco, chueco)
            pts.append(QPointF(cx + (x * cos_g - y * sin_g) * s, cy + (x * sin_g + y * cos_g) * s))
        p.addPolygon(QPolygonF(pts))
        p.closeSubpath()

    def barra(x0, x1, y0=-0.46, y1=0.46):
        figura([(x0, y0), (x1, y0 + rnd.uniform(-0.04, 0.04)), (x1, y1), (x0, y1 + rnd.uniform(-0.04, 0.04))])

    p = QPainterPath()
    if nombre in ("prev", "next"):
        sg = -1 if nombre == "prev" else 1
        barra(sg * 0.52, sg * 0.37)
        figura([(-sg * 0.5, -0.47), (sg * 0.17, rnd.uniform(-0.05, 0.05)), (-sg * 0.5, 0.45)])
    elif nombre == "pause":
        barra(-0.42, -0.12)
        barra(0.1, 0.4)
    else:  # play
        figura([(-0.36, -0.47), (0.48, rnd.uniform(-0.04, 0.04)), (-0.34, 0.46)])
    return p


class Burbuja(QWidget):
    """Globito dibujado con anterior / play-pausa / siguiente."""
    datos = Signal(object, object, object)   # (abierto, estado, cancion) del hilo de Spotify

    def __init__(self, mascota):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.mascota = mascota
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.setMouseTracking(True)
        self.setFixedSize(int(CUERPO_W + 2 * MARGEN + EXTRA), int(CUERPO_H + COLA_H + 2 * MARGEN + EXTRA))
        self.cola_arriba = False
        self.cola_x = self.width() / 2
        self.hover = None
        self.hover_ayuda = False
        self.presionado = None
        self.estado = None
        self.fuera = 0
        self.boton_antes = False
        self.spotify_abierto = True       # si no, el globo ofrece abrir Spotify
        self.abriendo = False
        self.vigia = QTimer(self, interval=50, timeout=self._vigilar)
        self.datos.connect(self._poner_datos)

    # --- geometria
    def _cuerpo(self):
        y = MARGEN + EXTRA + (COLA_H if self.cola_arriba else 0)
        return QRectF(MARGEN + EXTRA, y, CUERPO_W, CUERPO_H)

    def _centro_boton(self, i):
        c = self._cuerpo()
        return QPointF(c.center().x() + (i - 1) * 37 * U, c.center().y())

    def _rect_boton(self, i):
        p = self._centro_boton(i)
        return QRectF(p.x() - 17 * U, p.y() - CUERPO_H / 2, 34 * U, CUERPO_H)

    def _forma(self):
        c = self._cuerpo()
        forma = QPainterPath()
        forma.addRoundedRect(c, 17 * U, 17 * U)
        tx = max(c.left() + 24 * U, min(c.right() - 24 * U, self.cola_x))
        ancho = 10 * U
        if self.cola_arriba:
            tri = [QPointF(tx - ancho, c.top() + 4 * U), QPointF(tx - 1 * U, c.top() - COLA_H + 2 * U),
                   QPointF(tx + ancho, c.top() + 4 * U)]
        else:
            tri = [QPointF(tx - ancho, c.bottom() - 4 * U), QPointF(tx - 1 * U, c.bottom() + COLA_H - 2 * U),
                   QPointF(tx + ancho, c.bottom() - 4 * U)]
        cola = QPainterPath()
        cola.addPolygon(QPolygonF(tri))
        cola.closeSubpath()
        return _a_mano(forma.united(cola), semilla=7)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(BLANCO, TRAZO, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(NEGRO)
        p.drawPath(self._forma())

        if not self.spotify_abierto:
            p.setFont(self._letra())
            p.setPen(RESALTE if self.hover == 0 and not self.abriendo else BLANCO)
            c = self._cuerpo().translated(0, 1.5 * U if self.presionado == 0 else 0)
            p.save()
            p.translate(c.center())
            p.rotate(-2)                      # un poco chueco, como escrito a mano
            p.translate(-c.center())
            p.drawText(c, Qt.AlignCenter, self._texto())
            p.restore()
            self._pintar_ayuda(p)
            p.end()
            return

        medio = "play" if self.estado == "paused" else "pause"
        for i, nombre in enumerate(("prev", medio, "next")):
            color = RESALTE if self.hover == i else BLANCO
            c = self._centro_boton(i)
            dy = 1.5 * U if self.presionado == i else 0
            icono = _a_mano(_icono(nombre, c.x(), c.y() + dy, ICONO, semilla=5 + i * 13),
                            semilla=11 + i, amp=0.9 * U, paso=2.5)
            p.setPen(QPen(color, 2.6 * U, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.setBrush(color)
            p.drawPath(icono)
        self._pintar_ayuda(p)
        p.end()

    # --- signo de ayuda
    def _rect_ayuda(self):
        """Circulito de ayuda montado en la esquina de arriba a la izquierda del globo."""
        c = self._cuerpo()
        r = 7.5 * U
        centro = QPointF(c.left() + 2 * U, c.top() + 1 * U)
        return QRectF(centro.x() - r, centro.y() - r, 2 * r, 2 * r)

    def _pintar_ayuda(self, p):
        r = self._rect_ayuda()
        circulo = QPainterPath()
        circulo.addEllipse(r)
        p.setPen(QPen(BLANCO, 2.6 * U, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(NEGRO)
        p.drawPath(_a_mano(circulo, semilla=3, amp=0.5 * U, paso=2.0))
        f = QFont()
        f.setFamilies(["Segoe Print", "Comic Sans MS", "Chalkboard SE", "Comic Neue", "Sans Serif"])
        f.setBold(True)
        f.setPixelSize(int(11 * U))
        p.setFont(f)
        p.setPen(RESALTE if self.hover_ayuda else BLANCO)
        p.save()
        p.translate(r.center())
        p.rotate(-10)                         # chueco, como dibujado
        p.translate(-r.center())
        p.drawText(r, Qt.AlignCenter, "?")
        p.restore()

    def _pos_ayuda(self):
        """Donde va la ayuda: arriba del globo (o abajo si no cabe), sin tapar los botones."""
        f = QFont()
        f.setFamilies(["Segoe Print", "Comic Sans MS", "Chalkboard SE"])
        f.setBold(True)
        alto = QFontMetrics(f).boundingRect(QRect(0, 0, 2000, 2000), 0, self.texto_ayuda()).height() + 16
        r = self._rect_ayuda()
        arriba = self.mapToGlobal(QPoint(int(r.left()), int(r.top()) - alto - 4))
        pantalla = self.mascota.pantalla()
        if arriba.y() < pantalla.top():
            arriba = self.mapToGlobal(QPoint(int(r.left()), self.height() + 4))
        # Qt mueve el globito un poco abajo/derecha del punto: se compensa
        return arriba - QPoint(2, 21 if sys.platform.startswith("win") else 16)

    def texto_ayuda(self):
        sig = self.mascota.config["atajos"].get("next")
        if TECLAS_GLOBALES and sig:
            siguiente = f"{teclas.texto(sig)} (or double click) for next song"
        else:
            siguiente = "Double click the monkey for next song"
        return f"{siguiente}\nRight click for options"

    # --- mostrar junto a la mascota
    def abrir(self):
        self.reubicar()
        self.show()
        self.raise_()
        self.fuera = 0
        self.boton_antes = mouse_presionado()
        self.vigia.start()
        self.pedir_datos()     # el estado llega despues, sin trabar

    def pedir_datos(self, espera=0.0):
        def tarea():
            if espera:
                time.sleep(espera)
            if spotify.abierto():
                self.datos.emit(True, spotify.estado(), spotify.cancion())
            else:
                self.datos.emit(False, None, None)
        en_fondo(tarea)

    def _poner_datos(self, abierto, estado, cancion):
        self.spotify_abierto = abierto
        if abierto:
            self.abriendo = False
        if estado:
            self.estado = estado
        self.setToolTip(cancion or "")
        self.update()

    def _letra(self):
        """Letra tipo escrita a mano, ajustada para que quepa en el globo."""
        f = QFont()
        f.setFamilies(["Segoe Print", "Comic Sans MS", "Chalkboard SE", "Comic Neue", "Sans Serif"])
        f.setBold(True)
        tam = int(17 * U)
        while tam > 7:
            f.setPixelSize(tam)
            if QFontMetrics(f).horizontalAdvance(self._texto()) < CUERPO_W - 16 * U:
                break
            tam -= 1
        return f

    def _texto(self):
        return "opening..." if self.abriendo else "open Spotify"

    def cerrar(self):
        self.abriendo = False
        self.vigia.stop()
        self.hide()

    def reubicar(self):
        m = self.mascota.geometry()
        pantalla = self.mascota.pantalla()
        w, h = self.width(), self.height()
        cx = m.center().x()
        self.cola_arriba = m.top() - h < pantalla.top()
        y = m.bottom() - int(MARGEN + EXTRA) + 2 if self.cola_arriba else m.top() - h + int(MARGEN) - 2
        x = max(pantalla.left(), min(pantalla.right() - w, cx - w // 2))
        self.cola_x = cx - x
        self.move(x, y)
        self.update()

    def _vigilar(self):
        pos = QCursor.pos()
        dentro = self.geometry().contains(pos) or self.mascota.geometry().contains(pos)
        # click en cualquier otro lado: se cierra
        boton = mouse_presionado()
        if boton and not self.boton_antes and not dentro:
            self.mascota.cerrar_menu()
            return
        self.boton_antes = boton
        # o si el mouse se queda lejos 4 segundos
        self.fuera = 0 if dentro else self.fuera + 1
        if self.fuera >= 80:
            self.mascota.cerrar_menu()

    # --- mouse
    def _boton_en(self, pos):
        if not self.spotify_abierto:          # todo el globo es el boton "abrir Spotify"
            return 0 if self._cuerpo().contains(QPointF(pos)) else None
        for i in range(3):
            if self._rect_boton(i).contains(QPointF(pos)):
                return i
        return None

    def event(self, e):
        # sobre el "?" no se muestra la cancion: ahi va la ayuda
        if e.type() == QEvent.ToolTip and self.hover_ayuda:
            return True
        return super().event(e)

    def mouseMoveEvent(self, e):
        pos = e.position().toPoint()
        ayuda = self._rect_ayuda().adjusted(-2 * U, -2 * U, 2 * U, 2 * U).contains(QPointF(pos))
        if ayuda != self.hover_ayuda:
            self.hover_ayuda = ayuda
            if ayuda:
                QToolTip.showText(self._pos_ayuda(), self.texto_ayuda(), self)
            else:
                QToolTip.hideText()
            self.update()
        b = None if ayuda else self._boton_en(pos)
        if b != self.hover:
            self.hover = b
            self.setCursor(Qt.PointingHandCursor if b is not None else Qt.ArrowCursor)
            self.update()

    def leaveEvent(self, _):
        self.hover = None
        if self.hover_ayuda:
            self.hover_ayuda = False
            QToolTip.hideText()
        self.update()

    def contextMenuEvent(self, e):
        self.mascota.contextMenuEvent(e)      # click derecho en el globo: mismas opciones

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and not self.hover_ayuda:
            self.presionado = self._boton_en(e.position().toPoint())
            self.update()

    def mouseReleaseEvent(self, e):
        b = self.presionado
        self.presionado = None
        self.update()
        if b is None or b != self._boton_en(e.position().toPoint()):
            return
        if not self.spotify_abierto:
            if not self.abriendo:
                self.abriendo = True
                en_fondo(spotify.abrir)
                self.mascota.hacer_accion()
                for s in (3, 3, 4):           # revisa varias veces mientras abre
                    self.pedir_datos(espera=s)
            return
        en_fondo([spotify.anterior, spotify.play_pausa, spotify.siguiente][b])
        self.mascota.hacer_accion()
        if b == 1 and self.estado:
            self.estado = "paused" if self.estado == "playing" else "playing"
        self.pedir_datos(espera=0.4)


# ---------------------------------------------------------------- chispita
class Chispa(QWidget):
    """Chispita pixel art que sale de la mano del mono cuando hace algo."""
    LADO = 15                                   # en pixeles del sprite
    CUADROS = 8

    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                         | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.setFixedSize(self.LADO * ESCALA, self.LADO * ESCALA)
        self.k = 0
        self.timer = QTimer(self, interval=55, timeout=self._avanzar)

    def lanzar(self, centro):
        self.k = 0
        self.move(centro - QPoint(self.width() // 2, self.height() // 2))
        self.show()
        self.raise_()
        self.timer.start()
        self.update()

    def _avanzar(self):
        self.k += 1
        if self.k >= self.CUADROS:
            self.timer.stop()
            self.hide()
        self.update()

    def paintEvent(self, _):
        blanco, amarillo, naranja = QColor("#fffbe6"), QColor("#ffd23f"), QColor("#ff9f1c")
        p = QPainter(self)
        c, k, E = self.LADO // 2, self.k, ESCALA

        def px(x, y, color):
            p.fillRect(x * E, y * E, E, E, color)

        brazo = [1, 2, 3, 3, 2, 1, 0, 0][k]       # cruz del centro
        for i in range(1, brazo + 1):
            color = naranja if i == brazo and brazo > 1 else amarillo
            for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
                px(c + dx, c + dy, color)
        if k in (2, 3):
            for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                px(c + dx, c + dy, amarillo)
        if k <= 4:
            px(c, c, blanco)
        radio = [0, 0, 0, 4, 5, 6, 6, 7][k]       # puntitos que salen volando
        if radio:
            color = amarillo if k < 5 else naranja
            d = round(radio * 0.7)
            for dx, dy in ((radio, 0), (-radio, 0), (0, radio), (0, -radio), (d, d), (d, -d), (-d, d), (-d, -d)):
                if k < 7 or (dx and dy):
                    px(c + dx, c + dy, color)
        p.end()


class Mascota(QWidget):
    info_lista = Signal(object)          # (titulo, artista) que llega del hilo de Spotify
    musica_lista = Signal(bool)          # True si Spotify esta sonando (para bailar)
    ABAJO, DERECHA, ARRIBA, IZQUIERDA = range(4)

    def __init__(self, clave=MASCOTA_DEFAULT):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.setCursor(Qt.PointingHandCursor)

        datos = MASCOTAS[clave]
        pal = datos["paleta"]
        # cuadros[pose] = [cuadro1, cuadro2, ...]; parpadeo[pose] = cuadro1 con ojos cerrados
        self.cuadros, self.parpadeos = {}, {}
        for pose, filas in datos["poses"].items():
            self.cuadros[pose] = [pixmap_de_filas(f, pal, ESCALA) for f in filas]
            self.parpadeos[pose] = pixmap_de_filas([f.replace("e", "b") for f in filas[0]], pal, ESCALA)
        self._cache = {}

        self.borde = self.ABAJO
        self.dir = 1                       # 1: sentido antihorario, -1: horario
        g = self.pantalla()
        self.cx = g.left() + g.width() * random.uniform(0.2, 0.8)
        self.cy = 0
        self.modo = "caminar"              # caminar | quieto | menu | arrastre | caida
        self.accion_t = 0                  # cuadros que le quedan a la animacion de accion
        self.agachado = 0                  # cuadros que le quedan agachado
        self.animacion = None              # "baile" / "dj" / "perreo" mientras esta quieto
        self.perreo_inicio = 0.0
        self.revisando_musica = False
        self._proyectar()

        self.pausado = False
        self.oculto = False
        self.t = 0                         # cuadros de animacion (RITMO)
        self.cuadro = 0                    # cuadros de movimiento (FPS)
        self.pintado = None                # el dibujo que esta en pantalla
        self.espera = 0
        self.parpadeo = 0
        self.arrastre_inicio = None
        self.manos = datos.get("manos", {})
        self.chispa = Chispa()
        self.pos_arrastre = QPoint()
        self.canasta = None                # juego de basketball (se crea al prenderlo)
        self.lanzado_desde = None          # donde lo soltaste en el tiro de ahorita
        self.pego = None                   # en este tiro: None, "tablero" o "aro"
        self.angulo = 0.0                  # cuanto ha girado la bolita (radianes)
        self.marcador = 0                  # puntos de esta sesion
        self.jugaba = False                # la canasta estaba puesta antes de esconder al mono
        # sonidos del mono: se turnan al azar (mono.wav, mono_2.wav, mono_3.wav...)
        carpeta = os.path.join(BASE, "sonidos")
        self.sonido = SonidoAlAzar([os.path.join(carpeta, f) for f in sorted(os.listdir(carpeta))
                                    if f.startswith("mono") and f.endswith(".wav")]
                                   if os.path.isdir(carpeta) else [])
        self.sonido_enceste = Sonido(os.path.join(BASE, "sonidos", "enceste.wav"))
        self.rastro = []                   # (hora, punto) del mouse en los ultimos 0.1 s de arrastre
        self.vx = self.vy = 0              # solo se usan en la caida
        self.ultimo_toque = 0.0
        self.ultima_tecla = None
        self.menu_antes = False
        self.config = config.cargar()
        self.info_vista = "?"                    # ultima cancion vista ("?" = aun no se sabe)
        self.revisor = QTimer(self, interval=700, timeout=self._revisar_cancion)
        self.buscando = False                    # para no encimar revisiones
        self.forzar_notificacion = False
        self.info_lista.connect(self._info_lista)
        self.musica_lista.connect(self._musica_lista)

        self.burbuja = Burbuja(self)
        self.crear_bandeja(datos)
        self.letra = cargar_letra_mano()
        self.notificacion = Notificacion(pixmap_de_filas(datos["poses"]["caminar"][0], pal, 2),
                                         self.letra)
        self.timer = QTimer(self, interval=1000 // FPS, timerType=Qt.PreciseTimer, timeout=self._tick)
        self.timer.start()
        self._actualizar_ventana()
        if sys.platform == "darwin":             # que se vea en todos los escritorios
            import mac
            for ventana in (self, self.burbuja, self.chispa, self.notificacion):
                mac.en_todos_los_espacios(ventana)

    # ---------------------------------------------------------- geometria
    def pantalla(self):
        scr = QApplication.screenAt(QPoint(int(getattr(self, "cx", 0)), int(getattr(self, "cy", 0))))
        return (scr or QApplication.primaryScreen()).availableGeometry()

    def _limites(self):
        g = self.pantalla()
        return g.left(), g.top(), g.left() + g.width(), g.top() + g.height()

    def _pose(self, borde=None):
        if self.modo in EN_AIRE:             # lo agarraste o se cae: se asusta
            if self.jugando() and "bolita" in self.cuadros:
                return "bolita"              # jugando basketball: se hace bolita
            return "asustado" if "asustado" in self.cuadros else "colgar"
        borde = self.borde if borde is None else borde
        base = {self.ABAJO: "caminar", self.ARRIBA: "colgar"}.get(borde, "trepar")
        if self.accion_t:
            accion = "accion" if base == "caminar" else "accion_" + base
            if accion in self.cuadros:
                return accion
        if self.agachado and self.modo == "quieto" and "agachado" in self.cuadros:
            return "agachado"
        if self.animacion and self.modo == "quieto":
            return self.animacion
        return base

    def _espejo(self):
        """Los sprites miran a la derecha: se voltean segun el lado o la direccion."""
        if self.modo in EN_AIRE:
            return False
        if self.borde == self.ABAJO:
            return self.dir < 0              # camina a la izquierda
        if self.borde == self.ARRIBA:
            return self.dir > 0              # en el techo, dir +1 va a la izquierda
        return self.borde == self.IZQUIERDA  # pared izquierda: pared a su izquierda

    def _proyectar(self):
        """Pega la mascota a su borde actual y la mantiene dentro de la pantalla."""
        L, T, R, B = self._limites()
        pose = self._pose()
        pm = self.cuadros[pose][0]
        w, h = pm.width() / 2, pm.height() / 2
        if pose in GIRADAS and self.borde in (self.DERECHA, self.IZQUIERDA):
            w, h = h, w                          # girada 90 grados en la pared
        if self.borde == self.ABAJO:
            self.cy = B - h
            self.cx = min(max(self.cx, L + w), R - w)
        elif self.borde == self.ARRIBA:
            self.cy = T + h
            self.cx = min(max(self.cx, L + w), R - w)
        elif self.borde == self.DERECHA:
            self.cx = R - w
            self.cy = min(max(self.cy, T + h), B - h)
        else:
            self.cx = L + w
            self.cy = min(max(self.cy, T + h), B - h)

    def _sprite(self, pose, i):
        if pose == "bolita":
            # rueda en pasos de 90 grados para que siga viendose pixel art
            espejo, giro = False, 90 * (round(self.angulo / (math.pi / 2)) % 4)
        elif pose in GIRADAS:
            # dibujada para el piso: se voltea segun hacia donde va y se gira hacia su borde
            espejo, giro = self.dir < 0, -90 * self.borde
        else:
            espejo, giro = self._espejo(), 0
        clave = (pose, i, espejo, giro)
        if clave not in self._cache:
            pm = self.parpadeos[pose] if i == "parpadeo" else self.cuadros[pose][i]
            if espejo:
                pm = pm.transformed(QTransform().scale(-1, 1))
            if giro:
                pm = pm.transformed(QTransform().rotate(giro))
            self._cache[clave] = pm
        return self._cache[clave]

    def _cuadro_actual(self):
        pose = self._pose()
        if self.modo in EN_AIRE:
            return self._sprite(pose, (self.t // 4) % len(self.cuadros[pose]))
        if self.accion_t:
            return self._sprite(pose, min(len(self.cuadros[pose]) - 1, self._accion_pasado() // 4))
        if pose == "perreo":
            return self._sprite(pose, self._cuadro_perreo())
        if pose in ("baile", "dj"):
            return self._sprite(pose, (self.t // 9) % len(self.cuadros[pose]))
        if self.modo == "caminar":
            lento = 8 if pose == "caminar" else 10
            return self._sprite(pose, (self.t // lento) % len(self.cuadros[pose]))
        if self.parpadeo > 0:
            return self._sprite(pose, "parpadeo")
        return self._sprite(pose, 0)

    def _actualizar_ventana(self):
        pm = self._cuadro_actual()
        if self.size() != pm.size():
            self.resize(pm.size())
        if self.modo == "arrastre":
            # tiembla del susto
            tx, ty = (random.randint(-1, 1), random.randint(-1, 1)) if self.t % 2 else (0, 0)
            self.move(self.pos_arrastre + QPoint(tx, ty))
        else:
            if self.modo != "caida":
                self._proyectar()            # por si la pose cambio de tamano
            self.move(int(self.cx - pm.width() / 2), int(self.cy - pm.height() / 2))
        if pm is not self.pintado:           # si solo se movio no hace falta repintar
            self.update()

    # ---------------------------------------------------------- animacion
    def _tick(self):
        self.cuadro += 1
        if self.cuadro % max(1, round(FPS / RITMO)) == 0:
            self._animar()
        if self.oculto:
            return
        if self.modo == "caida":                 # aunque este en pausa: no se queda flotando
            self._caer()
        elif self.modo == "caminar" and not self.pausado and not self.accion_t:
            self._caminar()
        self._actualizar_ventana()

    def _animar(self):
        self.t += 1
        self._fin_perreo()
        if self.t % 10 == 0 and me_avisaron():   # alguien abrio otra copia: "aqui estoy"
            if self.oculto:
                self.alternar_visible()
            else:
                self.hacer_accion()
        if self.oculto:
            return
        if self.accion_t:
            self.accion_t -= 1
            momento = 4 * (len(self.cuadros[self._pose()]) - 1)   # cuando la mano ya esta arriba
            if self._accion_pasado() == max(1, momento):
                self._lanzar_chispa()
        if self.agachado:
            self.agachado -= 1
        if self.parpadeo > 0:
            self.parpadeo -= 1
        elif random.random() < 0.01:
            self.parpadeo = 5

        if self.modo == "caminar" and not self.pausado and not self.accion_t:
            if self.borde == self.ARRIBA and random.random() < PROB_RESBALAR:
                self._soltar()
            elif random.random() < 0.004:
                self.modo, self.espera = "quieto", random.randint(RITMO * 3, RITMO * 8)
                self.animacion = None
            elif random.random() < PROB_ANIMACION and not self.revisando_musica:
                # le dan ganas de bailar: primero revisa (en otro hilo) si hay musica
                self.revisando_musica = True
                en_fondo(lambda: self.musica_lista.emit(spotify.estado() == "playing"))
        elif self.modo == "quieto" and not self.pausado:
            self.espera -= 1
            if self.espera <= 0:
                self.modo = "caminar"
                self.animacion = None
                if random.random() < 0.3:
                    self.dir *= -1

    def _caminar(self):
        v = VELOCIDAD / FPS * self.dir * (1 if self.borde == self.ABAJO else 0.7)
        dx, dy = {self.ABAJO: (v, 0), self.DERECHA: (0, -v),
                  self.ARRIBA: (-v, 0), self.IZQUIERDA: (0, v)}[self.borde]
        antes = (self.cx, self.cy)
        self.cx += dx
        self.cy += dy
        self._proyectar()
        if abs(self.cx - antes[0]) + abs(self.cy - antes[1]) < 0.01:   # esquina
            if random.random() < PROB_TREPAR and not self.jugando():
                self.borde = (self.borde + self.dir) % 4
                self._proyectar()
            else:
                self.dir *= -1

    def _soltar(self, vx=0, vy=0):
        self.modo, self.accion_t = "caida", 0
        self.vx, self.vy = vx, vy

    # ---------------------------------------------------------- basketball (Show net)
    def gritar(self):
        """Sonido del mono (si estan prendidos; nunca se encima con el anterior)."""
        self.sonar(self.sonido)

    def sonar(self, sonido):
        if self.config.get("sonidos", True):
            sonido.tocar()

    def _alternar_sonidos(self, si):
        self.config["sonidos"] = si
        config.guardar(self.config)

    def jugando(self):
        return bool(self.canasta and self.canasta.isVisible())

    def alternar_canasta(self):
        if self.jugando():
            self.canasta.hide()
            return
        if not self.canasta:                     # se crea solo la primera vez que juegas
            self.canasta = canasta.Canasta(ESCALA)
            self.puntos = canasta.Puntos(self.letra)
            if sys.platform == "darwin":
                import mac
                for ventana in (self.canasta, self.puntos):
                    mac.en_todos_los_espacios(ventana)
        self.canasta.poner(self.pantalla(), (self.cx, self.cy))
        self.raise_()                            # el mono pasa por encima de la canasta
        self.gritar()
        if self.modo not in EN_AIRE and self.borde != self.ABAJO:
            self._soltar()                       # ya no se puede quedar en paredes ni techo

    def _caer_bola(self):
        """Un cuadro de la bolita: rebota en paredes, techo, tablero y aro; bota en el piso."""
        L, T, R, B = self._limites()
        pm = self._cuadro_actual()
        rb = (pm.width() + pm.height()) / 4
        px, py = self.cx, self.cy
        self.vy += GRAVEDAD / FPS
        self.cx += self.vx / FPS
        self.cy += self.vy / FPS
        if self.jugando():
            self._choques_canasta(px, py, rb)
        if self.cx < L + rb or self.cx > R - rb:
            self.cx = min(max(self.cx, L + rb), R - rb)
            self.vx = (1 if self.cx < (L + R) / 2 else -1) * abs(self.vx) * REB_PARED
        if self.cy < T + rb:
            self.cy, self.vy = T + rb, abs(self.vy) * REB_PARED
        if self.cy > B - rb:
            self.cy = B - rb
            if self.vy > BOTA_DESDE:
                self.vy, self.vx = -self.vy * REB_PISO, self.vx * 0.85
            else:
                self.vy = 0
                self.vx *= 1 - FRENADO / FPS
                if abs(self.vx) < PARA:          # se para y se desenrolla
                    self.lanzado_desde = None
                    self.borde, self.modo, self.espera = self.ABAJO, "quieto", RITMO * 3
                    self.agachado = AGACHADO
        self.angulo += self.vx / FPS / rb        # rueda: gira segun avanza

    def _choques_canasta(self, px, py, rb):
        frente, pegada, ya = self.canasta.aro()
        rr = ESCALA                              # grosor de las puntas del aro
        for ax in (frente, pegada):              # las puntas del aro son dos bolitas duras
            dx, dy = self.cx - ax, self.cy - ya
            d = math.hypot(dx, dy)
            if 0 < d < rb + rr:
                nx, ny = dx / d, dy / d
                self.cx, self.cy = ax + nx * (rb + rr), ya + ny * (rb + rr)
                vn = self.vx * nx + self.vy * ny
                if vn < 0:
                    self.vx -= (1 + REB_ARO) * vn * nx
                    self.vy -= (1 + REB_ARO) * vn * ny
                self.pego = self.pego or "aro"
        cara, arriba, abajo = self.canasta.tablero()
        if arriba < self.cy + rb and self.cy - rb < abajo:
            if self.canasta.izquierda and self.cx - rb < cara and self.vx < 0:
                self.cx, self.vx = cara + rb, -self.vx * REB_PARED
                self.pego = self.pego or "tablero"
            elif not self.canasta.izquierda and self.cx + rb > cara and self.vx > 0:
                self.cx, self.vx = cara - rb, self.vx * -REB_PARED
                self.pego = self.pego or "tablero"
        # canasta: cruza el aro de arriba hacia abajo entre las dos puntas
        if self.lanzado_desde and py < ya <= self.cy:
            xc = px + (self.cx - px) * (ya - py) / (self.cy - py)
            if min(frente, pegada) < xc < max(frente, pegada):
                self._anotar(rb)

    def _anotar(self, rb):
        desde, self.lanzado_desde = self.lanzado_desde, None
        pantalla = self.pantalla()
        aro = self.canasta.centro_aro()
        puntos, _, texto = canasta.calificar(desde, aro, self.pego or "limpio", 2 * rb, pantalla.width())
        self.canasta.enceste()
        self.sonar(self.sonido_enceste)
        x, y = aro[0], aro[1] - 8 * ESCALA
        if not puntos:
            self.puntos.mostrar(x, y, pantalla, texto, "shoot from farther", "#ffffff")
            return
        self.marcador += puntos
        record = puntos > self.config.get("record", 0)
        if record:
            self.config["record"] = puntos
            config.guardar(self.config)
        self.puntos.mostrar(x, y, pantalla, f"+{puntos}", "New record!" if record else f"{texto}  Score {self.marcador}")
        # la canasta se cambia de lugar un momento despues
        QTimer.singleShot(1200, lambda: self.jugando() and self.canasta.poner(self.pantalla(), (self.cx, self.cy)))

    def _caer(self):
        """Un cuadro de caida: al chocar con un borde se agarra de el, o rebota si iba muy rapido."""
        if self.jugando():
            return self._caer_bola()
        L, T, R, B = self._limites()             # antes de moverse: no se sale de su pantalla
        pm = self._cuadro_actual()
        w, h = pm.width() / 2, pm.height() / 2
        self.vy += GRAVEDAD / FPS
        x, y = self.cx + self.vx / FPS, self.cy + self.vy / FPS
        self.cx, self.cy = min(max(x, L + w), R - w), min(max(y, T + h), B - h)
        # solo choca si iba hacia afuera (la pueden soltar ya un poco salida de la pantalla)
        agarra = None
        if (x - self.cx) * self.vx > 0:
            pared = self.DERECHA if self.vx > 0 else self.IZQUIERDA
            self.vx *= 0 if abs(self.vx) < REBOTA_DESDE else -REBOTE
            if not self.vx:
                agarra = pared
        if (y - self.cy) * self.vy > 0:
            piso = self.vy > 0
            self.vy *= 0 if abs(self.vy) < REBOTA_DESDE else -REBOTE
            if piso:                             # el piso le gana a la pared, y primero se desliza
                self.vx *= 1 - FRENADO / FPS
                agarra = self.ABAJO if not self.vy and abs(self.vx) < PARA else None
            elif not self.vy:
                agarra = self.ARRIBA
        if agarra is not None:
            self.lanzado_desde = None
            self.borde = agarra
            self.modo, self.espera = "quieto", RITMO * 3
            self.agachado = AGACHADO

    def paintEvent(self, _):
        p = QPainter(self)
        self.pintado = self._cuadro_actual()
        p.drawPixmap(0, 0, self.pintado)
        p.end()

    # ---------------------------------------------------------- menu
    def abrir_menu(self):
        self.modo = "menu"
        self.animacion = None
        self._actualizar_ventana()
        self.burbuja.abrir()

    def cerrar_menu(self):
        self.burbuja.cerrar()
        if self.modo == "menu":
            self.modo = "caminar"

    def alternar_menu(self):
        if self.modo == "menu":
            self.cerrar_menu()
        elif self.modo not in EN_AIRE:
            self.abrir_menu()

    def toque(self):
        """Click en el mono: abre/cierra el menu al instante.
        Doble click: el menu regresa como estaba y cambia la cancion."""
        ahora = time.monotonic()
        doble = self.ultima_tecla == "mouse" and ahora - self.ultimo_toque < DOBLE
        self.ultima_tecla = "mouse"
        if doble:
            self.ultimo_toque = 0.0
            if self.menu_antes != (self.modo == "menu"):
                self.alternar_menu()
            self.siguiente_cancion()
        else:
            self.ultimo_toque = ahora
            self.menu_antes = self.modo == "menu"
            self.alternar_menu()

    # ---------------------------------------------------------- accion
    DURACION_ACCION = 22

    def hacer_accion(self):
        """Levanta la mano y saca una chispita (al cambiar cancion, play, etc.)."""
        if self.modo in EN_AIRE or self.oculto:
            return
        self.accion_t = self.DURACION_ACCION
        self._actualizar_ventana()

    def _accion_pasado(self):
        return self.DURACION_ACCION - self.accion_t

    def _lanzar_chispa(self):
        pose = self._pose()
        pm = self._cuadro_actual()
        mano = self.manos.get(pose)
        if mano:
            hx, hy = mano
            x, y = (hx + 0.5) * ESCALA, (hy + 0.5) * ESCALA
            if self._espejo():
                x = pm.width() - x
        else:
            x, y = pm.width() / 2, 0
        nx, ny = (0, 1) if self.borde == self.ARRIBA else (0, -1)
        sep = 3 * ESCALA                     # un poco hacia arriba de la mano (abajo en el techo)
        self.chispa.lanzar(self.pos() + QPoint(int(x + nx * sep), int(y + ny * sep)))

    def siguiente_cancion(self):
        en_fondo(spotify.siguiente)
        self.hacer_accion()
        if self.burbuja.isVisible():
            self.burbuja.pedir_datos(espera=0.4)
        if self.oculto:
            self.buscar_cancion(espera=0.3)      # para que la notificacion salga rapido

    # ---------------------------------------------------------- teclas globales (Windows y macOS)
    def registrar_atajos(self):
        if not TECLAS_GLOBALES:
            return
        if not hasattr(self, "atajos_win"):
            self.atajos_win = teclas.Atajos(int(self.winId()), self._presion)
            QApplication.instance().aboutToQuit.connect(self.atajos_win.quitar)
        # (vk, mods) -> {"simple": accion, "doble": accion}
        self.mapa_teclas = {}
        for accion, a in self.config["atajos"].items():
            if a:
                t = self.mapa_teclas.setdefault((a["vk"], a["mods"]), {"simple": None, "doble": None})
                t["doble" if a.get("doble") else "simple"] = accion
        fallaron = self.atajos_win.registrar(self.config["atajos"])
        if fallaron and self.bandeja:
            self.bandeja.showMessage("DJ Monkey", "Another app is already using: " + ", ".join(fallaron)
                                     + ". Change it in Key bindings.")

    def _presion(self, tecla):
        """Llego una tecla global. Una vez = su accion; dos veces rapido = su accion x2."""
        t = self.mapa_teclas.get(tecla)
        if not t:
            return
        ahora = time.monotonic()
        doble = self.ultima_tecla == tecla and ahora - self.ultimo_toque < DOBLE
        if doble and t["doble"]:
            self.ultimo_toque = 0.0
            if t["simple"] == "menu" and self.menu_antes != (self.modo == "menu"):
                self.alternar_menu()             # el primer toque abrio el menu: se regresa
            self.ejecutar(t["doble"])
            return
        self.ultima_tecla, self.ultimo_toque = tecla, ahora
        self.menu_antes = self.modo == "menu"
        if t["simple"]:
            self.ejecutar(t["simple"])

    def ejecutar(self, accion):
        if accion == "menu":
            if not self.oculto:
                self.alternar_menu()
                self.burbuja.fuera = -80         # da mas tiempo si se abrio con teclado
            return
        if accion == "next":
            self.siguiente_cancion()
            return
        if accion == "song":
            self.forzar_notificacion = True      # sale aunque la cancion no haya cambiado
            self.buscar_cancion()
            return
        en_fondo({"prev": spotify.anterior, "playpause": spotify.play_pausa}[accion])
        self.hacer_accion()
        if self.burbuja.isVisible():
            self.burbuja.pedir_datos(espera=0.4)
        if self.oculto:
            self.buscar_cancion(espera=0.3)

    def abrir_teclas(self):
        if hasattr(self, "atajos_win"):
            self.atajos_win.quitar()             # para que la ventana pueda "oir" las teclas
        v = teclas.VentanaTeclas(self.config["atajos"], self.letra)
        if v.exec():
            self.config["atajos"] = v.atajos
            config.guardar(self.config)
        self.registrar_atajos()

    def nativeEvent(self, tipo, mensaje):
        if sys.platform.startswith("win"):
            import ctypes.wintypes
            nombre = tipo.data() if hasattr(tipo, "data") else bytes(tipo)
            if nombre == b"windows_generic_MSG":
                msg = ctypes.wintypes.MSG.from_address(int(mensaje))
                if msg.message == 0x0312 and hasattr(self, "atajos_win"):   # WM_HOTKEY
                    tecla = self.atajos_win.tecla(msg.wParam)
                    if tecla:
                        self._presion(tecla)
                        return True, 0
        return super().nativeEvent(tipo, mensaje)

    # ---------------------------------------------------------- notificacion de cancion (escondido)
    def buscar_cancion(self, espera=0.0):
        def tarea():
            if espera:
                time.sleep(espera)
            self.info_lista.emit(spotify.info())   # None si Spotify esta cerrado
        en_fondo(tarea)

    def _revisar_cancion(self):
        if self.oculto and self.config["notificaciones"] and not self.buscando:
            self.buscando = True
            self.buscar_cancion()

    def _info_lista(self, info):
        self.buscando = False
        if self.forzar_notificacion:
            self.forzar_notificacion = False
            if info:
                self.notificacion.mostrar(info[0], info[1], self.pantalla())
            else:
                self.notificacion.mostrar("Nothing playing", "Spotify is closed", self.pantalla())
            self.info_vista = info
            return
        anterior, self.info_vista = self.info_vista, info
        if anterior == "?" or not info or info == anterior:
            return                               # primera vez o sin cambio: no avisa
        if self.oculto and self.config["notificaciones"]:
            self.notificacion.mostrar(info[0], info[1], self.pantalla())

    # ---------------------------------------------------------- Surprise! (perreo)
    def sorpresa(self):
        """Se pone a perrear en 4/4 al ritmo del dembow (ver _cuadro_perreo)."""
        if self.oculto or self.modo in EN_AIRE or "perreo" not in self.cuadros:
            return
        self.cerrar_menu()
        self.modo, self.animacion, self.espera = "quieto", "perreo", 10 ** 9
        self.perreo_inicio = time.monotonic()
        self._actualizar_ventana()

    def _cuadro_perreo(self):
        """Que cuadro toca segun el ritmo del dembow (4/4, cada compas en 16 semicorcheas):
        en cada tiempo (bombo) la cadera baja, y en el tiempo 1 baja todo el cuerpo; en los golpes
        del dembow da un brinco con la cola; en el resto rebota. En el tiempo 4 voltea atras."""
        tiempos = (time.monotonic() - self.perreo_inicio) * PERREO_BPM / 60
        paso = int(tiempos * 4) % 16
        if paso == 0:
            nivel = 0                            # tiempo 1: hasta abajo
        elif paso in (4, 8, 12):
            nivel = 1                            # bombo en los tiempos 2, 3 y 4
        elif paso in DEMBOW:
            nivel = 3                            # golpe del dembow: brinco
        else:
            nivel = 2
        voltea = paso >= 12                      # tiempo 4: mira hacia atras
        return nivel + 4 * voltea

    def _fin_perreo(self):
        if self.animacion == "perreo" and \
                time.monotonic() - self.perreo_inicio >= PERREO_COMPASES * 4 * 60 / PERREO_BPM:
            self.animacion = None
            self.modo = "quieto" if self.pausado else "caminar"
            self.hacer_accion()                  # remata con su chispita

    def _musica_lista(self, sonando):
        """Solo baila o cabecea si hay musica sonando."""
        self.revisando_musica = False
        if not sonando or self.modo != "caminar" or self.oculto or self.pausado:
            return
        opciones = [a for a in ("baile", "dj") if a in self.cuadros]
        if opciones:
            self.modo, self.espera = "quieto", random.randint(RITMO * 6, RITMO * 11)
            self.animacion = random.choice(opciones)
            self._actualizar_ventana()

    def _alternar_notificaciones(self, si):
        self.config["notificaciones"] = si
        config.guardar(self.config)

    # ---------------------------------------------------------- mouse
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.arrastre_inicio = (e.globalPosition().toPoint(), self.pos())
            self.rastro = []
            self.lanzado_desde = None
            self._anotar_mouse(e)
            if self.modo == "caida":             # atrapada en el aire
                self.modo, self.pos_arrastre = "arrastre", self.pos()

    def _anotar_mouse(self, e):
        ahora = time.monotonic()
        self.rastro = [r for r in self.rastro if ahora - r[0] < 0.1]
        self.rastro.append((ahora, e.globalPosition().toPoint()))

    def _velocidad_mouse(self):
        """Pixeles por segundo en los ultimos 0.1 s (si el mouse ya estaba quieto, 0)."""
        (t0, a), (t1, b) = self.rastro[0], self.rastro[-1]
        seg = max(0.03, t1 - t0)
        return (b.x() - a.x()) / seg, (b.y() - a.y()) / seg

    def mouseMoveEvent(self, e):
        if not self.arrastre_inicio:
            return
        self._anotar_mouse(e)
        inicio, pos0 = self.arrastre_inicio
        delta = e.globalPosition().toPoint() - inicio
        if self.modo != "arrastre" and delta.manhattanLength() > 5:
            self.burbuja.cerrar()
            self.modo = "arrastre"
            self.animacion = None
        if self.modo == "arrastre":
            self.pos_arrastre = pos0 + delta
            self._actualizar_ventana()

    def mouseDoubleClickEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        if self.modo == "caida":
            self.mousePressEvent(e)          # la atraparon justo despues de soltarla
        else:
            self.toque()                     # el segundo click del doble

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.LeftButton or not self.arrastre_inicio:
            return
        self.arrastre_inicio = None
        if self.modo == "arrastre":
            c = self.geometry().center()
            self.cx, self.cy = c.x(), c.y()
            L, T, R, B = self._limites()
            dist = {self.ABAJO: B - c.y(), self.ARRIBA: c.y() - T,
                    self.DERECHA: R - c.x(), self.IZQUIERDA: c.x() - L}
            borde = min(dist, key=dist.get)
            self._anotar_mouse(e)
            vx, vy = self._velocidad_mouse()
            if self.jugando() and borde != self.ABAJO:
                dist[borde] = PEGARSE                     # jugando solo se pega al piso
            if dist[borde] < PEGARSE and math.hypot(vx, vy) < DESPACIO:
                self.borde = borde
                self.modo = "quieto"
                self.espera = RITMO * 3
                self._proyectar()
            else:
                self._soltar(vx, vy)
                self.lanzado_desde = (self.cx, self.cy)   # para el basketball
                self.pego = None
            self._actualizar_ventana()
        else:
            self.toque()

    def contextMenuEvent(self, e):
        menu = QMenu()
        self.llenar_menu(menu)
        menu.exec(e.globalPos())

    def llenar_menu(self, menu):
        """Opciones del click derecho (en el mono, el globo y el icono de la bandeja)."""
        menu.clear()
        ver = QAction("Show monkey" if self.oculto else "Hide monkey", menu)
        ver.triggered.connect(self.alternar_visible)
        menu.addAction(ver)
        quieto = QAction("Walk around" if self.pausado else "Stay still", menu)
        quieto.triggered.connect(self._alternar_pausa)
        quieto.setEnabled(not self.oculto)
        texto_red = "Hide net" if self.jugando() else "Show net"
        if self.jugando() or self.config.get("record"):
            texto_red += f"  (score {self.marcador}, best shot {self.config.get('record', 0)})"
        red_menu = QAction(texto_red, menu)
        red_menu.triggered.connect(self.alternar_canasta)
        red_menu.setEnabled(not self.oculto)
        salir = QAction("Quit", menu)
        salir.triggered.connect(QApplication.quit)
        menu.addAction(quieto)
        menu.addAction(red_menu)
        sorpresa = QAction("Surprise!", menu)
        sorpresa.triggered.connect(self.sorpresa)
        sorpresa.setEnabled(not self.oculto and "perreo" in self.cuadros)
        menu.addAction(sorpresa)
        if self.sonido.dura is not None or self.sonido_enceste.dura is not None:   # si hay sonidos
            sonidos = QAction("Sounds", menu, checkable=True)
            sonidos.setChecked(self.config.get("sonidos", True))
            sonidos.toggled.connect(self._alternar_sonidos)
            menu.addAction(sonidos)
        notif = QAction("Song notifications (when hidden)", menu, checkable=True)
        notif.setChecked(self.config["notificaciones"])
        notif.toggled.connect(self._alternar_notificaciones)
        menu.addAction(notif)
        if TECLAS_GLOBALES:
            atajos = QAction("Key bindings...", menu)
            atajos.triggered.connect(self.abrir_teclas)
            menu.addAction(atajos)
        if sys.platform == "darwin":
            import mac
            inicio = QAction("Start at login", menu, checkable=True)
            inicio.setChecked(mac.inicio_activo())
            inicio.toggled.connect(lambda si: mac.poner_inicio(si, __file__))
            menu.addAction(inicio)
        elif sys.platform.startswith("win"):
            inicio = QAction("Start with Windows", menu, checkable=True)
            inicio.setChecked(inicio_windows_activo())
            inicio.toggled.connect(poner_inicio_windows)
            menu.addAction(inicio)
        menu.addSeparator()
        menu.addAction(salir)

    # ---------------------------------------------------------- bandeja (iconos ocultos)
    def crear_bandeja(self, datos):
        self.bandeja = None
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        filas = datos.get("icono") or datos["poses"]["caminar"][0]
        icono = QIcon()
        for lado in (16, 20, 24, 32, 48, 64):
            pm = pixmap_de_filas(filas, datos["paleta"], max(1, lado // max(len(filas[0]), len(filas))))
            cuadro = QPixmap(lado, lado)
            cuadro.fill(Qt.transparent)
            p = QPainter(cuadro)
            p.drawPixmap((lado - pm.width()) // 2, (lado - pm.height()) // 2, pm)
            p.end()
            icono.addPixmap(cuadro)
        self.bandeja = QSystemTrayIcon(icono, self)
        self.bandeja.setToolTip("DJ Monkey")
        self.menu_bandeja = QMenu()
        self.menu_bandeja.aboutToShow.connect(lambda: self.llenar_menu(self.menu_bandeja))
        self.llenar_menu(self.menu_bandeja)
        self.bandeja.setContextMenu(self.menu_bandeja)
        self.bandeja.activated.connect(self._click_bandeja)
        self.bandeja.show()

    def _click_bandeja(self, razon):
        # click izquierdo en el icono: mostrar/ocultar
        # (en macOS el click ya abre el menu, que trae Hide/Show monkey)
        if razon == QSystemTrayIcon.Trigger and sys.platform != "darwin":
            self.alternar_visible()

    def alternar_visible(self):
        if self.oculto:
            self.oculto = False
            self.revisor.stop()
            self.notificacion.ocultar()
            self.show()
            self.gritar()
            if self.canasta and self.jugaba:
                self.canasta.show()
            self.hacer_accion()                  # saluda con su chispita
        else:
            self.cerrar_menu()
            self.chispa.hide()
            self.jugaba = self.jugando()
            if self.canasta:
                self.canasta.hide()
            self.oculto = True
            self.hide()
            self.gritar()
            self.info_vista = "?"                # la cancion de ahorita no se avisa
            self.buscar_cancion()
            self.revisor.start()

    def _alternar_pausa(self):
        self.pausado = not self.pausado
        if self.pausado and self.modo == "caminar":
            self.modo = "quieto"
            self.espera = 1
        elif not self.pausado and self.modo == "quieto":
            self.modo = "caminar"


# ---------------------------------------------------------------- letra a mano
def cargar_letra_mano():
    """Letra tipo plumon (Gochi Hand, licencia OFL) para la notificacion."""
    ruta = os.path.join(BASE, "fuentes", "GochiHand-Regular.ttf")
    familias = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(ruta))
    return familias[0] if familias else "Comic Sans MS"


# ---------------------------------------------------------------- una sola instancia
_candado = None      # se guarda para que el candado dure mientras corre el programa
_aviso = None        # (Windows) evento para que otra copia le avise al mono que ya corre
_avisado = False     # (macOS y Linux) otra copia mando la senal SIGUSR1


def _senal_aviso(*_):
    global _avisado
    _avisado = True


def ya_esta_corriendo():
    """True si ya hay un mono abierto. Si hay, le avisa para que haga su chispita."""
    global _candado, _aviso
    if sys.platform.startswith("win"):
        import ctypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateMutexW.restype = ctypes.c_void_p
        k32.CreateEventW.restype = ctypes.c_void_p
        _candado = k32.CreateMutexW(None, False, "Local\\DJMonkeyMascota")
        otro = ctypes.get_last_error() == 183          # ERROR_ALREADY_EXISTS
        _aviso = k32.CreateEventW(None, False, False, "Local\\DJMonkeyAviso")
        if otro and _aviso:
            k32.SetEvent(ctypes.c_void_p(_aviso))
        return otro
    import fcntl
    import signal
    import tempfile
    # el candado guarda el numero de proceso del mono que ya corre, para poder avisarle
    _candado = open(os.path.join(tempfile.gettempdir(), "djmonkey.lock"), "a+")
    try:
        fcntl.flock(_candado, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        try:
            _candado.seek(0)
            os.kill(int(_candado.read().strip()), signal.SIGUSR1)
        except (OSError, ValueError):
            pass
        return True
    _candado.seek(0)
    _candado.truncate()
    _candado.write(str(os.getpid()))
    _candado.flush()
    signal.signal(signal.SIGUSR1, _senal_aviso)
    return False


def me_avisaron():
    """True si otra copia intento abrirse."""
    global _avisado
    if _avisado:
        _avisado = False
        return True
    if not _aviso:
        return False
    import ctypes
    return ctypes.windll.kernel32.WaitForSingleObject(ctypes.c_void_p(_aviso), 0) == 0


def main():
    if ya_esta_corriendo():
        return
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    if sys.platform == "darwin":
        import mac
        mac.sin_dock()
    # globitos de texto (cancion y ayuda) con el mismo estilo del menu
    app.setStyleSheet("QToolTip { color: white; background-color: #111111; border: 2px solid white;"
                      " border-radius: 7px; padding: 4px 6px; font-weight: bold;"
                      " font-family: 'Segoe Print', 'Comic Sans MS', 'Chalkboard SE'; }")
    clave = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in MASCOTAS else MASCOTA_DEFAULT
    mascota = Mascota(clave)
    mascota.show()
    mascota.registrar_atajos()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
