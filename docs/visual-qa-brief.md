# Visual-QA reviewer brief - Yuuwaku Office Renaika (PS1)

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Judge
The game is a 1999 office romance game for the PlayStation, 320x240. What the ids mean:
- `text/tNNN_NN`: every text box of the game in its own message window, two across, unit id in yellow above each.
  Background, woman and status panel are the viewer's own and never match the speaker: ignore them, judge the text.
- `text/namesNNN_NN`: the same boxes with the player's names at their widest, `WWWWWWWW`. Only layout counts here.
- `lists/lists_NN`: lists, profile pages, awards window and place names, all unlocked, opened over a random scene.
- `pics/NAME`: one full-screen picture. `scenes/NAME`: a scene played from its start, in reading order, about 3 s
  apart. `menus/NAME`: menus in play, in reading order, by a player named `WWWWWWWW`; `rich` with 9999999 yen. Black
  silhouettes are women not met yet; a frame may catch a fade, a wipe or a text still typing.
A sheet given as a pair has the original Japanese game beside it. In `scenes` the two drift apart, because the texts
have different lengths: compare panels, icons, pictures and window places, not the moment.

An `issue` is any of:
- Japanese still visible that should be English (exceptions below);
- text overflowing its box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: a name in its oval, a label, a caption;
- garbage tiles, wrong or missing glyphs, stray pixels across letters, traces of the old Japanese around English;
- a word split across lines without a hyphen of its own, a line cut off, an empty box where text belongs;
- a letter covered by an icon (heart, YES/NO signs, cursor) so that it can't be read;
- two choices on one line; text left over from the screen before;
- a spelling mistake, or a name that differs from the glossary.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`.
Do not report taste: wording you would have put differently, a short last line, a sentence that goes on in the next box.

Standing non-bugs, `ok`:
- text still typing out, a screen mid-fade, black or NOW LOADING frames, anything the original shows as well;
- the title logo and its faint pattern behind the name-entry screens, signs inside photographs, the Fuji card art;
- the heroine Nao Agano's own scenes, profile and New Year card stay Japanese on purpose; her name in lists is English;
- the pink heart, turning, at the bottom right of the box: the "press a button" sign;
- YES and NO signs over the right end of the message box: the text ends left of them;
- the choice window lying over the left part of the name plate: both stand where the original has them;
- in `scenes`, the status panel, the place and time ovals or an empty message box lying over the name entry, options,
  title, credits or a New Year card: the jump into the scene leaves them open, the game closes them first (`menus/` and
  `pics/` show those screens clean);
- in `lists`, a project name (`President's Summer Retreat` ..) lying over the "Dawn" oval: `COMRUN1` closes the place
  and time ovals before `sel_proj` opens that list, the viewer does not;
- in `text`, an empty box with a heart right after a text of the same id: that text clears itself, and the viewer (not
  the game) waits once more;
- "Promotion Department" in the ending scenes `YA_E1*`: the original says the short `推進部` there too;
- sums without a thousands separator (`100000 yen`), as the game prints numbers;
- text boxes that end in the middle of a line, or hold one short word;
- the date panel: `Year 1`, `4/` above `6 (Mo)`; `Dawn`, `Healthy`, `HP`, `Stress`, `Money` are the panel's labels;
- in `lists`, an empty first row, "Tree-Lined Avenue" twice (the original's data, which the game never unlocks all at
  once), an empty row under the cursor in the first shots (the player owns nothing yet), a doubled place name
  while its oval turns over, and the random scene, its woman and her torn picture behind the profile window.

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, the text, what is wrong).
