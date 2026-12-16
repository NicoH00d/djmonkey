"""Sprites de las mascotas en pixel art.

Cada mascota es una lista de filas de texto: cada letra es un pixel con el
color indicado en su paleta, y '.' es transparente. La mascota debe mirar
hacia la DERECHA con los pies en la ultima fila.

Para agregar otra mascota, copia el bloque de "mono" y cambia filas y paleta.
"""

# Mono, sacado de la imagen de referencia (1 letra = 1 pixel).
_MONO_BASE = [
    ".........aaaaaa..",
    "........aaabbbba.",
    "........aabbbbbb.",
    ".......bbabebbbe.",
    ".......bbabbbbbbb",
    "........aaabbbbbb",
    "..aa...aaccddd...",
    "..a....aacccbdd..",
    "..a...aaabccbdd..",
    "..aaaaaabbcc.dd..",
    "......aa.ddcc.dd.",
    "......aa.dbccbdd.",
]


def _paso(filas):
    """Segundo cuadro de caminata: el cuerpo baja un pixel y la cola se mueve."""
    vacia = "." * len(filas[0])
    nuevo = [vacia] + filas[:10] + [filas[11]]
    # cola un poco levantada
    nuevo[6] = ".a" + nuevo[6][2:]
    nuevo[7] = ".aa." + nuevo[7][4:]
    nuevo[8] = "..a." + nuevo[8][4:]
    nuevo[9] = "..a." + nuevo[9][4:]
    nuevo[10] = "..aaaaaa" + nuevo[10][8:]
    return nuevo


def _parpadeo(filas):
    return [f.replace("e", "b") for f in filas]


MASCOTAS = {
    "mono": {
        "nombre": "Mono",
        "paleta": {
            "a": "#813d18",  # cafe pelo
            "b": "#d8a067",  # piel
            "c": "#884a1b",  # cafe medio
            "d": "#5f200e",  # cafe oscuro
            "e": "#201b18",  # ojos
        },
        "caminar": [_MONO_BASE, _paso(_MONO_BASE)],
        "quieto": [_MONO_BASE],
        "parpadeo": _parpadeo(_MONO_BASE),
    },
}

MASCOTA_DEFAULT = "mono"
