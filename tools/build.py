"""build.py: the English disc -> build/yuuwaku-office-renaika_en.bin + .cue. Refuses any dump not listed in rom.sha1.

    python -X utf8 tools/build.py
    python -X utf8 tools/build.py --marker           every untranslated string becomes "<id> The quick brown fox..."
    python -X utf8 tools/build.py --marker --stress  ... and every dialogue line fills the box (buffer test)
    python -X utf8 tools/build.py --rulers           every string exactly as wide as docs/boxes.tsv says its box is
    python -X utf8 tools/build.py --set ID=TEXT      override single units (script/pages), or strings with --marker
Test builds go to build/marker.bin unless --out says otherwise.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import check_rom
import font
import gfx
import icons
import movie
import pages
import scr
import tim
import unpack
import widths
import yk

ROOT = check_rom.ROOT
OUT = ROOT / "build/yuuwaku-office-renaika_en.bin"
DISC_XML = ROOT / "work/disc/disc.xml"
FILES = ROOT / "work/disc/files"
WORK = ROOT / "work/build"
CACHE = ROOT / "work/lzcache"
FOX = "The quick brown fox jumps over the lazy dog while five wizards box."
# Marker width per string: what the Japanese takes, but never more than the field holds
NARROW = {"speaker": 60, "sceneopen": 72, "svar:nickname": 40, "svar:name": 40, "svar:surename": 40}


def find_mkpsxiso():
    return next(p for p in (ROOT / "tools/mkpsxiso").rglob("mkpsxiso*") if p.is_file() and p.suffix in ("", ".exe"))


def pack_disc(out_bin, patched=None):
    """mkpsxiso over work/disc/, with {file name: path} taking the place of the dump's files."""
    if not DISC_XML.is_file():
        unpack.unpack()
    xml = DISC_XML.read_text(encoding="utf-8")
    for name, path in (patched or {}).items():
        tag = f'<file name="{name}" '
        assert xml.count(tag) == 1, name
        xml = xml.replace(tag, f'{tag}source="{path.resolve().as_posix()}" ')
    out_bin = Path(out_bin)
    use = DISC_XML
    if patched:
        use = DISC_XML.with_name(f"{out_bin.stem}.xml")
        use.write_text(xml, encoding="utf-8")
    out_bin.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(find_mkpsxiso()), "-y", "-o", str(out_bin), "-c", str(out_bin.with_suffix(".cue")), str(use)],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    return out_bin


