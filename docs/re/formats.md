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

## ARCH (verified: every entry of every archive read)
`"ARCH"`, u16 sector size (0x800), u16 count, then per entry 28 bytes: name[16], u32 size, u32 DOS date/time, u32
offset. Data is sector aligned.

## YKLZ (verified: all scripts decompress to the header size and consume all input)
`"YKLZ"`, 3-char type + NUL (`SPC`, `TIM`, `LST`, `TBL`, ...), u32 size, then `"LZ00"` + LZSS stream, or four zero
bytes + the data stored. LZSS: Okumura (flag byte LSB first, 1 = match; match `lo, hi`: ring offset
`lo | (hi & 0xF0) << 4`, length `(hi & 15) + 3`; ring 4096 zeros, write position 0xFEE). Code: `tools/yk.py`.
The game's compressor is not reproduced yet (phase 3): an unchanged entry can be kept as its original bytes.

## Free space
- Disc: unlimited for practical purposes (files are rebuilt by mkpsxiso; 27 MB dummy). Whether the game finds files
  by ISO name or by fixed LBA: **guess** by name (the INI gives folder names); the identity and grown-file tests settle it.
- RAM: scripts and archive entries load into malloc'd buffers (allocator 0x800549A4, free 0x80054A6C; static). Heap
  headroom and EXE free ranges for hooks are **not measured**: phase 5.
