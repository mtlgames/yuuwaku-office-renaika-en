"""Extraction coverage and byte-exact roundtrip tests for SCRIPT.ARC and YUUWAKU.INI."""
import json
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import scr  # noqa: E402
import unpack  # noqa: E402
import yk  # noqa: E402

ROM = ROOT / "rom" / "Yuuwaku Office Renaika (Japan).bin"
SCRIPT_ARC = ROOT / "work/disc/files/SCRIPT.ARC"
INI_FILE = ROOT / "work/disc/files/YUUWAKU.INI"
SCR_DIR = ROOT / "script/scr"
INI_JSON = ROOT / "script/ini.json"


def test_codec_roundtrip():
    cases = [
        b"",
        b"\x0c",
        b"\x0a",
        b"Hello, world!",
        b"[test] [00] [cls] [n]",
        "　今日は、奈緒ちゃんと約束してた日\nだよ。".encode("cp932"),
        "　専門学校卒･一人暮らし".encode("cp932"),
        b"\x81\x40\x80\xff\xfe\x5b\x5d",  # includes invalid/unmappable bytes and '['
        b"%v:V14778",
        "……！！！".encode("cp932"),
    ]
    for raw in cases:
        dec = scr.decode_str(raw)
        assert scr.encode_str(dec) == raw, (raw, dec)


@pytest.mark.skipif(not ROM.exists(), reason="no dump")
def test_script_extraction_covers_all_op10_and_roundtrips():
    if not SCRIPT_ARC.exists():
        unpack.unpack()
    arc = yk.read_arch(SCRIPT_ARC.read_bytes())
    json_files = sorted(SCR_DIR.glob("*.json"))
    assert len(json_files) == len(arc) == 1251

    total_strings = 0
    for name, _off, packed in arc:
        stem = name[:-4] if name.endswith("._SP") else name
        doc = json.loads((SCR_DIR / f"{stem}.json").read_text(encoding="utf-8"))
        assert doc["file"] == name

        orig_scr = yk.unlz(packed)
        code, _rest = yk.sections(orig_scr)
        orig_op10 = [(pc, a[2:-1]) for pc, op, a in yk.disasm(code) if op == 0x10]
        assert len(doc["entries"]) == len(orig_op10), name

        repl = {}
        for ent, (pc, raw) in zip(doc["entries"], orig_op10):
            assert int(ent["addr"], 16) == pc, (name, ent["id"], pc)
            enc = scr.encode_str(ent["jp"])
            assert enc == raw, (name, ent["id"], ent["jp"], raw, enc)
            if ent["status"] == "data":
                assert not scr.JP_RE.search(ent["jp"].strip("\u3000－")), (name, ent["id"], ent["jp"])
            repl[pc] = enc
            total_strings += 1

        rebuilt = scr.rebuild_scrp(orig_scr, repl)
        assert rebuilt == orig_scr, name

    assert total_strings == 85286


@pytest.mark.skipif(not ROM.exists(), reason="no dump")
def test_scrp_relocation_rewrites_all_pointers():
    if not SCRIPT_ARC.exists():
        unpack.unpack()
    arc = dict((n, d) for n, _, d in yk.read_arch(SCRIPT_ARC.read_bytes()))
    orig_scr = yk.unlz(arc["HO_OP_1._SP"])
    code, _rest = yk.sections(orig_scr)
    repl = {}
    for pc, op, a in yk.disasm(code):
        if op == 0x10:
            body = a[2:-1]
            if scr.JP_RE.search(scr.decode_str(body)):
                # Deliberately grow some strings and shrink others.
                repl[pc] = (body + b"ABCDE") if (pc % 2 == 0) else b"X"
    rebuilt = scr.rebuild_scrp(orig_scr, repl)
    assert rebuilt != orig_scr
    rc, rr = yk.sections(rebuilt)
    ins = list(yk.disasm(rc))
    starts = {pc: op for pc, op, _a in ins}
    for _pc, op, a in ins:
        if op == 0x22:
            assert starts.get(struct.unpack_from("<I", a, 1)[0] - 3) == 0x10
        elif op in (0x11, 0x13, 0x12):
            assert struct.unpack_from("<I", a, len(a) - 4)[0] in starts
        elif op == 0x15:
            for i in range(a[1]):
                assert struct.unpack_from("<I", a, 2 + 8 * i + 4)[0] in starts
    operand = {"NVAR": 0x70, "SVAR": 0x71, "FUNC": 0x80}
    for tag, _sym, refs in yk.tables(rr):
        assert all(starts.get(r - 1) == operand[tag] for r in refs), tag


@pytest.mark.skipif(not ROM.exists(), reason="no dump")
def test_ini_extraction_roundtrips():
    if not INI_FILE.exists():
        unpack.unpack()
    doc = json.loads(INI_JSON.read_text(encoding="utf-8"))
    assert doc["file"] == "YUUWAKU.INI"
    assert len(doc["entries"]) == 1
    ent = doc["entries"][0]
    raw = INI_FILE.read_bytes()
    line = next(ln for ln in raw.splitlines(keepends=True) if ln.startswith(b"CardName"))
    val = line.partition(b"=")[2].lstrip(b" ").rstrip(b"\r\n")
    assert scr.encode_str(ent["jp"]) == val
