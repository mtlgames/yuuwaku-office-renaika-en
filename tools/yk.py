"""Game formats: ARCH archives, YKLZ compression, SCRP script bytecode. See docs/re/."""
import struct


def read_arch(data):
    """ARCH archive -> [(name, offset, bytes)]."""
    assert data[:4] == b'ARCH'
    out = []
    for i in range(struct.unpack_from('<H', data, 6)[0]):
        name, size, _date, off = struct.unpack_from('<16sIII', data, 8 + 28 * i)
        out.append((name.split(b'\0')[0].decode('ascii'), off, data[off:off + size]))
    return out


def unlz(data):
    """'YKLZ' 3-char type, u32 size, then 'LZ00' + Okumura LZSS stream, or 4 zeros + stored bytes."""
    assert data[:4] == b'YKLZ' and data[12:16] in (b'LZ00', b'\0\0\0\0'), data[:16]
    size = struct.unpack_from('<I', data, 8)[0]
    if data[12:16] != b'LZ00':
        assert len(data) == 16 + size, (len(data), size)
        return data[16:]
    i, r, flags = 16, 0xFEE, 1
    ring, out = bytearray(4096), bytearray()
    while len(out) < size:
        if flags == 1:
            flags = data[i] | 0x100
            i += 1
        if flags & 1:
            a, b = data[i], data[i + 1]
            i += 2
            off = a | (b & 0xF0) << 4
            chunk = []
            for k in range((b & 15) + 3):
                c = ring[(off + k) & 4095]
                chunk.append(c)
                ring[r] = c
                r = (r + 1) & 4095
            out += bytes(chunk)
        else:
            c = data[i]
            i += 1
            out.append(c)
            ring[r] = c
            r = (r + 1) & 4095
        flags >>= 1
    assert len(out) == size and i == len(data), (len(out), size, i, len(data))
    return bytes(out)


# opcode -> operand bytes; None = variable (0x10 inline data, 0x15 switch). From the handler table at 0x80087BC8.
ONE = (0x28, 0x2A, 0x3A, 0x3B,0x3C, 0x46, 0x54, 0x58, 0x59, 0x5A, 0x5B, 0x5C, 0x5D, 0x79)
TWO = (0x20, 0x30, 0x32, 0x34, 0x36, 0x38, 0x40, 0x42, 0x44, 0x50, 0x52, 0x61, 0x72, 0x73, 0x78)
FIVE = (0x12, 0x21, 0x22, 0x31, 0x33, 0x35, 0x37, 0x39, 0x41, 0x43, 0x45, 0x51, 0x53, 0x60)
OPS = {0x10: None, 0x15: None, 0x11: 4, 0x13: 4, 0x29: 4, 0x80: 4, 0x70: 3, 0x71: 3,
       0x14: 0, 0x62: 0, 0x63: 0, 0x64: 0, 0x8F: 0,
       **dict.fromkeys(ONE, 1), **dict.fromkeys(TWO, 2), **dict.fromkeys(FIVE, 5)}


def sections(scr):
    """Decompressed script -> (code, rest after the CODE section)."""
    assert scr[:4] == b'SCRP' and scr[8:12] == b'CODE', scr[:16]
    n = struct.unpack_from('<I', scr, 12)[0]
    # 6-byte header inside CODE; every address in the bytecode and tables counts from after it
    return scr[22:16 + n], scr[16 + n:]


def tables(rest):
    """NVAR/SVAR/FUNC tables after CODE -> [(tag, name, [code offsets the loader patches])].

    NVAR's size field counts its 8-byte header; SVAR's and FUNC's do not.
    """
    out, p = [], 0
    while (tag := rest[p:p + 4]) != b'TERM':
        assert tag in (b'NVAR', b'SVAR', b'FUNC'), rest[p:p + 16]
        size = struct.unpack_from('<I', rest, p + 4)[0]
        end = p + size + (0 if tag == b'NVAR' else 8)
        q = p + 8
        while q < end - 1:
            z = rest.index(b'\0', q)
            name, q, refs = rest[q:z].decode('cp932'), z + 1, []
            while v := struct.unpack_from('<I', rest, q)[0]:
                refs.append(v)
                q += 4
            q += 4
            out.append((tag.decode(), name, refs))
        p = end
    return out


def disasm(code):
    """Yield (offset, opcode, operand bytes), up to the 0-3 zero bytes that pad the section.

    Raises on an unknown opcode or a cut instruction.
    """
    pc = 0
    while pc < len(code) and not (len(code) - pc < 4 and not any(code[pc:])):
        op, p = code[pc], pc + 1
        n = OPS[op]
        if op == 0x10:
            n = 2 + struct.unpack_from('<H', code, p)[0]
        elif op == 0x15:
            n = 2 + 8 * code[p + 1]
        assert p + n <= len(code), (hex(pc), hex(op))
        yield pc, op, code[p:p + n]
        pc = p + n
