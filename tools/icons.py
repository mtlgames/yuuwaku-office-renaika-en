"""UI icon sheets (TIMSYS ICON0n._PX, 256x256, 4 bit) with their rectangles (PARTSTBL._CS) and palettes (FD_0n._CL).

    python -X utf8 tools/icons.py                 -> work/gfx/src/ICON0n.png: every icon in its first palette, on grey
    python -X utf8 tools/icons.py list 30-160     number, sheet, x, y, w, h, palettes, Japanese name
    python -X utf8 tools/icons.py draw            -> gfx/out/icons/ICON0n.png: the English sheets; fails on text too wide

gfx/icons.tsv: `number<TAB>size<TAB>style<TAB>text`. size: `-` = the icon's own rectangle, `fit` = as large as
the text, on free ground of sheet 2 or 6 (the game reads size and place from PARTSTBL and centres labels itself); `fit:N` =
the same with N clear columns on the right, which moves the letters N/2 px left on the screen. style:
`-` = the 11-row message font in bold, `thin` = not bold, `NAME:PX[:WGHT]` = fonts/NAME.ttf. `|` breaks the line. Ink takes colours 1-10 from top
to bottom and the outline 15, as in every Japanese label, so all palettes work.
"""
import sys
from collections import namedtuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import font
import tim
from check_rom import ROOT

SPEC = ROOT / "gfx/icons.tsv"

Icon = namedtuple("Icon", "n name sheet x y w h pals")
GREY = (96, 96, 96)
NEW = {27: "0x06,0x03"}  # empty rows of PARTSTBL put to use: palettes. 27 = "/" between month and day (asm/vwf.asm)


def table():
    """{number: Icon} from PARTSTBL._CS."""
    out = {}
    for line in tim.entry("TIMSYS", "PARTSTBL").decode("cp932").split("\r\n")[1:]:
        c = [x.strip() for x in line.split(",")]
        if len(c) > 7 and c[0] and c[2]:
            out[int(c[0])] = Icon(int(c[0]), c[1], *map(int, c[2:7]), [int(p, 16) for p in c[7:] if p])
    return out


def palettes():
    """48 palettes of 16 u16 colours."""
    return np.concatenate([np.frombuffer(tim.entry("TIMSYS", f"FD_0{i}"), "<u2", 256, 20).reshape(16, 16) for i in range(3)])


def sheet(n):
    """256x256 colour indices."""
    raw = np.frombuffer(tim.entry("TIMSYS", f"ICON0{n}"), np.uint8, 0x8000, 20).reshape(256, 128)
    return np.stack([raw & 15, raw >> 4], -1).reshape(256, 256)


def packed(data, px):
    """The ._PX file `data` with these colour indices."""
    return data[:20] + (px[:, ::2] | px[:, 1::2] << 4).astype(np.uint8).tobytes()


def picture(px, pal):
    img = tim.rgb(pal)[px]
    img[pal[px] == 0] = GREY
    return img


def pixels(text, bold):
    """One line in the message font -> bool array, 11 rows, no outline."""
    cols = sum(font.GLYPHS[c][0] + bold for c in text) + 8
    out, x = np.zeros((font.ROWS, cols), bool), 0
    for c in text:
        advance, rows = font.GLYPHS[c]
        for y, bits in enumerate(rows):
            for b in range(8):
                if bits >> (7 - b) & 1:
                    out[y, x + b:x + b + 1 + bold] = True
        x += advance + bold
    return out[:, :np.flatnonzero(out.any(0))[-1] + 1]


def typeset(line, style):
    name, px, *wght = style.split(":")
    f = ImageFont.truetype(str(ROOT / f"fonts/{name}.ttf"), int(px))
    if wght:
        f.set_variation_by_axes([float(wght[0]) if b"eight" in a["name"] else a["default"] for a in f.get_variation_axes()])
    canvas = Image.new("L", (round(f.getlength(line)) + 8, int(px) * 2))
    ImageDraw.Draw(canvas).text((4, 0), line, font=f, fill=255)
    a = np.asarray(canvas) > 110
    xs = np.flatnonzero(a.any(0))
    top = f.getmetrics()[0] - round(int(px) * .75)
    return a[max(top, 0):max(top, 0) + int(px), xs[0]:xs[-1] + 1]


