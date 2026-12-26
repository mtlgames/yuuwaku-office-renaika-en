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

**Text groups = consumer classified by `tools/scr.py:classify_script`**: 45,852 strings to translate in 32 groups
(`dialogue` ~34,000, `speaker` ~9,100, `select`, `monologue`, `monologue0`, `svar:*` = script string arrays), each with
a measured box in `docs/boxes.tsv`. `"status": "data"` = not text (empty, blank or dash-only, `[cls]`, `%v:`, resource
names, identifiers); `"status": "debug"` = text of `scr.DEBUG_SCRIPTS`, developer screens the retail game can't open
(native `debugmode()` at 0x800187E4 always returns 0). Neither is translated.

## Font (verified in-game)
The game's own 1bpp 11x11 font in the EXE: 22 bytes per glyph, bank pointers at 0x80070554. Bank 0 (0x8005D97C) = up to
0x84BE: kana, symbols, then Greek/Cyrillic/box drawing (glyphs 378-523, used by no script string). Bank 1 (0x80060684)
= level-1 kanji. SJIS to index table at 0x8005B6F8, lookup at 0x800351C4 / 0x80035264; glyph of a code: 0x80014244.
Text goes to 16x13 4bpp cells in VRAM x 640-895, 19 rows of 64 cells, handed out 8 at a time by 0x800238FC.

## Text windows
- Message box and full-screen text: one object (parser 0x8001A28C, character draw 0x8001AA14, created by 0x8001AC88);
  its fields are named at the top of `asm/vwf.asm`. Message box: 3 rows, 16 px apart, at (22, 168).
- Everything else (ovals, `select`, lists, profile): a string drawn once into cells, shown 12 or 14 px apart.
  The name and place ovals centred by whole cells (up to 6 px left); they now use the string's width, `last_px`.
- Each `message` argument is one line; `%t` after it gives the newline, or the wait on row 3. Tokens: `\n \r \x0c`,
  `%c` colour, `%w` wait, `%p` position, `%[ %] %v %i %o %u %d %l %r %m %t`. A literal percent sign must be `％`.
- `openexselect` lists show row i of a string array only while the number array of the same name has flag i set.
- EXE strings: birthday entry `月` `日` at 0x800888A8 / 0x800888AC (now `/` and a blank).

## VWF (`asm/vwf.asm`, font `fonts/vwf.txt`, verified with a glyph torture page and `--stress`)
- Letters are composed into the game's own cells, so sprites, typewriter and scrolling are the original code. ASCII and
  full-width digits/letters use the 11-row font; every other SJIS character still draws as before, one cell wide.
- The message box is 19 cells wide (was 18), starts 8 px further left, and wraps at spaces by itself.
- String code replaces the original glyph routines (0x80014338-0x80014B08, 344 bytes left); font and window code
  replace glyphs 378-523 (0x8005F9F8-0x80060684, 1,103 bytes left).
- Uploads go through the game's ring of 50 buffers (0x800AF5C0). `LoadImage` (0x8003837C) only queues the address; the GPU
  reads it later. The VWF uploads a cell again for each letter, up to ~150 a box in one frame, so `upload` calls
  `DrawSync(0)` (0x800380D0) each time the ring wraps. Without it the first cells showed later letters in DuckStation, not
  in PCSX-Redux, which copies at once. Guard: `tools/debug/uploads.lua`, run by `check.py --qa` and `release.py`.
- Developer lists used a routine that turns ASCII into full width (0x800127FC); its script-facing callers now copy.

## Whole boxes (`tools/pages.py`, `tests/test_pages.py`)
The translation unit is a whole text box, not a string: `script/pages/<SCRIPT>.json`, one entry per different (box,
speaker, Japanese). `pages.splices` replaces the instructions that push a `message` call's arguments, so English word order
is free. `[name] [surename] [nickname] [v_day] ..` are script variables, `[local_a] [local_b]` the script's own strings 0 and 1
(op `73`; sums in KYUUYO, the class in SCHOOL).

## Name entry (verified by typing, cold boot)
`INPNAME` runs `INPNAME2` per name. Natives from 0x80033478; the letter picked is stored at 0x800343D0 and turned into a
string by `chr` (0x80058D08), which takes one-byte codes too. `ETC/INPNAME._TB` = four pages of 7 rows of 17 cells.

## Debug leftovers (for phase 2)
`_DEBUG._SP` is a full debug menu (run script, background / character / expression select, text test, movie, voice,
save, load, name entry); `_RUNSCR._SP` picks and runs any script from the `ETC.ARC` lists; also `_FUNCTST`,
`_CHKCHAR`, `_INITVAR`, `E_DEBUG`, `P_DEBUG`, `*_TEST`. How the game reaches `_DEBUG` is not yet known.
