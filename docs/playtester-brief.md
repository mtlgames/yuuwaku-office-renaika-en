# Playtester brief - Yuuwaku Office Renaika (PS1, English)

Follow the skill's `assets/playtester-brief.md` (loop, watch list, report format). This file is the game's part.
`$SKILL` = the output of `python tools/skill.py`. Run everything from the repo root.

- ROM: `build/yuuwaku-office-renaika_en.cue`. Never build or edit the repo; write only under your session dirs
  (`work/playtest/<your name>/`).
- Confirm = `circle`, back = `cross`, `start` skips the opening movie and works on PRESS START. D-pad moves cursors.
- Cold boot: `play.py SESSION --rom ROM --wait 2100`, then `start`, wait 500, `start`, wait 700, `circle` = New Game.
- Warp to any scene (scene names: column 1 of `tools/debug/scenes.tsv`; about 1 minute each), then play it:

      python -X utf8 $SKILL/scripts/emu.py build/yuuwaku-office-renaika_en.cue --out work/playtest/<you>/warp --script tools/debug/warp.lua --var "SCENE='HI_B1S1'" --frames 2400 --state-out work/playtest/<you>/HI_B1S1.sstate > work/playtest/<you>/warp.log 2>&1
      python -X utf8 $SKILL/scripts/play.py work/playtest/<you>/HI_B1S1 --rom build/yuuwaku-office-renaika_en.cue --state work/playtest/<you>/HI_B1S1.sstate

- Warp limits, not bugs: a warped scene runs on new-game variables, so only the default branch shows; a scene with
  no background of its own stays on the NOW LOADING picture; after the scene ends the game may do odd things;
  `INPNAME2`, `YM_B1D1`, `HI_TLDA`, `HO_TLDB` hang or reset (do not use them).
- Scene prefixes: YA Megumi Yahagi, KI Kasumi Kirishima, AK Kyoko Akizuki, KA Mana Kanzaki, YM Shizuka Yamashita,
  HI Amane Himekawa, HO Kaori Hosho; BA_, OS_ and the named ones (SHOP, SANPO, ...) are shared and system scripts.
- Left in Japanese on purpose (do not report): the title logo and its watermark; Nao Agano (`AG_*` scenes, her profile,
  her New Year cards).
- Long dialogue: `circle circle circle --gap 150 --every 60` shows every page in sheets of 12; read all of them.
