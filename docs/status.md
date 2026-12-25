# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract (not started). Last build: mkpsxiso identity rebuild of the dump (2026-12-25, sha1 `ccdfef61683e3d2cb395d1d6a32f046b49a18a1e`).
- **Done:** Step 0; phase 1 recon (`docs/re/`); phase 2 debug tool (`docs/re/debug.md`): `tools/debug/warp.lua` runs any script from a cold boot, 206 scenes regen with proof shots, `tools/debug/view.py` shows any string in the game's message box. Phase 3 identity build (`tests/test_identity.py`): `tools/build.py` repacks `work/disc/disc.xml` with mkpsxiso 2.30 byte-identically; `tools/yk.py` reproduces both ARCH packing (`write_arch`, incl. the `(size // 0x800 + 1) * 0x800` padding rule) and YKLZ compression (`lz00`/`lz`, exact Okumura LZSS.C BST) byte-for-byte. `tools/unpack.py` unpacks the disc to `work/disc/`; `tools/timsheet.py` renders TIMs.
- **Next:** phase 4: extract all script text and other strings to the repo's text format with a roundtrip test (`encode(decode())` == original bytes) and full coverage of text ranges.
- **Open bugs:** none. `YM_B1D1` and `INPNAME2` hang when warped to directly (excluded from the scene list; `YM_B1D1` not checked in normal play).
- **Debug tool gaps:** scenes run on new-game variables (one branch); no save editor, so no `--sav-cases`; viewer covers the message box only, not select or monologue boxes.
- **Shortcuts to replace:** none.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works). Dump hash not compared with Redump. Font draw path read statically only. RAM headroom for scripts and hooks (phase 5). YKLZ exact match tested on all of `SCRIPT.ARC`/`ETC.ARC`/`TIMSYS.ARC` and 10-entry samples of `MUSIC.ARC`/`TIMBG.ARC`/`TIMCH.ARC` (plus `unlz` verified on all 2896 entries).
- **Waiting on the user:** nothing blocking.
