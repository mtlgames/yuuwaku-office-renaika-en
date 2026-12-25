"""Extract all SCRIPT.ARC strings and YUUWAKU.INI CardName to script/.

Refuses to overwrite existing files unless --force is passed (never clobbers English).
    python -X utf8 tools/extract.py [--force] [--stats]
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import scr as scr_mod  # noqa: E402
import unpack  # noqa: E402
import yk  # noqa: E402

SCRIPT_ARC = ROOT / "work/disc/files/SCRIPT.ARC"
INI_FILE = ROOT / "work/disc/files/YUUWAKU.INI"
OUT_DIR = ROOT / "script"
SCR_OUT = OUT_DIR / "scr"
INI_OUT = OUT_DIR / "ini.json"


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def extract_ini(force: bool = False):
    if INI_OUT.exists() and not force:
        return None
    raw = INI_FILE.read_bytes()
    for line in raw.splitlines(keepends=True):
        if line.startswith(b"CardName"):
            key, sep, val = line.partition(b"=")
            # Preserve exact leading/trailing spaces? INI uses `CardName  = VALUE\r\n`
            stripped = val.lstrip(b" ").rstrip(b"\r\n")
            lead_spaces = len(val) - len(val.lstrip(b" "))
            doc = {
                "file": "YUUWAKU.INI",
                "entries": [
                    {
                        "id": "YUUWAKU.INI:CardName",
                        "key": "CardName",
                        "lead": lead_spaces,
                        "box": "card_name",
                        "speaker": "",
                        "jp": scr_mod.decode_str(stripped),
                        "en": "",
                        "status": "",
                    }
                ],
            }
            write_json(INI_OUT, doc)
            return doc
    raise RuntimeError("CardName not found in YUUWAKU.INI")


def extract_scripts(force: bool = False):
    if not SCRIPT_ARC.exists():
        unpack.unpack()
    arc_entries = yk.read_arch(SCRIPT_ARC.read_bytes())
    written = 0
    skipped = 0
    total = 0
    translatable = 0
    by_box = Counter()
    by_box_jp = Counter()
    unclassified_jp = []

    for name, _off, packed in arc_entries:
        stem = name[:-4] if name.endswith("._SP") else name
        out_path = SCR_OUT / f"{stem}.json"
        raw_scr = yk.unlz(packed)
        classified = scr_mod.classify_script(name, raw_scr)
        total += len(classified)
        json_entries = []
        for ent in classified:
            eid = f"{stem}:{ent['addr']:04x}"
            by_box[ent["box"]] += 1
            if ent["status"] != "data":
                translatable += 1
                by_box_jp[ent["box"]] += 1
                if ent["box"] == "unclassified" and len(unclassified_jp) < 20:
                    unclassified_jp.append((eid, ent["jp"]))
            json_entries.append({
                "id": eid,
                "addr": f"0x{ent['addr']:04x}",
                "ref": f"0x{ent['ref']:04x}",
                "box": ent["box"],
                "speaker": ent["speaker"],
                "jp": ent["jp"],
                "en": "",
                "status": ent["status"],
            })
        if out_path.exists() and not force:
            skipped += 1
            continue
        write_json(out_path, {"file": name, "entries": json_entries})
        written += 1

    return {
        "scripts": len(arc_entries),
        "written": written,
        "skipped": skipped,
        "total": total,
        "translatable": translatable,
        "by_box": by_box,
        "by_box_jp": by_box_jp,
        "unclassified_jp": unclassified_jp,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--force", action="store_true", help="overwrite existing JSON files (clobbers English!)")
    ap.add_argument("--stats", action="store_true", help="print breakdown by text group")
    args = ap.parse_args()

    if not SCRIPT_ARC.exists() or not INI_FILE.exists():
        unpack.unpack()

    ini_doc = extract_ini(force=args.force)
    stats = extract_scripts(force=args.force)
    print(f"scripts={stats['scripts']} written={stats['written']} skipped={stats['skipped']} "
          f"total={stats['total']} translatable={stats['translatable']} ini={'written' if ini_doc else 'skipped'}")
    if args.stats:
        print("\nTop 40 translatable groups:")
        for box, cnt in stats["by_box_jp"].most_common(40):
            print(f"  {box:28s} {cnt:6d} (of {stats['by_box'][box]})")
        if stats["unclassified_jp"]:
            print(f"\nSample unclassified translatable ({len(stats['unclassified_jp'])}):")
            for eid, jp in stats["unclassified_jp"][:15]:
                print(f"  {eid}: {jp!r}")


if __name__ == "__main__":
    main()
