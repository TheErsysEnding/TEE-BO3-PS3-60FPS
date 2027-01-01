# rep.S: the chip's pixel counters (reports) of the depth pass lie in the chip's own memory instead of the main memory.
# The depth pass counts the pixels of every surface (about 1,800 reports), the light passes skip a surface with the count 0 (a condition per surface).
# The chip waits 0.41 us for the answer of the main memory at every condition, for its own memory 0.13 us (measured with cmdbench.py).
# The numbers stay the same (8192..32767 = byte 20000..7ffff): only the memory object of the reports (method 1a8) is another one around every list of draws
# that the SPE programs have built. Nothing of the game draws into 0..bffff of the chip's memory (no picture of its table lies there, zero in all recordings).
# Repaired copy of mem/rep/rep.S by attack_rep (31 Dec): group of commands in one piece of the stream.
# REPW = work memory: +0 switch (1 = chip), +4 the same, held for one picture, +8 counter of the pictures
# LIVE = 1: with switch. LIVE = 0: always on, no work memory.
        .ifndef GROUP
        .set    GROUP,8
        .endif
        .text
        .globl  _start
_start:
# ---- instead of the first instruction of 3e57f0 (r3 = picture block, r4 = list): puts the jump into the finished commands of a list into the stream.
# THE WHOLE GROUP {object = chip, jump, scissor of a full list, object = main memory} MUST STAND IN ONE PIECE OF THE STREAM: when a piece of 16 KB is full, the game's
# function 403f0c begins the next one with a report 'the old piece is free again' (41ffb8, number 0..15) and waits for it in MAIN memory. Under the chip's object that
# report would be lost, the piece would never be free again and after 13 of them the game would wait for ever (attack_rep/t/t_fence.py). So the room is asked first.
        .globl  rep_list
rep_list:
        mflr    0
        std     0,16(1)
        stdu    1,-144(1)
        std     3,112(1)
        std     4,120(1)
        .if LIVE
        lis     9,REPW@ha
        lwz     10,REPW+4@l(9)
        cmpwi   10,0
        beq     2f
        .endif
        lwz     5,20(4)                 # no list: 3e57f0 joins nothing
        cmpwi   5,0
        beq     2f
        li      4,GROUP                 # 2 + 1 + 3 + 2 words; 3e57f0 asks for 3 words before the jump and before the scissor, both fits then
        bl      room
        cmpwi   3,0
        beq     2f
        lis     8,0xfeed                # the whole memory of the chip
        bl      object
        ld      3,112(1)
        ld      4,120(1)
        bl      orig
        lis     8,0xbad6
        ori     8,8,0x8000              # the report area of the main memory: as the game has set it, for its time stamps and its own reports
        bl      object
        addi    1,1,144
        ld      0,16(1)
        mtlr    0
        blr
2:      ld      3,112(1)
        ld      4,120(1)
        addi    1,1,144
        ld      0,16(1)
        mtlr    0
orig:   stdu    1,-0x80(1)              # the instruction that stood at 3e57f0
        b       a3e57f4
# ---- two words into the command stream: memory object of the reports = r8. The room for them is there
object: lis     5,0x2c8
        lwz     5,-0x2280(5)            # 2c7dd80
        lwz     3,8(5)
        lis     7,4
        ori     7,7,0x01a8
        stw     7,0(3)
        stw     8,4(3)
        addi    3,3,8
        stw     3,8(5)
        blr
# ---- room for r4 words in the stream: r3 = address (0 = none), r5 = the library's stream. The same test and call as everywhere in the game
room:   lis     5,0x2c8
        lwz     5,-0x2280(5)            # 2c7dd80
        lwz     3,8(5)
        lwz     6,4(5)
        slwi    7,4,2
        add     7,7,3
        cmplw   7,6
        blelr
        mflr    0
        std     0,16(1)
        stdu    1,-144(1)
        std     2,40(1)
        std     5,112(1)
        lwz     9,12(5)
        lwz     10,0(9)
        lwz     2,4(9)
        mr      3,5
        mtctr   10
        bctrl
        ld      2,40(1)
        ld      5,112(1)
        mr.     6,3
        li      3,0
        bne     1f
        lwz     3,8(5)
1:      addi    1,1,144
        ld      0,16(1)
        mtlr    0
        blr
# ---- in place of the call of 428a8c (sets the picture to draw into) in front of the clear of the scene.
# The counters of the movable models (own part, numbers 16384 + base .. + 4095) must read 'visible' when a model has not been counted. The SPE program writes ones
# into the main memory for that; here the chip fills the same 64 KB of its memory: a clear of 512 x 32 points with the value 1. All registers that are changed are
# written again by the game before its own clear directly behind.
        .globl  rep_fill
rep_fill:
        mflr    0
        std     0,16(1)
        stdu    1,-160(1)
        std     3,112(1)
        std     4,120(1)
        std     5,128(1)
        .if LIVE
        lis     9,REPW@ha
        lwz     10,REPW@l(9)
        stw     10,REPW+4@l(9)          # holds for this picture
        cmpwi   10,0
        beq     2f
        .endif
        li      4,(tabend-tab)/4
        bl      room
        cmpwi   3,0
        beq     2f
        lis     9,0x194
        lwz     9,0x7d00(9)             # picture block
        addis   9,9,0xe
        lwz     8,-0x5388(9)            # +dac78: 0 or 12288 = first number of this picture
        addi    8,8,0x4000
        slwi    8,8,4                   # 16 bytes per report
        bcl     20,31,3f
3:      mflr    9
        addi    9,9,tab-3b-4
        li      7,(tabend-tab)/4
        mtctr   7
        addi    6,3,-4
4:      lwzu    7,4(9)
        stwu    7,4(6)
        bdnz    4b
        stw     8,tabo-tab(3)
        addi    6,6,4
        stw     6,8(5)
        .if LIVE
        lis     9,REPW@ha
        lwz     10,REPW+8@l(9)
        addi    10,10,1
        stw     10,REPW+8@l(9)
        .endif
2:      ld      3,112(1)
        ld      4,120(1)
        ld      5,128(1)
        addi    1,1,160
        ld      0,16(1)
        mtlr    0
        b       a428a8c
tab:    .long   0x40194,0xfeed0000              # colour picture in the chip's memory
        .long   0x40220,1                       # one colour picture
        .long   0x180208,0x09090148,0x800       # linear, 8:8:8:8, bytes per row
tabo:   .long   0,0x01260000,0,0x40             # place of the counters; depth picture and second colour picture as the game has them
        .long   0x4022c,0x1400
        .long   0x402b8,0                       # window offset: the list of the second half of the sun map leaves 1024 rows here (found by attack_rep)
        .long   0x80200,0x02000000,0x00200000   # 512 x 32
        .long   0x808c0,0x02000000,0x00200000
        .long   0x40324,0x01010101              # all four colour channels
        .long   0x41d90,1                       # value of the clear
        .long   0x41d94,0xf0                    # clear, colour only
tabend:
