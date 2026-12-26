"""VWF font, EXE patch and width gate."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import font  # noqa: E402
import widths  # noqa: E402

EXE = ROOT / "work/disc/files/SLPS_014.60"
BASE = 0x8000F800
# The dead glyph drawing code, the unused Greek/Cyrillic/box glyphs and the patched instructions around the hooks
CODE = [(0x80014338, 0x80014B08), (0x8005F9F8, 0x80060684)]
HOOKS = [0x80016214, 0x80016224, 0x80016370, 0x80016380, 0x80016498, 0x800164A8, 0x80015D54,0x8001A5EC, 0x8001A9DC, 0x8001AA14, 0x800209BC, 0x80020CFC, 0x80020D10, 0x80020FC4, 0x800222A0,
         0x800222E0, 0x800222EC, 0x800242E8, 0x80024BF0, 0x80024C0C, 0x80024C14, 0x80024C34, 0x80025BA0, 0x80025BC4,
         0x80025BD0, 0x80025BF4,
         0x80032EA4, 0x80032EE8, 0x80032F24, 0x80033944, 0x800339BC, 0x800343D0, 0x8005ACCC,
         0x8005ACE8, 0x800888A8, 0x800888AC]


def test_font_has_every_printable_ascii_character():
    assert set(font.GLYPHS) == {chr(c) for c in range(0x20, 0x7F)}
    data = font.binary()
    assert len(data) == font.COUNT * (font.ROWS + 1)
    for i in range(font.COUNT):  # ink never reaches into the next letter's cell
        rows, advance = data[i * font.ROWS:(i + 1) * font.ROWS], data[font.COUNT * font.ROWS + i]
        assert 1 <= advance <= 8 and not any(r & (0xFF >> advance) for r in rows), chr(font.FIRST + i)


def test_width_counts_what_the_engine_draws():
    assert font.width("Ａ１ｚ") == font.width("A1z")
    assert font.width("面、") == 2 * font.CELL
    for px in widths.boxes().values():
        if px:
            assert font.width(build.ruler(px)) == px


def test_width_gate_reports_a_wide_line_and_an_unknown_group():
    def entry(box, en):
        return {"id": "X:0", "box": box, "en": en}
    limits = {"dialogue": 260}
    assert not widths.problems([entry("dialogue", "M" * 32 + "[n]" + "%c3;" + "M" * 32)], limits)
    assert len(widths.problems([entry("dialogue", "M" * 33)], limits)) == 1
    assert len(widths.problems([entry("nowhere", "M")], limits)) == 1


@pytest.mark.skipif(not EXE.exists() or not any((ROOT / "tools/armips").glob("armips*")), reason="no dump or armips")
def test_exe_changes_only_the_hooks_and_the_free_ranges(tmp_path):
    old, new = EXE.read_bytes(), build.build_exe(tmp_path / "out.exe").read_bytes()
    assert len(old) == len(new)
    allowed = CODE + [(h, h + 16) for h in HOOKS]
    stray = [hex(i + BASE) for i, (a, b) in enumerate(zip(old, new))
             if a != b and not any(lo <= i + BASE < hi for lo, hi in allowed)]
    assert not stray
