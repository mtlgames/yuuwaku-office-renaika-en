; English VWF. Text is drawn into the game's own 16x13 VRAM cells, shown `adv` px apart (12, 14 or 16), so sprites,
; typewriter effect and scrolling are untouched: letters are composed into a pixel strip and cut into cells.
; String code replaces the original glyph routines (every caller is hooked); the font and the text-window code replace
; the Greek, Cyrillic and box-drawing glyphs, which no script string uses. See docs/re/text.md "VWF".
; tools/build.py runs: armips asm/vwf.asm -erroronwarning -strequ EXE_IN .. -strequ EXE_OUT .. -strequ FONT_BIN ..
.psx
.open EXE_IN, EXE_OUT, 0x8000F800

OLDDRAW     equ 0x80014338      ; glyph (2 sizes) and string (2 sizes) drawing
OLDDRAW_END equ 0x80014B08
GREEK       equ 0x8005F9F8      ; glyphs 378-523 of bank 0
GREEK_END   equ 0x80060684
font_rows   equ (GREEK)         ; 96 glyphs from 0x20, 11 bytes each, bit 7 = left; then 96 advances
font_width  equ (GREEK + 96*11)
GLYPH_PTR   equ 0x80014244      ; a0 = SJIS code -> v0 = 11 rows of u16 (low byte = columns 0-7, bits 15-13 = 8-10)
LOADIMAGE   equ 0x8003837C      ; a0 = rect, a1 = data
DRAWSYNC    equ 0x800380D0      ; a0 = 0: wait until the GPU queue is empty
MALLOC      equ 0x800549A4      ; a0 = heap (0), a1 = size
STRCPY      equ 0x800355F4
VRAM_ALLOC  equ 0x800238FC      ; a0 = cells -> v0 = x | y << 16
KANA_TBL    equ 0x8005B6EC      ; single byte 0xA0-0xDF -> SJIS, pointers per 32 codes from 0x20
UPLOADS     equ 0x800AF5C0      ; ring of 50 * 204-byte glyph uploads, index at 0xAB8(gp)
ROWS        equ 13
CACHE       equ (ROWS*8)        ; bytes of the half-filled cell kept behind a text window's colour array
; text window fields (docs/re/text.md)
W_ADV       equ 0x08
W_COLS      equ 0x0C
W_ROWS      equ 0x0E
W_QSIZE     equ 0x10
W_ORGCOL    equ 0x28
W_ORGROW    equ 0x2A
W_VIEWCOLS  equ 0x2C
W_PEN       equ 0x30            ; was the current column, now px
W_ROW       equ 0x32
W_COLOUR    equ 0x38
W_DELAY     equ 0x3E
W_WAIT      equ 0x40
W_QUEUE     equ 0x44
W_QCOUNT    equ 0x48
W_QREAD     equ 0x4C
W_VRAM      equ 0x54
W_CELLS     equ 0x58

; ---- hook sites ----
.org 0x80015D54                 ; han2zen (numbers), debug lists, shtext: ASCII stays ASCII
    jal     STRCPY
.org 0x800242E8
    jal     STRCPY
.org 0x80032EA4
    jal     STRCPY

.org 0x8005ACB4 + 3 * 8         ; date on the status panel, records of icon, palette, x, y: "/" for the month sign ...
    .halfword 27                ; (tools/icons.py NEW)
.org 0x8005ACB4 + 6 * 8 + 4
    .halfword 400               ; ... and the day sign, once the Sunday icon, off the screen

.org 0x800888A8                 ; birthday entry: "month" and "day" behind the numbers
    .asciiz "/"
.org 0x800888AC
    .asciiz " "

.org 0x8001A5EC                 ; text window: colour array + room for the half-filled cell
    jal     win_alloc

.org 0x8001A9DC                 ; %pX,Y: column -> px
    j       win_setpos
    nop

.org 0x8001AA14                 ; text window: one character
    jal     win_char
    move    a0, s0
    j       0x8001AAA0
    nop

