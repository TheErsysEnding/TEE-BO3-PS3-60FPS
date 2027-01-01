# The second walk over the tree of display elements (796e40 calls itself for the children): it draws them.  In a normal picture it visits 531 elements, 306 of them are invisible,
# most of the others are white and only pass their recorded quads on.  The old way computes four colours in floating point for every element (each number goes through the memory
# and the processor waits for it), turns, moves and scales matrices for elements that never look at a matrix, and saves 40 registers for every level of the tree.
# Here:
#  - one loop with a small stack of its own walks through the tree;
#  - opacity and colours are looked at as whole numbers; factors are computed only when an element has a colour or opacity of its own and something below it needs them;
#  - the matrices are computed only when a function that reads them is called (796580 and 796c68 are then called in the same order as before);
#  - elements with a 3D window or a number of their own go the old way (place 7978ac: the old function comes back after this one element);
#  - the elements lie one after the other in the pool in most cases, so the one after the next two is fetched into the cache early.
#  r3 = number of the player, r4 = first element, r5 = root element, r6 = structure of the root, r7 = Lua state, f1..f4 = colour of the parent
# r16..r18 = distances for the cache, r19 = flags of special elements, r20 = list of quads, r21 = 7fff7fff, r22 = kind of the level (1: its colour is not white, 2: its opacity is
# not full), r23 = its colour (16 bytes), r24 = open elements whose matrix is not made yet, r25 = e3e160, r26 = player, r27 = Lua state, r28 = structure of the root, r29 = root
# element, r30 = top of the stack, r31 = element
 .text
 .align 4
 .set FR,896
 .set SAVE,128
 .set DONE,120                   # 1 = the old function has come back after one element
 .set TMP,256
 .set LEV,272                    # open elements: 8 bytes each (element, notes)
 .set PLACES,24
 .set COL,464                    # colours of the levels: 16 bytes each, 25 places
 .set LR1,864
 .set LR2,872
 .set AHEAD,3*288
# notes of an open element: 1, 2 = kind of its own level, 4 = its children have a colour of their own, 8 = moved, turned or scaled, 16 = the matrix is made
 .globl dr_walk
dr_walk: cmpwi 4,0
 lis 12,0x79
 beqlr
 lfs 0,0x6e38(12)                # 1.0
 lfs 5,0x6e30(12)                # 0.0
 fcmpu 0,4,0
 fcmpu 1,4,5
 fcmpu 5,1,0
 fcmpu 6,2,0
 fcmpu 7,3,0
 bgt 0,dr_old                    # the tests with whole numbers below are right only for 0 < opacity of the parent <= 1
 bng 1,dr_old
 mflr 0
 stdu 1,-FR(1)
 crand 22,22,26
 std 16,SAVE(1)
 std 17,SAVE+8(1)
 std 18,SAVE+16(1)
 std 19,SAVE+24(1)
 crand 22,22,30
 std 20,SAVE+32(1)
 std 21,SAVE+40(1)
 std 22,SAVE+48(1)
 std 23,SAVE+56(1)
 std 24,SAVE+64(1)
 std 25,SAVE+72(1)
 std 26,SAVE+80(1)
 std 27,SAVE+88(1)
 std 28,SAVE+96(1)
 std 29,SAVE+104(1)
 std 30,SAVE+112(1)
 std 31,SAVE+120(1)
 std 0,FR+16(1)
 li 22,0
 beq 0,1f
 li 22,2
1: beq 5,2f
 ori 22,22,1
2: addi 23,1,COL
 li 19,8
 lis 25,0xe4
 stfs 1,0(23)
 sldi 19,19,32
 stfs 2,4(23)
 lis 21,0x7fff
 stfs 3,8(23)
 oris 19,19,0x7e
 stfs 4,12(23)
 mr 31,4
 li 16,AHEAD+8
 extsb 26,3
 li 17,AHEAD+136
 mr 29,5
 li 18,AHEAD+212
 mr 28,6
 mr 27,7
 ori 19,19,4
 addi 25,25,-0x1ea0
 ori 21,21,0x7fff
 addi 30,1,LEV-8
 li 24,0

1: lwz 7,176(31)                 # next brother
 dcbt 16,31
 lhz 10,34(31)                   # opacity
 dcbt 17,31
 ld 5,8(31)                      # flags, 1 = visible
 dcbt 18,31
 addi 3,7,28
 addi 4,7,176
 addi 10,10,-4                   # 4/32767 is the first one above 0.0001
 dcbt 0,3
 cmplwi 1,10,32764
 andi. 0,5,1
 dcbt 0,4
 bge 1,8f
 beq 8f
 andi. 0,22,2
 bne 25f
2: lbz 8,19(31)                  # number of its own (3D window), 255 = none
 and 0,5,19
 lwz 9,156(28)
 xori 8,8,255
 cmplw 6,9,31
 or 0,0,8
 cmpdi 0,0
 beq 6,26f
 bne 20f
