"""build.py: rom/ -> build/yuuwaku-office-renaika_en.bin + .cue. Refuses any dump not listed in rom.sha1."""
import shutil

import check_rom

ROOT = check_rom.ROOT
SRC = ROOT / "rom/Yuuwaku Office Renaika (Japan).bin"
OUT = ROOT / "build/yuuwaku-office-renaika_en.bin"


def main():
    check_rom.check()
    OUT.parent.mkdir(exist_ok=True)
    # shortcut: plain copy of the dump, replace with the mkpsxiso unpack/repack in phase 3
    shutil.copyfile(SRC, OUT)
    OUT.with_suffix(".cue").write_text(
        f'FILE "{OUT.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n', encoding="ascii")
    print(f"built {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