.org 0x800209BC                 ; message box: text starts 8 px further left ...
    addiu   a1, zero, 0x0E
.org 0x80020CFC                 ; ... queue 1024 tokens (was 512) ...
    addiu   v0, zero, 0x400
.org 0x80020D10                 ; ... and is 19 cells wide (was 18)
    addiu   a3, zero, 19

.org 0x80016214                 ; message: one argument per line, an empty one takes no line (tools/pages.py)
    lw      a0, 0(s1)
    jal     msg_line
    addiu   s0, s0, 1
    sltu    v0, s0, s3
    bnez    v0, 0x80016214
    addiu   s1, s1, 4
    b       0x80016264
    addiu   a1, zero, 0x2CE
.org 0x80016370                 ; monologue: the same
    lw      a0, 0(s0)
    jal     msg_line
    addiu   s1, s1, 1
    sltu    v0, s1, s2
    bnez    v0, 0x80016370
    addiu   s0, s0, 4
    b       0x800163C0
    addiu   a1, zero, 0x2CE
.org 0x80016498                 ; monologue0: the same
    lw      a0, 0(s0)
    jal     msg_line
    addiu   s1, s1, 1
    sltu    v0, s1, s2
    bnez    v0, 0x80016498
    addiu   s0, s0, 4
    b       0x800164E8
    addiu   a1, zero, 0x2CE

.org 0x80020FC4                 ; list lines
    jal     str_list
.org 0x80024C0C                 ; speaker name
    jal     str_12
.org 0x80025BC4                 ; place name, two lines
    jal     str_12
.org 0x80032F24                 ; shtext
    jal     str_s4
.org 0x800339BC                 ; name-entry text
    jal     str_16

.org 0x80024BF0                 ; speaker name: no cut after 10 bytes
    slti    v0, v0, 0x7F
.org 0x80024C14
    jal     len_12
.org 0x80025BA0                 ; place name: no cut after 12 bytes
    slti    v0, v0, 0x7F
.org 0x80025BD0
    jal     len_12
.org 0x80024C34                 ; speaker name: centred by its px, not by whole 12 px cells ...
    lui     v0, hi(last_px)
    lhu     v0, lo(last_px)(v0)
    nop
.org 0x80025BF4                 ; ... and the place name
    lui     v0, hi(last_px)
    lhu     v0, lo(last_px)(v0)
    nop
.org 0x800222A0                 ; openexselect: widest line in px, not bytes
    jal     exselect_copy
.org 0x800222E0                 ; ... up to 15 cells (was 14)
    sltiu   v0, s6, 0x10
.org 0x800222EC
    addiu   s6, zero, 0x0F
.org 0x80032EE8
    jal     shtext_alloc
.org 0x80033944
    jal     inpname_alloc
.org 0x800343D0                 ; name entry: the letter picked, v1, goes to *a1 (the delay slot stores it too)
    jal     inp_letter

; ---- characters and strings ----
.org OLDDRAW

; a0 = code -> v0 = code, full-width digits and letters as ASCII. Clobbers v1.
narrow:
    li      v1, 0x824F          ; addiu can't subtract it: the immediate is signed
    subu    v1, a0, v1
    sltiu   v0, v1, 10
    bnez    v0, @@done
    addiu   v0, v1, 0x30
    addiu   v1, v1, 0x824F-0x8260
    sltiu   v0, v1, 26
    bnez    v0, @@done
    addiu   v0, v1, 0x41
    addiu   v1, v1, 0x8260-0x8281
    sltiu   v0, v1, 26
    bnez    v0, @@done
    addiu   v0, v1, 0x61
    move    v0, a0
@@done:
    jr      ra
    nop

; a0 = code (narrowed), a1 = cell advance -> v0 = advance in px. Clobbers v1.
advance:
    addiu   v1, a0, -0x20
    sltiu   v0, v1, 0x60
    beqz    v0, @@wide
    li      v0, 15              ; only the name-entry grid has cells this wide: its letters stay in columns
    beq     a1, v0, @@wide
    nop
    la      v0, font_width
    addu    v0, v0, v1
    lbu     v0, 0(v0)
    jr      ra
    nop