3: lwz 3,52(31)                  # scale, depth
 lwz 4,56(31)                    # turned around x and y
 lwz 9,192(31)                   # drawing function
 lwz 8,180(31)                   # first child
 clrlwi 3,3,16
 lwz 11,212(31)                  # recorded quads
 or 3,3,4
 cmpwi 1,9,0
 cmpwi 3,0
 bne 22f
4: beq 1,6f
 lbz 4,21(25)                    # 53fccc: are the recorded quads still right?
 cmpwi 11,0
 beq 10f
 lhz 3,22(11)
 or 4,4,3
 cmpwi 4,0
 bne 23f
 mr 20,11
5: lhz 5,20(20)
 lis 9,0xe1
 lwz 3,12(20)
 lwz 4,16(20)
 extsh 5,5
 lwz 6,0(20)
 cmpwi 5,0
 lwz 7,4(20)
 lwz 9,-0x16f8(9)
 lwz 8,8(20)
 extsw 9,9
 ble 51f
 bl a411a9c
51: lwz 5,24(20)
 mr 4,20
 mr 3,27
 cmpwi 5,-2
 beq 52f
 bl a53fc28
 cmpwi 3,0
 mr 20,3
 bne 5b
52: lwz 8,180(31)
 lwz 7,176(31)
6: cmpwi 8,0
 beq 8f
# down to the children
 lwz 3,28(31)
 lwz 4,32(31)
 addi 30,30,8
 addi 5,1,LEV+8*PLACES
 xor 3,3,21
 cmplw 30,5
 xor 4,4,21
 mr 6,22
 or 5,3,4
 bge 24f
 cmpwi 5,0
 beq 61f
 rlwinm 9,4,16,16,31
 clrlwi 10,4,16
 or 9,9,3
 cntlzw 10,10
 cntlzw 9,9
 rlwinm 10,10,28,30,30           # 2 = opacity full
 rlwinm 9,9,27,31,31             # 1 = white
 xori 10,10,2
 xori 9,9,1
 or 22,22,10
 or 22,22,9
61: cmpwi 22,0
 lwz 3,52(31)
 beq 62f
 bl dr_col
 addi 23,23,16
 ori 6,6,4
 stvx 7,0,23
62: lwz 4,56(31)
 lhz 5,60(31)
 or 3,3,4
 stw 31,0(30)
 or 3,3,5
 mr 31,8
 cmpwi 3,0
 beq 63f
 ori 6,6,8
 addi 24,24,1
63: stw 6,4(30)
 b 1b

8: cmpwi 7,0                     # the next one
 mr 31,7
 bne 1b
9: lwz 3,4(30)                   # end of the list: back up to the parent
 addi 4,1,LEV-8
 cmplw 30,4
 beq 99f
 lwz 31,0(30)
 andi. 0,3,12
 addi 30,30,-8
 clrlwi 22,3,30
 lwz 5,12(31)
 lwz 7,176(31)
 bne 91f
90: andi. 0,5,4
 beq 8b
 li 3,0
 mr 4,27
 bl a792ba8
 b 15f
91: andi. 0,3,4
 beq 92f
 addi 23,23,-16
92: andi. 0,3,8
 beq 90b
 andi. 0,3,16
 bne 93f
 addi 24,24,-1
 b 90b
93: mr 3,31
 mr 4,27
 bl a796c68
 lwz 5,12(31)
 lwz 7,176(31)
 b 90b
99: ld 0,FR+16(1)
 ld 16,SAVE(1)
 ld 17,SAVE+8(1)
 ld 18,SAVE+16(1)
 mtlr 0
 ld 19,SAVE+24(1)
 ld 20,SAVE+32(1)
 ld 21,SAVE+40(1)
 ld 22,SAVE+48(1)
 ld 23,SAVE+56(1)
 ld 24,SAVE+64(1)
 ld 25,SAVE+72(1)
 ld 26,SAVE+80(1)
 ld 27,SAVE+88(1)
 ld 28,SAVE+96(1)
 ld 29,SAVE+104(1)
 ld 30,SAVE+112(1)
 ld 31,SAVE+120(1)
 addi 1,1,FR
 blr

# the drawing function of the element
10: bl dr_push
11: bl dr_four
 lwz 6,192(31)
 mr 3,26
 mr 4,31
 mr 5,29
 lwz 7,0(6)
 mr 10,27
 std 2,40(1)
 mtctr 7
 lwz 2,4(6)
 bctrl
 ld 2,40(1)
 li 0,0
 stb 0,21(25)
12: lwz 5,12(31)
 mr 4,27
 li 3,0
 andi. 0,5,4
 beq 13f
 bl a792ba8
13: lwz 3,52(31)
 lwz 4,56(31)
 lhz 5,60(31)
 or 3,3,4
 mr 4,27
 or 0,3,5
 mr 3,31
 cmpwi 0,0
 beq 15f
 bl a796c68
15: lwz 7,176(31)
 b 8b

20: rldicl 6,5,29,63             # special ones: 3D window or number of its own?
 cmpwi 8,0
 or 0,6,8
 cmpwi 1,0,0
 andi. 0,5,4
 bne 1,26f
 bne 21f
 mr 3,31                         # numbers for the shader
 bl a796254
 lwz 7,176(31)
 b 3b
