"""Prueba de la caida con el mono de verdad, sin ventanas: python prueba_caida.py"""
import os
import time

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication

import main

app = QApplication([])
m = main.Mascota()
m.timer.stop()               # los cuadros se avanzan a mano
POR_DIBUJO = round(main.FPS / main.RITMO)
main.PROB_RESBALAR = 0
L, T, R, B = m._limites()
MEDIO = QPoint((L + R) // 2, (T + B) // 2)


def raton(tipo, p):
    boton = Qt.NoButton if tipo == QEvent.MouseMove else Qt.LeftButton
    app.sendEvent(m, QMouseEvent(tipo, QPointF(m.mapFromGlobal(p)), QPointF(p), boton, Qt.LeftButton, Qt.NoModifier))


def arrastrar(destino, lanzar=QPoint(0, 0)):
    """Agarra el mono, lo lleva a destino, espera quieto y lo suelta (moviendose si lanzar)."""
    p = m.geometry().center()
    raton(QEvent.MouseButtonPress, p)
    raton(QEvent.MouseMove, destino)
    assert m.modo == "arrastre"
    time.sleep(0.12)
    raton(QEvent.MouseMove, destino)
    if not lanzar.isNull():
        time.sleep(0.03)
        raton(QEvent.MouseMove, destino + lanzar)
    raton(QEvent.MouseButtonRelease, destino + lanzar)


def en_borde():
    """True si la ventana esta pegada al borde que dice el mono."""
    return abs({m.ABAJO: m.y() + m.height() - B, m.ARRIBA: m.y() - T,
                m.DERECHA: m.x() + m.width() - R, m.IZQUIERDA: m.x() - L}[m.borde]) <= 1


def caer():
    """Avanza hasta que se agarra de un borde, revisando que nunca se salga de la pantalla."""
    for _ in range(600):
        m._tick()
        assert L <= m.x() and m.x() + m.width() <= R + 1 and T <= m.y() and m.y() + m.height() <= B + 1, m.geometry()
        if m.modo != "caida":
            assert (m.modo, m._pose()) == ("quieto", "agachado") and en_borde()
            for _ in range(main.AGACHADO * POR_DIBUJO):
                m._tick()
            assert m._pose() != "agachado" and en_borde()      # ya se paro
            return m.borde
    raise AssertionError("nunca aterrizo")


# soltada en medio: cae derechito, aunque este en pausa
m.pausado = True
arrastrar(MEDIO)
assert (m.modo, m.vx, m.vy) == ("caida", 0, 0)
x = m.cx
assert caer() == m.ABAJO and m.cx == x
m.pausado = False

# despacio y cerca de un borde: se pega, como siempre
for borde, p in ((m.ARRIBA, QPoint(MEDIO.x(), T + 40)), (m.IZQUIERDA, QPoint(L + 40, MEDIO.y())),
                 (m.DERECHA, QPoint(R - 40, MEDIO.y())), (m.ABAJO, QPoint(MEDIO.x(), B - 40))):
    arrastrar(p)
    assert (m.modo, m.borde) == ("quieto", borde), borde

# lanzada hacia cada lado (tambien desde un borde y saliendose de la pantalla): siempre aterriza
for desde in (MEDIO, QPoint(L, T), QPoint(R - 1, B - 1)):
    for lanzar in (QPoint(200, -150), QPoint(-200, -150), QPoint(200, 0), QPoint(0, 200)):
        arrastrar(desde, lanzar)
        assert m.modo == "caida" and m.vx * lanzar.x() >= 0 and m.vy * lanzar.y() >= 0
        caer()

# cada borde: mas lento que REBOTA_DESDE se agarra a la primera; mas rapido rebota
for borde, dx, dy in ((m.ABAJO, 0, 1), (m.ARRIBA, 0, -1), (m.DERECHA, 1, 0), (m.IZQUIERDA, -1, 0)):
    for v, rebota in ((main.REBOTA_DESDE - 100, False), (main.REBOTA_DESDE + 100, True)):
        m.cx, m.cy = MEDIO.x() + dx * (R - L) * 0.47, MEDIO.y() + dy * (B - T) * 0.45
        m._soltar(dx * v, dy * v)
        m._tick()
        if rebota:
            assert m.modo == "caida" and m.vx * dx + m.vy * dy < 0, borde
            caer()
        else:
            assert m.modo == "quieto" and caer() == borde, borde

# deslizandose en el piso hasta la pared: se queda en el piso
m.cx, m.cy = R - 60, B - 24
m._soltar(1800, 0)
assert caer() == m.ABAJO

# cayendo de todo lo alto no rebota
m.cx, m.cy = MEDIO.x(), T + 24
m._soltar()
while m.modo == "caida":
    m._tick()
    assert m.vy >= 0, "reboto"

# en el aire: ni menu ni chispita, y se puede atrapar (tambien si Qt lo cuenta como doble click)
for click in (QEvent.MouseButtonPress, QEvent.MouseButtonDblClick):
    arrastrar(MEDIO)
    m._tick()
    m.alternar_menu()
    m.hacer_accion()
    assert m.modo == "caida" and not m.accion_t and not m.burbuja.isVisible()
    raton(click, m.geometry().center())
    assert m.modo == "arrastre"
    raton(QEvent.MouseButtonRelease, m.geometry().center())
    caer()

# resbalon del techo
main.PROB_RESBALAR = 1
m.modo, m.borde = "caminar", m.ARRIBA
m._actualizar_ventana()
for _ in range(POR_DIBUJO):
    m._tick()
assert m.modo == "caida"
assert caer() == m.ABAJO

# mas FPS se ve mas suave, pero no lo hace mas rapido
main.random.random = lambda: 0.999      # sin azar: camina parejo
for main.FPS in (21, 42, 62, 124):
    m.modo, m.borde, m.dir, m.cx = "caminar", m.ABAJO, 1, L + 100
    for _ in range(main.FPS):
        m._tick()
    assert abs(m.cx - L - 100 - main.VELOCIDAD) < 2, (main.FPS, m.cx)
    m.cx, m.cy, n = MEDIO.x(), T + 24, 0
    m._soltar()
    while m.modo == "caida":
        m._tick()
        n += 1
    ideal = (2 * (B - T - 48) / main.GRAVEDAD) ** 0.5
    assert abs(n / main.FPS - ideal) < 0.06, (main.FPS, n / main.FPS, ideal)

print("ok", flush=True)
os._exit(0)                  # sin esperar al hilo de Spotify
