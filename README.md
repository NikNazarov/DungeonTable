# Dungeon Table
Python 3.12 x64. From this directory run:

    python -m pip install -r requirements.txt
    python main.py
    python test_board.py

MVVM: model.py stores plain party records and the archive codec. BoardVM in viewmodel.py exposes state, undo and scene commands via Qt signals. board.py renders a custom QWidget with QPainter. main.py and editor.py provide controls and dialogs. See Manual_RU.md and Manual_EN.md.

Windows portable build: extract CPython 3.12.8 Windows embeddable amd64 into an empty DungeonTable folder. Unzip the Windows amd64 wheels PySide6-Essentials and shiboken6 6.8.3 there. Copy Python sources, manuals, diagnostic.cmd and Demo.dndparty there. Compile the GUI launcher with Zig 0.13:

    zig cc -target x86_64-windows-gnu -Os -Wl,--subsystem,windows start.c -luser32 -o DungeonTable/DungeonTable.exe

The launcher starts the adjacent pythonw.exe with main.py. Python and Qt components remain separate and replaceable. Qt/PySide and Shiboken sources: https://download.qt.io/archive/qt/6.8/6.8.3/ and https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.8.3-src/ . Bundled third-party components retain their own licenses.
