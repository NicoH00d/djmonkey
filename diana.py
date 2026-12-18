"""Juego de la diana: aparece en una pared y hay que atinarle aventando al mono.

Pensado para no pesar: la diana se dibuja una sola vez y no tiene temporizadores; el numerito
de puntos solo anima durante un segundo despues de un tiro. Ninguna de las dos recibe clicks.
"""
import math
import random

from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QWidget

LADO = 15                       # diametro en pixeles del sprite
SEPARACION = 2                  # pixeles de pantalla entre la diana y la pared
MUY_CERCA = 4                   # en anchos de mono: si lo sueltas mas cerca, no cuenta
# (hasta que distancia del centro, multiplicador, texto). La distancia va de 0 (centro) a 1 (orilla).
ANILLOS = [(0.22, 3, "Bullseye!"), (0.45, 2, "Great!"), (0.7, 1.5, "Nice!"), (99, 1, "Hit!")]

COLORES = {"o": "#5a2318", "r": "#e0483a", "w": "#f4efe6", "y": "#ffd23f"}


def _pixmap(escala):
    """Diana pixel art: anillos rojo y blanco, centro amarillo y orilla oscura."""
    pm = QPixmap(LADO * escala, LADO * escala)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    c = (LADO - 1) / 2
    for y in range(LADO):
        for x in range(LADO):
            d = math.hypot(x - c, y - c)
            if d > 7.4:
                continue
            tono = "y" if d < 1.6 else "r" if d < 3.2 else "w" if d < 4.8 else "r" if d < 6.4 else "o"
            p.fillRect(x * escala, y * escala, escala, escala, QColor(COLORES[tono]))
    p.end()
    return pm


def _ventana(widget):
    widget.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                          | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
    widget.setAttribute(Qt.WA_TranslucentBackground)
    widget.setAttribute(Qt.WA_ShowWithoutActivating)
    widget.setAttribute(Qt.WA_TransparentForMouseEvents)
    widget.setAttribute(Qt.WA_MacAlwaysShowToolWindow)


class Diana(QWidget):
    def __init__(self, escala):
        super().__init__()
        _ventana(self)
        self.pm = _pixmap(escala)
        self.setFixedSize(self.pm.size())
        self.r = self.pm.width() / 2

    def paintEvent(self, _):
        p = QPainter(self)
        p.drawPixmap(0, 0, self.pm)
        p.end()

    def centro(self):
        g = self.geometry()
        return g.x() + self.r, g.y() + self.r

    def poner(self, pantalla, lejos_de=None):
        """La pone en una de las dos paredes, a una altura al azar (lejos del mono si se puede)."""
        L, T = pantalla.left(), pantalla.top()
        R, B = L + pantalla.width(), T + pantalla.height()
        margen = pantalla.height() * 0.12
        for _ in range(8):
            derecha = random.random() < 0.5
            x = R - self.width() - SEPARACION if derecha else L + SEPARACION
            y = random.uniform(T + margen, B - margen - self.height())
            if not lejos_de or math.hypot(x + self.r - lejos_de[0], y + self.r - lejos_de[1]) > pantalla.width() / 4:
                break
        self.move(int(x), int(y))
        self.show()


class Puntos(QWidget):
    """Numerito que sube y se desvanece donde le atinaste."""
    DURA = 1100           # ms

    def __init__(self, familia):
        super().__init__()
        _ventana(self)
        self.grande = QFont(familia)
        self.grande.setPixelSize(30)
        self.chica = QFont(familia)
        self.chica.setPixelSize(17)
        self.lineas = []
        self.t = 0
        self.timer = QTimer(self, interval=33, timeout=self._avanzar)

    def mostrar(self, x, y, pantalla, grande, chica="", color="#ffd23f"):
        self.lineas = [(grande, self.grande, QColor(color))]
        if chica:
            self.lineas.append((chica, self.chica, QColor("#ffffff")))
        fm = [QFontMetrics(f) for _, f, _ in self.lineas]
        ancho = max(m.horizontalAdvance(t) for m, (t, _, _) in zip(fm, self.lineas)) + 16
        alto = sum(m.height() for m in fm) + 30           # + espacio para subir
        self.setFixedSize(ancho, alto)
        # centrado en el tiro, sin salirse de la pantalla
        x = min(max(pantalla.left(), x - ancho / 2), pantalla.left() + pantalla.width() - ancho)
        y = min(max(pantalla.top(), y - alto), pantalla.top() + pantalla.height() - alto)
        self.move(int(x), int(y))
        self.t = 0
        self.show()
        self.raise_()
        self.timer.start()
        self.update()

    def _avanzar(self):
        self.t += self.timer.interval()
        if self.t >= self.DURA:
            self.timer.stop()
            self.hide()
        self.update()

    def paintEvent(self, _):
        avance = min(1.0, self.t / self.DURA)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setOpacity(1.0 if avance < 0.6 else (1 - avance) / 0.4)
        y = 30 * (1 - avance)                             # sube 30 px
        for texto, fuente, color in self.lineas:
            fm = QFontMetrics(fuente)
            camino = QPainterPath()
            camino.addText(QPointF((self.width() - fm.horizontalAdvance(texto)) / 2, y + fm.ascent()),
                           fuente, texto)
            p.strokePath(camino, QPen(QColor("#111111"), 4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.fillPath(camino, color)
            y += fm.height()
        p.end()


def calificar(desde, impacto, cercania, ancho_mono, ancho_pantalla):
    """Puntos de un tiro: distancia desde donde lo soltaste (en linea recta) x que tan al centro.

    La distancia se mide del punto donde lo soltaste al punto donde pego, asi que da igual si fue
    una parabola suave o un tiro fuerte: cuenta desde que tan lejos le atinaste.
    Devuelve (puntos, multiplicador, texto).
    """
    distancia = math.hypot(impacto[0] - desde[0], impacto[1] - desde[1])
    if distancia < MUY_CERCA * ancho_mono:
        return 0, 0, "Too close!"
    for hasta, multiplicador, texto in ANILLOS:
        if cercania <= hasta:
            # cruzar toda la pantalla vale 100 antes del multiplicador (igual en cualquier monitor)
            return max(1, round(100 * distancia / ancho_pantalla * multiplicador)), multiplicador, texto
    return 0, 0, ""
