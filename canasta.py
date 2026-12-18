"""Juego de basketball: una canasta en una pared y hay que encestar aventando al mono hecho bolita.

Pensado para no pesar: la canasta se dibuja una sola vez y no tiene temporizadores (salvo 0.3 s
de la red moviendose al encestar); el numerito de puntos solo anima un segundo. Ninguna recibe
clicks. Los choques con el aro y el tablero se calculan en main.py solo mientras el mono vuela.
"""
import math
import random

from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QPixmap, QTransform
from PySide6.QtWidgets import QWidget

MUY_CERCA = 4                   # en anchos de bolita: si lo sueltas mas cerca, no cuenta
# como entro: (multiplicador, texto)
TIROS = {"limpio": (2, "Swish!"), "tablero": (1.5, "Bank shot!"), "aro": (1, "Score!")}

COLORES = {"w": "#f2f2f2", "g": "#9a9a9a", "o": "#e8692a", "O": "#a8431a", "n": "#e9e4da"}
ANCHO, ALTO = 30, 28            # pixeles del sprite (con la canasta en la pared derecha)
TABLERO_X = ANCHO - 2           # columna donde empieza el tablero
TABLERO_ALTO = 24               # filas del tablero
ARO_Y = 16                      # fila del aro
ARO_X = (1.5, TABLERO_X - 1.5)  # puntas del aro (frente y pegada al tablero): ~2 bolitas de ancho


def _filas(estirada=False):
    """Canasta de lado: tablero, aro y red (la red se estira un poco al encestar)."""
    g = [["."] * ANCHO for _ in range(ALTO)]
    for y in range(TABLERO_ALTO):
        g[y][TABLERO_X], g[y][TABLERO_X + 1] = "w", "g"
    g[0][TABLERO_X] = g[TABLERO_ALTO - 1][TABLERO_X] = "g"
    fin = TABLERO_X - 1                                         # el aro llega hasta el soporte
    g[ARO_Y][fin] = g[ARO_Y + 1][fin] = "g"                     # soporte
    for x in range(1, fin):
        g[ARO_Y][x] = "o"
    for x in range(2, fin - 1):
        g[ARO_Y + 1][x] = "O"
    alto_red = ALTO - ARO_Y - 2 - (0 if estirada else 2)
    for k in range(alto_red):
        r = ARO_Y + 2 + k
        meter = k * 2 // 5 + (1 if estirada else 0)                # la red se cierra hacia abajo
        izq, der = 2 + meter, fin - 2 - meter
        for x in range(izq, der + 1):
            if x in (izq, der) or (x + r) % 3 == 0:
                g[r][x] = "n"
    return g


def _pixmap(escala, izquierda, estirada=False):
    pm = QPixmap(ANCHO * escala, ALTO * escala)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    for y, fila in enumerate(_filas(estirada)):
        for x, ch in enumerate(fila):
            if ch != ".":
                p.fillRect(x * escala, y * escala, escala, escala, QColor(COLORES[ch]))
    p.end()
    return pm.transformed(QTransform().scale(-1, 1)) if izquierda else pm


def _ventana(widget):
    widget.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                          | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
    widget.setAttribute(Qt.WA_TranslucentBackground)
    widget.setAttribute(Qt.WA_ShowWithoutActivating)
    widget.setAttribute(Qt.WA_TransparentForMouseEvents)
    widget.setAttribute(Qt.WA_MacAlwaysShowToolWindow)


class Canasta(QWidget):
    def __init__(self, escala):
        super().__init__()
        _ventana(self)
        self.e = escala
        self.izquierda = False
        self.dibujos = {}                 # (izquierda, estirada) -> pixmap, se hacen una vez
        self.estirada = False
        self.setFixedSize(ANCHO * escala, ALTO * escala)
        self.red = QTimer(self, singleShot=True, interval=300, timeout=self._soltar_red)

    def _dibujo(self):
        clave = (self.izquierda, self.estirada)
        if clave not in self.dibujos:
            self.dibujos[clave] = _pixmap(self.e, *clave)
        return self.dibujos[clave]

    def paintEvent(self, _):
        p = QPainter(self)
        p.drawPixmap(0, 0, self._dibujo())
        p.end()

    def poner(self, pantalla, lejos_de=None):
        """La cuelga en una de las dos paredes, a una altura al azar (lejos del mono si se puede)."""
        L, T = pantalla.left(), pantalla.top()
        R = L + pantalla.width()
        for _ in range(8):
            self.izquierda = random.random() < 0.5
            x = L if self.izquierda else R - self.width()
            y = random.uniform(T + pantalla.height() * 0.15, T + pantalla.height() * 0.6)
            if not lejos_de or abs(x + self.width() / 2 - lejos_de[0]) > pantalla.width() / 3:
                break
        self.move(int(x), int(y))
        self.show()
        self.update()

    # --- geometria en la pantalla (para los choques)
    def _x(self, columna):
        """Columna del sprite -> x en pantalla (volteada si esta en la pared izquierda)."""
        return self.x() + (ANCHO - columna if self.izquierda else columna) * self.e

    def aro(self):
        """(x de la punta del frente, x de la punta del tablero, y del aro)."""
        return self._x(ARO_X[0]), self._x(ARO_X[1]), self.y() + (ARO_Y + 0.5) * self.e

    def tablero(self):
        """(x de la cara del tablero, y de arriba, y de abajo)."""
        cara = self._x(TABLERO_X + (2 if self.izquierda else 0))
        return cara, self.y(), self.y() + TABLERO_ALTO * self.e

    def centro_aro(self):
        a, b, y = self.aro()
        return (a + b) / 2, y

    def enceste(self):
        """La red se estira un momento."""
        self.estirada = True
        self.update()
        self.red.start()

    def _soltar_red(self):
        self.estirada = False
        self.update()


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


def calificar(desde, aro, como, ancho_bola, ancho_pantalla):
    """Puntos de una canasta: distancia desde donde lo soltaste (en linea recta) x como entro.

    La distancia se mide del punto donde lo soltaste al aro, asi que da igual si fue una parabola
    suave o un tiro fuerte: cuenta desde que tan lejos encestaste.
    Devuelve (puntos, multiplicador, texto).
    """
    distancia = math.hypot(aro[0] - desde[0], aro[1] - desde[1])
    if distancia < MUY_CERCA * ancho_bola:
        return 0, 0, "Too close!"
    multiplicador, texto = TIROS[como]
    # encestar desde el otro lado de la pantalla vale 100 antes del multiplicador (en cualquier monitor)
    return max(1, round(100 * distancia / ancho_pantalla * multiplicador)), multiplicador, texto
