# Architecture

Run `python -m src` from the repository root. [The entry point](../src/__main__.py) creates QApplication, the splash screen, and the main window.

| Package | Responsibility |
| --- | --- |
| [models](../src/models/party.py) | Factories for party, board item, and actor dictionaries |
| [viewmodels](../src/viewmodels/board.py) | BoardVM owns party state, selection, assets, combat, and change notifications |
| [views](../src/views/) | Window, dialogs, character sheet, and splash screen |
| [graphics](../src/graphics/board.py) | Board draws one shared coordinate space with QWidget and QPainter and handles input |
| [services](../src/services/) | Archive I/O, asset checksums, and paths for manuals and icons |
| [commands](../src/commands/history.py) | Up to 80 undo snapshots and a redo stack |
| [resources](../src/resources/) | ICO application icon and PNG splash artwork |

## Editing flow

Board input and window actions call BoardVM. Before an undoable edit, `mark()` snapshots the party and clears redo. A drag records one snapshot for the gesture. The view model emits `changed` to refresh panels and repaint the board. Some dialogs still update dictionaries directly and request a refresh.

Undo restores the party while retaining the current camera and clearing selection. Image bytes stay in a separate asset dictionary. Loading a party resets session history. QSettings stores local preferences independently of the [archive](SAVE_FORMAT.md).

## Packaging

PyInstaller uses the same entry point as source execution. Its data layout mirrors `docs/` and `src/resources/` below the bundle root. Inno Setup installs the application folder, demo, manuals, and license texts. See the [build guide](README_BUILD_EN.md).