21: bl dr_push                   # clip shape
 mr 3,31
 bl a796254
 lis 9,0x208
 mr 3,31
 lfs 1,240(31)
 mr 4,29
 lfs 2,244(31)
 li 10,0
 lfs 3,248(31)
 lfs 4,252(31)
 lwz 9,-0x5868(9)
 std 27,112(1)
 bl a792ef0
 li 3,1
 mr 4,27
 bl a792ba8
 lwz 5,192(31)
 mr 3,31
 mr 4,27
 cmpwi 5,0
 beq 211f
 bl a53bf84
 mr 3,31
 mr 4,27
 bl a53fccc
 cmpwi 3,0
 beq 11b
211: bl dr_four                  # its children with a frame of their own
 mr 3,26
 lwz 4,180(31)
 mr 5,29
 mr 6,28
 mr 7,27
 bl dr_walk
 b 12b
22: lwz 3,16(25)                 # the element is turned or moved in depth: 792a70, 796388 note that for the clip shapes
 lis 4,0x2c7
 li 0,1
 mulli 3,3,24
 addi 4,4,-0x310c
 stbx 0,4,3
 b 4b
23: lbz 4,21(25)                 # quads that are recorded in every picture
 cmplwi 1,3,0x100
 li 0,1
 cmpwi 4,0
 bne 10b
 bge 1,10b
 stb 0,22(11)
 b 10b
24: addi 30,30,-8                # more than 24 levels
 bl dr_push
 b 211b
25: bl dr_col                    # opacity as the old function computes it
 vspltw 8,7,3
 vcmpgtfp. 8,8,5
 blt 6,2b
 b 8b
26: cmpwi 24,0                   # the old way for this element
 beq 27f
 bl dr_apply
27: li 0,0
 lfs 1,0(23)
 mr 3,26
 lfs 2,4(23)
 mr 4,31
 lfs 3,8(23)
 mr 5,29
 lfs 4,12(23)
 mr 6,28
 mr 7,27
 stw 0,DONE(1)
 bl dr_old
dr_one: lwz 0,DONE(1)
 lwz 7,176(31)
 cmpwi 0,0
 bne 8b
 b 9b                            # the place 7978ac is switched off: the old function has drawn all brothers as well

dr_old: stdu 1,-832(1)
 b a796e44

# place 7978ac: the old function is ready with an element
dr_end: lis 3,dr_one@ha
 ld 4,848(1)
 lwz 27,176(27)
 addi 3,3,dr_one@l
 cmplw 4,3
 cmpwi 1,27,0
 beq 1f
 beq 1,2f
 b a796f58
1: ld 4,0(1)
 li 0,1
 stw 0,DONE(4)
2: b a7978b8

# colour of the element = its four numbers * (1/32767 * colour of the level) -> v7, v5 = 0.0001 (changes only r0, r12)
dr_col: lis 12,0x79
 vspltisw 6,-1
 addi 12,12,0x6e20
 lvx 2,0,23
 li 0,15
 lvx 3,0,12
 addi 12,31,28
 vslw 6,6,6                      # -0.0
 lvx 7,0,12
 lvx 8,12,0
 lvsl 9,0,12
 vspltw 4,3,2
 vperm 7,7,8,9
 vmaddfp 2,2,4,6
 vupkhsh 7,7
 vspltw 5,3,3
 vcfsx 7,7,0
 vmaddfp 7,7,2,6
 blr

# f1..f4 = colour of the element
dr_four: lwz 3,28(31)
 lwz 4,32(31)
 xor 3,3,21
 xor 4,4,21
 or 3,3,4
 or 3,3,22
 cmpwi 3,0
 bne 3f
 lis 12,0x79
 lfs 1,0x6e38(12)
 fmr 2,1
 fmr 3,1
 fmr 4,1
 blr
3: mflr 11
 bl dr_col
 addi 12,1,TMP
 mtlr 11
 stvx 7,0,12
 lfs 1,TMP(1)
 lfs 2,TMP+4(1)
 lfs 3,TMP+8(1)
 lfs 4,TMP+12(1)
 blr

# all matrices, the one of the element too
dr_push: mflr 0
 cmpwi 24,0
 std 0,LR2(1)
 beq 1f
 bl dr_apply
1: lwz 3,52(31)
 lwz 4,56(31)
 lhz 5,60(31)
 or 3,3,4
 or 0,3,5
 mr 3,31
 cmpwi 0,0
 mr 4,27
 beq 2f
 bl a796580
2: ld 0,LR2(1)
 mtlr 0
 blr

# the matrices of all open elements that have none yet, from the top of the tree down
dr_apply: mflr 0
 addi 20,1,LEV
 std 0,LR1(1)
1: lwz 3,4(20)
 rlwinm 4,3,0,27,28
 cmpwi 4,8
 bne 2f
 ori 3,3,16
 mr 4,27
 stw 3,4(20)
 lwz 3,0(20)
 bl a796580
2: addi 20,20,8
 cmplw 20,30
 ble 1b
 ld 0,LR1(1)
 li 24,0
 mtlr 0
 blr
