# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build (not started). Last build: setup copy of the dump (2026-12-25).
- **Done:** Step 0; phase 1 recon (`docs/re/`); phase 2 debug tool (`docs/re/debug.md`): `tools/debug/warp.lua` runs any script from a cold boot, 206 scenes regen with proof shots, `tools/debug/view.py` shows any string in the game's message box. `tools/yk.py` reads ARCH, YKLZ and script bytecode/tables; `tools/unpack.py` unpacks the disc to `work/disc/`; `tools/timsheet.py` renders TIMs.
- **Next:** phase 3: `tools/build.py` repacks `work/disc/` with mkpsxiso, identity test byte-identical to the dump (write the YKLZ compressor, or keep unchanged entries as their original bytes).
- **Open bugs:** none. `YM_B1D1` and `INPNAME2` hang when warped to directly (excluded from the scene list; `YM_B1D1` not checked in normal play).
- **Debug tool gaps:** scenes run on new-game variables (one branch); no save editor, so no `--sav-cases`; viewer covers the message box only, not select or monologue boxes.
- **Shortcuts to replace:** `tools/build.py` only copies the dump until phase 3 puts the mkpsxiso repack there.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works). Dump hash not compared with Redump. Font draw path read statically only. RAM headroom for scripts and hooks (phase 5). YKLZ compressor not written (phase 3).
- **Waiting on the user:** nothing blocking.
