# djmonkey

Un monito pixel art que camina por los bordes de tu pantalla.
Al darle click sale un globito con: anterior | play/pausa | siguiente.

## Windows (rapido)
Necesitas Python 3.11 o mas nuevo (python.org, marca "Add python to PATH").

- `iniciar.bat`: instala lo necesario y abre la mascota.
- `crear_exe.bat`: crea `dist\DJMonkey.exe` para usarlo sin Python.

## Uso
- **Click izquierdo**: abre/cierra el menu de Spotify. Pasa el mouse sobre el globito para ver la cancion.
- **Arrastrar**: lo mueves y se pega al borde mas cercano.
- **Click derecho**: Quedarse quieto / Iniciar con Windows / Salir.

## Como controla Spotify
No necesita login ni API. En Windows usa los controles de medios del sistema
(los mismos del panel de volumen), le habla solo a Spotify y sabe si esta sonando o en pausa.
Si eso falla, usa las teclas multimedia.

macOS (AppleScript) y Linux (D-Bus) tambien funcionan: `pip install -r requirements.txt` y `python main.py`.

## Agregar mascotas
Edita `mascotas.py`: cada mascota es una lista de filas de letras (1 letra = 1 pixel)
con su paleta. Luego: `python main.py <clave>`.
