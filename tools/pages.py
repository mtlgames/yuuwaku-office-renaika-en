"""Translation units: one whole text box each, however many string pieces the script builds it from.

    python -X utf8 tools/pages.py          write script/pages/*.json from the dump, keeping the English already there

A unit = everything one `message` or `monologue` call shows (its lines joined, variables as [name], [surename],
[nickname], ...), one `select` option, or one other string (names, lists). Equal units (same box, speaker and
Japanese) are stored once, in the first script that shows them: the build uses that English in every place.
`splices` puts English back: the whole box goes into the call's first text argument, the others become empty, and
asm/vwf.asm skips empty ones. The game wraps at spaces; `fit` adds the waits ("%m") between screens of 3 rows.
"""
import json
import re
import struct
import sys
from collections import namedtuple

import font
import scr
import yk
from check_rom import ROOT

PAGES = ROOT / "script/pages"
SOURCES = ROOT / "script/scr"
ARC = ROOT / "work/disc/files/SCRIPT.ARC"
CALLS = {"message", "monologue", "monologue0", "select"}
ROWS = 3
CLEAR = "[cls]"  # an argument of its own: wait for the button, then clear the box
# Widest value of a variable in px (docs/boxes.tsv); the rest are list entries
VARS = {"name": 60, "surename": 60, "nickname": 60, "v_day": 110, "mochi": 110, "suport": 110, "p_title": 130,
        "sanposcene": 110, "local_a": 48, "local_b": 140}

# start, end = instructions that push the text arguments; args = [[("s", pc) | ("v", variable), ..], ..]; temp = the
# argument is a string the script joins (and frees after the call)
Call = namedtuple("Call", "func start end args temp speaker yesno")


def walk(script):
    """[Call] of every text call of a decompressed script, in code order."""
    code, rest = yk.sections(script)
    names = {r - 1: name for _, items, _ in scr.parse_tables_raw(rest) for name, refs in items for r in refs}
    regs, stack, out, start = {}, [], [], None
    strings = {}
    code = list(yk.disasm(code))
    targets = {struct.unpack_from("<I", a, at)[0] for _, op, a in code for at in
               ({0x11: [0], 0x12: [1], 0x13: [0]}.get(op) or ([6 + 8 * i for i in range(a[1])] if op == 0x15 else []))}
    for pc, op, a in code:
        if start is None or pc in targets:
            start = pc
        if op == 0x10:
            strings[pc] = scr.decode_str(a[2:-1])
        elif op == 0x22:
            regs[a[0]] = [("s", struct.unpack_from("<I", a, 1)[0] - 3)], False
        elif op == 0x21:
            regs[a[0]] = [], False
        elif op in (0x70, 0x71):
            regs[a[2]] = [("v", names.get(pc, "?"))], False
        elif op == 0x73:  # a string of the script's own (KYUUYO: sums of money, SCHOOL: the class)
            regs[a[1]] = [("v", scr.LOCALS[a[0]] if a[0] < len(scr.LOCALS) else "?")], False
        elif op == 0x78:
            dst, src = a[0] & 0x7F, a[1] & 0x7F
            regs[dst] = regs.get(dst, ([], 0))[0] + regs.get(src, ([("v", "?")], 0))[0], True
        elif op == 0x28:
            stack.append((*regs.get(a[0], ([("v", "?")], False)), start))
            start = None
        elif op == 0x29:
            stack.append((struct.unpack_from("<I", a)[0], pc))
            start = None
        elif op == 0x80:
            func = names.get(pc, "?")
            if func in CALLS and stack and len(stack[-1]) == 2 and len(stack) > stack[-1][0]:
                argc, end = stack[-1]
                args = stack[-1 - argc:-1]
                speaker = ""
                if func == "message":
                    speaker = "".join(strings[p[1]] if p[0] == "s" else f"[{p[1]}]" for p in args[0][0])
                    args = args[1:]
                    if args and args[0][0] and args[0][0][0][0] == "s" and strings[args[0][0][0][1]].startswith("%v:"):
                        args = args[1:]
                if args:
                    out.append(Call(func, args[0][2], end, [x[0] for x in args], [x[1] for x in args], speaker, False))
            elif func == "selyesno" and out:
                out[-1] = out[-1]._replace(yesno=True)
            stack, start = [], None
        elif op in (0x2A, 0x79, 0x11, 0x12, 0x13, 0x14, 0x15, 0x8F):
            stack, start = [], None
        else:
            start = None  # not part of an argument: a replaced call must not swallow it
    return out


def units(stem, script, entries):
    """[(unit without English, where)]: where = (Call, option index or None), or the address of a lone string."""
    by_pc = {int(e["addr"], 16): e for e in entries}
    text = lambda pieces: "".join(by_pc[p[1]]["jp"] if p[0] == "s" else f"[{p[1]}]" for p in pieces)  # noqa: E731
    shown = lambda pieces: any(p[0] == "s" and by_pc[p[1]]["status"] == "" for p in pieces)  # noqa: E731
    first = lambda pieces: next(p[1] for p in pieces if p[0] == "s")  # noqa: E731
    out, done = [], set()
    for c in walk(script):
        for p in (p for arg in c.args for p in arg if p[0] == "s"):
            done.add(p[1])
        if not any(shown(arg) for arg in c.args):
            continue
        if c.func == "select":
            for i, arg in enumerate(c.args):
                if shown(arg):
                    out.append((unit(stem, first(arg), "select", "", text(arg)), (c, i)))
            continue
        lines = [text(arg).strip("　") for arg in c.args]
        lines = [x for x in lines if x not in ("", CLEAR)]
        joined = "".join(lines) if c.func == "message" else " / ".join(lines)
        box = "yesno" if c.yesno else "dialogue" if c.func == "message" else c.func
        at = first([p for arg in c.args if shown(arg) for p in arg])
        out.append((unit(stem, at, box, c.speaker.strip("　"), joined), (c, None)))
    for pc, e in by_pc.items():
        if e["status"] == "" and pc not in done:
            out.append((unit(stem, pc, e["box"], "", e["jp"]), pc))
    return sorted(out, key=lambda u: u[0]["id"])


