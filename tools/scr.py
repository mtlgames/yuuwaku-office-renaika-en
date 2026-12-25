"""SCRP script string codec, classifier, and byte-exact rebuilder. See docs/re/text.md."""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yk  # noqa: E402

TOKEN_RE = re.compile(r"\[cls\]|\[n\]|\[([0-9A-Fa-f]{2})\]")
JP_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff9f\u2026\u201d\u25a0-\u25ff\u2600-\u26ff\u00d7]")
# Native functions whose string arguments are filenames / resource IDs / voice IDs, never displayed text.
RES_FUNCS = {
    "loadbg", "shcha", "exec", "playvoice", "chain", "freads", "profopen",
    "loadch", "loadtim", "loadseq", "playbgm", "playse", "playmov", "movie",
    "delcha", "setbg", "setcha", "preload", "loadbg2", "playseq",
}
# Display functions whose string arguments are shown on screen (except opendebsel/openexselect varnames).
VARARG_FUNCS = {"opendebsel", "openexselect"}
# SVAR names known to hold resource IDs when ASCII-only (still checked for JP before marking data).
IDENT_RE = re.compile(r"^[A-Za-z0-9_.\-$#]*$")


def decode_str(raw: bytes) -> str:
    """Decode Shift-JIS (cp932) script string bytes without trailing NUL.

    Escapes 0x0C -> [cls], 0x0A -> [n], and any undecodable or non-canonical byte as [XX]
    so encode_str(decode_str(raw)) == raw for all inputs.
    """
    out = []
    i = 0
    n = len(raw)
    while i < n:
        b = raw[i]
        if b == 0x0C:
            out.append("[cls]")
            i += 1
        elif b == 0x0A:
            out.append("[n]")
            i += 1
        elif b < 0x80:
            if b == 0x5B:  # literal '[' could collide with [cls]/[n]/[XX] only if matched
                out.append("[5B]")
            else:
                out.append(chr(b))
            i += 1
        elif (0xA1 <= b <= 0xDF):
            # Single-byte halfwidth katakana
            ch = raw[i:i + 1].decode("cp932")
            if ch.encode("cp932") == raw[i:i + 1]:
                out.append(ch)
                i += 1
            else:
                out.append(f"[{b:02X}]")
                i += 1
        elif i + 1 < n and (0x81 <= b <= 0x9F or 0xE0 <= b <= 0xFC):
            pair = raw[i:i + 2]
            try:
                ch = pair.decode("cp932")
                if ch.encode("cp932") == pair:
                    out.append(ch)
                    i += 2
                    continue
            except UnicodeDecodeError:
                pass
            out.append(f"[{b:02X}]")
            i += 1
        else:
            out.append(f"[{b:02X}]")
            i += 1
    return "".join(out)


def encode_str(text: str) -> bytes:
    """Encode a string produced by decode_str (or English translation) back to cp932 bytes (no trailing NUL)."""
    out = bytearray()
    i = 0
    n = len(text)
    while i < n:
        m = TOKEN_RE.match(text, i)
        if m:
            tok = m.group(0)
            if tok == "[cls]":
                out.append(0x0C)
            elif tok == "[n]":
                out.append(0x0A)
            else:
                out.append(int(m.group(1), 16))
            i = m.end()
        else:
            ch = text[i]
            if ch == "\n":
                out.append(0x0A)
            elif ch == "\x0c":
                out.append(0x0C)
            else:
                out += ch.encode("cp932")
            i += 1
    return bytes(out)


def parse_tables_raw(rest: bytes):
    """Parse NVAR/SVAR/FUNC tables preserving exact order and trailing zero byte.

    Returns [(tag, [(name, [code_operand_offsets])...], trail_bytes)].
    """
    out = []
    p = 0
    while rest[p:p + 4] != b"TERM":
        tag = rest[p:p + 4]
        assert tag in (b"NVAR", b"SVAR", b"FUNC"), rest[p:p + 16]
        size = struct.unpack_from("<I", rest, p + 4)[0]
        end = p + size + (0 if tag == b"NVAR" else 8)
        q = p + 8
        items = []
        while q < end - 1:
            z = rest.index(b"\0", q)
            name = rest[q:z].decode("cp932")
            q = z + 1
            refs = []
            while v := struct.unpack_from("<I", rest, q)[0]:
                refs.append(v)
                q += 4
            q += 4
            items.append((name, refs))
        out.append((tag.decode("ascii"), items, rest[q:end]))
        p = end
    assert rest[p:] == b"TERM", rest[p:p + 16]
    return out


