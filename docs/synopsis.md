# Synopsis - Yuuwaku Office Renaika

An office romance sim (Takara, PS1). The hero (default Tamotsu Sasaki, nickname Tamocchi; the player can rename him)
is interviewed by Kaori Hosho, who turns out to be the president, and joins the toy company Treasia in April. He is
posted to the new Project Promotion Department under Yoji Osabe: it helps out another department each week and joins
month-long projects, and has two years to prove itself. The department builds the theme park Treasia Loveland (opens
in the second July), then must stage a demonstration wedding there to save it: the Wedding Project, run by the hero and
his rival Baba. The professional models never come (Baba forgot to book them), so the hero stands in as the groom and
asks one heroine to be the bride. The ending jumps three years ahead: married or not, promoted or not.

Nao Agano's route (`AG_*`) is not translated: she is a high school student (`AG_K1S1:1d47`, `AG_KXB1:11e7`,
`AG_KXB2:114a`) courted by an adult. See D10 in `docs/decisions.md`.

The hero says オレ: easygoing, a little cocky, teases, self-deprecating in his thoughts. Polite to seniors (Shizuka,
Kaori, Osabe), casual with the rest.

**How the script names work.**
`XX_tnLv`: XX = who (below), t = kind of scene, the letter before the last digit = how close they are:
A in love, B close, C friendly, D acquaintance (surname, polite), E angry with him, F cold and past caring.
Kinds: A chance events; AM hero's birthday; B lessons at school or gym; C lunch; D dates (D1 meeting up and arriving, D2 a
meal or a talk, D3 saying goodbye); E endings; F and N the private trip in the second year; G, P her birthday,
Valentine's, White Day; H New Year; K going home together; R the company trip; S mornings on the way to work;
T phone calls (TL.. asking for a date); W meeting by chance on a walk.
Within one file the lines are in script order, but alternatives sit side by side: after a choice come the replies to
each option, and good, middling and bad outcomes of the same moment follow one another. Don't read them as one talk.

## Megumi Yahagi - events
scripts: YA_[ABCFGH]*.json YA_[NPRSTW]*.json
AM Division, 20s, bright and warm, plays the big sister yet likes to be pampered. Loves karaoke, driving, horror films,
Chinese food; can't cook.

## Megumi Yahagi - dates, going home, endings
scripts: YA_[DKE]*.json

## Kasumi Kirishima - events
scripts: KI_[ABCFGH]*.json KI_[NPRSTW]*.json
Goods Division designer. Shy, earnest, clumsy, speaks politely (desu/masu) even in love. Paints, tells fortunes, has a cat.

## Kasumi Kirishima - dates, going home, endings
scripts: KI_[DKE]*.json

## Kyoko Akizuki - events
scripts: AK.json AK_[ABCFGH]*.json AK_[NPRSTW]*.json
Sales. Loud, sporty, everyone's mate; lives with her brother. The hero calls her 杏子 without a suffix when close.
Shiro Hibiki, a self-styled Wandering Hero fighting an imaginary Organization on his bike Raijin, crashes some scenes.

## Kyoko Akizuki - dates, going home, endings
scripts: AK_[DKE]*.json

## Mana Kanzaki - events
scripts: KA_[ABCFGH]*.json KA_[NPRSTW]*.json
Public Relations. Small, deadpan, computer and game geek with a boyish way of talking; keeps a frog. She is secretly
the voice of the Karin-chan telephone line, in a completely different, sugary voice.

## Mana Kanzaki - dates, going home, endings
scripts: KA_[DKE]*.json

## Shizuka Yamashita - events
scripts: YM_[ABCFGH]*.json YM_[NPRSTW]*.json
Secretarial Section, older than the hero, cool and composed, burning inside; flusters when she is in love. Loves horse
racing and mystery novels, plays the piano. The hero speaks politely to her.

## Shizuka Yamashita - dates, going home, endings
scripts: YM_[DKE]*.json

## Amane Himekawa - events
scripts: HI_[ABCFGH]*.json HI_[NPRSTW]*.json
Accounting. First met as a job applicant still at school (HI_A1S1, HI_A1S2, HI_B1S1, HI_W1_1 to 3: friendly advice, nothing romantic, worded neutrally on purpose); after
graduating she joins the company (HI_A1D1). The hero's junior, youngest of the staff and under 20, so she can't drink, a pampered romantic who drags out her words and calls him Senpai.
Bakes, keeps a mini rabbit, hates cockroaches.

## Amane Himekawa - dates, going home, endings
scripts: HI_[DKE]*.json

## Kaori Hosho - events
scripts: HO_[ABCFGHO]*.json HO_[NPRSTW]*.json
The young president of Treasia, daughter of its owner. HO_OP_1 is the job interview, HO_G* and similar her private side.
Confident and brisk in public, playful and lonely in private. Keeps a fennec, can't stand stubborn old men.

## Kaori Hosho - dates, going home, endings
scripts: HO_[DKE]*.json

## Baba, Osabe and shared scenes
scripts: OS_*.json BA_*.json AL_*.json ST_*.json DO_*.json
Osabe's department meetings (OS_AS_1 to 9 tell the main plot), Baba's rivalry gags (he garbles proverbs), New Year cards.

## System, shops, walks, projects
scripts: FD_*.json INP*.json COMRUN*.json PROJ*.json SEL_*.json SANPO.json SCHOOL.json SHOP.json BUY.json LOOK_IT.json MOCHI*.json P_*.json KYUUYO.json OMAKE*.json CARDCHK.json CLRSAVE.json SAVELOAD.json TEL_*.json
The hero's weekly plan, days off, walks, shop and item texts, project briefs and results.
