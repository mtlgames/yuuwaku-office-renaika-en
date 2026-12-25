# Graphics brief - Yuuwaku Office Renaika (PS1, 320x240 pictures)

You redraw Japanese text drawn inside pictures in English for a fan patch. Only text is replaced; never alter a figure or
the artwork. Work only on the group named in your dispatch, picture by picture. Do all the drawing yourself; no subagents.

## Read first
1. `python -X utf8 tools/gfx.py --help` does not exist: read the docstring at the top of `tools/gfx.py` (ops and options).
2. `gfx/awards.tsv` rows for `S_AM2` / `S_AM`: the pilot. One row per step, 5 tab-separated columns, `-` for an empty one
   (never leave the last column empty).
3. Your group below; `glossary.md` for names.

Originals: `work/gfx/src/TIMBG/<NAME>.png`. Output: `python -X utf8 tools/gfx.py <group> [NAME ..]` -> `gfx/out/<group>/`.
Look before drawing: `python -X utf8 tools/sk.py sheet.py work/gfx/src/TIMBG/X.png --crop x,y,w,h --zoom 4 --out work/gfx/<group>_1.png`,
then Read that PNG. Use file names starting with your group's name.

## You may write only
`gfx/<group>.tsv` and files in `work/gfx/` named after your group. Not `tools/`, `glossary.md`, other groups or git; don't run
the build or an emulator. If the generator can't do something, say so in your report with the op you need.

## Style
- Match the original's colour, outline, shadow, angle and place. English is horizontal, so vertical Japanese becomes a few
  short horizontal lines in the same area, slanted like the original if it was slanted. It must not cover a face.
