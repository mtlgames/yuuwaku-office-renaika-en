# Yuuwaku Office Renaika (PS1) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `python tools/skill.py` prints its folder). Read its SKILL.md before ROM, text or QA work.

## Commands (run from repo root)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)
- Build:    `python -X utf8 tools/build.py`        -> `build/yuuwaku-office-renaika_en.cue` + `.bin` (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/sk.py emu.py build/yuuwaku-office-renaika_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke` (cold boot to the first dialogue box)
- Widths:   `python -X utf8 tools/widths.py` (every English line fits its box in `docs/boxes.tsv`)
- Test discs: `tools/build.py --marker | --marker --stress | --rulers | --set ID=TEXT` -> `build/marker.cue` or `--out`; `tools/leftover.py` = Japanese left in the scripts
- Warp:     `tools/debug/` (`docs/re/debug.md`); never ask the user to play to a scene
- QA:       `tools/debug/cover.py`, `cover.py --names`, `lists.py`, `pics.py`, `menus.py`, `tools/tour.py` (sheets for every text, list, picture, scene; `docs/re/debug.md`), then `tools/check.py --qa` (boot, verdicts, coverage)
- Release:  `python -X utf8 tools/release.py` (written in phase 9: patch + verify; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original dump: `rom/Yuuwaku Office Renaika (Japan).bin` + `.cue` (SLPS-01460, one data track; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Emulator: this repo's own PCSX-Redux in `tools/pcsx/` (release `qa-3`, `python -X utf8 tools/sk.py fetch_emu.py pcsx --version qa-3`; `sk.py` runs any skill script; gitignored; emu.py writes its settings each run). Real BIOS: `tools/sk.py fetch_emu.py psx-bios` -> `tools/bios/scph5500.bin`.
- Tools, same script: `armips` (v0.11.0), `mkpsxiso` (v2.30, also `dumpsxiso`), `xdelta3` (v3.1.0), each in `tools/<name>/`.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/pages/*.json`, one entry per text box (`tools/pages.py`); change English only with `tools/batches.py fix FILE --since none` (id TAB English). `tools/show.py OUT.txt GLOB..` = readable copy; `tools/review.py pairs|story ..` = the review agent.
- Pictures: `gfx/*.tsv` drawn by `tools/gfx.py GROUP`, labels by `tools/icons.py draw`, movie cards by `tools/movie.py` (once per clone: `tools/movie.py fetch`, needs Java 8+). The build runs all three.
- Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Cold boot: black to about frame 700, loading picture, TAKARA logo to about 1800, then the opening movie. Start does nothing before the movie, so use `--frames 2100` for `--selfcheck`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
