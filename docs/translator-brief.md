# Translator brief - Yuuwaku Office Renaika (PS1, Takara)

You translate part of the Japanese script of an office romance sim into English for a fan patch: light comedy, flirting,
one hero (the player) and the women who work with him at a toy company.
**Nao Agano (`AG_*` scripts) is out of scope:** the script makes her a high school student, so her route is not
translated by anyone. Her name in lists, menus or a passing mention is fine; a line that flirts with her or sexualises her
is not: leave it out and report `SKIPPED: id`. Amane Himekawa is a job applicant still at school in `HI_A1S1`, `HI_A1S2` and
`HI_B1S1` (nothing romantic there), then a graduate and colleague, under Japan's drinking age of 20 (未成年). If any other
character turns out to be under 18 in a romantic or sexual scene, stop that scene and report it.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents, do not generate lines with a script. Read files over
~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - voices and example pairs. Match your character's voice.
2. `docs/synopsis.md` - plot, who is who, and "How the script names work" (which lines are alternatives).
3. `build/terms_<batch>.txt` - binding glossary rows for this batch (full table and rulings in `glossary.md`).

## Input: `work/tl/<batch>.tsv` (read with offset/limit, about 60 lines at a time)
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`. Each row is one whole text box; an empty speaker = the hero talking,
thinking in （ ） or narration. The id is SCRIPT:offset: rows of one script are one scene, in order.
- `dialogue`: a box shows 3 rows of 260 px (about 45 letters each) and wraps by itself at spaces: write the box as one
  running text, no line breaks, at most about 125 characters. Aim for under 110. A long Japanese box (over 58
  characters) may use up to 6 rows on two screens, but try to stay at 3.
- `yesno`: the same with 3 rows of 204 px (about 100 characters in all).
- `select`: an answer the player picks: one line, at most 168 px (about 28 letters). It is often repeated as the hero's
  next line: keep the two alike.
- `monologue`: ` / ` marks the Japanese line breaks; use `[n]` for a break that separates facts (title, department,
  period), let sentences wrap by themselves; at most 12 rows of 260 px, shown 3 at a time.
- `svar:*`, `speaker`: names and list entries, one line, the px limit given. `[n]` only where the Japanese has it.
- Shop and item texts (BUY, LOOK_IT) are "name：kind", description and price run together: write
  `Name: Kind[n]description[n]3,200 yen`, 3 rows in all.
- `[name]`, `[surename]`, `[nickname]`, `[mochi]`, ... are filled in by the game: use each one the Japanese has at least once
  and no others (they may move and repeat). Honorifics attach with a hyphen: `[name]-kun`, `[nickname]-senpai`.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII only: straight quotes, `...`, `--`, `~`; no accents, no
curly quotes. A percent sign is `％`; `☆ ★ ♪` stay. A row whose Japanese starts with a blank starts with one space.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run a long line with `python -X utf8 tools/batches.py fit --id SCRIPT:offset "text"`.
A glossary error that would make the line wrong (the word means something else there): reword to satisfy it if that reads
naturally, else leave it and report `UNSURE`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Jokes and
  wordplay must still land (no translator notes). Baba's garbled proverbs stay garbled.
- Keep the speaker audible: who is talking must show in every line. Alternatives of one moment (A in love .. F cold)
  must differ in warmth as the Japanese does.
- Japanese drops subjects: work out who does what from the scene before you write "I", "you" or "we".
- Natural spoken English, not calques: お疲れさま = "Good work today" / "See you tomorrow" / "Night!", よろしく and
  がんばって by context, never "Please take care of me".
- Never abbreviate names or terms to fit; shorten the sentence instead. If meaning would be lost, report `LONG: id`.
- "..." at most once or twice a line, even where the Japanese has more; a line of only …… stays "......".
- Holidays, food and honorifics stay Japanese in flavour (White Day, yokan, -san).

## Consistency
Never edit `glossary.md` or anything but your own `.out.tsv` files. For a recurring name or term not in the glossary,
pick a form, use it consistently, and report it.

## Report (reply with only this)
Batches done and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
