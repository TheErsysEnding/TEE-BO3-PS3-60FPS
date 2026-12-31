# regs.S (post): number of declared registers of small full-screen programs of the post-processing.
# The 4-tap program (320x180 -> 160x90 -> 80x45, half float pictures) declares 2 registers, so the chip works on about 880 pixels per pipe group at the same time: all their first reads, then all
# their second reads and so on.  That many pixels need more texels than the small picture memory of the chip holds, so every one of the four reads fetches the same texels from memory again.
# With more declared registers fewer pixels are in work at the same time, the calculation stays the same.  The number stands in the head of the program in main memory (word 0, byte 2),
# the game takes it from there for every draw.  This stub stands instead of the draw call of the first 4-tap pass (3d5470, "bl 3db9a8") and only looks at the head words.
# Only r0, r11, r12 and cr0 are used (free at the start of a function), all arguments go on to the game's function.
# NTAP, NBLUR: numbers for the 4-tap program and the two blur programs (0 = leave alone).  TEST: the words REGW (4-tap) and REGW+4 (blur) give another number: 0 = ours, 2 = the game's
.text
.globl reg_tap
.macro number mat, new, off
    lis 11,\mat@ha
    lwz 11,\mat@l(11)           # material
    cmpwi 11,0
    beq 9f
    lwz 11,24(11)               # set of techniques
    cmpwi 11,0
    beq 9f
    lwz 11,20(11)               # the one for flat pictures
    cmpwi 11,0
    beq 9f
    lwz 11,16(11)               # entry of the pixel program
    cmpwi 11,0
    beq 9f
    lwz 11,4(11)                # its head
    cmpwi 11,0
    beq 9f
.ifdef TEST
    lis 12,REGW@ha
    lwz 0,REGW+\off@l(12)       # number for the test, 0 = ours
    cmpwi 0,0
    bne 7f
    li 0,\new
7:  lwz 12,0(11)
    rlwinm 12,12,0,24,15        # head word without the number
    xoris 12,12,0x0f04
    cmpwi 12,0
    bne 9f
    lis 12,0x0f04
    rlwimi 12,0,8,16,23
    b 8f
.else
    lwz 12,0(11)
.endif
    lis 0,0x0f04
    ori 0,0,0x0200
    cmplw 12,0                  # only this head word (the game's: 2 registers)
    bne 9f
    addi 12,12,(\new-2)<<8
8:  stw 12,0(11)
9:
.endm
reg_tap:
.if NTAP
    number 0x1987218, NTAP, 0
.endif
.if NBLUR
    number 0x1987224, NBLUR, 4
    number 0x1987228, NBLUR, 4
.endif
    b a3db9a8
