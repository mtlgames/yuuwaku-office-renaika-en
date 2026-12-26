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
- `HI_TLDA`, `HO_TLDB` reset the console about 5 s after the warp, on the original disc too (same frame): phone calls
  that want a date set up first. Left out of `tools/tour.py`; their text is in `cover.py`.

## String viewer
`python -X utf8 tools/debug/view.py SCRIPT:OFFSET...` (or `--script NAME`; `--arc`, `--disc` for a built disc)

- `message` native 0x800160C8: a0 = string count, a1 = array of string pointers; first string is the name (empty =
  none), "\x0c" = wait for the button and clear. Table entry (name, function) at 0x8005A84C.
- **Scripts get native addresses from that table when they load** (operand of `80` is overwritten), so a hook must
  be in the table before the script loads.
- The viewer runs `HO_OP_1` (it opens its own window), rewrites its first message block's end to jump back to the block's start, and swaps
  in 3 strings per pass (`msghook.asm` at 0x8000C300). Other boxes: `cover.py`, `lists.py` below.

## QA viewers (phase 8; all write what `qa_gate.py` and `textcover.py` read)
- `tools/debug/cover.py`: every text call of the built disc through the game's own message, monologue, choice and
  YES/NO natives, 600 per boot -> sheets `work/qa/tour/text/`, logs `work/qa/cover/`. `--names` = the calls that hold
  a player name, at `WWWWWWWW`. A block fails when a text takes more screens than it has waits. Finished blocks are
  skipped until their text, the EXE or the viewer changes; `--redraw` only makes the sheets again from old shots.
- `tools/debug/lists.py`: all lists, profiles, awards and place names, unlocked, in one boot -> `tour/lists/`.
- `tools/debug/pics.py [--jp] [NAME..]`: every redrawn picture on screen -> `tour/pics/`, original `tour_jp/pics/`.
- `tools/tour.py [--en] [NAME..]`: every scene from a warp, original beside it -> `tour/scenes/`, `tour_jp/scenes/`.
  `OMAKE1` runs with `clear.lua` (every row of the bonus list open).
- `tools/debug/menus.py`: menus with the widest names -> `tour/menus/`: name entry, title and load, a work week, home
  menus, 9,999,999 yen (`rich.lua`), saving over a used card. Starts from `work/saves/stress_wide.mcd`, a real save
  made with the names `WWWWWWWW`; routes in `tools/routes/names.txt` and `week.txt`. Not in git. To make it again: play
  on from `names.txt` with `play.py` to a home evening (circle; "Rest" at the home menu), then `save.lua` from that
  savestate, YES to "Create save data?", slot 1, YES. `week.txt` fits the save of 4/21; another date needs new presses.
- `tools/debug/save.lua` with warp.lua and `SCENE='SAVELOAD'` from a savestate in play: the save screen next morning.
- The emulator keeps compiled code: patch a routine before the game first runs it, or the write has no effect.

## Lists, heap, own text
- `tools/debug/list.lua` (needs `--debugger`): any script string array in the game's list window. Usage in its header.
- `tools/debug/heap.lua`: lowest free heap of a run. Usage in its header.
- `view.py --text "..."` shows typed text in the message box; it needs a disc with the original `HO_OP_1`
  (`build.py` with no English yet, or the dump), because it patches that script by offset.
- Profile and awards windows: warp to `PROFILE` / `WORKS`, switch all flags on, then the first entry.

## Not built
- Save editor: the warp reaches every script and `work/saves/stress_wide.mcd` holds the widest names; no `--sav-cases` run.
