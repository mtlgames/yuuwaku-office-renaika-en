; String viewer hook (words in viewer.lua). The `message` table entry points here; a0=count, a1=string pointers.
; 0x8000C400: page arg count (0 = off), shown-page counter, then the pointers. "\x0c" (wait) calls pass through.
; armips tools/debug/msghook.asm  -> work/msghook.bin
.psx
.create "work/msghook.bin", 0x8000C300
    lw      t0, 0(a1)
    li      t3, 0x8000C400
    lbu     t1, 0(t0)
    li      t2, 0x0C
    beq     t1, t2, @@orig
    nop
    lw      t4, 0(t3)
    lw      t5, 4(t3)
    beqz    t4, @@orig
    addiu   t5, t5, 1
    sw      t5, 4(t3)
    move    a0, t4
    addiu   a1, t3, 8
@@orig:
    j       0x800160C8
    nop
.close