@@wide:
    jr      ra
    move    v0, a1

; Draw a glyph (fill 15, outline 5, as the game does) into a strip of ROWS * 16 bytes (32 px, 4bpp).
; a0 = code, a1 = strip, a2 = x in the strip, a3 = cell advance -> v0 = advance
draw:
    addiu   sp, sp, -0x28
    sw      ra, 0x24(sp)
    sw      s0, 0x10(sp)
    sw      s1, 0x14(sp)
    sw      s2, 0x18(sp)
    sw      s3, 0x1C(sp)
    sw      s4, 0x20(sp)
    move    s1, a1
    move    s2, a2
    move    s3, a3
    jal     narrow
    nop
    move    s4, v0
    addiu   v1, s4, -0x20
    sltiu   v0, v1, 0x60
    beqz    v0, @@wide
    move    s0, zero
    sll     t0, v1, 3           ; * 11
    sll     t1, v1, 1
    addu    t0, t0, t1
    addu    t0, t0, v1
    la      s0, font_rows
    b       @@rows
    addu    s0, s0, t0
@@wide:
    jal     GLYPH_PTR
    move    a0, s4
    move    s0, v0
@@rows:
    sltiu   t9, s4, 0x80        ; t9 = 1: one byte per row
    li      t8, 11              ; rows left
    li      t6, 0x555
    li      t7, 0x5F5
@@row:
    lbu     t0, 0(s0)
    bnez    t9, @@narrowrow
    sll     t0, t0, 8
    lbu     t1, 1(s0)
    addiu   s0, s0, 1
    or      t0, t0, t1
@@narrowrow:
    addiu   s0, s0, 1
    beqz    t0, @@nextrow
    move    t1, s2              ; x
@@col:
    andi    v0, t0, 0x8000
    beqz    v0, @@nextcol
    andi    t2, t1, 7
    sll     t2, t2, 2           ; bit shift inside the word
    li      t3, 31
    subu    t3, t3, t2
    srl     t4, t1, 3
    sll     t4, t4, 2
    addu    t4, t4, s1          ; word on the glyph row's top outline
    sllv    a0, t6, t2
    srl     a1, t6, 1
    srlv    a1, a1, t3          ; spill into the next word (0x555 >> (32 - shift))
    sllv    a2, t7, t2
    srl     a3, t7, 1
    srlv    a3, a3, t3
    lw      v0, 0(t4)
    lw      v1, 4(t4)
    or      v0, v0, a0
    or      v1, v1, a1
    sw      v0, 0(t4)
    sw      v1, 4(t4)
    lw      v0, 16(t4)
    lw      v1, 20(t4)
    or      v0, v0, a2
    or      v1, v1, a3
    sw      v0, 16(t4)
    sw      v1, 20(t4)
    lw      v0, 32(t4)
    lw      v1, 36(t4)
    or      v0, v0, a0
    or      v1, v1, a1
    sw      v0, 32(t4)
    sw      v1, 36(t4)
@@nextcol:
    sll     t0, t0, 1
    andi    t0, t0, 0xFFFF
    bnez    t0, @@col
    addiu   t1, t1, 1
@@nextrow:
    addiu   t8, t8, -1
    bnez    t8, @@row
    addiu   s1, s1, 16
    move    a0, s4
    jal     advance
    move    a1, s3
    lw      ra, 0x24(sp)
    lw      s0, 0x10(sp)
    lw      s1, 0x14(sp)
    lw      s2, 0x18(sp)
    lw      s3, 0x1C(sp)
    lw      s4, 0x20(sp)
    jr      ra
    addiu   sp, sp, 0x28

