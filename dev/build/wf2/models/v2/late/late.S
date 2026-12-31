# late.S - decides once per picture whether the drawing jobs shall make their own index lists (switch bit 40 of filt.bin). They save time of the graphics chip and cost time of the SPEs,
# so they are only worth it while the chip has not much time left. Measured: how long the chip had nothing to do before it gets the next picture.
#   lists on  -> off: the chip had late_set[0] or more left, late_set[2] pictures one behind the other
#   lists off -> on : the chip had less than late_set[1] left (0 when it still works on the picture before), at once
# Without the lists the chip needs up to about 2 ms more, therefore the two limits are so far away from each other.
# late_fin:  3e5448 in the game's handler of the chip's interrupt (3e5410), in place of stw r31,-18200(r4) = one more picture is finished
# late_note: 3c60a8 in 3c6024 = the drawing thread begins a picture, in place of a lwsync. r0, r3 .. r12, cr0 are free there, the return address was saved at 3c602c
# LATEW = 16 bytes of work memory (0 at the start): time when the chip was finished (79800 = 1 ms); how much time it had left before the last picture (only to look at); pictures in a row; 0 = lists on, 8 = off
# The jobs read the answer behind the note of the filter in the command memory of the picture before (pool + 36f088, more than 3 = off; idle() in filt.c, lit.c). Both ways draw the same picture
    .text
    .balign 16
    .globl late_set
late_set:                           # may be changed in the running game
    .long   240000                  # 3.0 ms (ffffffff = lists always on)
    .long   40000                   # 0.5 ms
    .long   16                      # pictures
    .long   0
    .globl late_fin
late_fin:
    mftb    5
    lis     6, (LATEW)@ha
    stw     5, (LATEW)@l(6)
    lwsync                          # the time has to be there before the number
    stw     31, -18200(4)           # e0b8e8, the displaced instruction
    blr
    .globl late_note
late_note:
    lis     3, 0xe1
    lis     7, (LATEW)@ha
    lwz     4, -0x471c(3)           # e0b8e4 = pictures given to the chip
    lwz     5, -0x4718(3)           # e0b8e8 = pictures it has finished
    addi    7, 7, (LATEW)@l
    lwsync
    lwz     6, 0(7)
    mftb    0
    subf    6, 6, 0                 # so long ago
    cmplw   4, 5
    beq     1f
    li      6, 0                    # it still works
1:  stw     6, 4(7)
    lis     3, late_set@ha
    addi    3, 3, late_set@l
    lwz     5, 8(7)
    lwz     4, 12(7)
    mr      8, 4
    cmpwi   4, 0
    bne     3f
    lwz     0, 0(3)                 # lists are on
    addi    5, 5, 1
    cmplw   6, 0
    bge     2f
    li      5, 0
2:  lwz     0, 8(3)
    cmplw   5, 0
    blt     4f
    li      5, 0
    li      4, 8
    b       4f
3:  lwz     0, 4(3)                 # lists are off
    cmplw   6, 0
    bge     4f
    li      4, 0
4:  stw     5, 8(7)
    stw     4, 12(7)
    lis     6, 0x194
    lwz     6, 0x7d00(6)            # 1947d00 = data of this picture
    addis   6, 6, 0xd
    lwz     6, -0x5af8(6)           # + ca508 = its command memory
    cmpwi   6, 0
    beq     5f                      # not there yet (pictures while the game starts)
    addis   6, 6, 0x37
    stw     4, -0xf78(6)            # + 36f088
    cmpwi   8, 0
    beq     5f
    li      0, 0                    # this picture was made without our lists: the note of the filter (memory taken by our lists, + 36f000, 128 bytes) is an old one and would be a wrong number for the next picture
    .irp    n, 0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88, 96, 104, 112, 120
    std     0, -0x1000 + \n(6)
    .endr
5:  lwsync                          # the displaced instruction
    blr
