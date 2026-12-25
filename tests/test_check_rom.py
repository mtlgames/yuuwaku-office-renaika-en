"""The build must refuse a dump that isn't the one in rom.sha1."""
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import check_rom


def test_wrong_or_missing_dump_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(check_rom, "ROOT", tmp_path)
    listing = tmp_path / "rom.sha1"
    listing.write_text(f"# header\n{hashlib.sha1(b'good').hexdigest()}  a game (Japan).bin\n", encoding="utf-8")
    dump = tmp_path / "a game (Japan).bin"
    with pytest.raises(SystemExit, match="missing"):
        check_rom.check(listing)
    dump.write_bytes(b"bad")
    with pytest.raises(SystemExit, match="expected"):
        check_rom.check(listing)
    dump.write_bytes(b"good")
    check_rom.check(listing)
