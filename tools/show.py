"""Units of some scripts as plain text, to read a scene in code order.

    python -X utf8 tools/show.py OUT.txt GLOB [GLOB ...]      e.g. work/hibiki.txt "HO_OP*" "AG_E1*"
"""
import json
import sys
from pathlib import Path

import pages

out = []
for glob in sys.argv[2:]:
    for path in sorted(pages.PAGES.glob(f"{glob}.json")):
        out.append(f"== {path.stem}")
        for u in json.loads(path.read_text(encoding="utf-8"))["entries"]:
            out.append(f"{u['id'].split(':')[1]} {u['speaker'] or u['box']}: {u['jp']}" + (f"  => {u['en']}" if u["en"] else ""))
Path(sys.argv[1]).write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"{len(out)} lines")
