# sup_h.S - entry of the quicker support point of a figure's cylinder (sup.c) and its constants.  
# SUPW = address of a switch word in memory (0 there = the original), --defsym SUPW=0 = always on
# 9c60f0: "stdu 1,-160(1)" becomes "b an_sup"; or, one jump less per call: the word at de4010 (first word of the descriptor of 9c60f0, its only use) becomes the address
# of an_sup, the second word (table pointer) stays.  Both ways work with the same code.
# To the original go: switch off, unaligned places, directions shorter than about 1e-16, infinite numbers and NaN in the direction
 .text
 .globl an_sup
an_sup:
 .if SUPW
 lis 11,SUPW@ha; lwz 11,SUPW@l(11); cmpwi 1,11,0; beq- 1,9f
 .endif
 or 12,3,4; lwz 9,0(4); or 12,12,5; lwz 10,4(4); andi. 12,12,15; bne- 9f
 rlwinm 8,9,5,27,27; clrlwi 9,9,1; rlwimi 8,10,6,26,26; clrlwi 10,10,1; add 12,9,10; addis 9,9,0x80; lis 11,0x2500; addis 10,10,0x80      # r8 = 16 * quarter
 cmplw 12,11; or 9,9,10; blt- 9f; cmpwi 1,9,0; blt- 1,9f        # sign of r9: one of the two is infinite or NaN
 lis 7,an_sk@ha; addi 7,7,an_sk@l; b an_sp
9: stdu 1,-160(1); b a9c60f4
 .align 4
an_sk:                         # layout: kt in sup.c
 .long 0xbe8930a3,0xbf7ffffe,0x3e8930a3,0xbe8930aa        # factors of the four comparisons, one row per quarter
 .long 0xbe8930a4,0x3f7ffffc,0x3e8930a3,0xbe8930aa
 .long 0xbe8930ab,0x3f7ffffe,0x3e893097,0xbe8930a9
 .long 0xbe89309f,0xbf7ffffc,0x3e8930a0,0xbe8930aa
 .long 0xb2800000,0xb3000000,0x32800000,0xb2800000        # half a step of each
 .long 0xb2800000,0x33000000,0x32800000,0xb2800000
 .long 0xb2800000,0x33000000,0x32800000,0xb2800000
 .long 0xb2800000,0xb3000000,0x32800000,0xb2800000
 .long 0x00010203,0x00010203,0x04050607,0x00010203        # divisor: |x| or |y|
 .long 0x00010203,0x04050607,0x04050607,0x00010203
 .long 0x00010203,0x04050607,0x04050607,0x00010203
 .long 0x00010203,0x00010203,0x04050607,0x00010203
 .long 0x04050607,0x04050607,0x10111213,0x04050607        # other number: |y| or -|x|
 .long 0x04050607,0x10111213,0x10111213,0x04050607
 .long 0x04050607,0x10111213,0x10111213,0x04050607
 .long 0x04050607,0x04050607,0x10111213,0x04050607
 .long 0x3f800000,0x3f5db3d7,0x3effffff,0x333bbd2e        # x of the corners: cosine of 0, 30, 60, 90 degrees as the game calculates it at its start (27fc008), with sign
 .long 0xbf800000,0xbf5db3d7,0xbeffffff,0x333bbd2e
 .long 0x3f800000,0x3f5db3d7,0x3effffff,0xb33bbd2e
 .long 0xbf800000,0xbf5db3d7,0xbeffffff,0xb33bbd2e
 .long 0x00000000,0x3f000000,0x3f5db3d7,0x3f800000        # y: sine (27fc018)
 .long 0x80000000,0x3f000000,0x3f5db3d7,0x3f800000
 .long 0x00000000,0xbf000000,0xbf5db3d7,0xbf800000
 .long 0x80000000,0xbf000000,0xbf5db3d7,0xbf800000
 .long 0x00000000,0x00000001,0x00000002,0x00000003        # number of the corner
 .long 0x00000006,0x00000005,0x00000004,0x00000003
 .long 0x00000000,0x0000000b,0x0000000a,0x00000009
 .long 0x00000006,0x00000007,0x00000008,0x00000009
 .long 0x00000000,0x00000000,0x00000000,0xbe8930aa        # one quotient (3e8930aa, x+ y-) that the original puts on the other side
 .long 0x00000000,0x00000000,0x00000000,0xb2800000
 .long 0x7f800000,0x7f800000,0x7f800000,0x80000000        # infinite = never
 .long 0x00010203,0x10111213,0x00010203,0x00010203        # 
