# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- `references/setup.md`: `emu.py --selfcheck` at the default 900 frames fails on a PS1 game that ignores Start during its loading screen and logos; take a `--shot-every 300 --sheet` run first and pass a `--frames` that lands in the opening movie.
- `references/emulator-qa.md`: a warp flag that only proves the hook ran passes for a scene that never loaded; latch it on game state the loader writes (and run one nonexistent scene as a negative control).
- `references/emulator-qa.md`: `scene_states.py` cannot pass `--debugger` to emu.py, so PS1 `warp.lua` can't use `L.on_exec`; patch a data table or a not-yet-run instruction from `L.on_frame` instead.
- `references/emulator-qa.md`: a warp whose proof shots look right can still skip half the game's init scripts (names, items and lists were empty for 206 scenes); log the script names that really ran once, and open one list window.
- `references/emulator-qa.md`: a `--route` keeps the button queue busy even while idle, so presses queued by a warp script wait for it; save a state at the scene and run the route from there.
- `references/pipeline.md` §Marker: fill each string to exactly the box table's limit and end it in `|` (`build.py --rulers`); one tour then proves every limit and found 4 wrong ones that ids alone had hidden.
- `references/platform-ps1.md`: armips keeps `.open`'s input file locked, so two builds at once fail; copy the EXE per build.
- `references/platform-ps1.md`: armips `addiu` with an immediate over 0x7FFF assembles as a negative number, no warning; compare SJIS codes with `li` + `subu`.
- `references/translation.md`: check every heroine's age in the script itself before writing "everyone is an adult" into the translator brief; a translator agent caught it here after 10 batches.
- `references/platform-ps1.md`: STR movie text: jPSXdec 2.0 `-replaceframes` with `<partial-replace rect= tolerance=4>` redraws name cards in place (264 frames in 30 s), no re-mux; a caption that stands still gives its own mask from the median over its frames.
- `references/graphics.md`: letters laid over a picture at a fixed opacity come off exactly with `(px - a*colour)/(1-a)`, which keeps the art that inpainting smears.
- `references/graphics.md`: move a label's rectangle in the game's own icon table instead of squeezing the word; check whether the code centres by that size first.
- `scripts/sheet.py`: file names with `[` or `]` (jPSXdec's frames) match nothing, because names are globbed.
- `references/translation.md` story pass: `qa_gate.py` keys a verdict file by its content, so writing the same "fixed" rows again after a chapter changed does not count; write a new file with a new note.
- `references/translation.md` story pass: `fixed` rows written by hand after the fixes failed the phase review; run the story reviewer again over every changed chapter and use `qa_gate.py verdict`.
- `assets/batches.py`: `fix` refuses empty English, so a line that goes back to Japanese needs `batches.merge()` from a small script plus a `keep_jp.txt` row.
- `references/translation.md` story pass: each re-review of an edited chapter finds new Minor lines, so it never converges; fix until no Critical/Important, then turn down that round's Minors.
- `references/graphics.md`: measure the opacity of overlaid letters (bare and lettered pixel of one column) before taking them off; 0.48 instead of 0.355 left dark blotches.
- `references/emulator-qa.md` §Hooks: PCSX-Redux keeps compiled code, so a Lua write to a routine that already ran has no effect; patch when the EXE has just loaded and switch behaviour through a data flag.
- `references/emulator-qa.md` §Visual QA: names centred by whole cells look fine alone; put JP and EN crops of the same oval side by side before the first full review round, a late engine fix redraws every text sheet.
- `scripts/emu.py`, `play.py`: a run wrapped in `timeout` dies in the slot queue and leaves its emulator behind; use the tools' own `--timeout`.
- `scripts/play.py`: a first press like `"-*150"` is parsed as an option; use a separate call with `--wait`.
- `scripts/vqa.py`: start the reviewer on a small sample (one chunk) and rule its systematic findings before sending 500 sheets.
- `references/graphics.md`: on the PS1 write pure black as the game's own 0x8000, not a near-black such as 0x0421; the near-black shows as a ghost of the old letters on black backgrounds.
- `scripts/textcover.py`: open the sheet a waiver points at before trusting it; "shown on sheet X" was false for a bonus list that opens only after an ending.
- `references/emulator-qa.md` §Debug tool: poke only a game's master variable, not the panel's heap copy; the heap copy is reused and the poke garbles the next screen.
- references/platform-ps1.md: Yuuwaku's monologue0 box waits only when its 3 rows are full; shorter English than a 3-line original ran the next question into it (tools/pages.py pads it).
- references/pipeline.md: a viewer that skips unchanged blocks leaves their sheets stamped with an old build, so qa_gate.py reports them stale after a rebuild (no snapshot); re-shoot them.
- references/platform-ps1.md: PCSX-Redux finishes `LoadImage` at once, so a VWF that reuses upload buffers before the GPU read them passes every tour and garbles in DuckStation and on hardware; count uploads per `DrawSync(0)`, and boot DuckStation once before release.