NAMES = ("name", "surename", "nickname")  # single strings; every other SVAR in a message is an array
LOCALS = ("local_a", "local_b")  # a script's own strings 0 and 1 (op 73)


def push_args(args, preset=False) -> tuple[list, dict[int, str]]:
    """Instructions that push string arguments, as [(op, operands)], and {index: variable its 71 loads}.

    args: [(joined, [bytes | variable name, ...])]. A joined argument is a heap string the script frees after the call;
    a plain one is a single literal. A 22's operand is relative: how many bytes its string lies before it.
    An array element's index is in register 0 before the call when
    preset, else 0: it is loaded first, and the text is then joined in register 2.
    """
    out, svars = [], {}

    def literal(reg, raw):
        raw += b"\0"
        out.append((0x10, struct.pack("<H", len(raw)) + raw))
        out.append((0x22, (reg, len(raw))))

    for joined, parts in args:
        if not joined:
            assert len(parts) < 2 and all(isinstance(p, bytes) for p in parts), parts
            literal(0, b"".join(parts))
        else:
            arrays = {p for p in parts if isinstance(p, str) and p not in NAMES + LOCALS}
            to = 0
            if arrays:
                (array,), to = arrays, 2
                if not preset:
                    out.append((0x21, bytes(5)))
                svars[len(out)] = array
                out.append((0x71, bytes(3)))
            out.append((0x21, bytes([to]) + bytes(4)))
            for p in parts or [b""]:
                if isinstance(p, bytes):
                    literal(1, p)
                    out.append((0x78, bytes([to, 1])))
                elif p in arrays:
                    out.append((0x78, bytes([to, 0x80])))
                else:
                    out.append((0x21, b"\1" + bytes(4)))
                    if p in LOCALS:
                        out.append((0x73, bytes([LOCALS.index(p), 1])))
                    else:
                        svars[len(out)] = p
                        out.append((0x71, b"\0\0\1"))
                    out.append((0x78, bytes([to, 0x81])))
            out.append((0x28, bytes([to])))
            continue
        out.append((0x28, b"\0"))
    return out, svars


