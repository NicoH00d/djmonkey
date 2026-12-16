# djmonkey

Un monito pixel art que pasea por los bordes de tu pantalla: camina abajo,
escala las paredes y se cuelga del techo.

![preview](preview.png)

Al darle click sale un globito con: anterior | play/pausa | siguiente.

## Windows (rapido)
Necesitas Python 3.11 o mas nuevo (python.org, marca "Add python to PATH").

- `iniciar.bat`: instala lo necesario y abre la mascota.
- `crear_exe.bat`: crea `dist\DJMonkey.exe` para usarlo sin Python.

## Uso
- **Click** o **F9**: abre/cierra el menu de Spotify. Pasa el mouse sobre el globito para ver la cancion.
- **Doble click** o **F9 dos veces rapido**: siguiente cancion (el mono da un saltito).
- **Click en cualquier otro lado**: cierra el menu.
- Si Spotify esta cerrado, el globo dice "abrir Spotify" y al picarle lo abre.
- **Arrastrar**: lo mueves y se pega al borde mas cercano.
- **Click derecho**: Quedarse quieto / Iniciar con Windows / Salir.

F9 y cerrar con click afuera son solo de Windows. La tecla se cambia con `ATAJO_F` en `main.py`.

## Como controla Spotify
No necesita login ni API. En Windows usa los controles de medios del sistema
(los mismos del panel de volumen), le habla solo a Spotify y sabe si esta sonando o en pausa.
Si eso falla, usa las teclas multimedia.

macOS (AppleScript) y Linux (D-Bus) tambien funcionan: `pip install -r requirements.txt` y `python main.py`.

## Agregar mascotas
Edita `mascotas.py`: cada mascota tiene 3 poses (caminar, trepar, colgar) de 2 cuadros,
dibujadas con filas de letras (1 letra = 1 pixel) y su paleta. Luego: `python main.py <clave>`.

## Tamano
Cambia `ESCALA` al inicio de `main.py` (pixeles de pantalla por pixel del sprite, ahora 3).
El menu tiene su propio tamano: `TAMANO_MENU` (ahora 0.8).