def unit(stem, pc, box, speaker, jp):
    return {"id": f"{stem}:{pc:04x}", "box": box, "speaker": speaker, "jp": jp}


def key(u):
    return u["box"], u["speaker"], u["jp"]


def scripts():
    """(stem, decompressed script, its strings) for every script that is translated."""
    for name, _, blob in yk.read_arch(ARC.read_bytes()):
        stem = name[:-4]
        if not scr.left_out(stem):
            yield stem, yk.unlz(blob), json.loads((SOURCES / f"{stem}.json").read_text(encoding="utf-8"))["entries"]


def load():
    """Every stored unit."""
    for path in sorted(PAGES.glob("*.json")):
        yield from json.loads(path.read_text(encoding="utf-8"))["entries"]


def english():
    """{key: English} of every translated unit."""
    return {key(u): u["en"] for u in load() if u["en"]}


def rows(text, limit):
    """text as the box shows it: [n] and the wrap at spaces; variables at their widest."""
    out = []
    for line in text.split("[n]"):
        cur = ""
        for word in line.split(" "):
            if cur and width(f"{cur} {word}") > limit:
                out.append(cur)
                cur = word
            else:
                cur = f"{cur} {word}" if cur else word
        out.append(cur)
    return out


def width(line):
    values = 0
    for var, px in VARS.items():
        values += px * line.count(f"[{var}]")
        line = line.replace(f"[{var}]", "")
    return values + font.width(line)


def fit(text, limit):
    """English for a text window: a wait after every third row, line breaks only where the author or limit needs one."""
    lines = rows(text, limit)
    if len(lines) <= ROWS and limit >= 260:
        return text
    screens = [lines[i:i + ROWS] for i in range(0, len(lines), ROWS)]
    return "%m".join("[n]".join(s) for s in screens)


def pieces(text):
    """English -> [bytes | variable name, ..]"""
    parts = re.split(r"\[(%s)\]" % "|".join(VARS), text)
    return [part if i % 2 else scr.encode_str(part) for i, part in enumerate(parts) if part]


def splices(stem, script, entries, en, limits):
    """({string address: bytes}, {start: (end, args)}) for scr.rebuild_scrp, from the translated units."""
    strings, calls = {}, {}
    by_pc = {int(e["addr"], 16): e["jp"] for e in entries}
    is_clear = lambda arg: [by_pc.get(p[1]) for p in arg] == [CLEAR]  # noqa: E731
    for u, where in units(stem, script, entries):
        text = en.get(key(u))
        if not text:
            continue
        if isinstance(where, int):
            strings[where] = scr.encode_str(text)
            continue
        c, option = where
        _, args = calls.setdefault(c.start, (c.end, [None] * len(c.args)))
        if option is not None:
            args[option] = pieces(text)
        else:
            # a joined argument stays one (the script frees it), and only a joined one can hold a variable
            # monologue0 has no wait of its own: a full box makes one, so keep full what the Japanese filled
            if u["box"] == "monologue0" and u["jp"].count(" / ") == ROWS - 1:
                text += "[n]" * (ROWS - len(rows(text, limits[u["box"]])))
            body, at = pieces(fit(text, limits[u["box"]])), c.temp.index(True) if any(c.temp) else 0
            # a clear in the middle goes: the whole text now stands in one place
            args[:] = [body if i == at else None if is_clear(arg) and i == len(c.args) - 1 else []
                       for i, arg in enumerate(c.args)]
    # None: the clear at the end, or a select option without English yet: as it was
    for c in walk(script):
        if c.start in calls:
            end, args = calls[c.start]
            calls[c.start] = end, [
                (temp, [scr.encode_str(by_pc[p[1]]) if p[0] == "s" else p[1] for p in arg] if new is None else new)
                for new, arg, temp in zip(args, c.args, c.temp)]
    return strings, calls


def main():
    old = {key(u): u for u in load()}
    seen, files = set(), {}
    for stem, script, entries in scripts():
        for u, _ in units(stem, script, entries):
            if key(u) in seen:
                continue
            seen.add(key(u))
            files.setdefault(stem, []).append({**u, "en": old.get(key(u), {}).get("en", "")})
    lost = [u["id"] for k, u in old.items() if u["en"] and k not in seen]
    assert not lost, f"translated units no longer in the scripts: {lost[:10]}"
    PAGES.mkdir(parents=True, exist_ok=True)
    for path in PAGES.glob("*.json"):
        if path.stem not in files:
            path.unlink()
    for stem, entries in files.items():
        (PAGES / f"{stem}.json").write_text(json.dumps({"entries": entries}, ensure_ascii=False, indent=1) + "\n",
                                            encoding="utf-8", newline="\n")
    print(f"{sum(map(len, files.values()))} units in {len(files)} files")


if __name__ == "__main__":
    sys.exit(main())
