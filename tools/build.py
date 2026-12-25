"""build.py: unpack (if needed) and repack work/disc/ with mkpsxiso -> build/yuuwaku-office-renaika_en.bin + .cue.

Refuses any dump not listed in rom.sha1.
"""
import subprocess
from pathlib import Path

import check_rom
import unpack

ROOT = check_rom.ROOT
OUT = ROOT / "build/yuuwaku-office-renaika_en.bin"
DISC_XML = ROOT / "work/disc/disc.xml"


def find_mkpsxiso():
    return next(p for p in (ROOT / "tools/mkpsxiso").rglob("mkpsxiso*") if p.is_file() and p.suffix in ("", ".exe"))


def build(out_bin=OUT):
    check_rom.check()
    if not DISC_XML.is_file():
        unpack.unpack()
    out_bin = Path(out_bin)
    out_bin.parent.mkdir(parents=True, exist_ok=True)
    out_cue = out_bin.with_suffix(".cue")
    subprocess.run(
        [str(find_mkpsxiso()), "-y", "-o", str(out_bin), "-c", str(out_cue), str(DISC_XML)],
        cwd=ROOT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return out_bin


def main():
    out = build(OUT)
    print(f"built {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
