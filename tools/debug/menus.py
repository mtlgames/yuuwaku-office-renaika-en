"""Menu sheets with the widest names (WWWWWWWW three times), from a cold boot and from a save with them on the card.

    python -X utf8 tools/debug/menus.py     -> work/qa/tour/menus/GROUP*.png (640 x 480 a frame, 12 a sheet)

movie: the opening's name cards and the title. new: name entry, birthday, ID card, interview. week: title, load, a work week with the pay slip, the home menu (its
savestate starts the rest). home: every menu under it. rich: 9,999,999 yen, all eight women met. save: over a used card.
The save is stress_wide.mcd: made by playing with `new`'s names, then save.lua.
"""
import re
import shutil
import sys

from cover import DISC, ROOT, run_cmd

OUT = ROOT / "work/qa/menus"
SHEETS = ROOT / "work/qa/tour/menus"
CARD = ROOT / "work/saves/stress_wide.mcd"  # no saves in git: how to make it again is in docs/re/debug.md
SK = [sys.executable, "-X", "utf8", str(ROOT / "tools/sk.py")]
HOME = OUT / "home.sstate"
SCHEDULE = "20 -;6 right;40 -;6 circle;230 -;"
STATUS = "20 -;6 left;40 -;6 down;40 -;6 circle;230 -;"
SYSTEM = "20 -;6 down;40 -;6 down;40 -;6 circle;260 -;"
FROM_HOME = {
    "phone": "20 -;6 circle;230 -;6 circle;230 -",
    "schedule": SCHEDULE.strip(";"),
    "goout": SCHEDULE + "6 circle;260 -;6 circle;260 -",
    "exercise": SCHEDULE + "6 right;40 -;6 circle;260 -",
    "tv": SCHEDULE + "6 left;40 -;6 down;40 -;6 circle;260 -",
    "grooming": SCHEDULE + "6 right;40 -;6 down;40 -;6 circle;260 -",
    "myself": STATUS + "6 circle;230 -",
    "girls": STATUS + "6 right;40 -;6 circle;260 -;6 circle;260 -",
    "items": "20 -;6 right;40 -;6 down;40 -;6 circle;260 -",
    "system": SYSTEM.strip(";"),
}


def frames(route):
    return sum(int(n) for n in re.findall(r"(\d+) ", route))


def emu(name, route, *extra, shots=()):
    """One run. shots: extra emu.py arguments; none = the last frame of every wait of 200 or more."""
    out = OUT / name
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    if not shots:
        at, ends = 0, []
        for part in route.split(";"):
            at += int(part.split()[0])
            if part.endswith("-") and int(part.split()[0]) >= 200:
                ends.append(at - 2)
        shots = ["--shots", ",".join(map(str, ends))]
    (out / "route.txt").write_text(route.replace(";", "\n") + "\n", encoding="utf-8")
    rc = run_cmd([*SK, "emu.py", str(DISC), "--out", str(out), "--route", str(out / "route.txt"), "--timeout", "900",
                  "--frames", str(frames(route)), *shots, *map(str, extra)], out / "run.log", 1200)
    print(f"{name}: {'ok' if rc == 0 else f'FAIL {rc}'}", flush=True)
    return rc


def sheet(name, runs):
    shots = [str(p) for r in runs for p in sorted((OUT / r).glob("f[0-9]*.png"))]
    return run_cmd([*SK, "sheet.py", *shots, "--cols", "3", "--zoom", "2", "--max", "12", "--changed", "0.03",
                    "--out", str(SHEETS / f"{name}.png")], OUT / f"{name}.log", 120)


def main():
    from concurrent.futures import ThreadPoolExecutor

    if not CARD.exists():
        sys.exit(f"{CARD} is missing; docs/re/debug.md, menus.py, says how to make it")
    routes = ROOT / "tools/routes"
    new, week = ((routes / f).read_text(encoding="utf-8").strip().replace("\n", ";") for f in ("names.txt", "week.txt"))
    shutil.rmtree(SHEETS, ignore_errors=True)
    SHEETS.mkdir(parents=True)
    every = ["--shot-every", "110"]
    with ThreadPoolExecutor(3) as pool:
        a = pool.submit(emu, "new", new, shots=every)
        b = pool.submit(emu, "week", week, "--sav", CARD, "--state-out", HOME, shots=every)
        # the opening movie: its 8 name cards, the door sign, the logo, the title
        cards = "2460,2700,3180,3540,3960,4380,4680,5160,5340,6000,6720"
        c = pool.submit(emu, "movie", "6800 -", shots=["--shots", cards])
        bad = a.result() | b.result() | c.result()
        if bad:
            return 1
        lua = ROOT / "tools/debug"
        rich = ["--script", lua / "rich.lua"]
        save = ["--script", lua / "warp.lua", "--script", lua / "save.lua", "--var", "SCENE='SAVELOAD'", "--sav", CARD]
        jobs = [pool.submit(emu, n, r, "--state-in", HOME) for n, r in FROM_HOME.items()]
        jobs.append(pool.submit(emu, "rich", FROM_HOME["myself"] + ";6 cross;90 -;6 cross;230 -", "--state-in", HOME, *rich))
        jobs.append(pool.submit(emu, "rich_phone", FROM_HOME["phone"], "--state-in", HOME, *rich))
        jobs.append(pool.submit(emu, "rich_girls", FROM_HOME["girls"], "--state-in", HOME, *rich))
        rest = SCHEDULE + "6 down;40 -;6 down;40 -;6 circle;1500 -;"
        jobs.append(pool.submit(emu, "save", rest + "6 circle;300 -;6 up;40 -;6 circle;900 -", "--state-in", HOME, *save))
        bad = any([j.result() for j in jobs])
    done = [sheet(n, [n]) for n in ("movie", "new", "week", "save")]
    done += [sheet("home", FROM_HOME), sheet("rich", ["rich", "rich_phone", "rich_girls"])]
    print("sheets", len(list(SHEETS.glob("*.png"))), done)
    return bool(bad or any(done))


if __name__ == "__main__":
    sys.exit(main())
