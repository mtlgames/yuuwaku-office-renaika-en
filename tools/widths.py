"""Width gate: every text group has a box in docs/boxes.tsv with a shot, and every English line fits it in pixels.

    python -X utf8 tools/widths.py          exit 0 = every group measured, every line fits
"""
import json
import re
import subprocess
import sys

import pages
from check_rom import ROOT

BOXES = ROOT / "docs/boxes.tsv"
TEXT = ROOT / "work/build/text.tsv"
CONTROL = re.compile(r"%(?:[cwp][0-9,]+;?|[\[\]vtlrm])")


def boxes():
    """{group: line_max in px}."""
    rows = [r.split("\t") for r in BOXES.read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    assert all(len(r) == 5 for r in rows), "boxes.tsv needs 5 columns"
    return {r[0]: int(r[2]) for r in rows}


def strings():
    """Every string that gets translated."""
    yield from pages.load()
    yield from json.loads((ROOT / "script/ini.json").read_text(encoding="utf-8"))["entries"]


def lines(text, limit=0):
    """Rows as the box shows them; text windows (with a limit) wrap at spaces."""
    text = CONTROL.sub("", text.replace("[cls]", ""))
    return pages.rows(text, limit) if limit else text.split("[n]")


def wraps(box, limits):
    return limits.get(box, 0) if box in pages.CALLS - {"select"} or box in ("dialogue", "yesno") else 0


def problems(entries, limits):
    """One message per English line that is too wide or holds a character the font lacks."""
    out = []
    for e in entries:
        for line in lines(e["en"], wraps(e["box"], limits)):
            if e["box"] == "card_name":
                continue  # drawn by the console's memory card screen, not by the game
            if (px := pages.width(line)) > limits.get(e["box"], 0):
                out.append(f'{e["id"]} {e["box"]}: {px} px, box holds {limits.get(e["box"], 0)}: {line}')
    return out


def main():
    entries = list(strings())
    TEXT.parent.mkdir(parents=True, exist_ok=True)
    limits = boxes()
    TEXT.write_text("".join("\t".join((e["id"], e["box"], e["jp"], "\\n".join(lines(e["en"], wraps(e["box"], limits)))))
                            + "\n" for e in entries), encoding="utf-8")
    bad = problems(entries, limits)
    print("\n".join(bad[:40]) or f"{len(entries)} strings: every English line fits its box")
    gate = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/sk.py"), "boxes.py",
                           str(TEXT), str(BOXES), "--root", str(ROOT)]).returncode
    return 1 if bad else gate


if __name__ == "__main__":
    sys.exit(main())
