@echo off
REM Builds AlchymistovaDilna.exe (single file, no console window) and a .zip for release.
REM Run from the repository root in PowerShell or cmd:  build_exe.bat

setlocal
cd /d "%~dp0"

python -m venv .build-venv || goto :error
call .build-venv\Scripts\activate.bat || goto :error
python -m pip install --upgrade pip || goto :error
pip install -r requirements.txt pyinstaller || goto :error

pyinstaller --noconfirm --clean --onefile --windowed ^
    --name AlchymistovaDilna ^
    --distpath dist --workpath build --specpath build ^
    run_game.py || goto :error

if exist dist\AlchymistovaDilna-windows.zip del dist\AlchymistovaDilna-windows.zip
powershell -NoProfile -Command "Compress-Archive -Path dist\AlchymistovaDilna.exe -DestinationPath dist\AlchymistovaDilna-windows.zip" || goto :error

echo.
echo Hotovo: dist\AlchymistovaDilna.exe a dist\AlchymistovaDilna-windows.zip
goto :eof

:error
echo.
echo Sestaveni selhalo. Zkontroluj vypis vyse.
exit /b 1
