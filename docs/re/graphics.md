# Graphics text survey

All rows done or ruled (phase 6). Rows and options: `gfx/<group>.tsv`, drawn by `tools/gfx.py` (full-screen pictures),
`gfx/icons.tsv` by `tools/icons.py` (label sheets), `tools/movie.py` (opening movie). The build draws and packs them itself.

Method: every TIM in TIMBG and TIMSYS rendered (`python -X utf8 tools/timsheet.py <arc> work/gfx/<name>`) and looked
at; TIMCH by sample sheets (sprites only); UI icon sheets rendered greyscale; the movie at 1 frame/s. TIMs are
16/8/4-bit, mostly LZ-packed. Japanese on real-world signs inside background photos is scenery and stays.

| Group | Files | Japanese text | English |
|---|---|---|---|
| Title logo | `TIMSYS/LOGO00._TI` | game title | kept Japanese (D12) |
| Logo watermark | `TIMBG/DF_BACK` (repeated logo pattern; faint copies behind the name screens), `TIMBG/TANJYO` | game logo | kept Japanese (D12) |
| Name-entry screens | `TIMBG/ADANA, MYOUJI, NAMAE, TANJYO` | prompts, かな/カナ/漢字/英字/決定 | `gfx/entry.tsv` |
| Name-entry kana grid | `TIMSYS/KANJI._TI` + `ETC/INPNAME._TB`, `KNJIDX._TB` | kana; needs an English entry screen (engine work) | letter page: `build.letter_page`, `scr.PATCHES`, asm `inp_letter`; the kanji pages can't be reached |
| UI labels: options, title menu | `TIMSYS/ICON00._PX` | メッセージスピード, 音声, BGMボリューム, おまけ, おはなし, 女の子, じぶん, 誠実 (NEW GAME, LOAD GAME, PRESS START are English) | `gfx/icons.tsv` |
| UI labels: menus, stats | `TIMSYS/ICON02._PX` | every icon in `PARTSTBL._CS` rows 56-141 (year, weekdays, stats, moods, departments, actions, ON/OFF) | `gfx/icons.tsv` |
| UI labels: time of day, names | `TIMSYS/ICON03._PX` | PARTSTBL rows 142-161, 201 (早朝..夜, character names, 取得賞, 取得資格) | `gfx/icons.tsv` |
| UI labels: kana tabs | `TIMSYS/ICON04._PX` | かな, カナ, 漢字, 英字, 決定 | `gfx/icons.tsv` (かな, カナ, 決定; the others are never shown) |
| Credits | `TIMBG/ENDBG00-17` | staff and cast names (`ENDBG00A` is a photo, `ENDBG17` is Latin) | `gfx/credits.tsv` |
| Loading screens | `TIMBG/LOAD_AGA, AKI, HIM, HOU, KAN, KIR, YAH, YAM` | caption per heroine | `gfx/cards.tsv` |
| Result cards | `TIMBG/SUCCESS, MISS, SHOCK` | 成功, 失敗, ガ～ン | `gfx/cards.tsv` |
| Please-wait card | `TIMBG/OMATI` | しばらくおまちください | `gfx/cards.tsv` |
| Profile cards | `TIMBG/RIREKI, SYAIN` | résumé and staff ID form | `gfx/people.tsv` |
| New Year cards | `TIMBG/NENG_AG, AK, BB, HI, HO, KI, OS, YM` (`NENG_KA, YA` are English) | handwritten greetings | `gfx/people.tsv`; `NENG_AG` kept Japanese (D10) |
| Name cards (omake) | `TIMBG/OM_AG, AK, BB, HI, HO, KI, KN, OS, YA, YM` (`OM_YAKI` is English) | character names | `gfx/people.tsv` |
| Award cards | `TIMBG/S_*` (32: certificates `S_AM, BISIN*, BISINE, GOODS*, MANAG*, PUBLI*, SECRE*`, `S_BEST*`, `S_BOSS*`, `S_DIREC*`, `S_NEW*`, `S_EIKEN, ESTE, HISYO, JKING`) | award titles and certificate body | `gfx/awards.tsv` |
| Opening movie | `ZMOVIE/YUOP.STR` | 8 character name cards (about seconds 8-10, 13-14, 21-22, 26-28, 34-35, 41-42, 46-47, 54-55) and the title logo (60-69). `社長室` door sign has its own English line | `tools/movie.py` (name cards); logo kept (D12) |
| Memory card title | `YUUWAKU.INI` CardName (and the save icon title built from it) | not graphics, but easy to miss | `script/ini.json` |

Already English, no work: `ROG0/1` (TREASIA), `OMAKE2` (Tour Party), `TAKARA2`.

## Icon sheets (verified in game)
- `TIMSYS/ICON0n._PX`: 20-byte header, 256x256, 4 bit. `PARTSTBL._CS` gives each icon number its sheet, rectangle and
  palettes; `FD_00-02._CL` are 48 palettes of 16. Labels: colours 1-10 top to bottom, outline 15, so every palette works.
- The game centres menu labels with the size from PARTSTBL, so a label can move and grow (`fit` in `gfx/icons.tsv`).
- Status panel date: records of (icon, palette, x, y) u16 at 0x8005ACB4. The month and day signs were the weekday icons
  月 and 日: now icon 27 ("/", a row that was empty) and off the screen.

## Opening movie
320x240, 1,063 frames, 15 a second. Name cards stand still for 33 frames each. jPSXdec 2.0 (`tools/movie.py fetch`, needs
Java) re-encodes the changed blocks in place: same file size, sound untouched.
