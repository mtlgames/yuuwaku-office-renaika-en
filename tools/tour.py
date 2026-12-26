"""Scene tour: every translated scene of tools/debug/scenes.tsv from a cold boot, one sheet each, on both discs.

    python -X utf8 tools/tour.py              -> work/qa/tour/scenes/NAME.png and work/qa/tour_jp/scenes/NAME.png
    python -X utf8 tools/tour.py NAME..       only these scenes
    python -X utf8 tools/tour.py --en         not the original again

The text itself is covered by tools/debug/cover.py and lists.py; this shows the screens around it: panels, icons,
pictures, menus. A scene whose disc did not change is skipped. Left out: what stays Japanese (scr.left_out).
"""
import argparse
import hashlib
import shutil
import sys

from PIL import Image

from check_rom import ROOT

sys.path.insert(0, str(ROOT / "tools/debug"))
import cover  # noqa: E402
import scr  # noqa: E402

JP = next((ROOT / "rom").glob("*.cue"), None)
BOOT = 1300  # frames until the warp has landed
SHOTS, EVERY = 9, 180
MASH = ["--mash", "45", "--mash-key", "circle"]
# scene: (shots, frames between them, route after the warp or None = press circle all the way)
SPECIAL = {
    "ST_ROLL": (24, 400, None),
    "CONFIG": (12, 60, "30 down;" * 8),
    "SAVELOAD": (12, 100, "60 -;6 down;60 -;6 circle;200 -;6 circle;300 -;6 cross;200 -"),
    "INPNAME": (12, 60, "60 -;6 circle;30 -;6 right;30 -;6 circle;30 -;6 down;30 -;6 circle;60 -;6 r1;60 -;6 l1;60 -"),
    "BIRTH": (12, 60, "60 -;6 up;30 -;6 circle;30 -;6 up;30 -;6 circle;60 -"),
    "OMAKE1": (9, 80, "120 -;6 circle;200 -" + ";6 down;40 -" * 9),
    "OMAKE2": (9, 80, "120 -;6 circle;200 -" + ";6 down;40 -" * 5 + ";200 -"),
}
CLEAR = {"OMAKE1"}  # with clear.lua: a new game has no ending seen, so only the exit row


CRASH = {"HI_TLDA", "HO_TLDB"}  # reset the console when warped to, the original disc too, at the same frame


def scenes():
    rows = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()
    names = [r.split("\t")[0] for r in rows if r[0] != "#"] + ["OMAKE2"]
    return [n for n in names if not scr.left_out(n) and n not in CRASH]


def sheet(shots, out):
    """Full frames at double size, 3 across; a frame like the one before is left out."""
    kept = [p for p, before in zip(shots, [None, *shots]) if before is None or p.read_bytes() != before.read_bytes()]
    page = Image.new("RGB", (3 * 644, (len(kept) + 2) // 3 * 484), (40, 40, 40))
    for k, p in enumerate(kept):
        with Image.open(p) as im:
            if im.width > 1:  # 1 x 1 = display off
                page.paste(im.convert("RGB").resize((640, 480), 0), (k % 3 * 644, k // 3 * 484))
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--en", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    names = a.names or scenes()
    discs = {"en": cover.DISC} if a.en else {"en": cover.DISC, "jp": JP}
    sha = {}
    for lang, cue in discs.items():
        with open(cue.with_suffix(".bin"), "rb") as f:
            sha[lang] = hashlib.file_digest(f, "sha1").hexdigest()
    warp = (ROOT / "tools/debug/warp.lua").read_text(encoding="utf-8")

    def folder(job):
        return ROOT / "work/qa/scenes" / job[0] / job[1]

    def key(job):
        return hashlib.sha1(f"{sha[job[0]]} {warp} {SPECIAL.get(job[1])} {SHOTS} {EVERY}".encode()).hexdigest()

    def run(job):
        lang, name = job
        out = folder(job)
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        count, every, route = SPECIAL.get(name, (SHOTS, EVERY, None))
        frames = [BOOT + every * k for k in range(1, count + 1)]
        keys = ["--route-str", f"{BOOT} -;{route.strip(';')}"] if route else MASH
        clear = ["--script", str(ROOT / "tools/debug/clear.lua")] if name in CLEAR else []
        rc = cover.run_cmd([sys.executable, "-X", "utf8", str(ROOT / "tools/sk.py"), "emu.py", str(discs[lang]), "--out", str(out),
                            "--script", str(ROOT / "tools/debug/warp.lua"), *clear, "--var", f"SCENE='{name}'", *keys,
                            "--frames", str(frames[-1] + 5), "--shots", ",".join(map(str, frames)), "--timeout", "300"],
                           out / "run.log", 900)
        shots = sorted(out.glob("f[0-9]*.png"))
        if rc == 0 and shots:
            sheet(shots, ROOT / "work/qa" / ("tour" if lang == "en" else "tour_jp") / "scenes" / f"{name}.png")
        return rc or not shots

    # the original: every menu and system screen, but only each sixth story scene, whose panels are all the same
    story = [n for n in names if n[2:3] == "_"]
    twins = set(names) - set(story) | set(story[::6]) if not a.names else set(names)
    jobs = [(lang, n) for n in names for lang in discs if lang == "en" or n in twins]
    result = cover.run_pool(jobs, run, workers=a.jobs, key=key, marker=lambda j: folder(j) / "done")
    bad = {j: r for j, r in result.items() if r not in ("ok", "skipped")}
    print(f"{len(jobs)} runs, {len(bad)} failed {bad or ''}")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
