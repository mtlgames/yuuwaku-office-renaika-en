# Debug tool (`tools/debug/`)

All verified by running it (proof shots in `work/states/`, viewer shots in `work/qa/view/`).

## Warp to any script
`sk.py emu.py DISC --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='HO_OP_1'" --frames 2400`

- Script VM: `exec` native at 0x800592C0; its `jal strcpy` at 0x800592D4 takes the script name in `a1`.
- `*0x80183690` = running script context, starting with the loaded script's name (stays absent if the load fails).
- Boot: `main` (0x80012348) runs `MAIN` -> `FD_MAIN` -> `fd_start` (`FD_START`: `fd_init1`, `fd_init2`, `fd_init0`,
  `cardchk`, title), then `FD_MAIN`'s day loop opens the message window and HUD and runs `comrun1`/`comrun2` and the
  events. `MAIN` restarts, with all variables cleared, when `FD_MAIN` returns.
- The warp renames calls (`hook.asm`, placed at 0x8000C000): `fd_start` -> `fd_init1`, then `fd_init2` (a temporary jump
  makes `FD_MAIN` run that call twice), `comrun1`/`comrun2` -> the scene. It presses circle past the first-day
  greeting. Without the inits events hang on NOW LOADING; without `FD_MAIN` they draw no message window. Until phase 5
  `fd_init2` never ran, so names, items and lists were empty.
- A scene runs on new-game variables (`fd_init0`'s date table is skipped): event scripts that branch on affection,
  date or flags take the default branch. Set the variables in warp.lua if a branch must be shown. A scene with no
  background of its own stays on the NOW LOADING picture.
- `tools/debug/make_scenes.py` writes `scenes.tsv` (206 scenes): one per script family, endings per heroine,
  menus. Regen: `status.json` phase 2 `check`; delete `work/states/` first after changing warp.lua (`--resume`
  keeps states newer than the disc). States are ~22 MB each.
- Hang when warped to (excluded): `INPNAME2` (step of `INPNAME`), `YM_B1D1` (cause unknown).

## String viewer
`python -X utf8 tools/debug/view.py SCRIPT:OFFSET...` (or `--script NAME`; `--arc`, `--disc` for a built disc)

- `message` native 0x800160C8: a0 = string count, a1 = array of string pointers; first string is the name (empty =
  none), "\x0c" = wait for the button and clear. Table entry (name, function) at 0x8005A84C.
- **Scripts get native addresses from that table when they load** (operand of `80` is overwritten), so a hook must
  be in the table before the script loads.
- The viewer runs `HO_OP_1` (it opens its own window), rewrites its first message block's end to jump back to the block's start, and swaps
  in 3 strings per pass (`msghook.asm` at 0x8000C300). Other boxes (`select`, `monologue`, menus) are not covered:
  reach those through their scenes.

## Lists, heap, own text
- `tools/debug/list.lua` (needs `--debugger`): any script string array in the game's list window. Usage in its header.
- `tools/debug/heap.lua`: lowest free heap of a run. Usage in its header.
- `view.py --text "..."` shows typed text in the message box; it needs a disc with the original `HO_OP_1`
  (`build.py` with no English yet, or the dump), because it patches that script by offset.
- Profile and awards windows: warp to `PROFILE` / `WORKS`, switch all flags on, then the first entry.

## Not built
- Save editor: the warp reaches every script, so no edited save is needed yet; no `--sav-cases` run.
