<p align="center">
  <img src="docs/icon.png" width="136" alt="DJ Monkey">
</p>

<h1 align="center">DJ Monkey</h1>

<p align="center">
  <b>A tiny monkey that roams the edges of your screen and gives you Spotify shortcuts.</b>
</p>

<p align="center">
  <a href="https://github.com/NicoH00d/djmonkey/releases"><img src="https://img.shields.io/github/v/release/NicoH00d/djmonkey?include_prereleases&label=release&color=d8a067" alt="Release"></a>
  <img src="https://img.shields.io/badge/Windows-0078D6?logo=windows&logoColor=white" alt="Windows">
  <img src="https://img.shields.io/badge/macOS-000000?logo=apple&logoColor=white" alt="macOS">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/for-Spotify-1DB954?logo=spotify&logoColor=white" alt="For Spotify">
</p>

<p align="center">
  <img src="docs/hero.gif" width="640" alt="The monkey walks, opens its menu, climbs the wall, vibes on the ceiling, slips and dances">
</p>

<p align="center">
  <a href="#-download">Download</a> &nbsp;·&nbsp;
  <a href="#-features">Features</a> &nbsp;·&nbsp;
  <a href="#-controls">Controls</a> &nbsp;·&nbsp;
  <a href="#-build-from-source">Build from source</a> &nbsp;·&nbsp;
  <a href="#-make-your-own-pet">Make your own pet</a>
</p>

---

## ✨ Features

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/menu.gif" width="100%" alt="Spotify menu"><br>
      <b>Spotify at a click</b><br>
      <sub>Click the monkey for previous, play/pause and next. It throws a little spark every time.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/throw.gif" width="100%" alt="Grab and throw"><br>
      <b>Grab it, throw it</b><br>
      <sub>It panics while you hold it, flies when you let go and grabs whatever edge it hits.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/dance.gif" width="100%" alt="Dancing"><br>
      <b>Vibes with your music</b><br>
      <sub>Every now and then it dances or puts on headphones, but only if something is playing.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/notification.png" width="100%" alt="Song notification"><br>
      <b>Song cards</b><br>
      <sub>Hide the monkey and a tiny card shows each new song in the corner.</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/basket.gif" width="50%" alt="Basketball"><br>
      <b>Basketball</b><br>
      <sub>Right click, <b>Show net</b>, grab the monkey (it curls into a ball) and shoot. The farther you shoot from, the more points.</sub>
    </td>
  </tr>
</table>

**And also:**

- 🧗 Walks the floor, climbs the walls and hangs from the ceiling, with its own animation for each side.
- ⌨️ Global hotkeys that work from any app (F9 by default), fully remappable.
- 💻 Works on Windows and macOS (on a Mac it lives in the menu bar, with no Dock icon).
- 🙈 Tray icon to hide or show it whenever you want (it says hi with a little monkey call, turn it off with **Sounds**).
- 🎧 Offers to open Spotify if it is closed.
- 🪶 Light: no login, no Spotify API, no internet. Only one monkey runs at a time.

## 📥 Download

### Windows

