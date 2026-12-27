# Party archive format

A `.dndparty` file is a ZIP archive. The [archive service](../src/services/archive.py) writes a temporary file and replaces the destination after closing the archive.

- `party.json` contains UTF-8 JSON with a top-level object.
- `assets/<sha256>` holds the original bytes of each image referenced by an item or library entry. The `asset` field contains the hex digest or an empty string. Identical images share one entry.

## Version 1

| Fields | Meaning |
| --- | --- |
| `version` | Integer 1 |
| `items`, `library` | Ordered board objects and independent character presets |
| `camera` | Center x, center y, zoom |
| `grid`, `cell`, `alpha`, `color`, `snap` | Grid type (0 off, 1 square, 2 hex), spacing in pixels, opacity, color, snapping |
| `fog`, `strokes` | Initial fog coverage and ordered brush operations |
| `template` | HTML for new character sheets |
| `combat`, `turn`, `round` | Ordered entries with actor ID, roll and modifier, zero-based active index, one-based round |
| `history` | Session log including dice and HP changes |

The [model factories](../src/models/party.py) define defaults. Each board object has an ID, kind, name, geometry, group, lock and visibility flags. Supported kinds are `map`, `actor`, `text`, `line`, `circle`, and `cone`. Actors store the initiative modifier separately from any rolled combat total.

BoardVM treats missing `combat` as an empty queue. When loading a legacy actor with a `dexterity` field and no nonzero initiative, it derives the modifier from the old score or sheet. Selection, undo snapshots, and window preferences stay outside the archive.

The reader checks the version, cell size (4–2048), object kinds, referenced image checksums, and total uncompressed size (at most 1,500,000,000 bytes). Only open trusted files. Hidden objects and private notes are included when sharing.

[Example archive](../examples/Demo.dndparty)
