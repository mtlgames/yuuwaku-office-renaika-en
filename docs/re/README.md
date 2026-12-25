# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| `formats.md` | disc files, ARCH, YKLZ compression, free space | verified except as marked |
| `text.md` | Shift-JIS strings, script bytecode and pointers, font, debug scripts | verified; control codes partly open |
| `graphics.md` | every tile-drawn Japanese element | surveyed |
| `debug.md` | script warp, string viewer, VM natives they hook | verified by running |
