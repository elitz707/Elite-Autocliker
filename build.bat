@echo off
setlocal
cd /d "%~dp0"

python -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --windowed ^
  --name "Elite Autoclicker" ^
  --icon "%~dp0elite_autoclicker.ico" ^
  --add-data "%~dp0elite_autoclicker.ico;." ^
  --distpath "%~dp0dist" ^
  --workpath "%~dp0build\work" ^
  --specpath "%~dp0build" ^
  autoclicker.py

if errorlevel 1 (
    echo Build failed. Review the error messages above.
    exit /b 1
)

echo Build complete: dist\Elite Autoclicker.exe
