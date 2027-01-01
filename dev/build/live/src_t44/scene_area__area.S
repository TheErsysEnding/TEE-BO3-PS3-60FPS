# Which client objects touch a box (193aec -> 19392c -> 193678, one call per object of every sector the box touches): the original first asks for the contents of each object
# (object handle, all its models, their surfaces: 5 to 7 lines from far memory) and only then compares the boxes, where almost all of them fail.
# Both tests only read, the result is "both true", so the order does not matter: here the boxes come first (same vector operations, same numbers), the original
# function 193678 decides about the few objects that are left. The next object of the list is asked for while the present one is tested.
# place: 1939b8 "addic r23,r23,-1" -> "b area_loop"   (r23 = object number + 1, not 0; r26 = query, r31 = r26+12, r29 = dfef5c, r30 = 4 * client; r24 is free, r23 and r24 are dead at 193a2c)
#
# area_touch: the same question from 122b84 (does a figure touch one of the client's trigger objects, asked for every third zombie per picture, at most 32 answers). The caller only looks at
# objects of kind 23, so only these are asked for their contents. When 32 or more boxes touch, the original list might have been cut off: then it is asked again the ordinary way.
# place: 122e70 "bl 193aec" -> "bl area_touch"        (marks its question with bit 16 in the length of the list, +40 = number of touching boxes)
# switch word AREAW: 0 = original way
 .text
 .globl area_touch
area_touch:
 lis 12,AREAW@ha
 lwz 12,AREAW@l(12)
 cmpwi 12,0
 bne+ 1f
 b a193aec
1: mflr 0
 std 0,16(1)
 stdu 1,-208(1)
 std 3,160(1)
 std 4,168(1)
 std 5,176(1)
 std 6,184(1)
 std 7,192(1)
 lwz 8,0(3)
 lwz 9,4(3)
 lwz 10,8(3)
 stw 8,112(1)
 stw 9,116(1)
 stw 10,120(1)
 lwz 8,0(4)
 lwz 9,4(4)
 lwz 10,8(4)
 stw 8,124(1)
 stw 9,128(1)
 stw 10,132(1)
 li 0,0
 oris 6,6,1
 stw 7,136(1)                 # contents
 stw 5,140(1)                 # list
 stw 6,144(1)                 # its length + mark
 stw 0,148(1)                 # number of answers
 stw 0,152(1)                 # number of touching boxes
 li 3,1
 addi 4,1,112
 bl a19392c
 lwz 5,152(1)
 lwz 3,148(1)
 cmpwi 5,32
 blt+ 2f
 ld 3,160(1)
 ld 4,168(1)
 ld 5,176(1)
 ld 6,184(1)
 ld 7,192(1)
 bl a193aec
2: addi 1,1,208
 ld 0,16(1)
 mtlr 0
 blr

 .globl area_loop
area_loop:
 lis 12,AREAW@ha
 lwz 12,AREAW@l(12)
 lwz 11,32(26)
 rlwimi 12,11,0,15,15         # a marked question always goes the new way
 cmpwi 12,0
 bne+ 1f
 addic 23,23,-1
 b a1939bc
1: lis 5,0xf373f4@ha
 lwz 7,0xf373f4@l(5)          # cg
 addi 11,5,0xf373fc@l
 lis 8,0x8eb8c@h
 lwzx 6,29,30                 # list records, 28 bytes each: +2 next object number + 1
 lwzx 10,11,30                # objects, 1592 bytes each
 ori 8,8,0xebd0
 lwzx 8,7,8
 addis 9,7,9
 addi 9,9,0x1a38              # own player's object (predicted)
 rlwinm. 8,8,0,29,30
 li 8,0
 beq 2f
 lis 8,8
 ori 8,8,0xebb0
 lwzx 8,7,8
 addi 8,8,1
2: lis 5,0xab4200@ha
 li 11,15
 addi 7,5,0xab42e0@l
 lvx 10,0,7                   # mask xyz
 addi 7,5,0xab4110@l
 lvx 11,0,7
 addi 7,5,0xab4200@l
 lvx 12,0,7
 lvx 2,0,26                   # box of the query
 lvx 3,11,26
 lvsl 4,0,26
 lvx 5,0,31
 lvx 6,11,31
 lvsl 7,0,31
 vperm 8,2,3,4                # smallest corner
 vperm 9,5,6,7                # largest corner
 vperm 11,11,11,12            # limit
 vand 8,8,10
 vand 9,9,10
 mulli 5,23,1592
 mulli 4,23,28
 add 5,5,10
 add 4,4,6
 addi 5,5,-1592
 cmpw 23,8
 bne+ 3f
 mr 5,9
3: dcbt 0,4
 addi 5,5,64
 dcbt 0,5
 dcbt 11,5
 .balign 16
# r23 = number + 1, r4 = its record + 28, r5 = its box
4: lhz 3,-26(4)               # next object
 mulli 12,3,1592
 mulli 7,3,28
 add 12,12,10
 add 7,7,6
 addi 12,12,-1592+64
 cmpw 3,8
 cmpwi 1,3,0
 bne+ 5f
 addi 12,9,64
5: beq- 1,6f
 dcbt 0,7
 dcbt 0,12
 addi 0,12,27
 dcbt 0,0
6: lvx 2,0,5
 lvx 3,11,5
 lvsl 4,0,5
 addi 5,5,12
 lvx 5,0,5
 lvx 6,11,5
 lvsl 7,0,5
 vperm 2,2,3,4                # its smallest corner
 vperm 5,5,6,7                # its largest corner
 vand 2,2,10
 vand 5,5,10
 vsubfp 5,8,5
 vsubfp 2,2,9
 vmaxfp 2,5,2
 vperm 2,2,2,12
 vcmpgtfp. 2,11,2
 blt- 6,8f                    # all smaller than the limit: the boxes touch
62: beq- 1,7f
 mr 23,3
 mr 4,7
 mr 5,12
 b 4b
7: b a193a2c                  # end of this sector's list
8: lwz 0,32(26)
 andis. 0,0,1
 beq+ 81f
 lwz 0,40(26)                 # question of area_touch
 addic 0,0,1
 cmpwi 6,0,32
 stw 0,40(26)
 lbz 0,951-76(5)
 cmpwi 0,23
 bge- 6,10f
 bne+ 62b
81: addi 24,4,-28
 addi 3,23,-1
 mr 4,26
 mr 5,31
 lwz 6,24(26)
 bl a193678
 cmpwi 3,0
 beq 9f
 lwz 3,36(26)
 lwz 4,32(26)
 cmpw 3,4
 beq 10f
 addi 5,23,-1
 slwi 6,3,2
 lwz 4,28(26)
 stwx 5,4,6
 addi 3,3,1
 stw 3,36(26)
9: lhz 23,2(24)
 cmpwi 23,0
 bne 1b
 b a193a2c
10: b a193ab8                 # list full
