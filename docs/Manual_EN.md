# Dungeon Table · GM handbook

## First run
Launch DungeonTable.exe after installation. From a source checkout, run `python -m src` in the repository root and open `examples/Demo.dndparty`. No internet connection is required. Select **Файл → Открыть партию**, choose Demo.dndparty and press Home. Demo maps are locked. Select a map on the left and press L to unlock it. Switch languages via **Вид → English / Русский**. Existing names and sheet contents retain their language.

## Board and camera
- **Ctrl+I** imports multiple PNG, JPEG, BMP or WebP images side by side. Double-click a row on the left to focus that location on the shared board.
- Wheel zoom follows the cursor. Drag with the middle button or Hand to pan. **Home** fits everything, **F** fits the selection, **Ctrl+0** restores 100% around the current center. Right-click for these commands.
- Use Pointer and Ctrl-click to toggle selection. Marquee selects fully enclosed unlocked objects. **Esc** returns to Pointer. **Ctrl+G** links a selection and **Ctrl+Shift+G** ungroups it.
- Drag or use arrows on the board. Shift with arrows moves by one grid step. **Ctrl+R** scales by percentage, **R** rotates in degrees, **Ctrl+D** duplicates, **Delete** removes. Unlock before transforming. **Ctrl+Z / Ctrl+Y** undo and redo up to 80 session changes.
- Overlapping upper maps fade around their entire perimeter. Bring forward changes order within a layer. Characters stay above maps.
- **G** controls square or hex grid, pixel spacing, line width (1–10 px), color, opacity (0–255) and snapping. A 1280 px map of 20 squares uses 64 px spacing. Embedded grid lines remain visible. Snapping works even with the overlay off. The first object anchors a group.

## Characters and combat
Add a hero or NPC. In Properties (Enter), select role, color and build or import a portrait. Set HP, maximum, temporary HP, AC and initiative (heroes and enemies only), conditions and private notes. Ungroup before editing an individual member.

**Ctrl+L** opens the sheet. The header uses Properties. Enter other values manually. Rules and modifiers are not calculated. Place the caret in a cell for row and column actions, select adjacent cells to merge, or split a merged cell. Insert new tables outside existing tables. Apply fill, bold, italics or size. The template checkbox copies all contents into new sheets in this party, so design templates on a blank character. Confirm with OK.

Store selected saves a snapshot in the library. Double-click a preset to place an independently numbered copy at the viewport center. Repeated copies may overlap.

Set an amount on the right, then use − HP or + HP. Damage consumes temporary HP first. All selected characters are affected. Roll throws one selected die. Log lists rolls and HP button changes.

Select heroes and NPCs and click Start combat in the Combat panel. Only those characters participate. Each participant rolls D20 plus the Initiative modifier from Properties. Include the Dexterity modifier in this value. The label below the health bar shows armor class (AC) and initiative (INIT). It shows the signed modifier outside combat and the roll total during combat. Projector mode hides these values.

Highest totals go first. Hover over a row to see the roll. Drag rows to reorder turns. ▶ marks the current turn. Ctrl+Space advances the turn and wraps to a new round. End combat clears the queue and resets the round while keeping characters, HP and the log.

## Drawing and projection
Drag with Ruler, Radius, Cone or Pencil. One grid step represents five feet. Ruler is temporary. Other shapes remain editable objects. T adds a note at the center.
Use View to cover or clear the entire field. Reveal erases fog and Fog paints it back. The brush spans two steps. H toggles secrecy.

**F11** enters shared full-screen presentation. Panels, exact HP, conditions and secret objects disappear. Fog becomes opaque. Names and health bars remain visible. Drag individual unlocked, ungrouped tokens or pan and zoom. F11 or Esc returns to GM mode. Everyone watching a mirrored screen will see GM controls when you exit. Pause the projector first for private edits.

## Sharing
**Ctrl+S** saves, **Ctrl+Shift+S** saves a copy. Send the .dndparty file to a friend running the application. It carries referenced images, library, sheets, camera, drawings and combat. Only open trusted files under 1.5 GB uncompressed. A single local recovery snapshot is overwritten every two minutes while changes are pending. File → Recover autosave loads it as an unsaved party. QSettings stores language, window layout and last folder locally.


Select an object or group with the selection tool. Drag any gold corner handle to scale proportionally around the opposite corner. Locked selections cannot be resized. Ctrl+Z undoes the drag.
