# Text, script bytecode, font

## Encoding (verified: first dialogue box matches `HO_OP_1._SP`; `tests/test_extract.py`)
Shift-JIS (`cp932`), NUL-terminated, inline in script code. All 85,286 `10` instructions roundtrip `cp932` with 0 errors
and 0 non-canonical bytes. Seen in strings: `\n` (26, escaped `[n]`), `\x0c` (13,830, all standalone, escaped `[cls]`),
`%v:Vnnnnn` (9,142 voice tags + 1 literal `%v:` in `_DEBUG`), `%pX,Y`, `%cR,G,B`, `%s`, `%u`, `%02u`, `%04u`, `%2d`,
1 halfwidth kana (`FD_INIT`). Total extracted: 85,286 script entries (47,339 translatable) + 1 `YUUWAKU.INI` `CardName`.
A dialogue box is name + up to 3 line strings of about 18 characters. No Japanese strings found in the EXE (only the
ASCII to full-width conversion tables near 0x80010FD8).

## Text ranges (verified: `tests/test_extract.py`)
All game text is the `10` instructions of the 1251 `SCRIPT.ARC` entries (some hold resource names, ASCII only), plus
`CardName` in `YUUWAKU.INI`. Extracted to `script/scr/*.json` and `script/ini.json` via `tools/extract.py` (never
clobbers existing files without `--force`). `ETC.ARC`'s `INPNAME._TB` is the 4-tab character-picker grid paired with
`TIMSYS/KANJI._TI` (engine work for the English name-entry screen, see `graphics.md`). `_LS` lists, `PARTSTBL._CS`,
and `VOICE._TB` hold no displayed text.

## Script format (verified: `tests/test_yk.py`, `tests/test_extract.py`)
Decompressed: `"SCRP"` u32 size; `"CODE"` u32 n; n bytes = 6-byte header (u16 0x0400, u32 meaning unknown, keep it)
+ code; then `NVAR`, `SVAR`, `FUNC` tables (each present table ends with one `0x00` byte; order is a subsequence of
`NVAR`, `SVAR`, `FUNC`) and `TERM` (always exactly 4 bytes). NVAR's size includes its 8-byte header, SVAR's and FUNC's
do not. Code is padded with `(-len) % 4` zero bytes (0–3).

**Pointers:** u32 offsets from the first code byte (after the 6-byte header):
- `22 reg addr`: address of a string (points at the bytes of a `10` instruction, i.e. its offset + 3). Verified across
  all 1,251 scripts: every `10` is referenced by exactly one `22`, immediately following it (`idx_22 - idx_10 == 1`),
  strictly NUL-terminated with no embedded NULs or trailing bytes, and no branch/jump/switch enters a `10`;
- `11 addr` jump, `12 reg addr` branch, `13 addr` call, `15 reg count (value, addr)*count` switch;
- the tables list the operand offsets the loader patches: FUNC entries patch `80` (native call), NVAR `70`, SVAR `71`.
`tools/scr.py:rebuild_scrp` rewrites all of these and reproduces all 1,251 scripts byte-for-byte.

**Opcodes** (table of handlers at 0x80087BC8; operand bytes): `10` u16 len + inline data (skipped) · `11/13/29/80`
4 · `12/21/22/31/33/35/37/39/41/43/45/51/53/60` 5 · `15` 2+8n · `70/71` 3 (`u16 idx, u8 reg`) · `20/30/32/34/36/38/40/42/44/50/52/61/72/73/78`
2 · `28/2A/3A/3B/3C/46/54/58-5D/79` 1 · `14/62/63/64/8F` 0.
`78 dst src` assigns/appends strings (used to concatenate dialogue fragments with `SVAR nickname`/`name`/`surename`
before pushing the buffer to `message`).

**Text groups = consumer classified by `tools/scr.py:classify_script`** (translatable counts): `dialogue` 34,285,
`speaker` 9,178, `select` 1,058, `monologue` 494, `monologue0` 152, `svar:*` (profiles `prof*`, `Item`, `item`,
`p_title`, `proj`, `datescene`, `FSelItem`, `TestProf`, `shou`, `shop`, `mochi`, `sanposcene`, `sikaku`, etc.),
`textout` 66, `unclassified` 82 (`PROFILE`, `SHOWPARA`, etc.), and other small display groups. Non-text entries
(empty, `[cls]`, `%v:`, resource-func args, ASCII-only identifiers) carry `"status": "data"`.

## Font (verified by rendering; the draw path is read statically, not breakpointed)
The game's own 1bpp 11x11 font in the EXE: 22 bytes per glyph, bank pointers at 0x80070554 (bank 0 at 0x8005D97C),
SJIS to (bank, index) table at 0x8005B6F8, lookup at 0x800351C4 / 0x80035264. One BIOS `Krom2RawAdd` caller exists
(0x800352D8), probably a fallback. English needs glyphs for ASCII and a VWF or half-width hook: phase 5.

## Debug leftovers (for phase 2)
`_DEBUG._SP` is a full debug menu (run script, background / character / expression select, text test, movie, voice,
save, load, name entry); `_RUNSCR._SP` picks and runs any script from the `ETC.ARC` lists; also `_FUNCTST`,
`_CHKCHAR`, `_INITVAR`, `E_DEBUG`, `P_DEBUG`, `*_TEST`. How the game reaches `_DEBUG` is not yet known.
