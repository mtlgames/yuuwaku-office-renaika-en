"""PS1 TIM images: read as RGB, write changed pixels back.

    python -X utf8 tools/tim.py ARC NAME [NAME ..]      e.g. TIMBG SUCCESS -> work/gfx/src/TIMBG/SUCCESS.png + its format
    python -X utf8 tools/tim.py --selftest

An entry can hold several TIMs one after another: NAME.png, NAME.1.png, ... `put` changes only the pixels that differ,
so everything not redrawn stays bit for bit (palette, semi-transparency bits).
"""
import functools
import struct
import sys
from collections import namedtuple

import numpy as np
from PIL import Image

import yk
from check_rom import ROOT

SRC = ROOT / "work/gfx/src"
FILES = ROOT / "work/disc/files"
BITS = {0: 4, 1: 8, 2: 16}
# start = file offset of the pixels; clut = [[u16]] rows or None
Tim = namedtuple("Tim", "bits w h start words cluts clut_at")


def parse(data):
    """[Tim] of every image in data."""
    out, p = [], 0
    while data[p:p + 4] == b"\x10\0\0\0":
        flags = struct.unpack_from("<I", data, p + 4)[0]
        p += 8
        cluts, at = None, None
        if flags & 8:
            n, _, _, w, h = struct.unpack_from("<IHHHH", data, p)
            cluts, at = [list(struct.unpack_from(f"<{w}H", data, p + 12 + 2 * w * i)) for i in range(h)], p + 12
            p += n
        n, _, _, words, h = struct.unpack_from("<IHHHH", data, p)
        bits = BITS[flags & 7]
        out.append(Tim(bits, words * 16 // bits, h, p + 12, words, cluts, at))
        p += n
    return out


def rgb(values):
    """u16 array -> (.., 3) uint8, 5 bits a channel spread over 8."""
    v = np.asarray(values, dtype=np.uint16)
    c = np.stack([(v >> s & 31).astype(np.uint8) for s in (0, 5, 10)], -1)
    return (c << 3 | c >> 2).astype(np.uint8)


def u16(img):
    c = ((np.asarray(img, dtype=np.uint32) * 31 + 127) // 255).astype(np.uint16)
    return c[..., 0] | c[..., 1] << 5 | c[..., 2] << 10


def indices(data, t):
    raw = np.frombuffer(data, dtype=np.uint8, count=t.words * 2 * t.h, offset=t.start).reshape(t.h, -1)
    if t.bits == 16:
        return raw.reshape(t.h, -1, 2).astype(np.uint16) @ np.array([1, 256], dtype=np.uint16)
    return raw if t.bits == 8 else np.stack([raw & 15, raw >> 4], -1).reshape(t.h, -1)


def get(data, n=0, row=0):
    """Image n as an RGB array, with palette row `row`."""
    t = parse(data)[n]
    px = indices(data, t)
    return rgb(px) if t.bits == 16 else rgb(np.array(t.cluts[row], dtype=np.uint16))[px]


def put(data, img, n=0, row=0):
    """data with image n redrawn as img (RGB array): changed pixels only, nearest palette colour."""
    t = parse(data)[n]
    img = np.asarray(img, dtype=np.uint8)
    old = get(data, n, row)
    assert img.shape == old.shape, (img.shape, old.shape)
    changed = (img != old).any(-1)
    px = indices(data, t).copy()
    if t.bits == 16:
        new = u16(img)[changed] | px[changed] & 0x8000
        px[changed] = np.where(new == 0, 0x8000, new)  # 0 is transparent; the game's own black is 0x8000
        raw = px.astype("<u2").tobytes()
    else:
        pal = rgb(np.array(t.cluts[row], dtype=np.uint16)).astype(int)
        usable = np.array([v != 0 for v in t.cluts[row]])  # colour 0 is transparent, keep off it
        want, inverse = np.unique(img[changed], axis=0, return_inverse=True)
        dist = ((want[:, None].astype(int) - pal[None]) ** 2 @ np.array([3, 6, 1])).astype(float)
        dist[:, ~usable] = np.inf
        px[changed] = dist.argmin(1)[inverse.reshape(-1)]
        raw = (px if t.bits == 8 else px[:, ::2] | px[:, 1::2] << 4).astype(np.uint8).tobytes()
    out = bytearray(data)
    out[t.start:t.start + len(raw)] = raw
    return bytes(out)


@functools.cache
def archive(arc):
    return {full.split(".")[0]: blob for full, _, blob in yk.read_arch((FILES / f"{arc}.ARC").read_bytes())}


def stored(arc, name):
    """Archive entry as on the disc, packed; name without extension."""
    return archive(arc)[name]


def entry(arc, name):
    """Decompressed archive entry."""
    return yk.unlz(stored(arc, name))


def selftest():
    data = entry("TIMBG", "SUCCESS")
    img = get(data)
    assert put(data, img) == data
    img[10:20, 10:20] = img[100, 100]
    assert (get(put(data, img))[10:20, 10:20] == img[100, 100]).all()
    print("tim ok")


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    arc, names = argv[0], argv[1:]
    (SRC / arc).mkdir(parents=True, exist_ok=True)
    for name in names:
        data = entry(arc, name)
        for i, t in enumerate(parse(data)):
            path = SRC / arc / (f"{name}.{i}.png" if i else f"{name}.png")
            Image.fromarray(get(data, i)).save(path)
            print(f"{path.name}\t{t.w}x{t.h}\t{t.bits} bit\t{len(t.cluts) if t.cluts else 0} palettes")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
