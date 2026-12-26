"""List viewer: every list, profile page, the awards window and every place name, all rows unlocked, in one cold boot.

    python -X utf8 tools/debug/lists.py          -> work/qa/cover/lists/, sheets in work/qa/tour/lists/

Rows count as shown (TEXT lines for textcover.py) once the cursor has gone past the last one.
"""
import shutil
import struct
import sys
from collections import defaultdict

from PIL import Image

import cover
import pages
import pics
import scr
import yk

ROOT = cover.ROOT
ADDR = {"mark": 0x8000C300, "openexselect": 0x8001652C, "exselect": 0x80016590, "closeexselect": 0x80016570,
        "profopen": 0x80017ADC, "profscroll": 0x80017BEC, "profclose": 0x80017C14, "worksopen": 0x800179D8,
        "worksscroll": 0x80017A94, "worksclose": 0x80017ABC, "sceneopen": 0x800169E4}
pics.N |= ADDR
LISTS = {"mochi": "mochi", "item": "item", "shop": "shop", "market": "market", "proj": "proj", "datescene": "datescene",
         "sanposcene": "sanposcene", "suport": "suport", "v_day": "v_day"}
FACES = {"yah": 0x9A, "kir": 0x9F, "aki": 0x9B, "kan": 0x9D, "yam": 0x9C, "him": 0x9E, "hou": 0xA1}  # as GAL_PROF
TILE = 9  # full screens per sheet, 3 across


def push(value, at):
    """Code that pushes a number or a string; at = its code offset."""
    if isinstance(value, int):
        return b"\x29" + struct.pack("<I", value)
    text = value.encode("ascii") + b"\0"
    return b"\x10" + struct.pack("<H", len(text)) + text + b"\x22\x00" + struct.pack("<I", at + 3) + b"\x28\x00"


def call(name, args, at):
    out = b""
    for v in args:
        out += push(v, at + len(out))
    # the native, then the stack cleaned of its arguments
    return out + b"\x29" + struct.pack("<I", len(args)) + b"\x80" + struct.pack("<I", ADDR.get(name) or pics.N[name]) + \
        b"\x2a\x00" + b"\x31\x0f" + struct.pack("<I", 4 * len(args))


def steps():
    """[(name, native calls, key presses, presses per shot, place name, unit numbers)]"""
    rows, number = defaultdict(list), {}
    for i, u in enumerate(pages.load()):
        rows[u["box"].removeprefix("svar:")].append((i, u))
    out = []
    for name, source in LISTS.items():
        n = len(rows[source]) if name != "mochi" else 14  # a new game's: empty rows, then "nothing"
        out.append((name, [("openexselect", (100, 10, name)), ("exselect", (1,)), ("closeexselect", ())], n, 4, "",
                    [i for i, _ in rows[source]]))
    close = [(x, (0,)) for x in ("dateclose", "timeclose", "ministclose", "messclose", "sceneclose")]
    for k, (who, face) in enumerate(FACES.items()):
        out.append((f"prof{who}", (close if k == 0 else []) + [("profopen", (f"prof{who}", f"P_{who.upper()}", face, 0)),
                    ("profscroll", ()), ("profclose", ())], len(rows[f"prof{who}"]), 8, "", [i for i, _ in rows[f"prof{who}"]]))
    works = [("worksopen", ()), ("worksscroll", ()), ("worksclose", ())]
    out.append(("works0", works, 0, 1, "", [rows[b][0][0] for b in ("shou", "sikaku")]))
    out.append(("works", works, 12, 4, "", [i for b in ("shou", "sikaku") for i, _ in rows[b][1:]]))
    for k, (i, u) in enumerate(rows["scene"]):
        out.append((f"scene{k:02d}", [("sceneopen", (0,))], 0, 1, u["en"], [i]))
        out.append((f"scene{k:02d}x", [("sceneclose", (0,))], 0, 1, u["en"], []))
    return out


def code(todo, at):
    """(bytes, [(gate operand, next step's offset)]): each step waits at its gate until lists.lua opens it."""
    out, gates = b"", []
    for _, natives, *_ in todo:
        out += call("mark", (), at + len(out))
        for name, args in natives:
            out += call(name, args, at + len(out))
        gate = at + len(out)
        out += call("waittime", (1,), gate) + b"\x11"
        gates.append((at + len(out), at + len(out) + 4))
        out += struct.pack("<I", gate)
    return out, gates


def main():
    script = cover.built_scripts()["HO_OP_1"]
    _, after, first, sig_at, sig = cover.loop(script)
    todo = steps()
    blob, gates = code(todo, after)
    assert after + len(blob) < len(yk.sections(script)[0]), len(blob)
    out = ROOT / "work/qa/cover/lists"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    lines = [f'{{"{name}", "", {presses}, {page}, {operand}, {to}, {cover.lua(scr.encode_str(place))}, '
             f'ids = {{{", ".join(chr(34) + format(i, "05X") + chr(34) for i in ids)}}}}}'
             for (name, _, presses, page, place, ids), (operand, to) in zip(todo, gates)]
    (out / "lists.lua").write_text("STEPS = {\n%s\n}\nCODE = %s\nAT = %d\nSIG = %s\nSIG_AT = %d\nCALL = %d\n" % (
        ",\n".join(lines), cover.lua(blob), after, cover.lua(sig), sig_at, first), encoding="ascii")
    (out / "strings.tsv").write_text("".join(f"{u['id']}\t{i:X}\n" for i, u in enumerate(pages.load())), encoding="utf-8")
    rc = cover.run_cmd([sys.executable, "-X", "utf8", str(ROOT / "tools/sk.py"), "emu.py", str(cover.DISC), "--out", str(out),
                        "--script", str(ROOT / "tools/debug/lists.lua"), "--var", f"LISTS_FILE='{(out / 'lists.lua').as_posix()}'",
                        "--var", f"DEBUG_DIR='{(ROOT / 'tools/debug').as_posix()}'", "--frames", "40000", "--timeout", "600",
                        "--stall", "120"], out / "run.log", 900)
    log = (out / "log.txt").read_text(encoding="utf-8")
    shots = [p for name, *_ in todo if not name.endswith("x") for p in sorted(out.glob(f"{name}_*.png"))]
    # a window scrolled to its end shows the same picture again
    shots = [p for p, before in zip(shots, [None, *shots]) if before is None or p.read_bytes() != before.read_bytes()]
    # every step must open on a picture of its own: a patch without effect showed one place name 13 times
    first = [out / f"{name}_01.png" for name, *_ in todo if not name.endswith("x")]
    if rc == 0 and len({p.read_bytes() for p in first if p.is_file()}) < len(first):
        rc = 10
    tour = ROOT / "work/qa/tour/lists"
    shutil.rmtree(tour, ignore_errors=True)
    tour.mkdir(parents=True)
    for k in range(0, len(shots), TILE):
        page = Image.new("RGB", (3 * 644, 3 * 484), (40, 40, 40))
        for j, p in enumerate(shots[k:k + TILE]):
            with Image.open(p) as im:
                page.paste(im.convert("RGB").resize((640, 480), 0), (j % 3 * 644, j // 3 * 484))
        page.save(tour / f"lists_{k // TILE:02d}.png")
    print(f"exit {rc}, {len(shots)} shots, {'DONE' if 'DONE' in log else log.splitlines()[-2:]}")
    return rc or "DONE" not in log


if __name__ == "__main__":
    sys.exit(main())