; Upload the strip's first 16 px to VRAM. a0 = x, a1 = y (halfword units), a2 = strip
upload:
    addiu   sp, sp, -0x20
    sw      ra, 0x1C(sp)
    sh      a0, 0x10(sp)
    sh      a1, 0x12(sp)
    li      v0, 4
    sh      v0, 0x14(sp)
    li      v0, ROWS
    sh      v0, 0x16(sp)
    lw      v0, 0xAB8(gp)
    nop
    addiu   v0, v0, 1
    sltiu   v1, v0, 50
    bnez    v1, @@slot
    nop
    sw      a2, 0x18(sp)        ; LoadImage only queues the slot's address: let the GPU read all 50 before reusing them
    jal     DRAWSYNC            ; (a box is up to ~150 uploads in one frame; tools/debug/uploads.lua)
    move    a0, zero
    lw      a2, 0x18(sp)
    move    v0, zero
@@slot:
    sw      v0, 0xAB8(gp)
    li      v1, 204
    multu   v0, v1
    mflo    v0
    la      a1, UPLOADS
    addu    a1, a1, v0
    move    t0, a1
    li      t1, ROWS
@@copy:
    lw      v0, 0(a2)
    lw      v1, 4(a2)
    sw      v0, 0(t0)
    sw      v1, 4(t0)
    addiu   a2, a2, 16
    addiu   t1, t1, -1
    bnez    t1, @@copy
    addiu   t0, t0, 8
    jal     LOADIMAGE
    addiu   a0, sp, 0x10
    lw      ra, 0x1C(sp)
    nop
    jr      ra
    addiu   sp, sp, 0x20

; Drop the strip's first a1 px (8..16). a0 = strip
shift:
    sll     t0, a1, 2
    addiu   t0, t0, -33         ; bits - 1, after one whole word
    li      t1, 31
    subu    t1, t1, t0          ; 32 - bits
    li      t9, ROWS
@@row:
    lw      t2, 4(a0)
    lw      t3, 8(a0)
    lw      t4, 12(a0)
    srl     t5, t2, 1
    srlv    t5, t5, t0
    sllv    t6, t3, t1
    or      t5, t5, t6
    sw      t5, 0(a0)
    srl     t5, t3, 1
    srlv    t5, t5, t0
    sllv    t6, t4, t1
    or      t5, t5, t6
    sw      t5, 4(a0)
    srl     t5, t4, 1
    srlv    t5, t5, t0
    sw      t5, 8(a0)
    sw      zero, 12(a0)
    addiu   t9, t9, -1
    bnez    t9, @@row
    addiu   a0, a0, 16
    jr      ra
    nop

; Clear a strip (and the word behind it, which draw touches). a0 = strip
clear:
    addiu   t0, a0, ROWS*16
@@loop:
    sw      zero, 0(a0)
    bne     a0, t0, @@loop
    addiu   a0, a0, 4
    jr      ra
    nop

; Next character of a string. a0 = pointer -> v0 = code (0 = end), a0 advanced. Clobbers v1, t0, t1.
next:
    lbu     v0, 0(a0)
    nop
    beqz    v0, @@ret
    sltiu   v1, v0, 0x80
    bnez    v1, @@ret
    addiu   a0, a0, 1
    sltiu   v1, v0, 0xA0
    bnez    v1, @@pair
    sltiu   v1, v0, 0xE0
    beqz    v1, @@pair
    addiu   v0, v0, -0x20       ; half-width kana
    srl     v1, v0, 5
    sll     v1, v1, 2
    la      t0, KANA_TBL
    addu    t0, t0, v1
    lw      t0, 0(t0)
    andi    v1, v0, 0x1F
    sll     v1, v1, 1
    addu    t0, t0, v1
    lbu     v0, 0(t0)
    lbu     v1, 1(t0)
    sll     v0, v0, 8
    jr      ra
    or      v0, v0, v1
@@pair:
    lbu     v1, 0(a0)
    addiu   a0, a0, 1
    sll     v0, v0, 8
    jr      ra
    or      v0, v0, v1
@@ret:
    jr      ra
    nop

; Cells a string fills. a0 = string, a1 = cell advance -> v0
cells:
    addiu   sp, sp, -0x20
    sw      ra, 0x1C(sp)
    sw      s0, 0x10(sp)
    sw      s1, 0x14(sp)
    sw      s2, 0x18(sp)
    move    s0, a0
    move    s1, a1
    move    s2, zero
