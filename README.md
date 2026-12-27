<img src="src/resources/DungeonTable.png" alt="Dungeon Table icon" width="96" align="right">

# Dungeon Table

Dungeon Table is an offline virtual tabletop for in-person D&D and other tabletop RPG sessions. Place a forest, a tavern, and a dungeon on one continuous board. Zoom between locations, run encounters, and show players the board on a shared TV or projector.

**Windows 10/11 x64** · **Python 3.12** · **PySide6** · **English and Russian**

[English handbook](docs/Manual_EN.md) · [Руководство на русском](docs/Manual_RU.md) · [Windows build guide](docs/README_BUILD_EN.md) · [Инструкция по сборке](docs/README_BUILD_RU.md)

## Run from source

Install Python 3.12 x64 with the Windows Python Launcher. Open PowerShell in the repository root and run the following commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src
```

Once dependencies are installed, only the last command is needed. The app runs locally without an account or internet connection.

## Try the demo

1. Switch languages through **Вид → English / Русский** if needed.
2. Press **Ctrl+O**, open [Demo.dndparty](examples/Demo.dndparty), and press **Home** to see the entire board.
3. Double-click a map in the left panel to focus it. Demo maps are locked. Press **L** to unlock the selected map.
4. Use **Ctrl+Shift+S** to save a working copy before editing.

## Run an encounter

Select a character and press **Enter** to set HP, armor class, and initiative. Enter the full initiative modifier, including Dexterity. For example, entering `3` gives a roll of `D20 + 3`.

1. **Ctrl-click** the heroes and NPCs taking part, then choose **Combat → Start combat**. Only selected characters join. Changing the selection later leaves the roster intact.
2. Hover over a turn to inspect the roll. Drag rows to adjust the order. The **▶** marker stays with the active character.
3. Press **Ctrl+Space** to advance. After the last turn, the next round starts.
4. Choose **End combat** to clear the queue and reset the round counter. Characters, HP, and the log stay in the party.

Tokens display armor class and the initiative modifier below the health bar. During combat, participants show their rolled total instead.

## Board controls

| Action | Control |
| --- | --- |
| Import maps | **Ctrl+I** |
| Pan and zoom | Middle-button drag and mouse wheel |
| Fit all, fit selection, reset zoom | **Home**, **F**, **Ctrl+0** |
| Group or ungroup | **Ctrl+G**, **Ctrl+Shift+G** |
| Resize proportionally or rotate | Drag a gold corner handle or press **R** to rotate |
| Configure the square or hex grid and snapping | **G** |
| Open a character sheet | **Ctrl+L** |
| Hide or reveal a selected object to players | **H** |
| Undo or redo | **Ctrl+Z**, **Ctrl+Y** |
| Toggle projector mode | **F11** |

Use the character library to place independent copies of creatures. The toolbar also includes distance measurement, spell areas, drawing, and fog of war.

**Projector mode** hides panels, secret objects, exact HP, armor class, initiative, and conditions. Names and health bars remain visible. On a mirrored display, pause projection before leaving full screen to make private edits.

## Save and share a party

Press **Ctrl+S** to save a portable `.dndparty` archive. It contains JSON game data and referenced images, including maps and portraits. The recipient only needs the archive and Dungeon Table.

**Share with care.** The archive also contains hidden objects and private notes. Projector visibility settings only affect what appears on screen.

While changes are pending, the app updates a local recovery copy every two minutes. Use **File → Recover autosave** to open it as an unsaved party.

## Development

### Run the tests

From the same virtual environment, install pytest and run the Qt tests.

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest -q
```

### Build the Windows installer

Install Inno Setup 6 and make sure `python` resolves to Python 3.12 x64. Run `.\build.bat` from the repository root. Set `ISCC` to the full path of `ISCC.exe` if the compiler is outside its default installation folders.

| Output | Location |
| --- | --- |
| PyInstaller application folder | `dist\DungeonTable\` |
| Windows installer | `installer\DungeonTable-Setup-x64.exe` |

Keep the entire application folder together when distributing the unpacked build.

### Repository guide

Start with the [architecture](docs/ARCHITECTURE.md) for the module layout and data flow. See the [save format](docs/SAVE_FORMAT.md) before changing serialization.

- [Changelog](CHANGELOG.md)
- [Roadmap](docs/ROADMAP.md)
- [Source entry point](src/__main__.py)
- [Tests](tests/test_board.py)

## Third-party components

Bundled components retain their own licenses. See the [GPL v3](docs/GPL-3) and [LGPL v3](docs/LGPL-3) texts in this repository and the upstream sources for [Qt 6.8.3](https://download.qt.io/archive/qt/6.8/6.8.3/) and [PySide6 and Shiboken](https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.8.3-src/).
