"""Unpack the dump into work/disc/ (files + disc.xml) with this repo's dumpsxiso."""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = 'rom/Yuuwaku Office Renaika (Japan).bin'


def unpack():
    exe = next(p for p in (ROOT / 'tools/mkpsxiso').rglob('dumpsxiso*') if p.is_file())
    out = ROOT / 'work/disc'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    # relative paths: -x is written verbatim into disc.xml
    subprocess.run([str(exe), '-x', 'work/disc/files', '-s', 'work/disc/disc.xml', ROM],
                   cwd=ROOT, check=True, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    unpack()
