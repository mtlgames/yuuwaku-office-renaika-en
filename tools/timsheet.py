"""Render the TIM images of an ARCH archive as labelled contact sheets (graphics-text survey).

    python -X utf8 tools/timsheet.py work/disc/files/TIMBG.ARC work/gfx/timbg [--cell 160 --cols 6 --rows 8]
"""
import argparse
import struct
from pathlib import Path

from PIL import Image, ImageDraw

import yk


def rgb(v):
    return ((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)


def tims(data):
    """Every TIM in data (a file may hold several back to back) -> list of RGB images, first CLUT row."""
    out, p = [], 0
    while data[p:p + 4] == b'\x10\0\0\0':
        flags = struct.unpack_from('<I', data, p + 4)[0]
        p += 8
        clut = None
        if flags & 8:
            n, _x, _y, w, _h = struct.unpack_from('<IHHHH', data, p)
            clut = [rgb(v) for v in struct.unpack_from('<%dH' % w, data, p + 12)]
            p += n
        n, _x, _y, w, h = struct.unpack_from('<IHHHH', data, p)
        px = data[p + 12:p + n]
        p += n
        bpp = (4, 8, 16, 24)[flags & 3]
        width = w * 16 // bpp
        if bpp == 4:
            clut = clut or [(i * 17,) * 3 for i in range(16)]
            cols = [clut[i] for b in px[:w * 2 * h] for i in (b & 15, b >> 4)]
        elif bpp == 8:
            clut = clut or [(i,) * 3 for i in range(256)]
            clut += [(255, 0, 255)] * (256 - len(clut))
            cols = [clut[b] for b in px[:w * 2 * h]]
        elif bpp == 16:
            cols = [rgb(v) for v in struct.unpack_from('<%dH' % (w * h), px)]
        else:
            cols = [tuple(px[y * w * 2 + x * 3:y * w * 2 + x * 3 + 3]) for y in range(h) for x in range(width)]
        im = Image.new('RGB', (width, h))
        im.putdata(cols)
        out.append(im)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arc')
    ap.add_argument('out')
    ap.add_argument('--cell', type=int, default=160)
    ap.add_argument('--cols', type=int, default=6)
    ap.add_argument('--rows', type=int, default=8)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    images = []
    for name, _off, d in yk.read_arch(Path(a.arc).read_bytes()):
        if d[:4] == b'YKLZ':
            d = yk.unlz(d)
        for i, im in enumerate(tims(d)):
            images.append((name.split('.')[0] + ('#%d' % i if i else ''), im))
    cw, ch, per = a.cell, a.cell * 3 // 4 + 12, a.cols * a.rows
    for s in range(0, len(images), per):
        sheet = Image.new('RGB', (cw * a.cols, ch * a.rows), (60, 0, 60))
        draw = ImageDraw.Draw(sheet)
        for k, (name, im) in enumerate(images[s:s + per]):
            x, y = k % a.cols * cw, k // a.cols * ch
            t = im.copy()
            t.thumbnail((cw, ch - 12))
            sheet.paste(t, (x, y + 12))
            draw.text((x + 2, y), '%s %dx%d' % (name, *im.size), fill=(255, 255, 0))
        sheet.save(out / ('sheet_%02d.png' % (s // per)))
    print(len(images), 'images,', (len(images) + per - 1) // per, 'sheets in', out)


if __name__ == '__main__':
    main()
