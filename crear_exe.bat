@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto error
rem "python -m" funciona aunque la carpeta Scripts de Python no este en el PATH
rem DJMonkey.spec deja fuera las partes de Qt que no se usan (el .exe pesa menos)
rem Si el mono esta abierto, Windows no deja reemplazar el .exe: se cierra primero
tasklist /FI "IMAGENAME eq DJMonkey.exe" 2>nul | find /I "DJMonkey.exe" >nul
if not errorlevel 1 (
    echo Closing the monkey that is running so the .exe can be replaced...
    taskkill /IM DJMonkey.exe /F >nul 2>&1
    timeout /t 2 /nobreak >nul
)
python -m PyInstaller --noconfirm DJMonkey.spec
if errorlevel 1 goto error
echo.
echo Done: %~dp0dist\DJMonkey.exe
explorer "%~dp0dist"
pause
exit /b 0

:error
echo.
echo Something went wrong, the .exe was NOT created. Check the messages above.
echo If it says "Access is denied": close the monkey (right click, Quit), wait a few seconds and try again.
pause
exit /b 1
