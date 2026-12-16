"""Notificacion de "cancion nueva" en la esquina de arriba a la derecha (cuando el mono esta escondido)."""
import random

from PySide6.QtCore import QEasingCurve, QParallelAnimationGroup, QPoint, QPropertyAnimation, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import QApplication, QWidget

FONDO = QColor("#1b1b1b")
BLANCO = QColor("#ffffff")
PAD = 16              # aire alrededor
GAP = 18              # entre el mono y el texto
TEXTO_MAX = 330       # ancho maximo del texto (si no cabe, se corta con ...)
DURACION = 4500       # ms que se queda en pantalla


class Notificacion(QWidget):
    def __init__(self, sprite, familia):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
                         | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.setCursor(Qt.PointingHandCursor)
        self.sprite = sprite
        self.f_titulo = QFont(familia)
        self.f_titulo.setPixelSize(38)
        self.f_artista = QFont(familia)
        self.f_artista.setPixelSize(24)
        self.titulo = self.artista = ""
        self.anim = None
        self.espera = QTimer(self, singleShot=True, interval=DURACION, timeout=self.ocultar)

    # --- texto que parece escrito a mano: cada letra un poco chueca
    def _cortar(self, texto, fuente):
        return QFontMetrics(fuente).elidedText(texto, Qt.ElideRight, TEXTO_MAX)

    def _escribir(self, p, texto, fuente, x, y_base):
        rnd = random.Random(texto)
        fm = QFontMetrics(fuente)
        p.setFont(fuente)
        for letra in texto:
            p.save()
            p.translate(x, y_base + rnd.uniform(-1.6, 1.6))
            p.rotate(rnd.uniform(-4, 4))
            p.drawText(0, 0, letra)
            p.restore()
            x += fm.horizontalAdvance(letra) + rnd.uniform(-0.4, 0.8)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(FONDO)
        p.drawRoundedRect(self.rect(), 12, 12)
        sy = (self.height() - self.sprite.height()) // 2
        p.drawPixmap(PAD, sy, self.sprite)
        x = PAD + self.sprite.width() + GAP
        ft, fa = QFontMetrics(self.f_titulo), QFontMetrics(self.f_artista)
        alto = ft.height() + (fa.height() if self.artista else 0)
        y = (self.height() - alto) // 2
        p.setPen(BLANCO)
        self._escribir(p, self.titulo, self.f_titulo, x, y + ft.ascent())
        if self.artista:
            self._escribir(p, self.artista, self.f_artista, x + 6, y + ft.height() + fa.ascent())
        p.end()

    # --- mostrar / ocultar
    def mostrar(self, titulo, artista, pantalla):
        self.titulo = self._cortar(titulo, self.f_titulo)
        self.artista = self._cortar(artista, self.f_artista)
        ft, fa = QFontMetrics(self.f_titulo), QFontMetrics(self.f_artista)
        ancho_txt = max(ft.horizontalAdvance(self.titulo), fa.horizontalAdvance(self.artista) + 6) + 10
        alto = max(self.sprite.height(), ft.height() + (fa.height() if artista else 0)) + 2 * PAD
        self.setFixedSize(PAD + self.sprite.width() + GAP + ancho_txt + PAD, alto)
        destino = QPoint(pantalla.right() - self.width() - 16, pantalla.top() + 16)

        self._parar()
        self.move(destino + QPoint(40, 0))
        self.setWindowOpacity(0.0)
        self.show()
        self.raise_()
        self.update()
        entra = QParallelAnimationGroup(self)
        for prop, a, b in ((b"windowOpacity", 0.0, 1.0), (b"pos", destino + QPoint(40, 0), destino)):
            an = QPropertyAnimation(self, prop, self)
            an.setDuration(260)
            an.setStartValue(a)
            an.setEndValue(b)
            an.setEasingCurve(QEasingCurve.OutCubic)
            entra.addAnimation(an)
        self.anim = entra
        entra.start()
        self.espera.start()

    def ocultar(self):
        self._parar()
        sale = QPropertyAnimation(self, b"windowOpacity", self)
        sale.setDuration(450)
        sale.setStartValue(self.windowOpacity())
        sale.setEndValue(0.0)
        sale.finished.connect(self.hide)
        self.anim = sale
        sale.start()

    def _parar(self):
        self.espera.stop()
        if self.anim:
            self.anim.stop()
            self.anim = None

    def mousePressEvent(self, _):
        self.ocultar()          # click: se va


def demo():
    """Para probar: python notificacion.py"""
    import sys
    import os
    from PySide6.QtGui import QFontDatabase
    import mascotas
    from main import ESCALA, pixmap_de_filas
    app = QApplication(sys.argv)
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuentes", "GochiHand-Regular.ttf")
    fam = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(ruta))[0]
    d = mascotas.MASCOTAS["mono"]
    n = Notificacion(pixmap_de_filas(d["poses"]["caminar"][0], d["paleta"], ESCALA + 2), fam)
    n.mostrar("Song Name", "Artist", app.primaryScreen().availableGeometry())
    QTimer.singleShot(6000, app.quit)
    app.exec()


if __name__ == "__main__":
    demo()