@@loop:
    jal     next
    move    a0, s0
    beqz    v0, @@end
    move    s0, a0
    jal     narrow
    move    a0, v0
    move    a0, v0
    jal     advance
    move    a1, s1
    b       @@loop
    addu    s2, s2, v0
@@end:
    lui     v0, hi(last_px)
    sw      s2, lo(last_px)(v0) ; the ovals centre by this
    addu    v0, s2, s1
    addiu   v0, v0, -1
    divu    v0, s1
    mflo    v0
    lw      ra, 0x1C(sp)
    lw      s0, 0x10(sp)
    lw      s1, 0x14(sp)
    lw      s2, 0x18(sp)
    jr      ra
    addiu   sp, sp, 0x20

last_px:                        ; width of the last string measured by cells
    .word 0

; Draw a string into a row of VRAM cells. a0 = x, a1 = y, a2 = string, a3 = cell advance -> v0 = cells
S_STRIP     equ 0x10
S_FRAME     equ 0x108
str_list:
    lbu     a3, 0x1C(s2)
    b       str
    nop
str_12:
    b       str
    li      a3, 12
str_16:
    b       str
    li      a3, 16
str_s4:
    andi    a3, s4, 0xFF
str:
    addiu   sp, sp, -S_FRAME
    sw      ra, 0x100(sp)
    sw      s0, 0xE8(sp)
    sw      s1, 0xEC(sp)
    sw      s2, 0xF0(sp)
    sw      s3, 0xF4(sp)
    sw      s4, 0xF8(sp)
    sw      s5, 0xFC(sp)
    move    s0, a2
    move    s1, a0
    move    s2, a1
    move    s3, a3
    move    s4, zero            ; x in the strip
    move    s5, zero            ; cells done
    jal     clear
    addiu   a0, sp, S_STRIP
@@loop:
    jal     next
    move    a0, s0
    beqz    v0, @@end
    move    s0, a0
    move    a0, v0
    addiu   a1, sp, S_STRIP
    move    a2, s4
    jal     draw
    move    a3, s3
    addu    s4, s4, v0
    sltu    v0, s4, s3
    bnez    v0, @@loop
    nop
    move    a0, s1
    move    a1, s2
    jal     upload
    addiu   a2, sp, S_STRIP
    addiu   a0, sp, S_STRIP
    jal     shift
    move    a1, s3
    subu    s4, s4, s3
    addiu   s1, s1, 4
    b       @@loop
    addiu   s5, s5, 1
@@end:
    beqz    s4, @@ret
    move    a0, s1
    move    a1, s2
    jal     upload
    addiu   a2, sp, S_STRIP
    addiu   s5, s5, 1
@@ret:
    move    v0, s5
    lw      ra, 0x100(sp)
    lw      s0, 0xE8(sp)
    lw      s1, 0xEC(sp)
    lw      s2, 0xF0(sp)
    lw      s3, 0xF4(sp)
    lw      s4, 0xF8(sp)
    lw      s5, 0xFC(sp)
    jr      ra
    addiu   sp, sp, S_FRAME

; strlen replacement for callers that halve it into 12 px cells. a0 = string
len_12:
    addiu   sp, sp, -0x18
    sw      ra, 0x10(sp)
    jal     cells
    li      a1, 12
    lw      ra, 0x10(sp)
    sll     v0, v0, 1
    jr      ra
    addiu   sp, sp, 0x18

; openexselect copies each line (s0) and keeps the longest length in s2
exselect_copy:
    addiu   sp, sp, -0x18
    sw      ra, 0x10(sp)
    jal     STRCPY
    nop
    jal     len_12
    move    a0, s0
    move    s2, v0
    lw      ra, 0x10(sp)
    nop
    jr      ra
    addiu   sp, sp, 0x18

