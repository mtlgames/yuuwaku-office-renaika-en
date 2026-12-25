"""Redraw the text in full-screen pictures from gfx/<group>.tsv: erase the Japanese, set the English.

    python -X utf8 tools/gfx.py GROUP [NAME ..]     -> gfx/out/<group>/NAME.png (gitignored; the build draws them itself)
    python -X utf8 tools/gfx.py --selftest

A row is `image<TAB>op<TAB>x,y,w,h<TAB>options<TAB>text`; `-` for an empty column; rows run top to bottom; `#` = comment.
image = archive/name (TIMBG/SUCCESS). Options are `key=value` pairs separated by spaces. Ops:

  erase  paint out the masked pixels of the box.
         mask=all | light:T | dark:T (brightness 0-255) | color:RRGGBB:DIST | sat:T | pale:T:S (light, and
         max - min channel at most S)      default all
         also=...  a second mask, added;  grow=N  widen the mask by N px (default 1)
         poly=X,Y;X,Y;..  a filled outline instead of box and mask;  but=X,Y;..  never inside that outline (`/` = next outline)
         by=inpaint (default) | fill:RRGGBB | copy:DX,DY (the pixels at that offset) | from:NAME (same place, other image)
            | tint:NAME (same place, other image with the same pattern in another colour)
            | band:Y,H (the same column in rows Y to Y+H-1, repeated: vertical wood grain)
            | green:NAME,.. (the first of those pictures that shows bare green background there; the rest inpainted)
            | median:N (N x N median, N odd: smooths leftover outlines) | unblend:RRGGBB:A[:N] (take away a layer of that colour laid over the picture with opacity A; N = then inpaint N px along the mask's border, needs but=) | rows (each row blends its left and right neighbours: plain or gradient paper)
  text   set the text in the box. font=NAME (fonts/NAME.ttf)  size=PX  wght=N (variable fonts)
         fill=RRGGBB[-RRGGBB..] (vertical gradient)  edge=RRGGBB:W  edge2=RRGGBB:W (outside edge)
         shadow=RRGGBB:DX,DY[:BLUR]  align=l|c|r  valign=t|m|b  lead=PX (line pitch)  xscale=F  track=PX  rot=DEG
         (counter-clockwise, round the box centre)  alpha=0-1  over=X,Y,W,H:A (another opacity inside that rectangle)  ss=N (supersampling, default 4; 1 = crisp small text)
         `|` in the text breaks the line. Fails if the unrotated text is larger than the box.
  keep   give the masked pixels of the box their original colours back (a figure standing in front of the text); same
         masks as erase, or poly=X,Y;X,Y;.. (a filled outline)
  like   start from the finished picture named in the text, and put back what differs between the two originals
         (a card with and without the hero on it); with a box, only the differences inside it;
         pair=A:B takes the figure from two other pictures instead
"""
import sys
from collections import namedtuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import tim
from check_rom import ROOT

GFX = ROOT / "gfx"
Row = namedtuple("Row", "image op box opts text")


def spec(group):
    rows = []
    for n, line in enumerate((GFX / f"{group}.tsv").read_text(encoding="utf-8").splitlines(), 1):
        if line and not line.startswith("#"):
            cells = line.split("\t")
            assert len(cells) == 5, f"{group}.tsv:{n}: {len(cells)} columns, not 5"
            image, op, box, opts, text = cells
            rows.append(Row(image, op, None if box == "-" else tuple(map(int, box.split(","))),
                            {} if opts == "-" else dict(o.split("=", 1) for o in opts.split()), text))
    return rows


def colour(s):
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def mask_of(area, rule):
    kind, *args = rule.split(":")
    light = area.astype(float) @ (0.299, 0.587, 0.114)
    if kind == "all":
        return np.ones(light.shape, bool)
    if kind == "light":
        return light >= float(args[0])
    if kind == "dark":
        return light <= float(args[0])
    if kind == "color":
        return np.sqrt(((area - colour(args[0])) ** 2).sum(-1)) <= float(args[1])
    if kind == "sat":
        return area.max(-1).astype(int) - area.min(-1) >= float(args[0])
    if kind == "pale":
        return (light >= float(args[0])) & (area.max(-1).astype(int) - area.min(-1) <= float(args[1]))
    raise ValueError(rule)


