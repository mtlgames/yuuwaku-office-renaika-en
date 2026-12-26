; Coverage viewer hook (words in cover.lua). The `message` table entry points here; a0 = count, a1 = string pointers.
; 0x8000C400: argument count (0 = off), calls shown, native to call, native for the wait that follows ("\x0c", 0 = the
; game's own; called with one argument 0, like selyesno in the scripts), then the pointers.
; armips tools/debug/coverhook.asm  -> work/coverhook.bin
.psx
.create "work/coverhook.bin", 0x8000C300
    lw      t0, 0(a1)
    li      t3, 0x8000C400
    lbu     t1, 0(t0)
    lw      t4, 0(t3)
    li      t2, 0x0C
    beqz    t4, @@orig
    nop
    beq     t1, t2, @@wait
    lw      t5, 4(t3)
    lw      t9, 8(t3)
    addiu   t5, t5, 1
    sw      t5, 4(t3)
    move    a0, t4
    jr      t9
    addiu   a1, t3, 0x10
@@wait:
    lw      t9, 12(t3)
    nop
    beqz    t9, @@orig
    nop
    sw      zero, 12(t3)
    addiu   a0, zero, 1
    jr      t9
    addiu   a1, t3, 12
@@orig:
    j       0x800160C8
    nop
.close
