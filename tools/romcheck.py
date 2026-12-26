"""romcheck.py: the built disc writes nothing outside the files, archive entries and EXE ranges the patch owns.

    python -X utf8 tools/romcheck.py        after tools/build.py; unpacks the build into work/romcheck/
"""
import shutil
import subprocess
from pathlib import Path

import build
import gfx
import scr
import unpack
import yk

ROOT = build.ROOT
FILES = build.FILES
OUT = ROOT / "work/romcheck"
# (address, length): the two code regions asm/vwf.asm takes over, then its hook sites
EXE = [(0x80014338, 0x80014B08 - 0x80014338), (0x8005F9F8, 0x80060684 - 0x8005F9F8),
       (0x80015D54, 4), (0x80016214, 32), (0x80016370, 32), (0x80016498, 32), (0x8001A5EC, 4), (0x8001A9DC, 4),
       (0x8001AA14, 16), (0x800209BC, 4), (0x80020CFC, 4), (0x80020D10, 4), (0x80020FC4, 4), (0x800222A0, 4),
       (0x800222E0, 16), (0x800242E8, 4), (0x80024BF0, 4), (0x80024C0C, 12), (0x80024C14, 4), (0x80024C34, 12),
       (0x80025BA0, 4), (0x80025BC4, 16), (0x80025BD0, 4), (0x80025BF4, 12), (0x80032EA4, 4), (0x80032EE8, 4), (0x80032F24, 4), (0x80033944, 4),
       (0x800339BC, 4), (0x800343D0, 4), (0x8005ACCC, 2), (0x8005ACE8, 4), (0x800888A8, 8)]


def outside(old, new, ranges, base=0):
    """Offsets (+base) where new differs from old and no (start, length) range covers it."""
    assert len(old) == len(new), "size changed"
    ok = {i for start, length in ranges for i in range(start, start + length)}
    return [base + i for i, (a, b) in enumerate(zip(old, new)) if a != b and base + i not in ok]


def pictures():
    """{archive: entry names} the build may redraw."""
    names = {"TIMSYS": {f"ICON0{n}" for n in (0, 2, 3, 4, 6)} | {"PARTSTBL"}, "ETC": {"INPNAME"}}
    for group in gfx.groups():
        for row in gfx.spec(group):
            arc, name = row.image.split("/")
            names.setdefault(arc, set()).add(name)
    return names


def files(folder):
    return {p.relative_to(folder).as_posix(): p for p in folder.rglob("*") if p.is_file()}


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    dump = next((ROOT / "tools/mkpsxiso").rglob("dumpsxiso*"))
    subprocess.run([str(dump), "-x", "work/romcheck/files", "-s", "work/romcheck/disc.xml", str(build.OUT)],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    old, new = files(FILES), files(OUT / "files")
    assert old.keys() == new.keys(), f"file list changed: {old.keys() ^ new.keys()}"
    bad, redraw = [], pictures()
    changed = [n for n in old if old[n].read_bytes() != new[n].read_bytes()]
    for name in changed:
        a, b = old[name].read_bytes(), new[name].read_bytes()
        if name == "SLPS_014.60":
            bad += [f"{name}: {x:#x} outside the patched ranges" for x in outside(a, b, EXE, 0x8000F800)[:10]]
        elif name.endswith(".ARC"):
            (sec_a, ea), (sec_b, eb) = yk.read_arch_entries(a), yk.read_arch_entries(b)
            assert sec_a == sec_b and [e[:2] for e in ea] == [e[:2] for e in eb], f"{name}: entry list changed"
            for (entry, _, x), (_, _, y) in zip(ea, eb):
                stem = entry.split(".")[0]
                ok = not scr.left_out(stem) if name == "SCRIPT.ARC" else stem in redraw.get(name[:-4], ())
                if x != y and not ok:
                    bad.append(f"{name}: {entry} changed")
        elif name not in ("YUUWAKU.INI", "ZMOVIE/YUOP.STR"):
            bad.append(f"{name}: changed")
    print(f"{len(changed)} files changed ({', '.join(sorted(changed))}), {len(bad)} problems")
    print("\n".join(bad[:50]))
    return 1 if bad else 0


if __name__ == "__main__":
    assert outside(b"abcd", b"aXcY", [(11, 1)], 10) == [13]
    raise SystemExit(main())