def masked(img, row, grow):
    """Full-size mask of a row's box."""
    full = np.zeros(img.shape[:2], bool)
    if "poly" in row.opts:
        return outline(img, row.opts["poly"])
    x, y, w, h = row.box
    area = img[y:y + h, x:x + w]
    m = mask_of(area, row.opts.get("mask", "all"))
    if "also" in row.opts:
        m |= mask_of(area, row.opts["also"])
    if grow:
        m = cv2.dilate(m.astype(np.uint8), np.ones((2 * grow + 1,) * 2, np.uint8)).astype(bool)
    full[y:y + h, x:x + w] = m
    if "but" in row.opts:
        full &= ~outline(img, row.opts["but"])
    return full


def outline(img, shapes):
    canvas = Image.new("1", (img.shape[1], img.shape[0]))
    for shape in shapes.split("/"):
        ImageDraw.Draw(canvas).polygon([tuple(map(int, p.split(","))) for p in shape.split(";")], fill=1)
    return np.array(canvas)


def erase(img, row, original):
    m = masked(img, row, int(row.opts.get("grow", 1)))
    how, _, arg = row.opts.get("by", "inpaint").partition(":")
    if how == "inpaint":
        return cv2.inpaint(img, m.astype(np.uint8), 3, cv2.INPAINT_TELEA)
    img = img.copy()
    if how == "fill":
        img[m] = colour(arg)
    elif how == "copy":
        dx, dy = map(int, arg.split(","))
        ys, xs = np.nonzero(m)
        img[ys, xs] = img[ys + dy, xs + dx]
    elif how == "from":
        img[m] = original(row.image.split("/")[0] + "/" + arg)[m]
    elif how == "tint":  # colours looked up on the outer 10 px, which must be bare pattern in both
        other = original(row.image.split("/")[0] + "/" + arg).astype(int)
        rim = np.ones(m.shape, bool)
        rim[10:-10, 10:-10] = False
        seen, here = np.unique(other[rim], axis=0), original(row.image)[rim].astype(float)
        means = np.array([here[(other[rim] == c).all(-1)].mean(0) for c in seen])
        img[m] = means[((other[m][:, None] - seen) ** 2).sum(-1).argmin(1)].round()
    elif how == "band":
        y0, h = map(int, arg.split(","))
        ys, xs = np.nonzero(m)
        img[ys, xs] = img[y0 + (ys - y0) % h, xs]
    elif how == "green":
        for name in arg.split(","):
            other = original(row.image.split("/")[0] + "/" + name).astype(int)
            good = (other[..., 1] > other[..., 2] + 60) & (other[..., 1] >= other[..., 0] - 8)
            good = m & (cv2.erode(good.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)  # not the letters' soft edges
            img[good] = other[good]
            m &= ~good
        img = cv2.inpaint(img, m.astype(np.uint8), 3, cv2.INPAINT_TELEA)
    elif how == "median":
        img[m] = cv2.medianBlur(img, int(arg))[m]
    elif how == "unblend":
        c, a, *rim = arg.split(":")
        if rim:  # the letters' soft edges have another opacity: inpaint them
            m = cv2.medianBlur(m.astype(np.uint8), 3)
            wide, slim = (f(m, np.ones((3, 3), np.uint8), iterations=int(rim[0])) for f in (cv2.dilate, cv2.erode))
            m, edge = m > 0, (wide > slim) & ~outline(img, row.opts["but"])
        img[m] = ((img[m] - float(a) * colour(c)) / (1 - float(a))).round().clip(0, 255)
        if rim:
            img = cv2.inpaint(img, edge.astype(np.uint8), 2, cv2.INPAINT_TELEA)
    elif how == "rows":
        for y in np.flatnonzero(m.any(1)):
            good = np.flatnonzero(~m[y])
            bad = np.flatnonzero(m[y])
            for c in range(3):
                img[y, bad, c] = np.interp(bad, good, img[y, good, c].astype(float))
    else:
        raise ValueError(how)
    return img


def font(opts, scale):
    f = ImageFont.truetype(str(ROOT / f"fonts/{opts['font']}.ttf"), round(float(opts["size"]) * scale))
    if "wght" in opts:
        axes = f.get_variation_axes()
        f.set_variation_by_axes([float(opts["wght"]) if b"eight" in a["name"] else a["default"] for a in axes])
    return f


def paint(img, layer, value, alpha=1.0):
    """value (colour, or one per pixel) over img where layer (0..1) covers it."""
    a = (layer * alpha)[..., None]
    return img * (1 - a) + value * a


def letters(row, scale):
    """The text as a coverage array at `scale`, without its margins."""
    o = row.opts
    f, lead = font(o, scale), float(o.get("lead", float(o["size"]) * 1.15)) * scale
    track, ascent = float(o.get("track", 0)) * scale, f.getmetrics()[0]
    lines = row.text.split("|")
    wide = [sum(f.getlength(c) + track for c in s) - track if track else f.getlength(s) for s in lines]
    pad = round(8 * scale)
    canvas = Image.new("L", (round(max(wide)) + 2 * pad, round(lead * len(lines)) + 2 * pad))
    draw = ImageDraw.Draw(canvas)
    if scale == 1:
        draw.fontmode = "1" if o.get("aa") == "0" else "L"
    for i, (s, w) in enumerate(zip(lines, wide)):
        x = pad + {"l": 0, "c": (max(wide) - w) / 2, "r": max(wide) - w}[o.get("align", "c")]
        if scale == 1:
            x = round(x)
        y = pad + round(lead * i) + ascent
        for c in s if track else [s]:
            draw.text((x, y), c, font=f, fill=255, anchor="ls")
            x += f.getlength(c) + track
    if "xscale" in o:
        canvas = canvas.resize((round(canvas.width * float(o["xscale"])), canvas.height), Image.LANCZOS)
    a = np.asarray(canvas)
    ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
    return a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]