def build_exe(out):
    fontbin = out.with_name("font.bin")
    fontbin.write_bytes(font.binary())
    original = shutil.copyfile(FILES / "SLPS_014.60", out.with_name("original.exe"))  # armips locks the file it opens
    names = {"EXE_IN": original, "EXE_OUT": out, "FONT_BIN": fontbin}
    args = [x for k, v in names.items() for x in ("-strequ", k, v.as_posix())]
    exe = next((ROOT / "tools/armips").glob("armips*"))
    r = subprocess.run([str(exe), str(ROOT / "asm/vwf.asm"), "-erroronwarning", *args], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return out


def marker(entry, stress=False):
    """Marker text for one string: its offset (and script, where there is room), then filler."""
    box, jp = entry["box"], entry["jp"]
    script, off = entry["id"].split(":")
    budget = NARROW.get(box, font.width(jp, 12))
    if stress and box in ("dialogue", "monologue", "monologue0"):
        budget = 266
    text = f"{script} {off} {FOX}" if budget > 100 else f"{off} {FOX}"
    while font.width(text) > budget and len(text) > len(off):
        text = text[:-1]
    return text.rstrip()


def ruler(px):
    """Text exactly px (even) wide that ends in '|': shows in full only where the box holds px."""
    wide, rest = divmod(px - font.width("|"), font.width("M"))
    text = "M" * wide + "." * (rest // font.width(".")) + "|"
    assert font.width(text) == px, px
    return text


def english(entry, mark, stress, rulers, overrides):
    if entry["id"] in overrides:
        return overrides[entry["id"]]
    if entry["status"]:
        return ""
    if rulers and entry["box"] in rulers:
        return ruler(rulers[entry["box"]])
    return marker(entry, stress) if mark else ""


def packed(raw, original):
    """raw compressed like the packed file `original`, cached by content."""
    path = CACHE / hashlib.sha1(raw).hexdigest()
    if not path.is_file():
        tmp = path.with_suffix(f".{hashlib.sha1(original).hexdigest()[:8]}")
        tmp.write_bytes(yk.lz(raw, original[4:8]))
        tmp.replace(path)
    return path.read_bytes()


def letter_page(table):
    """INPNAME._TB with the first page as letters, 7 rows of 17 (asm inp_letter stores them as ASCII; the other pages
    can't be reached any more, scr.PATCHES)."""
    lines = table.decode("cp932").split("\r\n")
    rows = ["ABCDEFGHIJKLM  .,", "NOPQRSTUVWXYZ  -’", "", "abcdefghijklm  !?", "nopqrstuvwxyz  &", "", "0123456789"]
    assert lines[0] == "0" and lines[8] == ""
    lines[1:8] = ["".join("　" if c == " " else c if c > "~" else chr(ord(c) + 0xFEE0) for c in r.ljust(17)) for r in rows]
    return "\r\n".join(lines).encode("cp932")


def draw_group(group):
    """{(archive, name): packed picture} of one gfx/<group>.tsv, or of the icon sheets."""
    out = {}
    if group == "icons":
        sheets, table = icons.english()
        new = {f"ICON0{n}": icons.packed(tim.entry("TIMSYS", f"ICON0{n}"), px) for n, px in sheets.items()} | {"PARTSTBL": table}
        for name, raw in new.items():
            out["TIMSYS", name] = packed(raw, tim.stored("TIMSYS", name))
        out["ETC", "INPNAME"] = packed(letter_page(tim.entry("ETC", "INPNAME")), tim.stored("ETC", "INPNAME"))
        return out
    rows = gfx.spec(group)
    pictures = gfx.Pictures(rows)
    for image in dict.fromkeys(r.image for r in rows):
        arc, name = image.split("/")
        out[arc, name] = packed(tim.put(tim.entry(arc, name), pictures.draw(image)), tim.stored(arc, name))
    return out


def build_graphics(work):
    """{archive file: path} with every redrawn picture."""
    CACHE.mkdir(parents=True, exist_ok=True)
    new = {}
    with ProcessPoolExecutor() as pool:
        for done in pool.map(draw_group, [*gfx.groups(), "icons"]):
            new |= done
    out = {}
    for arc in sorted({a for a, _ in new}):
        sec, entries = yk.read_arch_entries((FILES / f"{arc}.ARC").read_bytes())
        entries = [(n, d, new.pop((arc, n.split(".")[0]), b)) for n, d, b in entries]
        out[f"{arc}.ARC"] = work / f"{arc}.ARC"
        out[f"{arc}.ARC"].write_bytes(yk.write_arch(entries, sec))
    assert not new, f"no such pictures: {list(new)}"
    return out


def pack_script(job):
    """(packed original, stem, its strings, {offset: bytes} or {unit key: English}, box limits) -> packed script with
    the new strings, cached by content. With limits, the second form: whole boxes (tools/pages.py)."""
    blob, stem, entries, text, limits = job
    raw = scr.patched(stem, yk.unlz(blob))
    strings, calls = pages.splices(stem, raw, entries, text, limits) if limits else (text, {})
    if not strings and not calls and stem not in scr.PATCHES:
        return blob
    return packed(scr.rebuild_scrp(raw, strings, calls), blob)


def build_scripts(out, mark=False, stress=False, rulers=None, overrides=None):
    CACHE.mkdir(parents=True, exist_ok=True)
    overrides = dict(overrides or {})
    sec, entries = yk.read_arch_entries((FILES / "SCRIPT.ARC").read_bytes())
    limits, units = None, {}
    if not mark and not rulers:  # the translation: units, not strings
        limits = widths.boxes()
        units = pages.english() | {pages.key(u): overrides.pop(u["id"]) for u in pages.load() if u["id"] in overrides}
    jobs = {}
    for i, (name, _date, blob) in enumerate(entries):
        stem = name[:-4]
        doc = json.loads((ROOT / f"script/scr/{stem}.json").read_text(encoding="utf-8"))["entries"]
        if limits:
            if not scr.left_out(stem):
                jobs[i] = (blob, stem, doc, units, limits)
            continue
        repl = {int(e["addr"], 16): scr.encode_str(t) for e in doc if (t := english(e, mark, stress, rulers, overrides))}
        for e in doc:
            overrides.pop(e["id"], None)
        if repl:
            jobs[i] = (blob, stem, doc, repl, None)
    assert not overrides, f"unknown ids: {list(overrides)}"
    with ProcessPoolExecutor() as pool:
        done = dict(zip(jobs, pool.map(pack_script, jobs.values(), chunksize=8)))
    out.write_bytes(yk.write_arch([(n, d, done.get(i, b)) for i, (n, d, b) in enumerate(entries)], sec))
    return out


def build_ini(out):
    """YUUWAKU.INI with the English memory card title: full width, the console's own screen draws it."""
    (entry,) = json.loads((ROOT / "script/ini.json").read_text(encoding="utf-8"))["entries"]
    data = (FILES / "YUUWAKU.INI").read_bytes()
    if entry["en"]:
        wide = "".join("　" if c == " " else chr(ord(c) + 0xFEE0) for c in entry["en"])
        # the game appends "　（９９）" in a 64-byte stack buffer: 2 * (26 + 5) + NUL
        assert len(wide) <= 26, "a memory card title holds 26 characters before the save number"
        old = scr.encode_str(entry["jp"])
        assert data.count(old) == 1
        data = data.replace(old, scr.encode_str(wide))
    out.write_bytes(data)
    return out


def build(out_bin=OUT, **kw):
    check_rom.check()
    if not DISC_XML.is_file():
        unpack.unpack()
    work = WORK / Path(out_bin).stem  # one folder per output, so test builds can run side by side
    work.mkdir(parents=True, exist_ok=True)
    return pack_disc(out_bin, {
        "SLPS_014.60": build_exe(work / "SLPS_014.60"),
        "SCRIPT.ARC": build_scripts(work / "SCRIPT.ARC", **kw),
        "YUUWAKU.INI": build_ini(work / "YUUWAKU.INI"),
        "YUOP.STR": movie.movie(),
    } | build_graphics(work))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", action="store_true")
    ap.add_argument("--stress", action="store_true")
    ap.add_argument("--set", action="append", default=[], metavar="ID=TEXT")
    ap.add_argument("--rulers", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    overrides = dict(s.split("=", 1) for s in a.set)
    test = a.marker or a.stress or a.rulers or overrides
    out = Path(a.out).resolve() if a.out else OUT.with_name("marker.bin") if test else OUT
    out = build(out, mark=a.marker, stress=a.stress, rulers=widths.boxes() if a.rulers else None, overrides=overrides)
    with open(out, "rb") as f:
        print(f"built {out} sha1 {hashlib.file_digest(f, 'sha1').hexdigest()}")


if __name__ == "__main__":
    main()