def rebuild_scrp(scr: bytes, replacements: dict[int, bytes] | None = None, calls: dict | None = None) -> bytes:
    """Rebuild a decompressed SCRP script, optionally replacing 0x10 string bodies.

    `replacements`: {old_op10_pc: new_body_bytes_without_nul}. `calls`: {start_pc: (end_pc, args for push_args)}, the
    instructions from start to end are replaced by ones that push those arguments (tools/pages.py).
    Rewrites all 0x22 string pointers, 0x11/0x12/0x13/0x15 jump targets, and NVAR/SVAR/FUNC offsets.
    """
    assert scr[:4] == b"SCRP" and scr[8:12] == b"CODE", scr[:16]
    code_n = struct.unpack_from("<I", scr, 12)[0]
    hdr6 = scr[16:22]
    code = scr[22:16 + code_n]
    rest = scr[16 + code_n:]

    ins = list(yk.disasm(code))
    tbls = parse_tables_raw(rest)
    repl = replacements or {}

    # Compute new byte offset for every instruction.
    offset_map = {}
    new_pc = 0
    prepared = []
    new_svars = {}  # name -> new operand offsets of the 71s in replaced calls
    skip_to = 0
    for pc, op, a in ins:
        if pc < skip_to:
            continue
        offset_map[pc] = new_pc
        if calls and pc in calls:
            skip_to, args = calls[pc]
            pushed, svars = push_args(args, preset=op == 0x71)
            for i, (op2, a2) in enumerate(pushed):
                if op2 == 0x22:
                    a2 = bytes(a2[:1]) + struct.pack("<I", new_pc - a2[1])
                if i in svars:
                    new_svars.setdefault(svars[i], []).append(new_pc + 1)
                prepared.append((None, op2, a2))
                new_pc += 1 + len(a2)
            continue
        if op == 0x10 and pc in repl:
            raw = repl[pc] + b"\0"
            assert len(raw) <= 0xFFFF, f"string too long at {pc:#x}: {len(raw)}"
            new_a = struct.pack("<H", len(raw)) + raw
        else:
            new_a = a
        prepared.append((pc, op, new_a))
        new_pc += 1 + len(new_a)

    # Emit rewritten code.
    new_code = bytearray()
    for pc, op, a in prepared:
        new_code.append(op)
        if pc is None:
            new_code += a
        elif op == 0x22:
            reg = a[0]
            old_target = struct.unpack_from("<I", a, 1)[0]
            new_code.append(reg)
            new_code += struct.pack("<I", offset_map[old_target - 3] + 3)
        elif op in (0x11, 0x13):
            old_target = struct.unpack_from("<I", a, 0)[0]
            new_code += struct.pack("<I", offset_map[old_target])
        elif op == 0x12:
            reg = a[0]
            old_target = struct.unpack_from("<I", a, 1)[0]
            new_code.append(reg)
            new_code += struct.pack("<I", offset_map[old_target])
        elif op == 0x15:
            reg, cnt = a[0], a[1]
            new_code.append(reg)
            new_code.append(cnt)
            for i in range(cnt):
                val, old_target = struct.unpack_from("<iI", a, 2 + 8 * i)
                new_code += struct.pack("<iI", val, offset_map[old_target])
        else:
            new_code += a

    # Align CODE body to 4 bytes (verified on all 1,251 scripts).
    pad = (-len(new_code)) % 4
    new_code += b"\0" * pad

    # Rebuild NVAR/SVAR/FUNC tables with relocated operand offsets.
    new_rest = bytearray()
    for tag, items, trail in tbls:
        body = bytearray()
        for nm, refs in items:
            body += nm.encode("cp932") + b"\0"
            refs = [offset_map[r - 1] + 1 for r in refs if r - 1 in offset_map]
            for r in sorted(refs + new_svars.pop(nm, [])) if tag == "SVAR" else refs:
                body += struct.pack("<I", r)
            body += b"\0\0\0\0"
        body += trail
        size = len(body) + (8 if tag == "NVAR" else 0)
        new_rest += tag.encode("ascii") + struct.pack("<I", size) + body
    assert not new_svars, f"variables this script does not use: {list(new_svars)}"
    new_rest += b"TERM"

    payload = b"CODE" + struct.pack("<I", 6 + len(new_code)) + hdr6 + bytes(new_code) + bytes(new_rest)
    return b"SCRP" + struct.pack("<I", len(payload)) + payload


# Developer menus and tests: run by nothing, or only behind the native debugmode(), which always returns 0 (0x800187E4).
DEBUG_SCRIPTS = set("""_DEBUG _CHKCHAR _FUNCTST _INITVAR _RUNSCR INITVAR K_TEST T_SHOW NU_TEST T_TUIKA CHA_ANIM ROL_TEST
SE_TEST TXT_TEST CSRTST PROFILE WORKS SHOWPARA P_DEBUG E_DEBUG E_CHECK E_CHKN SAVE_DAT""".split())


def left_out(stem):
    """Scripts that stay byte for byte Japanese: developer screens, and Nao Agano's route (docs/decisions.md D10)."""
    return stem in DEBUG_SCRIPTS or stem == "AG" or stem.startswith("AG_")


# Constants changed in the code: {script: {code offset of a 33/37/29/21 instruction: (old value, new)}}. Name entry: one
# page of letters and "Done" instead of 4 pages of kana; names of up to 8 one-byte letters instead of 5 two-byte kana.
PATCHES = {"INPNAME2": {
    504: (4, 1), 713: (4, 1), 1008: (4, 1), 1289: (4, 1),  # number of the "Done" tab
    87: (0x3F, 0x5F), 141: (0x69, 0xBB), 105: (0x40, 0x43), 159: (0x40, 0x43),  # x and y of the lit tab names
    400: (5, 4), 1205: (5, 4), 1592: (5, 4),  # text cursor while there is room, in pairs of bytes
    1128: (2, 1), 1463: (2, 1), 1469: (5, 8),  # delete one byte; bytes in a letter; letters in a name
}}


def patched(stem, raw):
    """The decompressed script with its PATCHES."""
    raw = bytearray(raw)
    for pc, (old, new) in PATCHES.get(stem, {}).items():
        at = 22 + pc + (1 if raw[22 + pc] == 0x29 else 2)
        assert raw[22 + pc] in (0x21, 0x29, 0x33, 0x37) and struct.unpack_from("<I", raw, at)[0] == old, (stem, pc)
        struct.pack_into("<I", raw, at, new)
    return bytes(raw)


