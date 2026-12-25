; Source of the words in warp.lua. exec native's `jal strcpy` (0x800592D4) is pointed here; a0=dest, a1=name.
; Table at 0x8000C200: five 32-byte entries {match[16], replacement[16]}; an entry is used once, in table order.
; armips tools/debug/hook.asm  -> work/hook.bin
.psx
.create "work/hook.bin", 0x8000C000
    li      t0, 0x8000C200
    li      t4, 5
@@entry:
    move    t5, a1
    move    t6, t0
@@cmp:
    lbu     t1, 0(t5)
    lbu     t2, 0(t6)
    addiu   t5, t5, 1
    bne     t1, t2, @@next
    addiu   t6, t6, 1
    bnez    t1, @@cmp
    nop
    sb      zero, 0(t0)
    j       0x80057D5C          ; strcpy
    addiu   a1, t0, 16
@@next:
    addiu   t4, t4, -1
    bnez    t4, @@entry
    addiu   t0, t0, 32
    j       0x80057D5C
    nop
.close
