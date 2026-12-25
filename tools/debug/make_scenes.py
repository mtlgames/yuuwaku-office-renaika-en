"""Write tools/debug/scenes.tsv: one warp per script family (heroines take turns), every ending, every menu.

A family is a script name with its digits (and, for heroine events, the heroine prefix) removed. Families with no
Japanese text are logic-only and skipped unless listed in MENUS.
"""
import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from yk import disasm, read_arch, sections, unlz  # noqa: E402

GIRLS = ['YA', 'KI', 'AK', 'AG', 'KA', 'YM', 'HI', 'HO']
# screens built from images or natives, with no Japanese string of their own
MENUS = ['CONFIG', 'INPNAME', 'BIRTH', 'LOVE', 'SAVELOAD', 'GAL_PROF', 'ST_ROLL']
# hang when warped to directly (emulator stops on NOW LOADING):
#   INPNAME2: second step of INPNAME, which is a scene
#   YM_B1D1: cause unknown; YM_B1D2 and other heroines' B1D1 run
HANGS = {'INPNAME2', 'YM_B1D1'}
ENDING = re.compile(r'[EF]')  # heroine event types E* and F*: one scene per heroine


def has_japanese(packed):
    code = sections(unlz(packed))[0]
    return any(op == 0x10 and any(ord(c) > 0x3000 for c in a[2:].split(b'\0')[0].decode('cp932', 'replace'))
               for _, op, a in disasm(code))


def scenes():
    arc = read_arch((ROOT / 'work/disc/files/SCRIPT.ARC').read_bytes())
    scripts = {name[:-4]: data for name, _, data in arc}
    families = collections.defaultdict(list)
    for name in sorted(scripts):
        girl = re.match(r'(%s)_(.+)' % '|'.join(GIRLS), name)
        key = ('girl', re.sub(r'\d+', '', girl[2])) if girl else ('other', re.sub(r'\d+', '#', name))
        families[key].append(name)
    out, turn = [], 0
    for (kind, family), names in sorted(families.items()):
        text = [n for n in names if n not in HANGS and (n in MENUS or has_japanese(scripts[n]))]
        if not text:
            continue
        if kind == 'girl' and ENDING.match(family):
            out += [next(n for n in text if n.startswith(g + '_')) for g in GIRLS
                    if any(n.startswith(g + '_') for n in text)]
        elif kind == 'girl':
            girls = sorted({n[:2] for n in text}, key=GIRLS.index)
            girl = girls[turn % len(girls)]
            turn += 1
            out.append(next(n for n in text if n.startswith(girl + '_')))
        else:
            out.append(text[0])
    return out


if __name__ == '__main__':
    rows = scenes()
    missing = [m for m in MENUS if m not in rows]
    assert not missing, missing
    lines = ['# written by tools/debug/make_scenes.py. 8000C101=01: the game ran a script of this name (warp.lua)']
    lines += [f'{n}\t8000C101=01' for n in rows]
    (ROOT / 'tools/debug/scenes.tsv').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print(len(rows), 'scenes')
