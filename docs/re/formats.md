# Disc, archives, compression

SLPS-01460, one data track. `tools/unpack.py` runs dumpsxiso into `work/disc/` (files + `disc.xml`).

| File | Holds |
|---|---|
| `SLPS_014.60` | EXE (load 0x80010000, text size 0x79000; file offset + 0x8000F800 = RAM). Game font inside |
| `SCRIPT.ARC` | 1251 compiled scripts `*._SP`: all dialogue, menu and UI strings |
| `TIMBG.ARC` | 481 full-screen backgrounds / cards (TIM) |
| `TIMCH.ARC` | 1084 character sprites (no text) |
| `TIMSYS.ARC` | title logo, hearts, UI icon sheets `ICON0x._PX` + CLUTs `FD_0x._CL`, name-entry kana grid `KANJI._TI`, `PARTSTBL._CS` (icon rectangles) |
| `ETC.ARC` | resource lists `*._LS`, `INPNAME._TB` (name-entry layout), `KNJIDX._TB` (name-entry kanji list, guess), `DEBFONT._TI` |
| `MUSIC.ARC`, `VOICE/VOICE.XAM` | audio |
| `ZMOVIE/YUOP.STR` | opening movie (2336-byte sectors, 320x240, 15 fps, XA audio) |
| `YUUWAKU.INI` | Shift-JIS text: resource folder names, `CardName` (memory card title, Japanese) |
| `ZZZ.DMY` | 27 MB padding, spare disc space |

## ARCH (verified: all 6 archives repack byte-identically with `yk.write_arch`)
`"ARCH"`, u16 sector size (0x800), u16 count, then per entry 28 bytes: name[16], u32 size, u32 DOS date/time, u32
offset. Header and each entry are padded to `(size // sector_size + 1) * sector_size` (verified by `TIMCH.ARC` entry
`AG_82._TI`: 4096 bytes followed by a 2048-byte zero gap).

## YKLZ (verified: all 2896 entries decompress; exact compressor reproduced in `yk.lz00` / `yk.lz`)
`"YKLZ"`, 3-char type + NUL (`SPC`, `TIM`, `LST`, `TBL`, ...), u32 size, then `"LZ00"` + LZSS stream, or four zero
bytes + the data stored. LZSS: Haruhiko Okumura's `LZSS.C` BST with a zero-filled 4096-byte ring (write pos 0xFEE,
F = 18, threshold = 2), inverted flag byte (LSB first, 1 = match, unused trailing bits 0), match `lo, hi`: ring offset
`lo | (hi & 0xF0) << 4`, length `(hi & 15) + 3`. Verified byte-for-byte on all 1251 `SCRIPT.ARC` entries, all 19
`ETC.ARC` entries (2 stored: `KNJIDX._TB`, `MOVLIST._LS`), all 18 `TIMSYS.ARC` entries, and 10-entry samples of
`MUSIC.ARC`, `TIMBG.ARC`, and `TIMCH.ARC`. Stored entries also include `DRUMS._VB` (`MUSIC.ARC`) and 0-byte
`OM2_HI._TI` (`TIMBG.ARC`).

## Disc identity build (verified: `tests/test_identity.py`)
`tools/build.py` repacks `work/disc/disc.xml` with `mkpsxiso` 2.30 (matching SHA-1
`ccdfef61683e3d2cb395d1d6a32f046b49a18a1e`, 610,743,840 bytes).

## Free space
- Disc: unlimited for practical purposes (files are rebuilt by mkpsxiso; 27 MB dummy). The game finds files by
  ISO name: on the marker build `SCRIPT.ARC` is 240 KB smaller, the files behind it move, and scenes still load.
- RAM: scripts and archive entries load into malloc'd buffers (allocator 0x800549A4, free 0x80054A6C, heap pointer at
  0x80088C78). Lowest free heap 62,292 bytes, during boot; the same on the dump and on a `--marker --stress` build in 3
  scenes (`tools/debug/heap.lua`). That build's largest script growth is 12,552 bytes (`SEL_PROJ`).
- EXE: 344 bytes at 0x800149B0 and 1,103 at 0x80060235 behind the VWF code.
