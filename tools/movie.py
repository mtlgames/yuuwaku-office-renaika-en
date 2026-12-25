"""The opening movie (ZMOVIE/YUOP.STR) with the eight Japanese name cards set in English.

    python -X utf8 tools/movie.py            -> work/movie/YUOP.STR, a check sheet work/movie/cards.png
    python -X utf8 tools/movie.py fetch      jPSXdec into tools/jpsxdec/ (needs Java 8 or newer)

jPSXdec re-encodes only the blocks that change, in the original frame's own sectors, so size, sound and timing stay. The
title logo in the last seconds stays Japanese (docs/decisions.md D5). The result is kept until this file, gfx.py or the
font changes.
"""
import hashlib
import io
import shutil
import subprocess
import sys
import urllib.request
import zipfile

import cv2
import numpy as np
from PIL import Image

import gfx
from check_rom import ROOT

JAR = ROOT / "tools/jpsxdec/jpsxdec_v2.0/jpsxdec.jar"
URL = "https://github.com/m35/jpsxdec/releases/download/v2.0/jpsxdec_v2.0.zip"
SHA1 = "004f50efef9a61db633c97c6b9ec0b2968f5a9b4"
SOURCE = ROOT / "work/disc/files/ZMOVIE/YUOP.STR"
WORK = ROOT / "work/movie"
FONT = ROOT / "fonts/Anton.ttf"
LEFT, RIGHT = (16, 184, 196, 42), (100, 184, 212, 42)  # x, y, w, h that holds the name
# first and last frame, box, name
CARDS = [(127, 160, LEFT, "Megumi Yahagi"), (198, 231, LEFT, "Kasumi Kirishima"), (318, 351, RIGHT, "Kyoko Akizuki"),
         (396, 429, RIGHT, "Nao Agano"), (509, 542, RIGHT, "Mana Kanzaki"), (611, 644, RIGHT, "Shizuka Yamashita"),
         (694, 727, LEFT, "Amane Himekawa"), (812, 846, LEFT, "Kaori Hosho")]
BAR = 206  # the black bar starts above this row


def jpsxdec(*args):
    r = subprocess.run(["java", "-jar", str(JAR), *map(str, args)], cwd=WORK, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]
    return r.stdout


def fetch():
    data = urllib.request.urlopen(URL).read()
    assert hashlib.sha1(data).hexdigest() == SHA1, "not the jPSXdec release this was written with"
    zipfile.ZipFile(io.BytesIO(data)).extractall(JAR.parents[1])


def frames(first, last):
    jpsxdec("-x", "movie.idx", "-i", 0, "-dir", "frames", "-vf", "png", "-noaud", "-start", first, "-end", last)
    return [np.asarray(Image.open(WORK / f"frames/YUOP.STR[0][{i:04d}].png").convert("RGB")) for i in range(first, last + 1)]


def redraw(shots, box, name):
    """[frame or None (no name on it)] with the English name."""
    x, y, w, h = box
    stack = np.stack(shots)[:, y:y + h, x:x + w].astype(int)
    middle = np.median(stack[4:-4], 0)
    bar = middle[BAR + 4 - y:]
    lit = bar[bar.max(-1) > 120]
    ink = np.median(lit, 0)
    still = np.abs(stack[4:-4] - middle).mean((0, 3)) < 14
    core = (np.abs(middle - ink).max(-1) < 60) & still
    core = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
    mask = np.zeros(shots[0].shape[:2], np.uint8)
    mask[y:y + h, x:x + w] = cv2.dilate(core.astype(np.uint8), np.ones((9, 9), np.uint8))
    low = mask.copy()
    low[:BAR] = 0
    row = gfx.Row("movie/card", "text", box, {"font": "Anton", "size": "26","edge": "0A0A0A:2.5",
                                              "fill": "%02X%02X%02X" % tuple(int(v) for v in ink)}, name)
    out = []
    for shot, part in zip(shots, stack):
        if np.abs(part[core] - ink).mean() > 45:
            out.append(None)
            continue
        img = cv2.inpaint(shot, mask, 3, cv2.INPAINT_TELEA)
        img[low > 0] = np.median(shot[BAR + 6:BAR + 26].reshape(-1, 3), 0)
        out.append(gfx.text(img, row))
    return out


def movie():
    """Path of the finished movie; builds it if anything it depends on is newer."""
    key = hashlib.sha1(b"".join(p.read_bytes() for p in (ROOT / "tools/movie.py", ROOT / "tools/gfx.py", FONT))).hexdigest()
    out = WORK / "YUOP.STR"
    if out.is_file() and (WORK / "key").is_file() and (WORK / "key").read_text() == key:
        return out
    assert JAR.is_file(), "python -X utf8 tools/movie.py fetch"
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "key").unlink(missing_ok=True)
    shutil.copyfile(SOURCE, out)
    jpsxdec("-f", "YUOP.STR", "-x", "movie.idx")
    xml, sheet = ['<?xml version="1.0"?>', '<str-replace version="0.3">'], []
    (WORK / "new").mkdir(exist_ok=True)
    for first, last, box, name in CARDS:
        done = redraw(shots := frames(first, last), box, name)
        for i, (old, img) in enumerate(zip(shots, done), first):
            if img is not None:
                Image.fromarray(img).save(WORK / f"new/{i:04d}.png")
                xml.append(f'<partial-replace frame="{i}" tolerance="4" rect="{",".join(map(str, box))}">new/{i:04d}.png</partial-replace>')
        kept = [i for i, img in enumerate(done) if img is None]
        print(f"{name}: {len(done) - len(kept)} frames, none on {[first + i for i in kept]}")
        sheet.append(np.concatenate([img if img is not None else old for old, img in
                                     [(shots[k], done[k]) for k in (0, 1, 12, 24, -3, -1)]], 1))
    (WORK / "cards.xml").write_text("\n".join([*xml, "</str-replace>"]), encoding="utf-8")
    Image.fromarray(np.concatenate(sheet)[::2, ::2]).save(WORK / "cards.png")
    jpsxdec("-x", "movie.idx", "-i", 0, "-replaceframes", "cards.xml")
    assert out.stat().st_size == SOURCE.stat().st_size
    (WORK / "key").write_text(key)
    return out


if __name__ == "__main__":
    fetch() if sys.argv[1:] == ["fetch"] else print(movie())
