"""Japanese left in a build's scripts (decompressed code, developer scripts skipped), through the skill's jp_left.py.

    python -X utf8 tools/leftover.py [BUILD]     BUILD = folder in work/build/ (default: marker)
"""
import subprocess
import sys

import scr
import yk
from check_rom import ROOT

work = ROOT / "work/build" / (sys.argv[1] if len(sys.argv) > 1 else "marker")
scan = work / "scripts.bin"
scan.write_bytes(b"\0".join(yk.sections(yk.unlz(blob))[0] for name, _, blob in yk.read_arch((work / "SCRIPT.ARC").read_bytes())
                            if name.split(".")[0] not in scr.DEBUG_SCRIPTS))
sys.exit(subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/sk.py"), "jp_left.py", str(scan), "--sjis",
                         "--min", "2", "--kanji-runs"]).returncode)
