"""Coverage viewer: every text call of the built scripts, drawn by the game's own message box, choice list or YES/NO box.

    python -X utf8 tools/debug/cover.py                 all blocks -> work/qa/cover/<block>/, sheets in work/qa/tour/text/
    python -X utf8 tools/debug/cover.py --names         only boxes with a player name, names at 8 wide letters
    python -X utf8 tools/debug/cover.py --only HO_OP_1 YA_A   only scripts starting so

The strings come out of the disc's own SCRIPT.ARC (work/build/<disc>/), so a wrong pointer or splice shows here. A
block whose strings, font and engine did not change is skipped. build/strings.tsv gets every unit's id and number;
each run logs "TEXT <number>" for textcover.py.
"""
import argparse
import hashlib
import re
import shutil
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

sys.path.append(f"{SKILL}/scripts")
import pages  # noqa: E402
import scr  # noqa: E402
import yk  # noqa: E402
from pool import run_cmd, run_pool  # noqa: E402

DISC = ROOT / "build/yuuwaku-office-renaika_en.cue"
BUILT = ROOT / "work/build/yuuwaku-office-renaika_en"
COVER = ROOT / "work/qa/cover"
TOUR = ROOT / "work/qa/tour/text"
NATIVE = {"message": 0x800160C8, "monologue": 0x800162CC, "monologue0": 0x80016404, "select": 0x800167E4}
SELYESNO, CLS = 0x80016B34, 0x80016008
# What the game puts in for a variable: new-game names, the widest entry of each list
VALUES = {"name": "Tamotsu", "surename": "Sasaki", "nickname": "Tamocchi", "v_day": "Shizuka Yamashita",
          "mochi": "", "suport": "Secretarial Section", "p_title": "President's Summer Retreat",
          "sanposcene": "Tree-Lined Avenue", "local_a": "100000", "local_b": "English Conversation Class"}
WIDE = "W" * 8
BLOCK = 600  # calls per emulator run, ~35 frames each; the boot costs 1300
COLS, ROWS = 2, 9


def built_scripts():
    return {n[:-4]: yk.unlz(b) for n, _, b in yk.read_arch((BUILT / "SCRIPT.ARC").read_bytes())}


def loop(script):
    """The code offsets cover.lua needs of the disc's HO_OP_1: its first message call and the wait after it."""
    code, rest = yk.sections(script)
    sites = sorted(r - 1 for _, items, _ in scr.parse_tables_raw(rest) for nm, refs in items if nm == "message" for r in refs)
    call, wait = sites[:2]
    first = pages.walk(script)[0]
    # the speaker's own instruction comes before the text arguments
    ops = list(yk.disasm(code))
    at = [pc for pc, _, _ in ops]
    begin = max(pc for pc, op, _ in ops if op == 0x31 and pc < first.start) + 6
    end = at[at.index(wait) + 3]  # after `2a` and the `31` that cleans the stack
    text = next((pc, a) for pc, op, a in ops if op == 0x10 and pc >= first.start)
    return begin, end, call, text[0], b"\x10" + text[1]


def calls():
    """[(numbers of the units shown, script, func, yesno, [arguments with [variables] in place])], each unit once."""
    number = {pages.key(u): i for i, u in enumerate(pages.load())}
    built, out, seen, choices, plates = built_scripts(), [], set(), {}, {}
    for i, u in enumerate(pages.load()):
        if u["box"] == "speaker":
            plates.setdefault(u["en"], []).append(i)
    for stem, script, entries in pages.scripts():
        script = scr.patched(stem, script)
        old, new = pages.walk(script), pages.walk(built[stem])
        assert [c.func for c in old] == [c.func for c in new], stem
        code, _ = yk.sections(built[stem])
        strings = {pc: scr.decode_str(a[2:-1]) for pc, op, a in yk.disasm(code) if op == 0x10}
        shown = {}
        for u, where in pages.units(stem, script, entries):
            if not isinstance(where, int):
                shown.setdefault(where[0].start, []).append(number[pages.key(u)])
        for before, after in zip(old, new):
            ids = shown.get(before.start, [])
            args = ["".join(strings[p[1]] if p[0] == "s" else f"[{p[1]}]" for p in arg) for arg in after.args]
            if after.func == "select" and tuple(args) in choices:  # drawn once, counts for every unit it holds
                choices[tuple(args)].extend(i for i in ids if i not in choices[tuple(args)])
                continue
            if not ids or ids[0] in seen:
                continue
            if after.func == "select":
                choices[tuple(args)] = ids = list(ids)
            else:
                seen |= set(ids)
            if after.func == "message":  # the name plate's own unit, on the first box it stands over
                ids = ids + plates.pop(after.speaker, [])
            out.append((ids, stem, after.func, before.yesno, ([after.speaker] if after.func == "message" else []) + args))
    return out


