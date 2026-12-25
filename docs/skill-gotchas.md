# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- `references/setup.md`: `emu.py --selfcheck` at the default 900 frames fails on a PS1 game that ignores Start during its loading screen and logos; take a `--shot-every 300 --sheet` run first and pass a `--frames` that lands in the opening movie.
- `references/emulator-qa.md`: a warp flag that only proves the hook ran passes for a scene that never loaded; latch it on game state the loader writes (and run one nonexistent scene as a negative control).
- `references/emulator-qa.md`: `scene_states.py` cannot pass `--debugger` to emu.py, so PS1 `warp.lua` can't use `L.on_exec`; patch a data table or a not-yet-run instruction from `L.on_frame` instead.
