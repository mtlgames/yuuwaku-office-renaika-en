# Graphics text survey

Method: every TIM in TIMBG and TIMSYS rendered (`python -X utf8 tools/timsheet.py <arc> work/gfx/<name>`) and looked
at; TIMCH by sample sheets (sprites only); UI icon sheets rendered greyscale; the movie at 1 frame/s. TIMs are
16/8/4-bit, mostly LZ-packed. Japanese on real-world signs inside background photos is scenery and stays.

| Group | Files | Japanese text |
|---|---|---|
| Title logo | `TIMSYS/LOGO00._TI` | game title |
| Logo watermark | `TIMBG/DF_BACK` (repeated logo pattern; faint copies behind the name screens), `TIMBG/TANJYO` | game logo |
| Name-entry screens | `TIMBG/ADANA, MYOUJI, NAMAE, TANJYO` | prompts, かな/カナ/漢字/英字/決定 |
| Name-entry kana grid | `TIMSYS/KANJI._TI` + `ETC/INPNAME._TB`, `KNJIDX._TB` | kana; needs an English entry screen (engine work) |
| UI labels: options, title menu | `TIMSYS/ICON00._PX` | メッセージスピード, 音声, BGMボリューム, おまけ, おはなし, 女の子, じぶん, 誠実 (NEW GAME, LOAD GAME, PRESS START are English) |
| UI labels: menus, stats | `TIMSYS/ICON02._PX` | every icon in `PARTSTBL._CS` rows 56-141 (year, weekdays, stats, moods, departments, actions, ON/OFF) |
| UI labels: time of day, names | `TIMSYS/ICON03._PX` | PARTSTBL rows 142-161, 201 (早朝..夜, character names, 取得賞, 取得資格) |
| UI labels: kana tabs | `TIMSYS/ICON04._PX` | かな, カナ, 漢字, 英字, 決定 |
| Credits | `TIMBG/ENDBG00-17` | staff and cast names (`ENDBG00A` is a photo, `ENDBG17` is Latin) |
| Loading screens | `TIMBG/LOAD_AGA, AKI, HIM, HOU, KAN, KIR, YAH, YAM` | caption per heroine |
| Result cards | `TIMBG/SUCCESS, MISS, SHOCK` | 成功, 失敗, ガ～ン |
| Please-wait card | `TIMBG/OMATI` | しばらくおまちください |
| Profile cards | `TIMBG/RIREKI, SYAIN` | résumé and staff ID form |
| New Year cards | `TIMBG/NENG_AG, AK, BB, HI, HO, KI, OS, YM` (`NENG_KA, YA` are English) | handwritten greetings |
| Name cards (omake) | `TIMBG/OM_AG, AK, BB, HI, HO, KI, KN, OS, YA, YM` (`OM_YAKI` is English) | character names |
| Award cards | `TIMBG/S_*` (32: certificates `S_AM, BISIN*, BISINE, GOODS*, MANAG*, PUBLI*, SECRE*`, `S_BEST*`, `S_BOSS*`, `S_DIREC*`, `S_NEW*`, `S_EIKEN, ESTE, HISYO, JKING`) | award titles and certificate body |
| Opening movie | `ZMOVIE/YUOP.STR` | 8 character name cards (about seconds 8-10, 13-14, 21-22, 26-28, 34-35, 41-42, 46-47, 54-55) and the title logo (60-69). `社長室` door sign has its own English line |
| Memory card title | `YUUWAKU.INI` CardName (and the save icon title built from it) | not graphics, but easy to miss |

Already English, no work: `ROG0/1` (TREASIA), `OMAKE2` (Tour Party), `TAKARA2`.
