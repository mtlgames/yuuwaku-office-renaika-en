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


def read_arch_entries(data):
    """ARCH archive -> (sector_size, [(name, date, bytes)])."""
    assert data[:4] == b'ARCH'
    sec, count = struct.unpack_from('<HH', data, 4)
    out = []
    for i in range(count):
        name, size, date, off = struct.unpack_from('<16sIII', data, 8 + 28 * i)
        out.append((name.split(b'\0')[0].decode('ascii'), date, data[off:off + size]))
    return sec, out


def write_arch(entries, sector_size=0x800):
    """[(name, date, bytes)] -> ARCH archive bytes (matches original sector padding)."""
    def pad(n):
        return (n // sector_size + 1) * sector_size

    off = pad(8 + 28 * len(entries))
    header = bytearray(struct.pack('<4sHH', b'ARCH', sector_size, len(entries)))
    body = bytearray()
    for name, date, blob in entries:
        raw_name = name.encode('ascii')
        assert len(raw_name) < 16, name
        header += struct.pack('<16sIII', raw_name, len(blob), date, off)
        body += blob
        gap = pad(len(blob)) - len(blob)
        body += b'\0' * gap
        off += len(blob) + gap
    header += b'\0' * (pad(len(header)) - len(header))
    return bytes(header + body)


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


def lz00(src):
    """Compress bytes with Okumura's LZSS.C (zero-filled ring, flag 1 = match, unused tail bits 0)."""
    N, F, THRESHOLD = 4096, 18, 2
    NIL = N
    n = len(src)
    if n == 0:
        return b''
    text_buf = bytearray(N + F - 1)
    lson = [NIL] * (N + 1)
    rson = [NIL] * (N + 257)
    dad = [NIL] * (N + 1)
    match_pos = 0
    match_len = 0

    def insert_node(r):
        nonlocal match_pos, match_len
        cmp = 1
        p = N + 1 + text_buf[r]
        rson[r] = lson[r] = NIL
        match_len = 0
        while True:
            if cmp >= 0:
                if rson[p] != NIL:
                    p = rson[p]
                else:
                    rson[p] = r
                    dad[r] = p
                    return
            else:
                if lson[p] != NIL:
                    p = lson[p]
                else:
                    lson[p] = r
                    dad[r] = p
                    return
            i = 1
            while i < F:
                cmp = text_buf[r + i] - text_buf[p + i]
                if cmp != 0:
                    break
                i += 1
            if i > match_len:
                match_pos = p
                match_len = i
                if i >= F:
                    break
        dad[r] = dad[p]
        lson[r] = lson[p]
        rson[r] = rson[p]
        dad[lson[p]] = r
        dad[rson[p]] = r
        if rson[dad[p]] == p:
            rson[dad[p]] = r
        else:
            lson[dad[p]] = r
        dad[p] = NIL

    def delete_node(p):
        if dad[p] == NIL:
            return
        if rson[p] == NIL:
            q = lson[p]
        elif lson[p] == NIL:
            q = rson[p]
        else:
            q = lson[p]
            if rson[q] != NIL:
                while rson[q] != NIL:
                    q = rson[q]
                rson[dad[q]] = lson[q]
                dad[lson[q]] = dad[q]
                lson[q] = lson[p]
                dad[lson[p]] = q
            rson[q] = rson[p]
            dad[rson[p]] = q
        dad[q] = dad[p]
        if rson[dad[p]] == p:
            rson[dad[p]] = q
        else:
            lson[dad[p]] = q
        dad[p] = NIL

    out = bytearray()
    code_buf = bytearray(17)
    code_buf_ptr = 1
    mask = 1
    s = 0
    r = N - F
    length = min(F, n)
    text_buf[r:r + length] = src[:length]
    idx = length
    for i in range(1, F + 1):
        insert_node(r - i)
    insert_node(r)
    while length > 0:
        ml = min(match_len, length)
        if ml <= THRESHOLD:
            ml = 1
            code_buf[0] |= mask
            code_buf[code_buf_ptr] = text_buf[r]
            code_buf_ptr += 1
        else:
            code_buf[code_buf_ptr] = match_pos & 0xFF
            code_buf[code_buf_ptr + 1] = ((match_pos >> 4) & 0xF0) | (ml - (THRESHOLD + 1))
            code_buf_ptr += 2
        mask = (mask << 1) & 0xFF
        if mask == 0:
            out.append(code_buf[0] ^ 0xFF)
            out.extend(code_buf[1:code_buf_ptr])
            code_buf[0] = 0
            code_buf_ptr = 1
            mask = 1
        i = 0
        while i < ml and idx < n:
            delete_node(s)
            c = src[idx]
            idx += 1
            text_buf[s] = c
            if s < F - 1:
                text_buf[s + N] = c
            s = (s + 1) & (N - 1)
            r = (r + 1) & (N - 1)
            insert_node(r)
            i += 1
        while i < ml:
            delete_node(s)
            s = (s + 1) & (N - 1)
            r = (r + 1) & (N - 1)
            length -= 1
            if length > 0:
                insert_node(r)
            i += 1
    if code_buf_ptr > 1:
        out.append((code_buf[0] ^ 0xFF) & (mask - 1))
        out.extend(code_buf[1:code_buf_ptr])
    return bytes(out)


def lz(raw, tag, store=False):
    """Wrap raw bytes in a YKLZ container. Stores uncompressed if store=True or LZ doesn't shrink it."""
    if isinstance(tag, str):
        tag = tag.encode('ascii').ljust(4, b'\0')
    assert len(tag) == 4, tag
    if store:
        return b'YKLZ' + tag + struct.pack('<I', len(raw)) + b'\0\0\0\0' + raw
    comp = lz00(raw)
    if len(comp) >= len(raw):
        return b'YKLZ' + tag + struct.pack('<I', len(raw)) + b'\0\0\0\0' + raw
    return b'YKLZ' + tag + struct.pack('<I', len(raw)) + b'LZ00' + comp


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
