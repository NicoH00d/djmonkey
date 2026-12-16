"""Mascota de escritorio que camina por los bordes de la pantalla.
Click izquierdo: abre/cierra el mini menu de Spotify.
Arrastrar: mueve la mascota (se pega al borde mas cercano).
Click derecho: opciones (quedarse quieto, salir).
"""
import os
import random
import sys

from PySide6.QtCore import QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QAction, QColor, QCursor, QPainter, QPixmap, QTransform
from PySide6.QtWidgets import QApplication, QMenu, QWidget

import spotify
from mascotas import MASCOTA_DEFAULT, MASCOTAS

ESCALA = 3          # tamano de cada pixel del sprite en pantalla
FPS = 30
VELOCIDAD = 1.5     # pixeles de pantalla por cuadro
PROB_TREPAR = 0.6   # al llegar a una esquina: trepar o darse la vuelta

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


# ---------------------------------------------------------------- iconos menu
ICONOS = {
    "prev": ["X....X.", "X...XX.", "X..XXX.", "X.XXXX.", "X..XXX.", "X...XX.", "X....X."],
    "next": [".X....X", ".XX...X", ".XXX..X", ".XXXX.X", ".XXX..X", ".XX...X", ".X....X"],
    "play": [".X.....", ".XX....", ".XXX...", ".XXXX..", ".XXX...", ".XX....", ".X....."],
    "pause": [".XX.XX."] * 7,
    "playpause": [".......", "X...X.X", "XX..X.X", "XXX.X.X", "XX..X.X", "X...X.X", "......."],
}

ICON = 7      # tamano del icono en pixeles del sprite
PAD = 3
GAP = 4
COLA = 4      # alto del piquito de la burbuja


