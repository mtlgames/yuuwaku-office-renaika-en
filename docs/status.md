# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon (not started). Last build: setup copy of the dump (2026-12-25).
- **Done:** Step 0. Emulator, BIOS, armips, mkpsxiso and xdelta3 are in `tools/`; `emu.py --selfcheck --frames 2100` passes on the original (boot, input, Lua); the guard blocks the in-session canary; `tools/routes/boot.txt` reaches the first dialogue box.
- **Next:** phase 1. Seen so far:
  - Disc files: `SLPS_014.60` (EXE), `SCRIPT.ARC` (3.5 MB, by its name the text), `TIMSYS.ARC`, `TIMBG.ARC`, `TIMCH.ARC`, `ETC.ARC`, `MUSIC.ARC`, `VOICE/VOICE.XAM`, `ZMOVIE/YUOP.STR` (opening movie), `YUUWAKU.INI`. Formats not looked at yet.
  - Japanese drawn as graphics: the loading picture's caption, the title logo, and character names inside the opening movie. NEW GAME / LOAD GAME and PRESS START are already English.
  - Dialogue box: name plate plus 3 lines shown in the first scene.
- **Open bugs:** none.
- **Shortcuts to replace:** `tools/build.py` only copies the dump until phase 3 puts the mkpsxiso repack there.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run, needs window focus; scripted input works). Dump hash not compared with Redump.
- **Waiting on the user:** nothing blocking.
