"""Format checks against the dump's SCRIPT.ARC; skipped until work/disc is unpacked."""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import unpack  # noqa: E402
import yk  # noqa: E402

ARC = ROOT / 'work/disc/files/SCRIPT.ARC'


@pytest.mark.skipif(not (ROOT / 'rom' / 'Yuuwaku Office Renaika (Japan).bin').exists(), reason='no dump')
def test_every_script_disassembles():
    if not ARC.exists():
        unpack.unpack()
    strings = 0
    for name, _off, data in yk.read_arch(ARC.read_bytes()):
        code, rest = yk.sections(yk.unlz(data))
        ins = list(yk.disasm(code))
        starts = {i[0]: i[1] for i in ins}
        for _pc, op, a in ins:
            if op == 0x22:
                assert starts.get(struct.unpack_from('<I', a, 1)[0] - 3) == 0x10, name
            elif op in (0x11, 0x13, 0x12):
                assert struct.unpack_from('<I', a, len(a) - 4)[0] in starts, name
            strings += op == 0x10
        operand = {'NVAR': 0x70, 'SVAR': 0x71, 'FUNC': 0x80}
        for tag, _sym, refs in yk.tables(rest):
            assert all(starts.get(r - 1) == operand[tag] for r in refs), (name, tag)
    assert strings == 85286
