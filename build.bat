@echo off
setlocal
cd /d "%~dp0"
python -m venv .venv || exit /b 1
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt -r requirements-build.txt || exit /b 1
python -m PyInstaller --clean --noconfirm DungeonTable.spec || exit /b 1
if not defined ISCC set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (echo Install Inno Setup 6 or set ISCC to its compiler path. & exit /b 1)
"%ISCC%" DungeonTable.iss || exit /b 1
 echo Build complete: installer\DungeonTable-Setup-x64.exe
