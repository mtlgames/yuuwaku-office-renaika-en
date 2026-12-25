# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool (not started). Last build: setup copy of the dump (2026-12-25).
- **Done:** Step 0; phase 1 recon (`docs/re/`: formats, text and font, graphics survey). `tools/yk.py` reads ARCH, YKLZ and script bytecode/tables; `tools/unpack.py` unpacks the disc to `work/disc/`; `tools/timsheet.py` renders TIMs.
- **Next:** phase 2. Start from the leftover debug scripts `_DEBUG._SP` / `_RUNSCR._SP` in `SCRIPT.ARC` (find how the game starts a script by name; `MAIN` in the EXE is a likely boot script name). A warp can then run any script by name. Set the phase 2 check in `status.json` to the real `scene_states.py` command.
- **Open bugs:** none.
- **Shortcuts to replace:** `tools/build.py` only copies the dump until phase 3 puts the mkpsxiso repack there.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works). Dump hash not compared with Redump. Font draw path read statically only. RAM headroom for scripts and hooks (phase 5). YKLZ compressor not written (phase 3).
- **Waiting on the user:** nothing blocking.