def fill(text, names):
    values = {**VALUES, "mochi": max((u["en"] for u in pages.load() if u["box"] == "svar:item" and "(" not in u["en"]),
                                     key=pages.font.width)} if "[mochi]" in text else VALUES
    text = text.replace("[local_b] yen", "223000 yen")  # payday; elsewhere it is a class
    if names:
        values = {**values, "name": WIDE, "surename": WIDE, "nickname": WIDE}
    text = re.sub(r"\[(%s)\]" % "|".join(values), lambda m: values[m[1]], text)
    return scr.encode_str(text)


def lua(value):
    return '"' + "".join(f"\\{b:03d}" for b in value) + '"'


def lua_page(call, names):
    ids, _, func, yesno, args = call
    kind = "yesno" if yesno else "select" if func == "select" else "text"
    # the wait that follows is the game's own, or the YES/NO box
    head = [f'"{ids[0]:05X}"', str(NATIVE[func]), str(SELYESNO if yesno else 0), f'"{kind}"']
    tail = ["ids = {%s}" % ", ".join(f'"{i:05X}"' for i in ids)]
    page = "{" + ", ".join(head + [lua(fill(a, names)) for a in args] + tail) + "}"
    # every script clears the box after YES/NO (native cls)
    return page + (f', {{"cls", {CLS}, 0, "text", "", ids = {{}}}}' if yesno else "")


def odd_screens(block, todo, listing):
    """Boxes drawn in more or fewer screens than their text has waits: text that ran past row 3, or was never shown."""
    out = []
    for call, line in zip(todo, listing.split("PAGES = {\n")[1].splitlines()):
        tag = f"{call[0][0]:05X}"
        text = re.sub(r"\\(\d{3})", lambda m: chr(int(m[1])), line)
        want = 1 + text.count("%m") + text.count("\x0c") if '"text"' in line else 1
        drawn = len(list(block.glob(f"{tag}_*.png")))
        if drawn != want and not (call[2] == "select" and drawn):
            out.append((tag, want, drawn))
    return out