- Fonts (fonts/*.ttf, all open licence): Fredoka (rounded labels, credits, names), Anton (tall heavy titles), Bangers (comic
  shouts), KaushanScript (brush captions), Kalam-Bold (handwriting), PermanentMarker (rough brush), ArchivoNarrow (small print
  at 8-9 px with ss=1).
- One font, size and fill per kind of label across the whole group. Letters at least 7 px high (capitals); below 12 px use ss=1.
- Erase completely: no ghost of the Japanese, no blurry patch that stands out. Raise `grow` until outlines and shadows go;
  prefer a tight mask (light/dark/color) over `all` on photos, `by=rows` or `by=from:` where they fit better than inpaint.
- Pairs of the same picture with and without the hero: draw one, then `like` for the other.

## Check every picture
`python -X utf8 tools/sk.py sheet.py gfx/out/<group>/X.png --compare work/gfx/src/TIMBG/X.png --zoom 2 --out work/gfx/<group>_cmp.png`
and Read it; zoom 4 for text under 12 px. Every letter readable, spelling right, nothing left of the Japanese.

## Report (your final message)
Pictures done; pictures not done and why; anything you guessed (names, wording); generator changes you need.

# Groups

## awards (24 pictures S_*)
Titles exactly: S_AM/S_AM2 "AM Gem" (done), S_GOODS/2 "Goods Gem", S_BISINE/S_BISIN2 "Sales Gem", S_PUBLIC/S_PUBLI2 "Public Relations
Gem" (narrow font or two lines), S_MANAGE/S_MANAG2 "Accounting Gem", S_SECRET/S_SECRE2 "Secretarial Section Gem" (same).
Certificates: same body rows as the pilot. Trophies: S_NEW/2 "Department Rookie Award" (plate: Department / Rookie Award),
S_DIRECT/S_DIREC2 "Department Chief's Award", S_BOSS/2 "Kaori Hosho Award", S_BEST/2 "Treasia Gem". Licences: S_EIKEN "Eiken
Special Grade" (blue ぺらぺら = "blah blah"), S_HISYO "Secretary Special Grade", S_JKING "Gym King", S_ESTE "Bright Eyes".
The big translucent letters over the trophies must stay translucent over the trophy, as in the original (`alpha`, `keep`).

## cards (12 pictures)
LOAD_* captions beside "NOW LOADING..." (which stays): LOAD_AGA ねえ、もう少し待ってよ・・・ "Hey, wait|a little|longer...";
LOAD_AKI あせってばかりじゃダメだよ "Rushing won't|get you|anywhere!"; LOAD_HIM 昼下がりの並木道～ちょっと寄り道 "An afternoon|avenue, a little|detour~";
LOAD_HOU ようこそ我が社へ～ "Welcome to|our company~"; LOAD_KAN 少し・・・考えています "Just...|thinking|a little"; LOAD_KIR もう少しこのままで～
"Let's stay|like this a|little longer~"; LOAD_YAH しばし時の流れに身をまかせ～ "Drifting|with the flow|of time~"; LOAD_YAM 夜風に吹かれて～気分転換 "A change|of mood in|the night breeze~".
Font KaushanScript, the original's colours (gradient, outline). SUCCESS 成功 "SUCCESS", MISS 失敗・・・ "FAILURE...", SHOCK ガ～ン "SHOCK!",
OMATI しばらくおまちください "Please wait a moment".

## people (19 pictures)
New Year cards NENG_*: the greeting on the tilted card, handwriting, at the card's angle, keeping the little drawings.
NENG_AK あけましておめでとう 今年もヨロシク "Happy|New Year!|Let's have|a great one!"; NENG_BB 今年もオレが勝つ!! over 謹賀新年 "This year|I win|again!!" (red brush);
NENG_HI 賀正 本年もよろしくおねがいします "Happy|New Year|I hope for|your kindness|this year, too"; NENG_HO 賀正 (big, grey) + 明けましておめでとうございます "Happy|New Year";
NENG_KI 明けましておめでとうございます "Happy|New Year"; NENG_OS 賀正 "Happy|New Year"; NENG_YM 新年あけましておめでとうございます 今年もよろしくお願いします "Happy New Year|I look forward|to another year|with you".
Name cards OM_*: OM_AG Nao Agano, OM_AK Kyoko Akizuki, OM_BB Haruo Baba, OM_HI Amane Himekawa, OM_HO Kaori Hosho, OM_KI Kasumi Kirishima,
OM_KN Mana Kanzaki, OM_OS Yoji Osabe, OM_YA Megumi Yahagi, OM_YM Shizuka Yamashita (one size; two lines where the figure is near).
Forms: the game prints values into the empty cells, so cell borders must not move. RIREKI: 最終履歴書 "Final Résumé" -> write "Final Resume",
名字 Surname, 名前 Name, あだ名 Nickname, 誕生日 Birthday, 月 / 日 -> "/" and nothing (the month number stands before 月, the day before 日: keep
the gaps clear), 19○×年 "19XX", 学歴 Education, then the school rows ("19XX  Graduated Takara Municipal Elementary School" and so on, as far
as visible). SYAIN: トレジア社員証 "Treasia Employee ID", same labels, 発行日◇△年4月 "Issued: April", 有効期間 1年 "Valid: 1 year".

## credits (ENDBG00-16)
Same places, colours (white, soft dark edge) and two sizes (role small, name larger), Fredoka. ENDBG00 『ゆうわくオフィス　恋愛課』
"Yuuwaku Office Renaika". Leave text that is already Latin. Names (given name first; readings marked ? are guesses):
佐藤博久 Hirohisa Sato, 森川雅博 Masahiro Morikawa, 中野隆幸 Takayuki Nakano, 笠川弘史 Hiroshi Kasagawa?, 森岡俊広 Toshihiro Morioka, 岩崎正浩 Masahiro
Iwasaki, 鳥浜克哉 Katsuya Torihama, 熊田聡 Satoshi Kumada, 山崎弘 Hiroshi Yamazaki, 田浦達也 Tatsuya Taura, 飯田哲也 Tetsuya Iida, 佐藤孝夫 Takao Sato,
ほうちょう達也 Tatsuya Hocho, 大草俊一 Shunichi Okusa, 池上剛史 Takeshi Ikegami, 高田直幸 Naoyuki Takada, 早坂憲洋 Norihiro Hayasaka, 池沢寿彦 Toshihiko
Ikezawa, おざわふみひこ Fumihiko Ozawa, 五十嵐毅 Takeshi Igarashi, 中村睦美 Mutsumi Nakamura, 青木優 Yu Aoki?, 杉本暁 Akira Sugimoto, 荒木香恵 Kae Araki, 半場友恵
Tomoe Hanba, 松本さち Sachi Matsumoto, 橘ひかり Hikari Tachibana, 南央美 Omi Minami, 岡本麻弥 Maya Okamoto, 菊池志穂 Shiho Kikuchi, 桑島法子 Houko
Kuwashima, とべこーじ Koji Tobe, 岡和男 Kazuo Oka, 吉原正訓 Masanori Yoshihara, 黒川仁 Hitoshi Kurokawa, 梶秋幸 Akiyuki Kaji, 宮本信生 Nobuo Miyamoto,
林家志弦 Shizuru Hayashiya, 岩瀬忠 Tadashi Iwase, 村上紳 Shin Murakami, 村上早紀 Saki Murakami, 牧野修 Osamu Makino, 山口一美 Kazumi Yamaguchi, 折茂賢司 Kenji
Orimo, 山越浩二 Koji Yamakoshi, 國京健一 Kenichi Kunikyo?, 木槫孝 Takashi Kigure?, 鈴木信行 Nobuyuki Suzuki, 吉村政彦 Masahiko Yoshimura, 塚田一男 Kazuo Tsukada,
須江剛 Tsuyoshi Sue, 吉田さおり Saori Yoshida. Companies: 日本メディアプログラミング Nihon Media Programming, マックス・エンターテインメント Max Entertainment, 陸演隊
Rikuentai, 旭プロダクション Asahi Production, ラボ東京 Labo Tokyo, アーツビジョン Arts Vision, クリーク・アンド・リバー社 Creek & River, 東京録音 Tokyo Rokuon,
ハルパソコン研究所 Haru Pasokon Kenkyujo (株式会社 Co., Ltd.; 有限会社 Ltd.). Roles: Senior Executive Producer, Executive Producers, Producer, Chief Marketing,
Marketing Staff, Sales, Special Thanks, Artwork Design, Production Producer, Directors, Character Designer, Scenario Writers, Message Text, Chief
Designer, Programmers, Still Photography, Sound Creator, Movie Digitizing & Movie Creation, Assistant Director, Treasia CI Design, Production
Cooperation. Check each against the picture; report any name the picture shows differently.