def label(text, style, w, h):
    """w x h colour indices of a label, centred."""
    lines = [typeset(s, style) if ":" in style else pixels(s, style != "thin") for s in text.split("|")]
    wide = max(a.shape[1] for a in lines)
    lead = min(max(a.shape[0] for a in lines), (h - 2) // len(lines)) if len(lines) > 1 else lines[0].shape[0]
    block = np.zeros((lead * (len(lines) - 1) + lines[-1].shape[0], wide), bool)
    shade = np.zeros(block.shape, np.uint8)
    for i, a in enumerate(lines):
        x = (wide - a.shape[1]) // 2
        part = np.s_[i * lead:i * lead + a.shape[0], x:x + a.shape[1]]
        block[part] |= a
        rows = np.flatnonzero(a.any(1))
        ramp = 1 + (np.arange(a.shape[0]) - rows[0]).clip(0, None) * 9 // max(rows[-1] - rows[0], 1)
        shade[part] = np.where(a, ramp[:, None].clip(1, 10), shade[part])
    ys = np.flatnonzero(block.any(1))
    block, shade = block[ys[0]:ys[-1] + 1], shade[ys[0]:ys[-1] + 1]
    assert wide + 2 <= w and block.shape[0] + 2 <= h, f"{text!r} needs {wide + 2}x{block.shape[0] + 2}, has {w}x{h}"
    ink = np.zeros((h, w), np.uint8)
    y, x = (h - block.shape[0]) // 2, (w - wide) // 2
    ink[y:y + block.shape[0], x:x + wide] = shade
    edge = cv2.dilate((ink > 0).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return np.where(ink > 0, ink, np.where(edge, 15, 0)).astype(np.uint8)


def english():
    """({sheet: indices}, PARTSTBL bytes) with the labels of gfx/icons.tsv."""
    icons, sheets = table() | {n: Icon(n, "new", 0, 0, 0, 0, 0, []) for n in NEW}, {}
    lines = tim.entry("TIMSYS", "PARTSTBL").decode("cp932").split("\r\n")
    rows = [r.split("\t") for r in SPEC.read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    free = {2: np.zeros((256, 256), np.uint8), 6: np.zeros((256, 256), np.uint8)}
    free[6][160:] = 1
    for number, size, _, _ in rows:  # the old rectangles of moved labels are free, unless they overlap another icon
        i = icons[int(number)]
        if size[:3] == "fit":
            sheets.setdefault(i.sheet, sheet(i.sheet).copy())[i.y:i.y + i.h, i.x:i.x + i.w] = 0
            if i.sheet == 2:
                free[2][i.y:i.y + i.h, i.x:i.x + i.w] = 1
    moved = {int(r[0]) for r in rows if r[1][:3] == "fit"}
    for i in icons.values():
        if i.sheet == 2 and i.n not in moved:
            free[2][i.y:i.y + i.h, i.x:i.x + i.w] = 0
    for number, size, style, text in sorted(rows, key=lambda r: (r[1][:3] != "fit", -r[3].count("|"), -len(r[3]))):
        i = icons[int(number)]
        if int(number) in NEW:
            at = next(k for k, s in enumerate(lines) if s.split(",")[0] == number)
            lines[at] = f"{number},new,0,0,0,0,0,{NEW[int(number)]},,"
        right = int(size[4:] or 0)
        if size[:3] == "fit":
            wide = max((pixels(s, style != "thin") if ":" not in style else typeset(s, style)).shape[1] for s in text.split("|"))
            w, h = wide + 2 + wide % 2 + right, 24 if "|" in text else 14
            spots = ((n, cv2.erode(np.pad(f, ((0, 1), (0, 1))), np.ones((h, w), np.uint8), anchor=(0, 0),
                                   borderType=cv2.BORDER_CONSTANT, borderValue=0)) for n, f in free.items())
            spot = next(((n, *np.argwhere(ok)[0]) for n, ok in spots if ok.any()), None)
            assert spot, f"no room for icon {number}"
            n, y, x = map(int, spot)
            free[n][y:y + h, x:x + w] = 0
            i = i._replace(sheet=n, x=x, y=y, w=w, h=h)
            at = next(k for k, s in enumerate(lines) if s.split(",")[0] == number)
            cells = lines[at].split(",")
            cells[2:7] = map(str, (i.sheet, i.x, i.y, i.w, i.h))
            lines[at] = ",".join(cells)
        px = sheets.setdefault(i.sheet, sheet(i.sheet).copy())
        px[i.y:i.y + i.h, i.x:i.x + i.w] = 0
        px[i.y:i.y + i.h, i.x:i.x + i.w - right] = label(text, style, i.w - right, i.h)
    return sheets, "\r\n".join(lines).encode("cp932")


def main(argv):
    icons, pals = table(), palettes()
    if argv == ["draw"]:
        out = ROOT / "gfx/out/icons"
        out.mkdir(parents=True, exist_ok=True)
        for n, px in english()[0].items():
            img = np.full((256, 256, 3), GREY, np.uint8)
            img[px > 0] = tim.rgb(pals[0])[px[px > 0]]
            Image.fromarray(img).resize((768, 768), Image.NEAREST).save(out / f"ICON0{n}.png")
        return
    if argv and argv[0] == "list":
        lo, hi = map(int, argv[1].split("-"))
        for i in icons.values():
            if lo <= i.n <= hi:
                print(i.n, i.sheet, i.x, i.y, i.w, i.h, i.pals, i.name)
        return
    for n in range(7):
        px, out = sheet(n), np.full((256, 256, 3), GREY, np.uint8)
        for i in icons.values():
            if i.sheet == n and i.pals:
                box = np.s_[i.y:i.y + i.h, i.x:i.x + i.w]
                out[box] = picture(px[box], pals[i.pals[0]])
        Image.fromarray(out).resize((768, 768), Image.NEAREST).save(tim.SRC / f"ICON0{n}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