def sheets(block, todo, units, out_dir):
    """Crops of every screen of a block, tiled in play order with the unit id over each."""
    tiles = []
    for call in todo:
        tag = f"{call[0][0]:05X}"
        top = 100 if call[2] == "select" or call[3] else 126
        shots = sorted(block.glob(f"{tag}_*.png"), key=lambda p: int(p.stem.split("_")[1]))
        for shot in shots[:1] if call[2] == "select" else shots:  # after a choice only the empty box is left
            with Image.open(shot) as im:
                tiles.append((units[call[0][0]]["id"], im.convert("RGB").crop((0, top, im.width, 224)).resize((640, 2 * (224 - top)), 0)))
    for old in out_dir.glob(f"{block.name}_*.png"):
        old.unlink()
    out_dir.mkdir(parents=True, exist_ok=True)
    per = COLS * ROWS
    for k in range(0, len(tiles), per):
        part = tiles[k:k + per]
        heights = [max(t[1].height for t in part[r:r + COLS]) + 14 for r in range(0, len(part), COLS)]
        page = Image.new("RGB", (COLS * 648, sum(heights)), (40, 40, 40))
        draw, y = ImageDraw.Draw(page), 0
        for r, h in enumerate(heights):
            for c, (label, im) in enumerate(part[r * COLS:r * COLS + COLS]):
                draw.text((c * 648 + 4, y + 1), label, fill=(255, 255, 0))
                page.paste(im, (c * 648, y + 13))
            y += h
        page.save(out_dir / f"{block.name}_{k // per:02d}.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--names", action="store_true")
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--limit", type=int, help="calls in all (a trial)")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--redraw", action="store_true", help="make the sheets again from the shots there are")
    a = ap.parse_args()
    units = list(pages.load())
    (ROOT / "build/strings.tsv").write_text("".join(f"{u['id']}\t{i:X}\n" for i, u in enumerate(units)), encoding="utf-8")
    todo = calls()
    if a.only:
        todo = [c for c in todo if c[1].startswith(tuple(a.only))]
    if a.names:
        todo = [c for c in todo if any(re.search(r"\[(name|surename|nickname)\]", x) for x in c[4])]
    todo = todo[:a.limit]
    prefix = "names" if a.names else "only" if a.only or a.limit else "t"
    blocks = {f"{prefix}{k // BLOCK:03d}": todo[k:k + BLOCK] for k in range(0, len(todo), BLOCK)}
    if not a.only and not a.limit:
        for stale in COVER.glob(f"{prefix}[0-9]*"):
            if stale.name not in blocks:
                shutil.rmtree(stale)
    begin, end, call, sig_at, sig = loop(built_scripts()["HO_OP_1"])
    engine = b"".join((ROOT / p).read_bytes() for p in ("tools/debug/cover.lua", "tools/debug/warp.lua")) + (BUILT / "SLPS_014.60").read_bytes()
    listing = {}
    for name, part in blocks.items():
        listing[name] = "LOOP = { from = %d, at = %d, call = %d, sig_at = %d, sig = %s }\nPAGES = {\n%s\n}\n" % (
            begin, end, call, sig_at, lua(sig), ",\n".join(lua_page(c, a.names) for c in part))
    key = {n: hashlib.sha1(engine + t.encode("ascii")).hexdigest() for n, t in listing.items()}

    def run(name):
        out = COVER / name
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        (out / "pages.lua").write_text(listing[name], encoding="ascii")
        shutil.copy(ROOT / "build/strings.tsv", out)
        frames = 4000 + 900 * len(blocks[name])
        code = run_cmd([sys.executable, "-X", "utf8", str(ROOT / "tools/sk.py"), "emu.py", str(DISC), "--out", str(out),
                        "--script", str(ROOT / "tools/debug/cover.lua"),
                        "--var", f"PAGES_FILE='{(out / 'pages.lua').as_posix()}'",
                        "--var", f"DEBUG_DIR='{(ROOT / 'tools/debug').as_posix()}'",
                        "--frames", str(frames), "--timeout", "900", "--stall", "120"], out / "run.log", 960)
        log = (out / "log.txt").read_text(encoding="utf-8", errors="replace") if (out / "log.txt").is_file() else ""
        if code == 0 and "DONE" not in log:
            code = 9  # stalled, or out of frames
        if code == 0 and (odd := odd_screens(out, blocks[name], listing[name])):
            print(f"{name}: screens drawn differ from the waits written: {odd[:10]}")
            code = 10
        if code == 0:
            sheets(out, blocks[name], units, TOUR)
        return code

    if a.redraw:
        for name in blocks:
            sheets(COVER / name, blocks[name], units, TOUR)
        return 0
    result = run_pool(list(blocks), run, workers=a.jobs, key=key.get, marker=lambda n: COVER / n / "done")
    bad = {n: r for n, r in result.items() if r not in ("ok", "skipped")}
    print(f"{len(todo)} calls in {len(blocks)} blocks: {len(bad)} failed {bad or ''}")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
