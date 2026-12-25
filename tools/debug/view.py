"""Show strings in the game's own message box, 3 per page, with a proof shot per page.

    python -X utf8 tools/debug/view.py SCRIPT:OFFSET... [--arc SCRIPT.ARC] [--disc CUE] [--out DIR]
    python -X utf8 tools/debug/view.py --script HO_OP_1          (every Japanese string of a script)

A string id is SCRIPT:OFFSET, the code offset of its `10` instruction. --arc supplies the bytes (default: the
original's); --disc is the image that draws them (its font and hooks).
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from scr import encode_str  # noqa: E402
from yk import disasm, read_arch, sections, unlz  # noqa: E402


def strings(arc):
    """{'SCRIPT:OFFSET': bytes} for every `10` instruction."""
    out = {}
    for name, _, data in read_arch(Path(arc).read_bytes()):
        for off, op, a in disasm(sections(unlz(data))[0]):
            if op == 0x10:
                out[f'{name[:-4]}:{off}'] = a[2:].split(b'\0')[0]
    return out


def pages(table, ids):
    """[(tag, s1, s2, s3)] with fewer strings on the last page."""
    return [(f'{i // 3:05d}', *(table[x] for x in ids[i:i + 3])) for i in range(0, len(ids), 3)]


def lua(value):
    return '"' + ''.join(f'\\{b:03d}' for b in value) + '"'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--script')
    ap.add_argument('--text', action='append', default=[], help='show this text itself (repeatable, 3 per page)')
    ap.add_argument('--arc', default=str(ROOT / 'work/disc/files/SCRIPT.ARC'))
    ap.add_argument('--disc', default=str(ROOT / 'rom/Yuuwaku Office Renaika (Japan).cue'))
    ap.add_argument('--out', default=str(ROOT / 'work/qa/view'))
    a = ap.parse_args()
    table = strings(a.arc)
    ids = a.ids
    if a.script:
        ids += [k for k, v in table.items() if k.startswith(a.script + ':') and any(b > 0x7F for b in v)]
    for i, text in enumerate(a.text):
        table[f'text:{i}'] = encode_str(text)
        ids.append(f'text:{i}')
    if not ids:
        ap.error('no string ids')
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    todo = pages(table, ids)
    listing = out / 'pages.lua'
    listing.write_text('PAGES = {\n' + ''.join(
        '{"%s", %s},\n' % (p[0], ', '.join(map(lua, p[1:]))) for p in todo) + '}\n', encoding='ascii')
    frames = 2400 + 200 * len(todo)
    return subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'tools/sk.py'), 'emu.py', a.disc,
                           '--out', str(out), '--script', str(ROOT / 'tools/debug/viewer.lua'),
                           '--var', f"PAGES_FILE='{listing.resolve().as_posix()}'",
                           '--var', f"DEBUG_DIR='{(ROOT / 'tools/debug').as_posix()}'",
                           '--frames', str(frames), '--timeout', str(frames // 10 + 120), '--sheet']).returncode


if __name__ == '__main__':
    sys.exit(main())
