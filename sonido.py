"""Sonido del mono, sin librerias de audio extra (nada que haga pesar mas al .exe).

- Windows: winsound (viene con Python).
- macOS:   afplay (viene con el sistema).
- Linux:   paplay o aplay, si estan instalados.

No se encima: si el sonido no ha terminado, no se vuelve a poner.
"""
import shutil
import subprocess
import sys
import time
import wave


class Sonido:
    def __init__(self, ruta):
        self.ruta = ruta
        try:
            with wave.open(ruta) as w:
                self.dura = w.getnframes() / w.getframerate()
        except (OSError, EOFError, wave.Error):
            self.dura = None                     # no hay archivo: se queda callado
        self.fin = 0.0
        self.proceso = None

    def tocar(self):
        """Lo pone si no esta sonando ya. Devuelve True si sono."""
        if self.dura is None or time.monotonic() < self.fin:
            return False
        try:
            if sys.platform.startswith("win"):
                import winsound
                winsound.PlaySound(self.ruta, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            else:
                if self.proceso:
                    self.proceso.poll()          # recoge el anterior (que no quede colgado)
                reproductor = "afplay" if sys.platform == "darwin" else (shutil.which("paplay") or shutil.which("aplay"))
                if not reproductor:
                    return False
                self.proceso = subprocess.Popen([reproductor, self.ruta],
                                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            return False
        self.fin = time.monotonic() + self.dura + 0.05
        return True
