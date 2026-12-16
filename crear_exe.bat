@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller
pyinstaller --noconsole --onefile --name DJMonkey --collect-submodules winrt main.py
echo.
echo Listo: dist\DJMonkey.exe
pause
