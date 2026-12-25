# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build (not started). Last build: mkpsxiso identity rebuild of the dump (2026-12-25, sha1 `ccdfef61683e3d2cb395d1d6a32f046b49a18a1e`).
- **Done:** Step 0; phase 1 recon (`docs/re/`); phase 2 debug tool (`docs/re/debug.md`): `tools/debug/warp.lua` runs any script from a cold boot, 206 scenes regen with proof shots, `tools/debug/view.py` shows any string in the game's message box. Phase 3 identity build (`tests/test_identity.py`): `tools/build.py` repacks `work/disc/disc.xml` with mkpsxiso 2.30 byte-identically; `tools/yk.py` reproduces both ARCH packing and YKLZ compression byte-for-byte. Phase 4 extract (`tests/test_extract.py`): `tools/scr.py` (`decode_str`/`encode_str` cp932 codec, `rebuild_scrp` full pointer/table relocator, `classify_script` VM consumer classifier), `tools/tbl.py` copied from skill, and `tools/extract.py` extracted all 85,286 `0x10` strings (47,339 translatable) from 1,251 `SCRIPT.ARC` entries to `script/scr/*.json` plus `YUUWAKU.INI` `CardName` to `script/ini.json`; byte-exact roundtrip, 100% `0x10` coverage, and length-changing relocation all pass.
- **Next:** phase 5: font/VWF engine spike (hook EXE font draw path for ASCII glyphs + width table), marker build replacing every translatable line with `[id] ...`, measure every text group in-game with `boxes.py` and `docs/boxes.tsv` (plus run `jp_left.py` on the marker build to catch anything missed).
- **Open bugs:** none. `YM_B1D1` and `INPNAME2` hang when warped to directly (excluded from the scene list; `YM_B1D1` not checked in normal play).
- **Debug tool gaps:** scenes run on new-game variables (one branch); no save editor, so no `--sav-cases`; viewer covers the message box only, not select or monologue boxes.
- **Shortcuts to replace:** none.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works). Dump hash not compared with Redump. Font draw path read statically only. RAM headroom for scripts and hooks (phase 5). YKLZ exact match tested on all of `SCRIPT.ARC`/`ETC.ARC`/`TIMSYS.ARC` and 10-entry samples of `MUSIC.ARC`/`TIMBG.ARC`/`TIMCH.ARC` (plus `unlz` verified on all 2896 entries).
- **Waiting on the user:** nothing blocking.
