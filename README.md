# djmonkey

A tiny monkey that roams the edges of your screen and gives you spotify shortcuts

![preview](preview.png)

Click it and a little speech bubble pops up with: previous | play/pause | next.

## Windows (quick start)
You need Python 3.11 or newer (python.org, check "Add python to PATH").

- `iniciar.bat`: installs what it needs and starts the monkey.
- `crear_exe.bat`: builds `dist\DJMonkey.exe` (with the monkey icon) so you can use it without Python.

## macOS (quick start)
You need Python 3.11 or newer (python.org or `brew install python`) and the Spotify app.

- `iniciar.command`: double click it. Installs what it needs (in a `.venv` folder) and starts the monkey.
- `crear_app.command`: builds `dist/DJMonkey.app` (with the monkey icon) so you can use it without Python. Drag it to Applications.

The first time it touches Spotify, macOS asks if it can control Spotify: click **Allow**.
If macOS says the downloaded `.command` file can't be opened, right click it and choose **Open**.

On a Mac the default key is **F9** (hold **fn** if your F keys control brightness/volume); change it in Key bindings.
The monkey has no Dock icon: it lives in the menu bar, and shows on every desktop (Space).

## Usage
- **Click** or **F9**: open/close the Spotify menu. Hover over the bubble to see the current song.
- **Double click** or **F9 twice quickly**: next song.
- **Click anywhere else**: closes the menu.
- Every action (next, play/pause, etc.) makes the monkey raise its hand and throw a little spark.
- If Spotify is closed, the bubble says "open Spotify" and opens it when clicked.
- **Drag**: move it around; it sticks to the nearest edge (and gets scared while you hold it).
- **Right click**: Hide monkey / Stay still / Song notifications / Key bindings / Start with Windows (Start at login on a Mac) / Quit.
- **Tray icon** (the hidden icons next to the clock; the menu bar on a Mac): click it to hide/show the monkey, right click for the same options (on a Mac, any click opens the options). While hidden, your keys still work.
- **Song notifications**: while the monkey is hidden, a little card with the song name and artist pops up in the top right corner every time the song changes. Turn it on/off from the menu.
- **Key bindings**: pick global keys for open menu, previous, play/pause, next and "show song playing" (pops up the song card anytime). Each one can be a single or a double press. Default: F9 opens the menu, F9 twice skips the song.

Global keys and click-outside-to-close work on Windows and macOS. Settings are saved in `%APPDATA%\DJMonkey\config.json` (Windows) or `~/Library/Application Support/DJMonkey/config.json` (macOS).

The handwriting font is [Gochi Hand](https://fonts.google.com/specimen/Gochi+Hand) (SIL Open Font License, see `fuentes/OFL.txt`).

## How it controls Spotify
No login or API needed. On Windows it uses the system media controls
(the same ones as the volume flyout), talks only to Spotify and knows whether it is playing or paused.
If that fails, it falls back to the media keys.

On macOS it talks to the Spotify app with AppleScript. Global keys use the system hotkey API, so no Accessibility permission is needed.

Linux (D-Bus) also works: `pip install -r requirements.txt` and `python main.py`.

## Adding pets
Edit `mascotas.py`: each pet has poses (walk, climb, hang, scared, action), each with its animation frames,
drawn as rows of letters (1 letter = 1 pixel) plus a palette. Then: `python main.py <key>`.

## Size
Change `ESCALA` at the top of `main.py` (screen pixels per sprite pixel, currently 3).
The menu has its own size: `TAMANO_MENU` (currently 0.8).