; shtext: s0 = text, s4 = advance, s1 = cells to show
shtext_alloc:
    addiu   sp, sp, -0x18
    sw      ra, 0x10(sp)
    move    a0, s0
    jal     cells
    andi    a1, s4, 0xFF
    move    s1, v0
    lw      ra, 0x10(sp)
    addiu   sp, sp, 0x18
    j       VRAM_ALLOC
    move    a0, s1

; name entry: text pointer in the caller's 0x28(sp), s0 = cells, s1 = byte length (2 per cell)
inpname_alloc:
    lw      a0, 0x28(sp)
    addiu   sp, sp, -0x18
    sw      ra, 0x10(sp)
    jal     cells
    li      a1, 16
    move    s0, v0
    sll     s1, v0, 1
    lw      ra, 0x10(sp)
    addiu   sp, sp, 0x18
    j       VRAM_ALLOC
    move    a0, s0

; name entry: v1 = letter picked (full width), a1 = where the script reads it, a0 = sound to play
inp_letter:
    addiu   sp, sp, -0x18
    sw      ra, 0x10(sp)
    sw      a0, 0x14(sp)
    jal     narrow
    move    a0, v1
    la      t0, inp_marks
@@loop:
    lhu     v1, 0(t0)
    nop
    beqz    v1, @@done
    addiu   t0, t0, 4
    bne     v1, v0, @@loop
    nop
    lhu     v0, -2(t0)
@@done:
    lw      ra, 0x10(sp)
    lw      a0, 0x14(sp)
    sw      v0, 0(a1)
    j       0x8001C408          ; the sound call this replaced
    addiu   sp, sp, 0x18
    .align  4
inp_marks:                      ; full-width code, ASCII
    .halfword 0x8140, " ", 0x8144, ".", 0x8143, ",", 0x817C, "-", 0x8166, "'", 0x8195, "&", 0x8149, "!", 0x8148, "?", 0, 0

; message, monologue: "%m" (new line, or wait on row 3) and the string to the text window; nothing for "". a0 = string
msg_line:
    addiu   sp, sp, -0x18
    lbu     v0, 0(a0)
    sw      ra, 0x10(sp)
    beqz    v0, @@ret
    sw      a0, 0x14(sp)
    lui     a3, 0x8009
    jal     @@send
    addiu   a3, a3, -0x7F40     ; "%m"
    jal     @@send
    lw      a3, 0x14(sp)
@@ret:
    lw      ra, 0x10(sp)
    nop
    jr      ra
    addiu   sp, sp, 0x18
@@send:
    lui     a0, 0x8009
    lw      a0, -0x7354(a0)     ; window object, its first word = message handler
    li      a1, 0x2CE
    lw      v0, 0(a0)
    nop
    jr      v0
    move    a2, zero

.if org() > OLDDRAW_END
    .error "string code runs into live code"
.endif

; ---- font and text window ----
.org GREEK
    .incbin FONT_BIN
    .align 4

; Text window: colour array with CACHE + 4 bytes behind it. a1 = size
win_alloc:
    addiu   sp, sp, -0x18
    sw      ra, 0x10(sp)
    sw      a1, 0x14(sp)
    move    a0, zero
    jal     MALLOC
    addiu   a1, a1, CACHE+4
    beqz    v0, @@ret
    lw      a1, 0x14(sp)
    nop
    addu    a1, a1, v0
    sw      zero, CACHE(a1)
@@ret:
    lw      ra, 0x10(sp)
    nop
    jr      ra
    addiu   sp, sp, 0x18

; a0 = window -> v0 = its half-filled cell; CACHE(v0) = 1 + the cell it belongs to
win_cache:
    lhu     v0, W_ROWS(a0)
    lhu     v1, W_COLS(a0)
    nop
    multu   v0, v1
    lw      v1, W_CELLS(a0)
    mflo    v0
    sll     v0, v0, 2
    jr      ra
    addu    v0, v0, v1

; s0 = window, a3 = token
win_setpos:
    lbu     v0, 0(a3)
    lhu     v1, W_ADV(s0)
    nop
    multu   v0, v1
    lbu     v0, 1(a3)
    mflo    v1
    sh      v0, W_ROW(s0)
    sh      v1, W_PEN(s0)
    jal     win_cache           ; ra is saved by the hooked function
    move    a0, s0
    j       0x8001AA9C
    sw      zero, CACHE(v0)

