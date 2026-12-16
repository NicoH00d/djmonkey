@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller
pyinstaller --noconsole --onefile --name DJMonkey --icon icono.ico --collect-submodules winrt main.py
echo.
echo Done: dist\DJMonkey.exe
pause