1. Download **`DJMonkey.exe`** from the [latest release](https://github.com/NicoH00d/djmonkey/releases).
2. Run it. Windows may say *"Windows protected your PC"* because the app is not signed: click **More info** and then **Run anyway**.
3. Open the **Spotify desktop app** and click the monkey. 🐒

> Want it every time you turn on your PC? Right click the monkey and check **Start with Windows**.

### macOS

1. [Clone or download](#-build-from-source) the repo and double click **`iniciar.command`** (or **`crear_app.command`** to get `DJMonkey.app`).
2. If macOS says the `.command` file can't be opened, right click it and choose **Open**.
3. The first time the monkey touches Spotify, macOS asks if it can control Spotify: click **Allow**.

> On a Mac the monkey has no Dock icon: look for it in the menu bar. Right click it and check **Start at login** to have it every day.

## 🎮 Controls

| Do this | To |
| --- | --- |
| **Click** the monkey, or press **F9** | Open or close the Spotify menu |
| **Double click** it, or press **F9 twice** | Skip to the next song |
| Hover the **?** in the menu | See a quick help |
| Hover the menu | See the current song |
| **Drag** it | Move it (it gets scared). Drop it near an edge and it sticks there, anywhere else it falls |
| **Throw** it (let go while moving) | It flies and grabs the edge it hits. Click it mid-air to catch it |
| Throw it into the **net** | Score points (see below) |
| **Right click** it | Hide monkey, Stay still, Show net, Sounds, Song notifications, Key bindings, Start with Windows (Start at login on a Mac), Quit |
| Click the **tray icon** | Hide or show the monkey (on a Mac, the menu bar icon opens the options) |

### 🏀 Basketball

Right click the monkey and pick **Show net**: a hoop appears on the left or right wall.

- **The ball is the monkey:** grab it and it curls into a ball, hugging its legs. In this mode it bounces off the walls, the ceiling, the backboard and the rim, and only stops on the floor.
- **Distance:** points come from the straight line between where you let go and the hoop, so a soft arc and a hard throw from the same spot score the same. Scoring from the other side of the screen is worth about 100 points, on any monitor.
- **How it went in:** **x2** for a clean *Swish!*, **x1.5** for a *Bank shot!* off the backboard, **x1** if it touched the rim.
- **No cheating:** let go right next to the hoop and it says *Too close!*
- Every basket plays a little *swish* (turn it off with **Sounds**) and then the hoop moves. Your score and best shot show up in the right click menu, and the best shot is saved.

### ⌨️ Key bindings

<img src="docs/keybindings.png" align="right" width="320" alt="Key bindings window">

Right click the monkey and pick **Key bindings...** to choose global keys for:

- Open menu *(default: F9)*
- Previous song
- Play / Pause
- Next song *(default: F9 twice)*
- Show song playing

Each one can be a single press or a double press (**x2**), with Ctrl, Alt or Shift if you want. Your keys keep working while the monkey is hidden.

On a Mac, hold **fn** if your F keys control brightness or volume.

<br clear="right">

## 🛠️ Build from source

You need **Python 3.11+** (on Windows, check *"Add python to PATH"* when installing).

```bash
git clone https://github.com/NicoH00d/djmonkey.git
cd djmonkey
```

| | Windows | macOS | Linux |
| --- | --- | --- | --- |
| **Run it** | Double click `iniciar.bat` | Double click `iniciar.command` | `pip3 install -r requirements.txt` then `python3 main.py` |
| **Build the app** | Double click `crear_exe.bat`, you get `dist\DJMonkey.exe` | Double click `crear_app.command`, you get `dist/DJMonkey.app` | Not ready yet |

The build uses `DJMonkey.spec`, which leaves out the parts of Qt the monkey does not use, so the app stays small.

<details>
<summary><b>How it controls Spotify</b></summary>

<br>

No login and no Spotify API: it talks to the Spotify app already running on your computer.

| OS | How |
| --- | --- |
| Windows | The system media controls (the same ones as the volume flyout), with the media keys as a backup |
| macOS | AppleScript (macOS asks for permission the first time). Hotkeys use the system hotkey API, so no Accessibility permission is needed |
| Linux | MPRIS over D-Bus (`playerctl` if installed) |

Global hotkeys and closing the menu by clicking outside work on Windows and macOS.

</details>

<details>
<summary><b>Settings and tweaks</b></summary>

<br>

- Your key bindings and song notification setting are saved in `%APPDATA%\DJMonkey\config.json` (macOS: `~/Library/Application Support/DJMonkey`, Linux: `~/.config/djmonkey`).
- At the top of `main.py` you can tweak the monkey: `ESCALA` (size), `VELOCIDAD` (walking speed), `PROB_ANIMACION` (how often it dances), `GRAVEDAD`, `REBOTA_DESDE` and friends (physics).
- `TAMANO_MENU` changes the size of the menu bubble.

</details>

<details>
<summary><b>Project structure</b></summary>

<br>

```
main.py          the monkey, its menu bubble, the spark and the tray icon
mascotas.py      the pixel art (every pose of every pet)
spotify.py       talks to Spotify on Windows, macOS and Linux
mac.py           macOS only: hotkeys, menu bar app, start at login
teclas.py        global hotkeys and the Key bindings window
notificacion.py  the song card
config.py        saves your settings
DJMonkey.spec    recipe to build DJMonkey.exe (Windows) and DJMonkey.app (macOS)
prueba_caida.py  tests the physics with the real monkey, no windows needed
```

</details>



## 🤝 Contributing

Ideas, new pets and fixes are welcome! Open an issue or a pull request. If you touch the physics, run `python prueba_caida.py` before sending it.

## 🙏 Credits

- Handwriting font: [Gochi Hand](https://fonts.google.com/specimen/Gochi+Hand) by Juan Pablo del Peral (Huerta Tipográfica), under the [SIL Open Font License](fuentes/OFL.txt).
- Built with [PySide6 (Qt for Python)](https://doc.qt.io/qtforpython-6/) and [PyInstaller](https://pyinstaller.org).
- Spotify is a trademark of Spotify AB. This is a fan-made project, not affiliated with Spotify.

<p align="center"><sub>Made with 🍌 by <a href="https://github.com/NicoH00d">NicoH00d</a> and <a href="https://github.com/NicoH00d/djmonkey/graphs/contributors">contributors</a></sub></p>
