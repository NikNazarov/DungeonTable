# Windows x64 build
Install Python 3.12 x64 with Python Launcher and Inno Setup 6. Run build.bat. It creates a virtual environment, installs dependencies, builds PyInstaller onedir and compiles the installer. Outputs: dist/DungeonTable and installer/DungeonTable-Setup-x64.exe. Set ISCC to the compiler path if needed. Splash progress reflects window initialization stages, not PyInstaller bootloader startup. Animation runs while Qt processes events between stages. Windows build has not been tested in this environment.

Version 1.3: icon embedded in EXE, shortcuts and installer; PNG used on splash screen.
