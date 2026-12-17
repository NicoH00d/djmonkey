# djmonkey

A tiny monkey that roams the edges of your screen and gives you spotify shortcuts

![preview](preview.png)

Click it and a little speech bubble pops up with: previous | play/pause | next.

## Windows (quick start)
You need Python 3.11 or newer (python.org, check "Add python to PATH").

- `iniciar.bat`: installs what it needs and starts the monkey.
- `crear_exe.bat`: builds `dist\DJMonkey.exe` (with the monkey icon) so you can use it without Python.

## Usage
- **Click** or **F9**: open/close the Spotify menu. Hover over the bubble to see the current song.
- **Double click** or **F9 twice quickly**: next song.
- **Click anywhere else**: closes the menu.
- Every action (next, play/pause, etc.) makes the monkey raise its hand and throw a little spark.
- If Spotify is closed, the bubble says "open Spotify" and opens it when clicked.
- **Drag**: move it around (it gets scared while you hold it). Let go gently near an edge and it sticks there; anywhere else it falls.
- **Throw**: let go while moving and it flies until it grabs whatever edge it hits, in a little crouch. Throw it really hard and it bounces off instead. Click it mid-air to catch it. Sometimes it also slips off the top of the screen by itself.
- **Right click**: Hide monkey / Stay still / Song notifications / Key bindings / Start with Windows / Quit.
- **Tray icon** (the hidden icons next to the clock): click it to hide/show the monkey, right click for the same options. While hidden, your keys still work.
- **Song notifications**: while the monkey is hidden, a little card with the song name and artist pops up in the top right corner every time the song changes. Turn it on/off from the menu.
- **Key bindings**: pick global keys for open menu, previous, play/pause, next and "show song playing" (pops up the song card anytime). Each one can be a single or a double press. Default: F9 opens the menu, F9 twice skips the song.

Global keys and click-outside-to-close are Windows only. Settings are saved in `%APPDATA%\DJMonkey\config.json`.

The handwriting font is [Gochi Hand](https://fonts.google.com/specimen/Gochi+Hand) (SIL Open Font License, see `fuentes/OFL.txt`).

## How it controls Spotify
No login or API needed. On Windows it uses the system media controls
(the same ones as the volume flyout), talks only to Spotify and knows whether it is playing or paused.
If that fails, it falls back to the media keys.

macOS (AppleScript) and Linux (D-Bus) also work: `pip install -r requirements.txt` and `python main.py`.

## Adding pets
Edit `mascotas.py`: each pet has poses (walk, climb, hang, scared, action), each with its animation frames,
drawn as rows of letters (1 letter = 1 pixel) plus a palette. Then: `python main.py <key>`.

## Size
Change `ESCALA` at the top of `main.py` (screen pixels per sprite pixel, currently 3).
The menu has its own size: `TAMANO_MENU` (currently 0.8).
