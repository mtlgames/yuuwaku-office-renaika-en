# Playtest reports

Agent playtest of the release candidate, 2026-12-26 (four players: cold boot/menus/system, Megumi/Kasumi,
Kyoko/Mana/Shizuka, Amane/Kaori/shared). Warped scenes show the default branch only.

- [x] `SANPO` - walk confirm box: the monologue did not clear, so the question scrolled it and ran under YES/NO.
  Fixed in `tools/pages.py` (a `monologue0` the Japanese filled waits again); seen on the fixed build.
- [x] `BA_CS_1:0c6a` - "a troublesome guy to have joined with" was ungrammatical. Fixed.
- [x] `KA_E1C1:0b9e` - dropped "but" broke the next line. Fixed.
- [x] `YA_E1*` (6 lines) - "Promotion Department" read as another department; now "Project Promotion". Fixed.
- [x] `HI_B1S1`, `HI_R1D1`, `HO_K1B1` - choice panel covers half the speaker's name oval.
  waived: the Japanese disc does the same (compared on `HO_K1B1`).
- [x] Any long box - first letters garbled in DuckStation ("f j i e Who daydreams.."), 2026-12-27, from the owner's save.
  The glyph buffers were reused before the GPU had read them (`docs/re/text.md` VWF). Fixed in `asm/vwf.asm`; the first
  three boxes compared in DuckStation on the old and the fixed build.
- [x] `KI_PSB1` - Japanese sign (史料館) in a background photo. waived: part of the photograph, not game text.
