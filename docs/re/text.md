# Text, script bytecode, font

## Encoding (verified: first dialogue box matches `HO_OP_1._SP`)
Shift-JIS, NUL-terminated, inline in script code. Seen in strings: `\n` (26), `\x0c` (13830), `%v:Vnnnnn` (voice tag,
its own string), `%p`, `%c`, `%s`, `%u`, `%0n`, `%2n` (meanings not worked out). 85,286 strings, 47,335 with
Japanese, 472k characters, 21,291 unique Japanese strings. A dialogue box is name + up to 3 line strings of about 18
characters. No Japanese strings found in the EXE (only the ASCII to full-width conversion tables near 0x80010FD8).

## Text ranges
All game text is the `10` instructions of the 1251 `SCRIPT.ARC` entries (some hold resource names, ASCII only), plus
`CardName` in `YUUWAKU.INI`. The dump has no other text file; `_LS` lists and `PARTSTBL._CS` are not displayed.

## Script format (verified: `tests/test_yk.py`)
Decompressed: `"SCRP"` u32 size; `"CODE"` u32 n; n bytes = 6-byte header (u16 0x0400, u32 meaning unknown, keep it)
+ code; then `NVAR`, `SVAR`, `FUNC` tables and `TERM`. NVAR's size includes its 8-byte header, SVAR's and FUNC's do
not. Code is padded with up to 3 zeros.

**Pointers:** u32 offsets from the first code byte (after the 6-byte header):
- `22 reg addr`: address of a string (points at the bytes of a `10` instruction, i.e. its offset + 3);
- `11 addr` jump, `12 reg addr` branch, `13 addr` call, `15 reg count (value, addr)*count` switch;
- the tables list the operand offsets the loader patches: FUNC entries patch `80` (native call), NVAR `70`, SVAR `71`.
Changing a string's length means rewriting all of these.

**Opcodes** (table of handlers at 0x80087BC8; operand bytes): `10` u16 len + inline data (skipped) · `11/13/29/80`
4 · `12/21/22/31/33/35/37/39/41/43/45/51/53/60` 5 · `15` 2+8n · `70/71` 3 · `20/30/32/34/36/38/40/42/44/50/52/61/72/73/78`
2 · `28/2A/3A/3B/3C/46/54/58-5D/79` 1 · `14/62/63/64/8F` 0.

**Text groups = native function that consumes the strings** (FUNC table name; approximate counts of Japanese
strings): message 43483, select 1058, monologue 495 + monologue0 166, datetosno 454, fadein 343, opendebsel 316,
openexselect 137, textclr 58, str 57, textout 51, loadbg 33, exec 33, others < 30. ~500 are built without a call in
the same block (menus, tables).

## Font (verified by rendering; the draw path is read statically, not breakpointed)
The game's own 1bpp 11x11 font in the EXE: 22 bytes per glyph, bank pointers at 0x80070554 (bank 0 at 0x8005D97C),
SJIS to (bank, index) table at 0x8005B6F8, lookup at 0x800351C4 / 0x80035264. One BIOS `Krom2RawAdd` caller exists
(0x800352D8), probably a fallback. English needs glyphs for ASCII and a VWF or half-width hook: phase 5.

## Debug leftovers (for phase 2)
`_DEBUG._SP` is a full debug menu (run script, background / character / expression select, text test, movie, voice,
save, load, name entry); `_RUNSCR._SP` picks and runs any script from the `ETC.ARC` lists; also `_FUNCTST`,
`_CHKCHAR`, `_INITVAR`, `E_DEBUG`, `P_DEBUG`, `*_TEST`. How the game reaches `_DEBUG` is not yet known.