class Burbuja(QWidget):
    """Globito pixel art con anterior / play-pausa / siguiente."""

    def __init__(self, mascota):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.mascota = mascota
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.setMouseTracking(True)
        self.ancho = 1 + PAD + 3 * ICON + 2 * GAP + PAD + 1
        self.alto_cuerpo = 1 + PAD + ICON + PAD + 1
        self.setFixedSize(self.ancho * ESCALA, (self.alto_cuerpo + COLA) * ESCALA)
        self.cola_arriba = False
        self.cola_x = self.ancho // 2
        self.hover = None
        self.presionado = None
        self.estado = None
        self.fuera = 0
        self.vigia = QTimer(self, interval=500, timeout=self._vigilar)

    # --- geometria en pixeles del sprite
    def _y_cuerpo(self):
        return COLA if self.cola_arriba else 0

    def _rect_boton(self, i):
        x = 1 + PAD + i * (ICON + GAP)
        y = self._y_cuerpo() + 1 + PAD
        return QRect(x * ESCALA, y * ESCALA, ICON * ESCALA, ICON * ESCALA).adjusted(-6, -6, 6, 6)

    def _forma(self):
        """Conjunto de pixeles dentro del globo (cuerpo redondeado + piquito)."""
        dentro = set()
        y0 = self._y_cuerpo()
        w, h = self.ancho, self.alto_cuerpo
        for y in range(h):
            for x in range(w):
                if min(x, w - 1 - x) + min(y, h - 1 - y) >= 2:   # esquinas recortadas
                    dentro.add((x, y + y0))
        tx = max(4, min(w - 5, self.cola_x))
        for i in range(COLA):
            mitad = COLA - 1 - i
            y = (y0 + h + i) if not self.cola_arriba else (COLA - 1 - i)
            for x in range(tx - mitad, tx + mitad + 1):
                dentro.add((x, y))
        return dentro

    def paintEvent(self, _):
        p = QPainter(self)
        dentro = self._forma()
        for (x, y) in dentro:
            borde = any((x + dx, y + dy) not in dentro for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            p.fillRect(x * ESCALA, y * ESCALA, ESCALA, ESCALA, BLANCO if borde else NEGRO)
        medio = {"playing": "pause", "paused": "play"}.get(self.estado, "playpause")
        for i, nombre in enumerate(("prev", medio, "next")):
            color = RESALTE if self.hover == i else BLANCO
            r = self._rect_boton(i).adjusted(6, 6, -6, -6)
            off = ESCALA if self.presionado == i else 0
            for y, fila in enumerate(ICONOS[nombre]):
                for x, ch in enumerate(fila):
                    if ch == "X":
                        p.fillRect(r.x() + x * ESCALA, r.y() + y * ESCALA + off, ESCALA, ESCALA, color)
        p.end()

    # --- mostrar junto a la mascota
    def abrir(self):
        self.estado = spotify.estado()
        self.setToolTip(spotify.cancion() or "")
        self.reubicar()
        self.show()
        self.raise_()
        self.fuera = 0
        self.vigia.start()

    def cerrar(self):
        self.vigia.stop()
        self.hide()

    def reubicar(self):
        m = self.mascota.geometry()
        pantalla = self.mascota.pantalla()
        w, h = self.width(), self.height()
        cx = m.center().x()
        self.cola_arriba = m.top() - h < pantalla.top()
        y = m.bottom() + 2 if self.cola_arriba else m.top() - h - 2
        x = max(pantalla.left(), min(pantalla.right() - w, cx - w // 2))
        self.cola_x = (cx - x) // ESCALA
        self.move(x, y)
        self.update()

    def _vigilar(self):
        pos = QCursor.pos()
        if self.geometry().contains(pos) or self.mascota.geometry().contains(pos):
            self.fuera = 0
        else:
            self.fuera += 1
            if self.fuera >= 8:   # 4 segundos lejos del menu
                self.mascota.cerrar_menu()

    # --- mouse
    def _boton_en(self, pos):
        for i in range(3):
            if self._rect_boton(i).contains(pos):
                return i
        return None

    def mouseMoveEvent(self, e):
        b = self._boton_en(e.position().toPoint())
        if b != self.hover:
            self.hover = b
            self.setCursor(Qt.PointingHandCursor if b is not None else Qt.ArrowCursor)
            self.update()

    def leaveEvent(self, _):
        self.hover = None
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.presionado = self._boton_en(e.position().toPoint())
            self.update()

    def mouseReleaseEvent(self, e):
        b = self.presionado
        self.presionado = None
        self.update()
        if b is None or b != self._boton_en(e.position().toPoint()):
            return
        [spotify.anterior, spotify.play_pausa, spotify.siguiente][b]()
        if b == 1 and self.estado:
            self.estado = "paused" if self.estado == "playing" else "playing"
        QTimer.singleShot(500, self._refrescar)

    def _refrescar(self):
        nuevo = spotify.estado()
        if nuevo:
            self.estado = nuevo
        self.setToolTip(spotify.cancion() or "")
        self.update()


class Mascota(QWidget):
    ABAJO, DERECHA, ARRIBA, IZQUIERDA = range(4)

    def __init__(self, clave=MASCOTA_DEFAULT):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_MacAlwaysShowToolWindow)
        self.setCursor(Qt.PointingHandCursor)

        datos = MASCOTAS[clave]
        pal = datos["paleta"]
        # cuadros[pose] = [cuadro1, cuadro2, parpadeo]
        self.cuadros = {}
        for pose, filas in datos["poses"].items():
            pms = [pixmap_de_filas(f, pal, ESCALA) for f in filas]
            pms.append(pixmap_de_filas([f.replace("e", "b") for f in filas[0]], pal, ESCALA))
            self.cuadros[pose] = pms
        self._cache = {}

        self.borde = self.ABAJO
        self.dir = 1                       # 1: sentido antihorario, -1: horario
        g = self.pantalla()
        self.cx = g.left() + g.width() * random.uniform(0.2, 0.8)
        self.cy = 0
        self.modo = "caminar"              # caminar | quieto | menu | arrastre
        self._proyectar()

        self.pausado = False
        self.t = 0
        self.espera = 0
        self.parpadeo = 0
        self.arrastre_inicio = None

        self.burbuja = Burbuja(self)
        self.timer = QTimer(self, interval=1000 // FPS, timeout=self._tick)
        self.timer.start()
        self._actualizar_ventana()

    # ---------------------------------------------------------- geometria
    def pantalla(self):
        scr = QApplication.screenAt(QPoint(int(getattr(self, "cx", 0)), int(getattr(self, "cy", 0))))
        return (scr or QApplication.primaryScreen()).availableGeometry()

    def _limites(self):
        g = self.pantalla()
        return g.left(), g.top(), g.left() + g.width(), g.top() + g.height()

    def _pose(self, borde=None):
        if self.modo == "arrastre":
            return "colgar"                  # lo cargas de las manos
        borde = self.borde if borde is None else borde
        if borde == self.ABAJO:
            return "caminar"
        if borde == self.ARRIBA:
            return "colgar"
        return "trepar"

    def _espejo(self):
        """Los sprites miran a la derecha: se voltean segun el lado o la direccion."""
        if self.modo == "arrastre":
            return False
        if self.borde == self.ABAJO:
            return self.dir < 0              # camina a la izquierda
        if self.borde == self.ARRIBA:
            return self.dir > 0              # en el techo, dir +1 va a la izquierda
        return self.borde == self.IZQUIERDA  # pared izquierda: pared a su izquierda

    def _proyectar(self):
        """Pega la mascota a su borde actual y la mantiene dentro de la pantalla."""
        L, T, R, B = self._limites()
        pm = self.cuadros[self._pose()][0]
        w, h = pm.width() / 2, pm.height() / 2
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
        espejo = self._espejo()
        clave = (pose, i, espejo)
        if clave not in self._cache:
            pm = self.cuadros[pose][i]
            if espejo:
                pm = pm.transformed(QTransform().scale(-1, 1))
            self._cache[clave] = pm
        return self._cache[clave]

    def _cuadro_actual(self):
        pose = self._pose()
        if self.modo == "caminar":
            lento = 8 if pose == "caminar" else 12
            return self._sprite(pose, (self.t // lento) % 2)
        if self.parpadeo > 0:
            return self._sprite(pose, 2)
        return self._sprite(pose, 0)

    def _actualizar_ventana(self):
        pm = self._cuadro_actual()
        if self.size() != pm.size():
            self.resize(pm.size())
        if self.modo != "arrastre":
            self.move(int(self.cx - pm.width() / 2), int(self.cy - pm.height() / 2))
        self.update()

    # ---------------------------------------------------------- animacion
    def _tick(self):
        self.t += 1
        if self.parpadeo > 0:
            self.parpadeo -= 1
        elif random.random() < 0.01:
            self.parpadeo = 5

        if self.modo == "caminar" and not self.pausado:
            self._caminar()
            if random.random() < 0.004:
                self.modo, self.espera = "quieto", random.randint(FPS * 2, FPS * 6)
        elif self.modo == "quieto" and not self.pausado:
            self.espera -= 1
            if self.espera <= 0:
                self.modo = "caminar"
                if random.random() < 0.3:
                    self.dir *= -1
        self._actualizar_ventana()

    def _caminar(self):
        v = VELOCIDAD * self.dir * (1 if self.borde == self.ABAJO else 0.7)
        dx, dy = {self.ABAJO: (v, 0), self.DERECHA: (0, -v),
                  self.ARRIBA: (-v, 0), self.IZQUIERDA: (0, v)}[self.borde]
        antes = (self.cx, self.cy)
        self.cx += dx
        self.cy += dy
        self._proyectar()
        if abs(self.cx - antes[0]) + abs(self.cy - antes[1]) < 0.01:   # esquina
            if random.random() < PROB_TREPAR:
                self.borde = (self.borde + self.dir) % 4
                self._proyectar()
            else:
                self.dir *= -1

    def paintEvent(self, _):
        p = QPainter(self)
        p.drawPixmap(0, 0, self._cuadro_actual())
        p.end()

    # ---------------------------------------------------------- menu
    def abrir_menu(self):
        self.modo = "menu"
        self._actualizar_ventana()
        self.burbuja.abrir()

    def cerrar_menu(self):
        self.burbuja.cerrar()
        if self.modo == "menu":
            self.modo = "caminar"

    # ---------------------------------------------------------- mouse
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.arrastre_inicio = (e.globalPosition().toPoint(), self.pos())

    def mouseMoveEvent(self, e):
        if not self.arrastre_inicio:
            return
        inicio, pos0 = self.arrastre_inicio
        delta = e.globalPosition().toPoint() - inicio
        if self.modo != "arrastre" and delta.manhattanLength() > 5:
            self.burbuja.cerrar()
            self.modo = "arrastre"
            self._actualizar_ventana()
        if self.modo == "arrastre":
            self.move(pos0 + delta)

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
            self.borde = min(dist, key=dist.get)
            self.modo = "quieto"
            self.espera = FPS * 2
            self._proyectar()
            self._actualizar_ventana()
        elif self.modo == "menu":
            self.cerrar_menu()
        else:
            self.abrir_menu()

    def contextMenuEvent(self, e):
        menu = QMenu()
        quieto = QAction("Pasear" if self.pausado else "Quedarse quieto", menu)
        quieto.triggered.connect(self._alternar_pausa)
        salir = QAction("Salir", menu)
        salir.triggered.connect(QApplication.quit)
        menu.addAction(quieto)
        if sys.platform.startswith("win"):
            inicio = QAction("Iniciar con Windows", menu, checkable=True)
            inicio.setChecked(inicio_windows_activo())
            inicio.toggled.connect(poner_inicio_windows)
            menu.addAction(inicio)
        menu.addSeparator()
        menu.addAction(salir)
        menu.exec(e.globalPos())

    def _alternar_pausa(self):
        self.pausado = not self.pausado
        if self.pausado and self.modo == "caminar":
            self.modo = "quieto"
            self.espera = 1
        elif not self.pausado and self.modo == "quieto":
            self.modo = "caminar"


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    clave = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in MASCOTAS else MASCOTA_DEFAULT
    mascota = Mascota(clave)
    mascota.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
