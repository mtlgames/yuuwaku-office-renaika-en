"""VWF font: fonts/vwf.txt -> the 1bpp rows + advances asm/vwf.asm includes, and pixel widths for the lint."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROWS = 11
FIRST, COUNT = 0x20, 96
CELL = 14  # advance of a full-width character in the message box (12 in lists and ovals)


def load(path=ROOT / "fonts/vwf.txt"):
    """{char: (advance, [row bitmask, bit 7 = left])}."""
    out = {}
    for block in re.split(r"^== ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
        head, *rows = block.splitlines()
        name, *adv = head.split()
        rows = [r for r in rows if r]
        assert len(rows) <= ROWS and all(re.fullmatch(r"[.#]{1,8}", r) for r in rows), head
        bits = [int(r.ljust(8, ".").replace("#", "1").replace(".", "0"), 2) for r in rows] + [0] * (ROWS - len(rows))
        ink = max((r.rfind("#") + 1 for r in rows), default=0)
        out[" " if name == "\\s" else name] = (int(adv[0]) if adv else ink + 1, bits)
    return out


GLYPHS = load()


def binary():
    """COUNT * ROWS bitmap bytes, then COUNT advances (0x7F has no glyph: empty, 4 px)."""
    glyphs = [GLYPHS.get(chr(c), (4, [0] * ROWS)) for c in range(FIRST, FIRST + COUNT)]
    return b"".join(bytes(b) for _, b in glyphs) + bytes(a for a, _ in glyphs)


def width(text, cell=CELL):
    """Pixels the engine advances for text; full-width digits and letters draw as ASCII, other SJIS as one cell."""
    total = 0
    for ch in text:
        if "０" <= ch <= "９" or "Ａ" <= ch <= "Ｚ" or "ａ" <= ch <= "ｚ":
            ch = chr(ord(ch) - 0xFEE0)
        total += GLYPHS[ch][0] if ch in GLYPHS else cell
    return total