; Px from the token after the one being read up to the next space or control code. a0 = window -> v0
word:
    addiu   sp, sp, -0x28
    sw      ra, 0x20(sp)
    sw      s0, 0x10(sp)
    sw      s1, 0x14(sp)
    sw      s2, 0x18(sp)
    sw      s3, 0x1C(sp)
    move    s0, a0
    lhu     s1, W_QCOUNT(s0)
    lhu     s2, W_QREAD(s0)
    move    s3, zero
@@loop:
    addiu   s1, s1, -1
    blez    s1, @@end
    addiu   s2, s2, 1
    lhu     v0, W_QSIZE(s0)
    lw      v1, W_QUEUE(s0)
    bne     s2, v0, @@noring
    nop
    move    s2, zero
@@noring:
    sll     v0, s2, 2
    addu    v0, v0, v1
    lw      a0, 0(v0)
    nop
    srl     v0, a0, 24
    bnez    v0, @@end
    xori    v0, a0, 0x20
    beqz    v0, @@end
    ori     v0, zero, 0x8140
    beq     a0, v0, @@end
    nop
    jal     narrow
    nop
    lhu     a1, W_ADV(s0)
    jal     advance
    move    a0, v0
    b       @@loop
    addu    s3, s3, v0
@@end:
    move    v0, s3
    lw      ra, 0x20(sp)
    lw      s0, 0x10(sp)
    lw      s1, 0x14(sp)
    lw      s2, 0x18(sp)
    lw      s3, 0x1C(sp)
    jr      ra
    addiu   sp, sp, 0x28

; Text window: draw one character token. a0 = window, a3 = token -> v0 = 1 consumed, 0 = call again (line was full)
; Letters that don't finish a cell cost no delay, so English types at about the speed of the Japanese.
; A space before a word that doesn't fit becomes the line break.
W_STRIP     equ 0x10
W_FRAME     equ 0x118
win_char:
    addiu   sp, sp, -W_FRAME
    sw      ra, 0x110(sp)
    sw      s0, 0xE8(sp)
    sw      s1, 0xEC(sp)
    sw      s2, 0xF0(sp)
    sw      s3, 0xF4(sp)
    sw      s4, 0xF8(sp)
    sw      s5, 0xFC(sp)
    sw      s6, 0x100(sp)
    sw      s7, 0x104(sp)
    move    s0, a0
    move    s1, a3
    lhu     s2, W_ADV(s0)
    lhu     v0, W_VIEWCOLS(s0)
    lhu     s4, W_PEN(s0)
    multu   v0, s2
    lhu     s5, 0(s1)           ; code
    mflo    s3                  ; line width, px
    li      v0, 0x20
    bne     s5, v0, @@fits
    nop
    jal     word
    move    a0, s0
    addu    v0, v0, s4
    addiu   v0, v0, 4           ; the space itself
    sltu    v0, s3, v0
    beqz    v0, @@fits
    lui     v0, 0x0F00
    sw      v0, 0(s1)           ; not a character any more: no delay
    b       @@newline
    li      s7, 1
@@fits:
    jal     narrow
    move    a0, s5
    move    a0, v0
    jal     advance
    move    a1, s2
    addu    v0, v0, s4
    sltu    v0, s3, v0
    beqz    v0, @@draw
    move    s7, zero
@@newline:
    lhu     v0, W_ROW(s0)
    sh      zero, W_PEN(s0)
    addiu   v0, v0, 1
    sh      v0, W_ROW(s0)
    b       @@ret
    move    v0, s7
@@draw:
    divu    s4, s2
    mflo    s6                  ; cell
    mfhi    s7                  ; px inside it
    jal     clear
    addiu   a0, sp, W_STRIP
    move    a0, s5
    addiu   a1, sp, W_STRIP
    move    a2, s7
    jal     draw
    move    a3, s2
    move    s5, v0              ; advance
    jal     win_cache
    move    a0, s0
    beqz    s4, @@nocache       ; start of a line: nothing to the left
    sw      v0, 0x108(sp)
    lw      v1, CACHE(v0)
    addiu   t0, s6, 1
    bne     v1, t0, @@nocache
    addiu   t0, sp, W_STRIP
    li      t1, ROWS
