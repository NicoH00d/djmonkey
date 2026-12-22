"""Sprites de las mascotas en pixel art.

Cada cuadro es una lista de filas de texto: cada letra es un pixel con el
color indicado en su paleta, y '.' es transparente. Todas miran a la DERECHA.

Poses (cada una con los cuadros de animacion que quieras):
- caminar: pies en la ultima fila (borde de abajo).
- trepar:  manos y pies tocando la columna de la derecha (paredes).
- colgar:  manos en la primera fila (techo).
- asustado: cuando lo arrastras (opcional; si no hay, usa colgar).
- agachado: un momento al aterrizar de una caida (opcional).
- bolita: hecho bolita para el basketball, cuando lo agarras o vuela (opcional).
- perreo: para Surprise! (opcional), de lado y agachado. 8 cuadros: 4 niveles de cadera
           (bajito, abajo, arriba, brinco) y los mismos mirando hacia atras.
- baile, dj: animaciones al azar (opcionales). Igual que agachado, se dibujan para el piso
           y se giran solas en las paredes y el techo.
- accion, accion_trepar, accion_colgar: levanta la mano al hacer algo, abajo,
           en la pared y en el techo (opcionales). En "manos" va el pixel de la
           mano de donde sale la chispita.
El parpadeo se genera solo cambiando los ojos ('e') por piel ('b').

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

# Escalando: la pared esta a la derecha.
_MONO_TREPAR1 = [
    "............bb",
    "..aaaaaa...cbb",
    ".aaabbbba..c..",
    ".aabbbbbb.c...",
    "bbabebbbe.c...",
    "bbabbbbbbbc...",
    ".aaabbbbbc....",
    "...aacccc.....",
    "...aaccbddddbb",
    "...aacbc......",
    "...aacbc......",
    "...aaccc......",
    "...aaccccccc..",
    "..a.dd....ccbb",
    ".a....dd......",
    ".a......dddddd",
    "..aa..........",
]

_MONO_TREPAR2 = [
    "...........dd.",
    "..aaaaaa..ddd.",
    ".aaabbbba.d...",
    ".aabbbbbb.d...",
    "bbabebbbe.d...",
    "bbabbbbbbbd...",
    ".aaabbbbbd....",
    "...aacccc.....",
    "...aacccccccbb",
    "...aacbc......",
    "...aacbc......",
    "...aaccc......",
    "...aaccdddd...",
    "..a.cc...ddddd",
    ".a...cc.......",
    ".a....cccccbbb",
    "..aa..........",
]

# Colgado del techo, avanzando mano sobre mano (4 cuadros):
# brazo de enfrente adelante -> arriba -> atras -> suelto, y el de atras al reves.
_MONO_COLGAR1 = [
    "..dd......bb..",
    "...d......c...",
    "...d.....c....",
    "...daaaaac....",
    "...aaabbbba...",
    "...aabbbbbb...",
    "..bbabebbbe...",
    "..bbabbbbbbb..",
    "...aaabbbbbb..",
    "....aacccc....",
    "....aacbcc....",
    "....aacccc....",
    "....aaccc.....",
    "...aa.cc.dd...",
    "..a..cc...d...",
    "..a..bb...dd..",
    "...aa.........",
]

_MONO_COLGAR2 = [
    "......bb......",
    "......c.......",
    "......c.......",
    "....aacaaa....",
    "...aaabbbba...",
    "...aabbbbbb...",
    "..bbabebbbe...",
    "..bbabbbbbbb..",
    "...aaabbbbbb..",
    "..d.aacccc....",
    "..dd.acbcc....",
    "....aacccc....",
    "....aaccc.....",
    "...aa.cc.dd...",
    "..a...cc.dd...",
    "..a...bb..dd..",
    "...aa.........",
]

_MONO_COLGAR3 = [
    "..bb......dd..",
    "...c......d...",
    "...c.....d....",
    "...caaaaad....",
    "...aaabbbba...",
    "...aabbbbbb...",
    "..bbabebbbe...",
    "..bbabbbbbbb..",
    "...aaabbbbbb..",
    "....aacccc....",
    "....aacbcc....",
    "....aacccc....",
    "....aaccc.....",
    "...aa.ccdd....",
    "..a....ccdd...",
    "..a.....bbdd..",
    "...aa.........",
]

_MONO_COLGAR4 = [
    ".......dd.....",
    ".......d......",
    ".......d......",
    "....aaaaaa....",
    "...aaabbbba...",
    "...aabbbbbb...",
    "..bbabebbbe...",
    "..bbabbbbbbb..",
    "...aaabbbbbb..",
    "....aacccccc..",
    "....aacbcc.c..",
    "....aacccc.bb.",
    "....aaccc.....",
    "...aa.cc.dd...",
    "..a...cc.dd...",
    "..a...bb..dd..",
    "...aa.........",
]

# Asustado cuando lo agarras: ojos y boca abiertos, y la cola parada.
_MONO_SUSTO1 = [
    "dd.........bb.",
    ".d.........c..",
    "..d.......c...",
    "..d.aaaaaac...",
    "...aaabbbba...",
    "...aabebbbe...",
    "..bbabebbbe...",
    "..bbabbbbbbb..",
    ".a.aaabbbeb...",
    ".a..aacccc....",
    "..a.aacbcc....",
    "..a.aacccc....",
    "...aaaccc.....",
    ".....d.c......",
    "....d...c.....",
    "...dd....bb...",
]

_MONO_SUSTO2 = [
    "...dd....bb...",
    "....d....c....",
    "....d...c.....",
    "....daaaca....",
    "...aaabbbba...",
    "...aabebbbe...",
    "..bbabebbbe...",
    "..bbabbbbbbb..",
    "a..aaabbbeb...",
    ".a..aacccc....",
    ".a..aacbcc....",
    "..a.aacccc....",
    "...aaaccc.....",
    "......dcc.....",
    "......d..c....",
    ".....dd...bb..",
]

# Accion (cambiar cancion, play, etc.): levanta la mano y de ahi sale una chispita.
_MONO_ACCION1 = [
    ".........aaaaaa....",
    "........aaabbbba...",
    "........aabbbbbb...",
    ".......bbabebbbe...",
    ".......bbabbbbbbb..",
    "........aaabbbbbb..",
    "..aa...aaccddddddbb",
    "..a....aacccb......",
    "..a...aaabccb.dd...",
    "..aaaaaabbcc.dd....",
    "......aa.ddcc.dd...",
    "......aa.dbccbdd...",
]

_MONO_ACCION2 = [
    ".........aaaaaa..bb",
    "........aaabbbba.bb",
    "........aabbbbbb.d.",
    ".......bbabebbbe.d.",
    ".......bbabbbbbbbd.",
    "........aaabbbbbbd.",
    "..aa...aaccdddddd..",
    "..a....aacccb......",
    "..a...aaabccb.dd...",
    "..aaaaaabbcc.dd....",
    "......aa.ddcc.dd...",
    "......aa.dbccbdd...",
]

# Accion en la pared: suelta la mano y la levanta.
_MONO_ACCION_TREPAR = [
    "..........bb..",
    "..aaaaaa..bb..",
    ".aaabbbba.c...",
    ".aabbbbbb.c...",
    "bbabebbbe.c...",
    "bbabbbbbbbc...",
    ".aaabbbbbc....",
    "...aacccc.....",
    "...aaccbddddbb",
    "...aacbc......",
    "...aacbc......",
    "...aaccc......",
    "...aaccccccc..",
    "..a.dd....ccbb",
    ".a....dd......",
    ".a......dddddd",
    "..aa..........",
]

# Baile (al azar, en cualquier lado): manos arriba de un lado y la cadera al otro, alternando.
_MONO_BAILE1 = [
    ".dd.......bb......",
    "..d........c......",
    "..d.........c.....",
    "...d...aaaaaac....",
    "...d..aaabbbbac...",
    "....d.aabbbbbb.c..",
    "....dbbabebbbe.c..",
    "....dbbabbbbbbbc..",
    "....d.aaabbbbbbc..",
    ".......aacc.......",
    ".a.....acbc.......",
    "..a....acbc.......",
    "..aaa...aacc......",
    ".....aa.aacc......",
    "........ddcc......",
    ".......dd..cc.....",
    ".......dd..cc.....",
    "......dd...cc.....",
    ".....ddd...bbb....",
]

_MONO_BAILE2 = [
    ".......dd.......bb",
    ".......d.........c",
    "......d..........c",
    "......daaaaaa...c.",
    ".....daaabbbba..c.",
    "....d.aabbbbbb.c..",
    "....dbbabebbbe.c..",
    "....dbbabbbbbbbc..",
    "....d.aaabbbbbbc..",
    ".......aacc.......",
    ".......acbc.......",
    ".......acbc.......",
    ".a....aacc........",
    ".a..a.aacc........",
    "..aa..ddcc........",
    ".....dd..cc.......",
    ".....dd..cc.......",
    ".....dd...cc......",
    "....ddd...bbb.....",
]

# DJ (al azar, en cualquier lado): audifonos y cabeceando con los ojos cerrados.
_MONO_DJ1 = [
    ".........kkkkkk...",
    "........kaabbbba..",
    "........kabbbbbb..",
    ".......kgabebbbe..",
    ".......kkabbbbbbb.",
    "........aaabbbbbb.",
    "........aaccdd....",
    "..aa...aaccddd....",
    "..a....aacccbdd...",
    "..a...aaabccbdd...",
    "..aaaaaabbcc.dd...",
    "......aa.ddcc.dd..",
    "......aa.dbccbdd..",
]

_MONO_DJ2 = [
    "..................",
    "..........kkkkkk..",
    ".........kaabbbba.",
    ".........kabbbbbb.",
    "........kgabdbbbd.",
    "........kkabbbbbbb",
    ".........aaabbbbbb",
    "..aa...aaccddd....",
    "..a....aacccbdd...",
    "..a...aaabccbdd...",
    "..aaaaaabbcc.dd...",
    "......aa.ddcc.dd..",
    "......aa.dbccbdd..",
]

# Bolita (basketball): abraza sus piernas contra el pecho. Al rodar se gira solo.
_MONO_BOLITA = [
    "....aaaaa....",
    "..aaaaabbba..",
    ".aaaaabbebe..",
    ".baaabbbbbbb.",
    ".aaaaabbbbb..",
    "aaaaaaabbb...",
    "aaaaabbbbbb..",
    "aaaacbbbbbbb.",
    "aaacccccccbb.",
    ".aaaabbbbbd..",
    "..aaadddddd..",
    "....aaaaaa...",
]

# Perreo (opcion Surprise!): de lado, agachado con las manos en las rodillas y las pompas hacia
# atras. 4 niveles de cadera: bajito (todo el cuerpo abajo), abajo, arriba y brinco (cola en
# latigo); los ultimos 4 son los mismos mirando hacia atras.
_MONO_PERREO_BAJITO = [
    "..................",
    "..........aaaaaa..",
    ".........aaabbbba.",
    "...a.....aabbbbbb.",
    "..a.....bbabebbbe.",
    "..a.....bbabbbbbbb",
    "...a.....aaabbbbbb",
    "...aaa..aaccbbb...",
    "..aaaaaaaccbbd....",
    "..aaaaaacccbd.....",
    "...aaaaaccccd.....",
    ".....ddccccccbb...",
    "......d...cc......",
    ".....dd..cc.......",
    "....ddd..cccc.....",
]

_MONO_PERREO_ABAJO = [
    "..........aaaaaa..",
    ".........aaabbbba.",
    "...a.....aabbbbbb.",
    "..a.....bbabebbbe.",
    "..a.....bbabbbbbbb",
    "...a.....aaabbbbbb",
    "...aaa..aaccbbb...",
    "..aaaaaaaccbbd....",
    "..aaaaaacccbd.....",
    "...aaaaaccccd.....",
    ".....ddccc..cbb...",
    ".....dd...ccc.....",
    "......d...cc......",
    ".....dd..cc.......",
    "....ddd..cccc.....",
]

_MONO_PERREO_ARRIBA = [
    "..........aaaaaa..",
    "...a.....aaabbbba.",
    "..a......aabbbbbb.",
    "..a.....bbabebbbe.",
    "...a....bbabbbbbbb",
    "...aaa...aaabbbbbb",
    "..aaaaaaaaccbbb...",
    "..aaaaaaaccbbd....",
    "...aaaaacccbd.....",
    ".....ddcccccd.....",
    ".....ddccc..cbb...",
    ".....dd...ccc.....",
    "......d...cc......",
    ".....dd..cc.......",
    "....ddd..cccc.....",
]

_MONO_PERREO_BRINCO = [
    ".a........aaaaaa..",
    ".a.......aaabbbba.",
    "..a......aabbbbbb.",
    "...a....bbabebbbe.",
    "....aa..bbabbbbbbb",
    "....aaaa.aaabbbbbb",
    "..aaaaaaaaccbbb...",
    "...aaaaaaccbbd....",
    ".....ddccccbd.....",
    ".....ddcccccd.....",
    ".....ddccc..cbb...",
    ".....dd...ccc.....",
    "......d...cc......",
    ".....dd..cc.......",
    "....ddd..cccc.....",
]

_MONO_PERREO_BAJITO_VOLTEA = [
    "..................",
    ".........aaaaaa...",
    "........abbbbaaa..",
    "...a....bbbbbbaa..",
    "..a.....ebbbebabb.",
    "..a....bbbbbbbabb.",
    "...a...bbbbbbaaa..",
    "...aaa..aaccbbb...",
    "..aaaaaaaccbbd....",
    "..aaaaaacccbd.....",
    "...aaaaaccccd.....",
    ".....ddccccccbb...",
    "......d...cc......",
    ".....dd..cc.......",
    "....ddd..cccc.....",
]

_MONO_PERREO_ABAJO_VOLTEA = [
    ".........aaaaaa...",
    "........abbbbaaa..",
    "...a....bbbbbbaa..",
    "..a.....ebbbebabb.",
    "..a....bbbbbbbabb.",
    "...a...bbbbbbaaa..",
    "...aaa..aaccbbb...",
    "..aaaaaaaccbbd....",
    "..aaaaaacccbd.....",
    "...aaaaaccccd.....",
    ".....ddccc..cbb...",
    ".....dd...ccc.....",
    "......d...cc......",
    ".....dd..cc.......",
    "....ddd..cccc.....",
]

_MONO_PERREO_ARRIBA_VOLTEA = [
    ".........aaaaaa...",
    "...a....abbbbaaa..",
    "..a.....bbbbbbaa..",
    "..a.....ebbbebabb.",
    "...a...bbbbbbbabb.",
    "...aaa.bbbbbbaaa..",
    "..aaaaaaaaccbbb...",
    "..aaaaaaaccbbd....",
    "...aaaaacccbd.....",
    ".....ddcccccd.....",
    ".....ddccc..cbb...",
    ".....dd...ccc.....",
    "......d...cc......",
    ".....dd..cc.......",
    "....ddd..cccc.....",
]

_MONO_PERREO_BRINCO_VOLTEA = [
    ".a.......aaaaaa...",
    ".a......abbbbaaa..",
    "..a.....bbbbbbaa..",
    "...a....ebbbebabb.",
    "....aa.bbbbbbbabb.",
    "....aaabbbbbbaaa..",
    "..aaaaaaaaccbbb...",
    "...aaaaaaccbbd....",
    ".....ddccccbd.....",
    ".....ddcccccd.....",
    ".....ddccc..cbb...",
    ".....dd...ccc.....",
    "......d...cc......",
    ".....dd..cc.......",
    "....ddd..cccc.....",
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


MASCOTAS = {
    "mono": {
        "nombre": "Mono",
        "paleta": {
            "a": "#813d18",  # cafe pelo
            "b": "#d8a067",  # piel
            "c": "#884a1b",  # cafe medio
            "d": "#5f200e",  # cafe oscuro
            "e": "#201b18",  # ojos
            "k": "#2a2a2a",  # audifonos
            "g": "#6a6a6a",  # brillo de los audifonos
        },
        "poses": {
            "caminar": [_MONO_BASE, _paso(_MONO_BASE)],
            "trepar": [_MONO_TREPAR1, _MONO_TREPAR2],
            "colgar": [_MONO_COLGAR1, _MONO_COLGAR2, _MONO_COLGAR3, _MONO_COLGAR4],
            "asustado": [_MONO_SUSTO1, _MONO_SUSTO2],
            "agachado": [_MONO_BASE[:6] + [_MONO_BASE[8], _MONO_BASE[9], _MONO_BASE[11]]],
            "accion": [_MONO_ACCION1, _MONO_ACCION2],
            "accion_trepar": [_MONO_ACCION_TREPAR],
            "accion_colgar": [_MONO_COLGAR4],          # mano de enfrente suelta
            "baile": [_MONO_BAILE1, _MONO_BAILE2],
            "dj": [_MONO_DJ1, _MONO_DJ2],
            "bolita": [_MONO_BOLITA],
            "perreo": [_MONO_PERREO_BAJITO, _MONO_PERREO_ABAJO, _MONO_PERREO_ARRIBA, _MONO_PERREO_BRINCO,
                       _MONO_PERREO_BAJITO_VOLTEA, _MONO_PERREO_ABAJO_VOLTEA,
                       _MONO_PERREO_ARRIBA_VOLTEA, _MONO_PERREO_BRINCO_VOLTEA],
        },
        # icono para la bandeja de Windows (iconos ocultos): solo la cara
        "icono": [f[7:17] for f in _MONO_BASE[:6]],
        # pixel de la mano de donde sale la chispita (columna, fila), en el ultimo cuadro
        "manos": {
            "accion": (17, 0),
            "accion_trepar": (10, 0),
            "accion_colgar": (11, 11),
        },
    },
}

MASCOTA_DEFAULT = "mono"
