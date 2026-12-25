# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- `references/setup.md`: `emu.py --selfcheck` at the default 900 frames fails on a PS1 game that ignores Start during its loading screen and logos; take a `--shot-every 300 --sheet` run first and pass a `--frames` that lands in the opening movie.