@@merge:
    lw      t2, 0(v0)
    lw      t3, 4(v0)
    lw      t4, 0(t0)
    lw      t5, 4(t0)
    or      t2, t2, t4
    or      t3, t3, t5
    sw      t2, 0(t0)
    sw      t3, 4(t0)
    addiu   v0, v0, 8
    addiu   t1, t1, -1
    bnez    t1, @@merge
    addiu   t0, t0, 16
@@nocache:
    jal     win_cell
    nop
    addu    v0, s4, s5
    sh      v0, W_PEN(s0)
    addu    s7, s7, s5
    sltu    v0, s7, s2
    beqz    v0, @@nextcell
    lui     v0, 0x0F00
    b       @@keep
    sw      v0, 0(s1)           ; same cell: no delay
@@nextcell:
    lhu     v0, W_DELAY(s0)
    addiu   a0, sp, W_STRIP
    sh      v0, W_WAIT(s0)
    jal     shift
    move    a1, s2
    addiu   s6, s6, 1
    beq     s7, s2, @@keep      ; ends on the cell edge: only the outline spills, the next glyph brings it
    nop
    jal     win_cell
    nop
@@keep:
    lw      v0, 0x108(sp)
    addiu   v1, s6, 1
    sw      v1, CACHE(v0)
    addiu   t0, sp, W_STRIP
    li      t1, ROWS
@@save:
    lw      t2, 0(t0)
    lw      t3, 4(t0)
    sw      t2, 0(v0)
    sw      t3, 4(v0)
    addiu   v0, v0, 8
    addiu   t1, t1, -1
    bnez    t1, @@save
    addiu   t0, t0, 16
    li      v0, 1
@@ret:
    lw      ra, 0x110(sp)
    lw      s0, 0xE8(sp)
    lw      s1, 0xEC(sp)
    lw      s2, 0xF0(sp)
    lw      s3, 0xF4(sp)
    lw      s4, 0xF8(sp)
    lw      s5, 0xFC(sp)
    lw      s6, 0x100(sp)
    lw      s7, 0x104(sp)
    jr      ra
    addiu   sp, sp, W_FRAME

; Show win_char's strip as cell s6 of the current row, in the current colour. Uses win_char's frame.
win_cell:
    lh      t0, W_ORGROW(s0)
    lh      v0, W_ROW(s0)
    lh      t1, W_ORGCOL(s0)
    addu    t0, t0, v0          ; row
    addu    t1, t1, s6          ; column
    lhu     v0, W_COLS(s0)
    nop
    sltu    v1, t1, v0
    beqz    v1, @@ret           ; outline past the last column
    multu   t0, v0
    lw      a0, W_COLOUR(s0)
    lw      a1, W_CELLS(s0)
    andi    v0, a0, 0xF8        ; 24-bit colour -> 15-bit
    srl     v0, v0, 3
    srl     v1, a0, 6
    andi    v1, v1, 0x3E0
    or      v0, v0, v1
    srl     v1, a0, 9
    andi    v1, v1, 0x7C00
    or      v0, v0, v1
    mflo    v1
    addu    v1, v1, t1
    sll     v1, v1, 2
    addu    v1, v1, a1
    sw      v0, 0(v1)
    lw      v0, W_VRAM(s0)
    sll     t0, t0, 2
    addu    v0, v0, t0
    lw      a1, 0(v0)
    sll     t1, t1, 2
    andi    a0, a1, 0xFFFF
    addu    a0, a0, t1
    srl     a1, a1, 16
    j       upload
    addiu   a2, sp, W_STRIP
@@ret:
    jr      ra
    nop

.if org() > GREEK_END
    .error "text window code runs into the kanji"
.endif
.close
