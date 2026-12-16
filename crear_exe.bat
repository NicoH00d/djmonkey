@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto error
rem "python -m" funciona aunque la carpeta Scripts de Python no este en el PATH
rem DJMonkey.spec deja fuera las partes de Qt que no se usan (el .exe pesa menos)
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
pause
exit /b 1
