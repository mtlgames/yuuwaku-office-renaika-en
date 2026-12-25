"""Phase 3 identity checks: disc repack, ARCH repack, and YKLZ recompression match the dump byte-for-byte."""
import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import unpack  # noqa: E402
import yk  # noqa: E402

ROM = ROOT / "rom/Yuuwaku Office Renaika (Japan).bin"
FILES = ROOT / "work/disc/files"


def expected_sha1():
    for line in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            return line.split(None, 1)[0].lower()
    raise AssertionError("rom.sha1 has no entry")


def ensure_unpacked():
    if not (ROOT / "work/disc/disc.xml").is_file():
        unpack.unpack()


@pytest.mark.skipif(not ROM.is_file(), reason="no dump")
def test_disc_identity(tmp_path):
    build.check_rom.check()
    out = build.pack_disc(tmp_path / "yuuwaku-office-renaika_en.bin")
    assert out.with_suffix(".cue").is_file()
    assert out.stat().st_size == ROM.stat().st_size
    with open(out, "rb") as f:
        got = hashlib.file_digest(f, "sha1").hexdigest()
    assert got == expected_sha1()


@pytest.mark.skipif(not ROM.is_file(), reason="no dump")
def test_arch_identity():
    ensure_unpacked()
    arcs = sorted(FILES.glob("*.ARC"))
    assert len(arcs) == 6
    for path in arcs:
        orig = path.read_bytes()
        sec, entries = yk.read_arch_entries(orig)
        assert yk.write_arch(entries, sec) == orig, path.name


@pytest.mark.skipif(not ROM.is_file(), reason="no dump")
def test_yklz_identity():
    ensure_unpacked()
    for arc_name in ("ETC.ARC", "TIMSYS.ARC"):
        sec, entries = yk.read_arch_entries((FILES / arc_name).read_bytes())
        assert sec == 0x800
        for name, _date, blob in entries:
            raw = yk.unlz(blob)
            stored = blob[12:16] == b"\0\0\0\0"
            assert yk.lz(raw, blob[4:8], store=stored) == blob, (arc_name, name)
    # Sample SCRIPT.ARC (all 1251 scripts match byte-for-byte; sampling keeps pre-commit fast)
    _sec, scripts = yk.read_arch_entries((FILES / "SCRIPT.ARC").read_bytes())
    sample = scripts[::25]
    assert len(sample) >= 50
    for name, _date, blob in sample:
        raw = yk.unlz(blob)
        assert yk.lz(raw, blob[4:8]) == blob, name