# Strings stored in a script-local array: what the script does with it
LOCAL_ARRAYS = {"SANPO": "scene", "SCHOOL": "school"}


def classify_script(name: str, scr: bytes) -> list[dict]:
    """Extract and classify every 0x10 instruction in a decompressed SCRP script.

    Uses a lightweight abstract VM state walk to associate each string with the exact
    native function call (and argument index/speaker) or SVAR assignment that consumes it.
    """
    code, rest = yk.sections(scr)
    ins = list(yk.disasm(code))
    tbls = parse_tables_raw(rest)

    func_at = {}
    svar_at = {}
    for tag, items, _trail in tbls:
        for nm, refs in items:
            for r in refs:
                if tag == "FUNC":
                    func_at[r - 1] = nm
                elif tag == "SVAR":
                    svar_at[r - 1] = nm

    # Record every 0x10 entry in instruction order.
    by_pc = {}
    entries = []
    for pc, op, a in ins:
        if op == 0x10:
            raw = a[2:-1]
            assert a[-1:] == b"\0", (name, hex(pc), a)
            ent = {
                "addr": pc,
                "ref": None,
                "raw": raw,
                "jp": decode_str(raw),
                "box": "unclassified",
                "speaker": "",
                "status": "",
                "_consumer": None,
            }
            by_pc[pc] = ent
            entries.append(ent)

    # Abstract VM walk to assign consumers (func calls + SVAR stores).
    # Each register holds either ("str", [op10_pc, ...]), ("svar", name), ("svar_dst", name), ("int", val), or None.
    # For 0x78 dst src: when dst already holds a string list (concatenation into a local buffer before message()),
    # preserve both sides so every fragment (e.g. 'あっ、' + nickname + 'っ！') gets the same consumer and speaker.
    regs = {}
    stack = []
    last_svar = None
    branch_targets = set()
    for pc, op, a in ins:
        if op in (0x11, 0x13):
            branch_targets.add(struct.unpack_from("<I", a, 0)[0])
        elif op == 0x12:
            branch_targets.add(struct.unpack_from("<I", a, 1)[0])
        elif op == 0x15:
            for i in range(a[1]):
                branch_targets.add(struct.unpack_from("<I", a, 2 + 8 * i + 4)[0])

    # Track strings copied to a register or pushed onto the call stack.
    for pc, op, a in ins:
        if pc in branch_targets:
            # Conservative reset on join targets prevents stale consumer leaks across branches.
            regs.clear()
            stack.clear()
            last_svar = None

        if op == 0x22:
            reg = a[0]
            target_pc = struct.unpack_from("<I", a, 1)[0] - 3
            assert target_pc in by_pc, (name, hex(pc), hex(target_pc))
            by_pc[target_pc]["ref"] = pc
            regs[reg] = ("str", [target_pc])
        elif op == 0x20:
            regs[a[0]] = None
        elif op == 0x21:
            regs[a[0]] = ("int", struct.unpack_from("<I", a, 1)[0])
        elif op == 0x71:
            sname = svar_at.get(pc, "?")
            regs[a[2]] = ("svar", sname)
            last_svar = sname
        elif op == 0x70:
            regs[a[2]] = None
            last_svar = None
        elif op == 0x73:
            # 73 <u16 idx> ? — array index into previous SVAR (e.g. sanpo[7] = "...").
            pass
        elif op == 0x79:
            # Load address/slot of string variable in reg a[0].
            if regs.get(a[0]) and regs[a[0]][0] == "svar":
                regs[a[0]] = ("svar_dst", regs[a[0]][1])
            else:
                regs[a[0]] = ("svar_dst", last_svar or "?")
        elif op == 0x78:
            dst, src = a[0], a[1]
            dst_val = regs.get(dst)
            src_val = regs.get(src)
            if src_val and src_val[0] == "str":
                if dst_val and dst_val[0] in ("svar_dst", "svar"):
                    for spc in src_val[1]:
                        by_pc[spc]["_consumer"] = ("svar", dst_val[1])
                    regs[dst] = src_val
                elif dst_val and dst_val[0] == "str":
                    regs[dst] = ("str", dst_val[1] + src_val[1])
                else:
                    regs[dst] = ("str", list(src_val[1]))
            elif src_val and src_val[0] == "svar" and dst_val and dst_val[0] == "str":
                # Keep the accumulated string fragments when appending an SVAR (e.g. nickname).
                continue
            elif (src & 0x80) and dst_val and dst_val[0] == "str":
                # Concat from dynamic/indirect string register (e.g. 78 00 81).
                continue
            else:
                regs[dst] = src_val
        elif op == 0x28:
            stack.append(regs.get(a[0]))
        elif op == 0x29:
            stack.append(("int", struct.unpack_from("<I", a, 0)[0]))
        elif op == 0x2A:
            if stack:
                stack.pop()
        elif op == 0x80:
            fname = func_at.get(pc, "?")
            argc = stack[-1][1] if stack and stack[-1] and stack[-1][0] == "int" else None
            if argc is not None and len(stack) >= argc + 1:
                args = stack[-(argc + 1):-1]
                del stack[-(argc + 1):]
                # Speaker is arg[0] for message().
                spk = ""
                if fname == "message" and args and args[0] and args[0][0] == "str":
                    spk_raw = by_pc[args[0][1][0]]["jp"]
                    if spk_raw not in ("", "[cls]") and not spk_raw.startswith("%v:"):
                        spk = spk_raw
                for idx, arg in enumerate(args):
                    if arg and arg[0] == "str":
                        for spc in arg[1]:
                            by_pc[spc]["_consumer"] = ("func", fname, idx, argc, spk)
            else:
                stack.clear()
        elif op in (0x11, 0x12, 0x13, 0x14, 0x15, 0x8F):
            regs.clear()
            stack.clear()
            last_svar = None

    stem = name.split(".")[0]
    # Finalize box / speaker / status for every entry.
    for ent in entries:
        jp = ent["jp"]
        has_jp = bool(JP_RE.search(jp))
        cons = ent.pop("_consumer")

        # Hard classifications independent of caller.
        if jp == "":
            ent["box"] = "empty"
            ent["status"] = "data"
            continue
        if jp == "[cls]":
            ent["box"] = "cls"
            ent["status"] = "data"
            continue
        if jp.startswith("%v:"):
            ent["box"] = "voice"
            ent["status"] = "data"
            continue

        if cons is None:
            ent["box"] = "unclassified"
            ent["status"] = "" if has_jp else "data"
        elif cons[0] == "func":
            _kind, fname, idx, argc, spk = cons
            if fname == "message":
                if idx == 0:
                    ent["box"] = "speaker"
                    ent["speaker"] = ""
                    ent["status"] = "" if has_jp else "data"
                else:
                    ent["box"] = "dialogue"
                    ent["speaker"] = spk
                    ent["status"] = "" if has_jp else ("data" if IDENT_RE.fullmatch(jp) and len(jp) <= 2 else "")
            elif fname in ("select", "monologue", "monologue0", "textout", "textclr", "shtext",
                           "sceneopen", "timeopen", "messopen", "han2zen", "str"):
                ent["box"] = fname
                ent["status"] = "" if has_jp else ("data" if (fname in ("textout", "shtext") and IDENT_RE.fullmatch(jp)) or re.fullmatch(r"(%[pc][0-9,]+|\[n\])+", jp) else "")
            elif fname in VARARG_FUNCS:
                ent["box"] = f"vararg:{fname}"
                ent["status"] = "" if has_jp else "data"
            elif fname in RES_FUNCS:
                ent["box"] = f"resource:{fname}"
                ent["status"] = "data" if not has_jp else ""
            else:
                ent["box"] = f"func:{fname}"
                ent["status"] = "" if has_jp else "data"
        elif cons[0] == "svar":
            sname = cons[1]
            if sname == "?":  # element of a script-local string array
                sname = LOCAL_ARRAYS.get(stem, sname)
            ent["box"] = f"svar:{sname}"
            ent["status"] = "" if has_jp else "data"

        # Safety net: never drop Japanese characters into status=data automatically (blanks and rules aren't text).
        if has_jp:
            ent["status"] = "" if jp.strip("\u3000－") else "data"
        if stem in DEBUG_SCRIPTS and ent["status"] == "":
            ent["status"] = "debug"

    return entries