def text(img, row):
    o, scale = row.opts, int(row.opts.get("ss", 4))
    x, y, w, h = row.box
    ink = letters(row, scale)
    edges = [o[k].split(":") for k in ("edge", "edge2") if k in o]
    margin = sum(float(e[1]) for e in edges)
    need = ink.shape[1] / scale + 2 * margin, ink.shape[0] / scale + 2 * margin
    assert need[0] <= w + .5 and need[1] <= h + .5, f"{row.image}: {row.text!r} needs {need[0]:.0f}x{need[1]:.0f}, box {w}x{h}"
    H, W = img.shape[0] * scale, img.shape[1] * scale
    left = {"l": x + margin, "c": x + (w - need[0]) / 2 + margin, "r": x + w - need[0] + margin}[o.get("align", "c")]
    top = {"t": y + margin, "m": y + (h - need[1]) / 2 + margin, "b": y + h - need[1] + margin}[o.get("valign", "m")]
    left, top = round(left * scale) if scale > 1 else round(left), round(top * scale) if scale > 1 else round(top)
    full = np.zeros((H, W), np.uint8)
    full[top:top + ink.shape[0], left:left + ink.shape[1]] = ink
    ramp = np.clip((np.arange(H) - top) / max(ink.shape[0] - 1, 1), 0, 1)
    turn = None
    if "rot" in o:
        turn = cv2.getRotationMatrix2D(((x + w / 2) * scale, (y + h / 2) * scale), float(o["rot"]), 1)
        full = cv2.warpAffine(full, turn, (W, H), flags=cv2.INTER_LINEAR)
    ramp = np.repeat(ramp[:, None], W, 1).astype(np.float32)
    if turn is not None:
        ramp = cv2.warpAffine(ramp, turn, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def down(a):
        return a if scale == 1 else cv2.resize(a.astype(np.float32), (W // scale, H // scale), interpolation=cv2.INTER_AREA)

    def cover(a):
        return down(a.astype(np.float32) / 255)

    shapes, grown = [], 0.0
    for c, width in edges:
        grown += float(width)
        r = max(1, round(grown * scale))
        disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)
        shapes.append((colour(c), cover(cv2.dilate(full, disc))))
    out, alpha = img.astype(float), np.full(img.shape[:2], float(o.get("alpha", 1)))
    if "over" in o:
        area, a = o["over"].split(":")
        ox, oy, ow, oh = map(int, area.split(","))
        alpha[oy:oy + oh, ox:ox + ow] = float(a)
    if "shadow" in o:
        c, offset, *blur = o["shadow"].split(":")
        dx, dy = map(float, offset.split(","))
        s = cv2.warpAffine((shapes[-1][1] if shapes else cover(full)).astype(np.float32), np.float32([[1, 0, dx], [0, 1, dy]]),
                           (img.shape[1], img.shape[0]))
        out = paint(out, cv2.GaussianBlur(s, (0, 0), float(blur[0])) if blur else s, colour(c), alpha)
    for c, shape in reversed(shapes):
        out = paint(out, shape, c, alpha)
    stops = np.array([colour(c) for c in o["fill"].split("-")], float)
    r, at = down(ramp), np.linspace(0, 1, len(stops))
    out = paint(out, cover(full), np.stack([np.interp(r, at, stops[:, c]) for c in range(3)], -1), alpha)
    return out.round().clip(0, 255).astype(np.uint8)


class Pictures:
    """The finished pictures of the given rows, drawn on demand."""

    def __init__(self, rows):
        self.rows, self.done, self.source = rows, {}, {}

    def original(self, image):
        if image not in self.source:
            self.source[image] = tim.get(tim.entry(*image.split("/")))
        return self.source[image]

    def draw(self, image):
        if image in self.done:
            return self.done[image]
        first = img = self.original(image)
        for row in (r for r in self.rows if r.image == image):
            if row.op == "erase":
                img = erase(img, row, self.original)
            elif row.op == "text":
                img = text(img, row)
            elif row.op == "keep":
                m = masked(first, row, int(row.opts.get("grow", 0)))
                img = np.where(m[..., None], first, img)
            elif row.op == "like":
                other = image.split("/")[0] + "/" + row.text
                figure, bare = first, self.original(other)
                if "pair" in row.opts:
                    figure, bare = (self.original(image.split("/")[0] + "/" + n) for n in row.opts["pair"].split(":"))
                differs = (figure != bare).any(-1)
                if row.box:
                    x, y, w, h = row.box
                    inside = np.zeros_like(differs)
                    inside[y:y + h, x:x + w] = True
                    differs &= inside
                img = np.where(differs[..., None], figure, self.draw(other))
            else:
                raise ValueError(row.op)
        self.done[image] = img
        return img


def groups():
    return sorted(p.stem for p in GFX.glob("*.tsv") if p.stem != "icons")  # icons.tsv belongs to icons.py


def selftest():
    blank = np.full((60, 120, 3), 200, np.uint8)
    row = Row("X/Y", "text", (10, 10, 100, 40), {"font": "Fredoka", "size": "20", "wght": "600", "fill": "FF0000-0000FF",
                                                 "edge": "FFFFFF:2", "rot": "10"}, "Hello")
    out = text(blank, row)
    assert out.shape == blank.shape and (out != blank).any() and (out[:3] == blank[:3]).all()
    assert (erase(out, Row("X/Y", "erase", (0, 0, 120, 60), {"by": "fill:C8C8C8"}, "-"), None) == blank).all()
    try:
        text(blank, row._replace(box=(0, 0, 20, 10)))
    except AssertionError:
        pass
    else:
        raise AssertionError("text wider than its box went through")
    for group in groups():
        assert spec(group), group
    print("gfx ok")


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    group, names = argv[0], argv[1:]
    pictures = Pictures(spec(group))
    out = GFX / "out" / group
    out.mkdir(parents=True, exist_ok=True)
    for image in dict.fromkeys(r.image for r in pictures.rows):
        name = image.split("/")[1]
        if not names or name in names:
            drawn = pictures.draw(image)
            Image.fromarray(tim.rgb(tim.u16(drawn))).save(out / f"{name}.png")
            print(name, int((drawn != pictures.original(image)).any(-1).sum()), "pixels changed")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
