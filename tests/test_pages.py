"""Whole-box English put into the scripts (tools/pages.py, scr.rebuild_scrp) comes out of them again."""
import re
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pages  # noqa: E402
import scr  # noqa: E402
import widths  # noqa: E402
import yk  # noqa: E402


def texts(script):
    """Every text call of a script as (function, speaker, [argument text with variables])."""
    strings = {pc: scr.decode_str(a[2:-1]) for pc, op, a in yk.disasm(yk.sections(script)[0]) if op == 0x10}
    return [(c.func, c.speaker, ["".join(strings[p[1]] if p[0] == "s" else f"[{p[1]}]" for p in arg) for arg in c.args])
            for c in pages.walk(script)]


@pytest.mark.skipif(not pages.ARC.exists(), reason="no dump")
def test_whole_boxes_go_in_and_come_out():
    limits, seen = widths.boxes(), set()
    for n, (stem, script, entries) in enumerate(pages.scripts()):
        if n % 9 and stem not in ("KYUUYO", "COMRUN1", "SEL_PROJ"):  # a sample; the build runs all of them
            continue
        en = {}
        for u, _ in pages.units(stem, script, entries):  # every variable twice, and one ahead of any text
            names = re.findall(r"\[[a-z_]{2,}\]", u["jp"])
            en[pages.key(u)] = " ".join([*names, "English", u["id"], *names])
        strings, calls = pages.splices(stem, script, entries, en, limits)
        new = scr.rebuild_scrp(script, strings, calls)
        before, after = texts(script), texts(new)
        assert [(f, len(a)) for f, _, a in before] == [(f, len(a)) for f, _, a in after], stem
        for (func, _, old), (_, _, got) in zip(before, after):
            if func != "select" and any(scr.JP_RE.search(a) and a.strip("　－") for a in old):
                body = [a for a in got if a not in ("", pages.CLEAR)]
                assert len(body) == 1 and "English" in body[0], (stem, old, got)
                used = [set(re.findall(r"\[[a-z_]{2,}\]", t)) - {pages.CLEAR} for t in ("".join(old), body[0])]
                assert used[0] == used[1], (stem, old, got)
                assert (old[-1] == pages.CLEAR) == (got[-1] == pages.CLEAR) and pages.CLEAR not in got[:-1], (stem, old)
                seen.add(func)
        code = yk.sections(new)[0]
        starts = {pc for pc, _, _ in yk.disasm(code)}
        for pc, op, a in yk.disasm(code):
            if op == 0x22:
                assert struct.unpack_from("<I", a, 1)[0] - 3 in starts, (stem, hex(pc))
            elif op in (0x11, 0x12, 0x13):
                assert struct.unpack_from("<I", a, op == 0x12)[0] in starts, (stem, hex(pc))
    assert seen >= {"message", "monologue"}


def test_rows_wrap_like_the_box_and_long_text_gets_a_wait():
    assert pages.rows("aa bb[n]cc", 260) == ["aa bb", "cc"]
    assert pages.width("[name]") == 60
    long = " ".join(["word"] * 60)
    assert pages.fit("short", 260) == "short"
    assert pages.fit(long, 260).count("%m") == (len(pages.rows(long, 260)) - 1) // 3
    assert all(pages.width(r) <= 204 for r in re.split(r"\[n\]|%m", pages.fit(long, 204)))
