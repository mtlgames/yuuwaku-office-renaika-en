"""Picture viewer: every full-screen picture of gfx/*.tsv, loaded and drawn by the game from a cold boot.

    python -X utf8 tools/debug/pics.py                    the English disc -> work/qa/tour/pics/NAME.png
    python -X utf8 tools/debug/pics.py --jp               the original     -> work/qa/tour_jp/pics/NAME.png
    python -X utf8 tools/debug/pics.py NAME..             only these TIMBG pictures
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

from PIL import Image

import cover
import gfx
import scr
import yk

ROOT = cover.ROOT
N = {"loadbg": 0x8000C300, "fadein": 0x80015678, "fadeout": 0x800156AC, "waittime": 0x800156E0, "messclose": 0x80015FE0,
     "nameclose": 0x80016928, "dateclose": 0x80016CB8, "timeclose": 0x80016B14, "sceneclose": 0x80016A7C,
     "ministclose": 0x80016EA0, "delcha": 0x80016794}
JOBS = 3


def native(name):
    return b"\x80" + struct.pack("<I", N[name]) + b"\x2a\x00" + b"\x31\x0f" + struct.pack("<I", 4)


def call(name, value=0):
    return b"\x29" + struct.pack("<I", value) + b"\x29" + struct.pack("<I", 1) + native(name)


def code(at):
    """(bytes, offset of the name, offset of the gate jump's operand, offset of the loop)"""
    out = b"".join(call(n) for n in ("delcha", "nameclose", "messclose", "dateclose", "timeclose", "sceneclose", "ministclose"))
    loop = at + len(out)
    out += call("fadeout")
    name = at + len(out) + 3
    out += b"\x10" + struct.pack("<H", 14) + bytes(14)
    out += b"\x22\x00" + struct.pack("<I", name) + b"\x28\x00" + b"\x29" + struct.pack("<I", 1) + native("loadbg")
    out += call("fadein")
    gate = at + len(out)
    out += call("waittime", 1) + b"\x11"
    operand = at + len(out)
    return out + struct.pack("<I", gate), name, operand, loop, gate


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--jp", action="store_true")
    a = ap.parse_args()
    names = a.names or sorted({r.image.split("/")[1] for g in gfx.groups() for r in gfx.spec(g) if r.image.startswith("TIMBG/")})
    arc = ROOT / "work/disc/files/SCRIPT.ARC" if a.jp else cover.BUILT / "SCRIPT.ARC"
    script = next(yk.unlz(b) for n, _, b in yk.read_arch(arc.read_bytes()) if n[:-4] == "HO_OP_1")
    _, after, first, sig_at, sig = cover.loop(script)
    size = len(yk.sections(script)[0])
    blob, name_at, gate_at, loop, gate = code(after)
    assert after + len(blob) < size and scr
    disc = next((ROOT / "rom").glob("*.cue")) if a.jp else cover.DISC
    tour = ROOT / "work/qa" / ("tour_jp" if a.jp else "tour") / "pics"
    tour.mkdir(parents=True, exist_ok=True)
    parts = {f"{'jp_' if a.jp else ''}pics{k}": names[k::JOBS] for k in range(JOBS) if names[k::JOBS]}

    def run(part):
        out = ROOT / "work/qa/pics" / part
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        (out / "pics.lua").write_text(
            f"PICS = {{ {', '.join(f'{chr(34)}{n}{chr(34)}' for n in parts[part])} }}\nCODE = {cover.lua(blob)}\nAT = {after}\n"
            f"NAME_AT = {name_at}\nGATE_AT = {gate_at}\nGATE_SELF = {gate}\nLOOP_FROM = {loop}\nSIG = {cover.lua(sig)}\nSIG_AT = {sig_at}\nCALL = {first}\n", encoding="ascii")
        rc = cover.run_cmd([sys.executable, "-X", "utf8", str(ROOT / "tools/sk.py"), "emu.py", str(disc), "--out", str(out),
                            "--script", str(ROOT / "tools/debug/pics.lua"),
                            "--var", f"PICS_FILE='{(out / 'pics.lua').as_posix()}'",
                            "--var", f"DEBUG_DIR='{(ROOT / 'tools/debug').as_posix()}'",
                            "--frames", str(3000 + 600 * len(parts[part])), "--timeout", "600", "--stall", "120"], out / "run.log", 660)
        if rc == 0 and "DONE" not in (out / "log.txt").read_text(encoding="utf-8"):
            return 9
        for n in parts[part] if rc == 0 else []:
            with Image.open(out / f"{n}.png") as im:
                im.resize((im.width * 3, im.height * 3), 0).save(tour / f"{n}.png")
        return rc

    result = cover.run_pool(list(parts), run, workers=JOBS)
    print(len(names), "pictures", result)
    return any(r != "ok" for r in result.values())


if __name__ == "__main__":
    sys.exit(main())
