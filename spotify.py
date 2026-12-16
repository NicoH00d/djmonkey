"""Control de Spotify sin API ni login.

- Windows: controles de medios del sistema (teclas multimedia como plan B).
- macOS:   AppleScript a la app de Spotify.
- Linux:   MPRIS por D-Bus (playerctl si esta instalado).
"""
import os
import shutil
import subprocess
import sys

# en Windows, que los comandos no abran una ventanita negra
_SIN_VENTANA = 0x08000000 if sys.platform.startswith("win") else 0


def _run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=3, creationflags=_SIN_VENTANA)
        return r.stdout.strip()
    except Exception:
        return ""


if sys.platform.startswith("win"):
    import ctypes

    import asyncio

    # Control de medios de Windows (el mismo del panel de volumen).
    # Permite hablarle SOLO a Spotify y saber si esta sonando.
    try:
        from winrt.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager as _Manager,
            GlobalSystemMediaTransportControlsSessionPlaybackStatus as _Status,
        )
    except Exception:
        _Manager = None

    _VK = {"next": 0xB0, "prev": 0xB1, "playpause": 0xB3}

    def _tecla(nombre):
        """Plan B: tecla multimedia (va a la app que tenga el control)."""
        vk = _VK[nombre]
        user32 = ctypes.windll.user32
        user32.keybd_event(vk, 0, 1, 0)      # tecla abajo
        user32.keybd_event(vk, 0, 1 | 2, 0)  # tecla arriba

    async def _sesion_spotify():
        mgr = await _Manager.request_async()
        for s in mgr.get_sessions():
            if "spotify" in (s.source_app_user_model_id or "").lower():
                return s
        return None

    def _con_sesion(func):
        if _Manager is None:
            return None

        async def correr():
            s = await _sesion_spotify()
            return await func(s) if s else None
        try:
            return asyncio.run(correr())
        except Exception:
            return None

    async def _hacer(s, nombre):
        if nombre == "next":
            return await s.try_skip_next_async()
        if nombre == "prev":
            return await s.try_skip_previous_async()
        return await s.try_toggle_play_pause_async()

    def _accion(nombre):
        ok = _con_sesion(lambda s: _hacer(s, nombre))
        if not ok:
            _tecla(nombre)

    async def _leer_estado(s):
        st = s.get_playback_info().playback_status
        if st == _Status.PLAYING:
            return "playing"
        if st in (_Status.PAUSED, _Status.STOPPED):
            return "paused"
        return None

    def estado():
        return _con_sesion(_leer_estado)

    async def _leer_info(s):
        p = await s.try_get_media_properties_async()
        if p and p.title:
            return (p.title, p.artist or "")
        return None

    def info():
        return _con_sesion(_leer_info)

elif sys.platform == "darwin":
    _AS = {"next": "next track", "prev": "previous track", "playpause": "playpause"}

    def _accion(nombre):
        _run(["osascript", "-e",
              f'if application "Spotify" is running then tell application "Spotify" to {_AS[nombre]}'])

    def estado():
        s = _run(["osascript", "-e",
                  'if application "Spotify" is running then tell application "Spotify" to player state as string'])
        return s or None  # "playing" / "paused"

    def info():
        s = _run(["osascript", "-e",
                  'if application "Spotify" is running then tell application "Spotify" '
                  'to (name of current track) & linefeed & (artist of current track)'])
        if not s:
            return None
        titulo, _, artista = s.partition("\n")
        return (titulo, artista)

else:
    _MPRIS = {"next": "Next", "prev": "Previous", "playpause": "PlayPause"}

    def _accion(nombre):
        if shutil.which("playerctl"):
            _run(["playerctl", "-p", "spotify", {"next": "next", "prev": "previous",
                                                  "playpause": "play-pause"}[nombre]])
        else:
            _run(["dbus-send", "--print-reply", "--dest=org.mpris.MediaPlayer2.spotify",
                  "/org/mpris/MediaPlayer2", f"org.mpris.MediaPlayer2.Player.{_MPRIS[nombre]}"])

    def estado():
        if shutil.which("playerctl"):
            s = _run(["playerctl", "-p", "spotify", "status"]).lower()
        else:
            out = _run(["dbus-send", "--print-reply", "--dest=org.mpris.MediaPlayer2.spotify",
                        "/org/mpris/MediaPlayer2", "org.freedesktop.DBus.Properties.Get",
                        "string:org.mpris.MediaPlayer2.Player", "string:PlaybackStatus"])
            s = out.lower()
        if "playing" in s:
            return "playing"
        if "paused" in s or "stopped" in s:
            return "paused"
        return None


if "info" not in globals():
    def info():
        if shutil.which("playerctl"):
            s = _run(["playerctl", "-p", "spotify", "metadata", "--format", "{{title}}\n{{artist}}"])
            if s:
                titulo, _, artista = s.partition("\n")
                return (titulo, artista)
        return None


def cancion():
    """'Cancion - Artista' o None."""
    i = info()
    if not i:
        return None
    return f"{i[0]} - {i[1]}" if i[1] else i[0]


def anterior():
    _accion("prev")


def play_pausa():
    _accion("playpause")


def siguiente():
    _accion("next")


def abierto():
    """True si la app de Spotify esta corriendo."""
    if sys.platform.startswith("win"):
        return "spotify.exe" in _run(["tasklist", "/FI", "IMAGENAME eq Spotify.exe", "/NH"]).lower()
    nombre = "Spotify" if sys.platform == "darwin" else "spotify"
    return bool(_run(["pgrep", "-x", nombre]))


def abrir():
    try:
        if sys.platform.startswith("win"):
            os.startfile("spotify:")          # sirve para la version normal y la de la Store
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-a", "Spotify"])
        else:
            subprocess.Popen(["spotify"] if shutil.which("spotify") else ["xdg-open", "spotify:"])
    except Exception:
        pass
