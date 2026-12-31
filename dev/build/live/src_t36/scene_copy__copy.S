# Structure copies: the compiler wrote "a = b" of big structures as loops of 11 instructions per 8 or 16 bytes in which every instruction waits for the one before (about 30 cycles per round).
# Here all rounds but the last ones are copied straight on, the last ones run in the original loop: so every register of the original has the same value behind the loop.
#  a  1536a0  164 bytes, 20 rounds: [object+600] -> [object+428], for every object of the picture           (r5 -> r4, position r6)
#  b  1501a0  376 bytes, 23 rounds: entry of the server's picture -> [object+592], for every object          (r26 -> r25, r8)
#  c  1c8b98  376 bytes, 23 rounds: ring of the received objects -> entry of the picture, for every object   (r8 -> r7, r9)
#  d  41a31c, e  41de60  17344 bytes, 2168 rounds; f  419f98, g  41c104  4800 bytes, 600 rounds; k  5c3f30  11904 bytes, 744 rounds: scene data, once per picture
#  h  9c080c  2400 bytes, 300 rounds, server (r5 + 388 -> r6 + 388)
# places: first instruction of every loop -> "b copy_x". Switch word COPYW: 0 = original way. Registers used here are free behind the loops (livecheck.py, live.py); the return address is saved
# in all these functions, only h is one without a frame and keeps it in r10.
 .text
 .macro START t               # \t = rounds left; cr0 = equal: switched off
 lis 3,COPYW@ha
 mfctr \t
 lwz 3,COPYW@l(3)
 cmpwi 3,0
 .endm
 .globl copy_a
copy_a: lis 10,COPYW@ha
 mfctr 12
 lwz 10,COPYW@l(10)
 cmpwi 12,20
 bne 9f
 cmpwi 10,0
 beq- 9f
 add 10,6,5
 add 11,6,4
 .set i,0
 .rept 12
 lwz 0,i(10)
 lwz 12,i+4(10)
 lwz 31,i+8(10)
 stw 0,i(11)
 stw 12,i+4(11)
 stw 31,i+8(11)
 .set i,i+12
 .endr
 lwz 0,144(10)
 lwz 12,148(10)
 li 31,1
 stw 0,144(11)
 stw 12,148(11)
 mtctr 31
 addi 6,6,152                 # 19 rounds are done
9: addc 10,6,5
 b a1536a4

 .globl copy_b
copy_b: START 5
 beq- 9f
 cmpwi 5,23
 bne 9f
 add 3,8,26
 add 5,8,25
 bl copy352
 li 5,1
 addi 8,8,352
 mtctr 5
9: addc 3,8,26
 b a1501a4
 .globl copy_c
copy_c: START 5
 beq- 9f
 cmpwi 5,23
 bne 9f
 add 3,9,8
 add 5,9,7
 bl copy352
 li 5,1
 addi 9,9,352
 mtctr 5
9: addc 3,9,8
 b a1c8b9c
copy352: .set i,0             # 352 bytes from r3 to r5 (both multiples of 8)
 .rept 4
 .irp n,0,1,2,3,4,5,6,7,8,9,10
 lfd \n,i+8*\n(3)
 .endr
 .irp n,0,1,2,3,4,5,6,7,8,9,10
 stfd \n,i+8*\n(5)
 .endr
 .set i,i+88
 .endr
 blr

 .macro BIG name, src, dst, pos, sh, tot, back    # \sh = 3 or 4: 8 or 16 bytes per round; \tot = free register
 .globl \name
\name: mfctr \tot
 cmplwi \tot,64               # the last rounds
 blt- 9f
 lis 3,COPYW@ha
 lwz 3,COPYW@l(3)
 cmpwi 3,0
 beq- 9f
 add 3,\pos,\src
 add 11,\pos,\dst
 slwi 12,\tot,\sh
 bl vcopy
 srwi 0,12,\sh
 add \pos,\pos,12
 subf \tot,0,\tot
 mtctr \tot
9: addc 3,\pos,\src
 b \back
 .endm
 BIG copy_d, 6, 5, 29, 3, 9, a41a320
 BIG copy_f, 6, 5, 7, 3, 9, a419f9c
 BIG copy_g, 5, 6, 4, 3, 9, a41c108
 BIG copy_k, 30, 20, 5, 4, 7, a5c3f34
 .globl copy_e
copy_e: mfctr 5
 cmplwi 5,64
 blt- 9f
 lis 3,COPYW@ha
 lwz 3,COPYW@l(3)
 cmpwi 3,0
 beq- 9f
 add 3,7,8
 add 11,7,22
 slwi 12,5,3
 bl vcopy
 srwi 0,12,3
 add 7,7,12
 subf 5,0,5
 mtctr 5
9: addc 3,7,8
 b a41de64
 .globl copy_h
copy_h: mfctr 9
 cmplwi 9,64
 blt- 9f
 lis 7,COPYW@ha
 lwz 7,COPYW@l(7)
 cmpwi 7,0
 beq- 9f
 mflr 10
 mr 8,3                       # r3 is needed behind the loop
 addi 3,5,388
 addi 11,6,388
 slwi 12,9,3
 bl vcopy
 mtlr 10
 mr 3,8
 srwi 0,12,3
 add 5,5,12
 add 6,6,12
 subf 9,0,9
 mtctr 9
9: addic 7,5,388
 b a9c0810

# vcopy: r3 from, r11 to, r12 = bytes (at least 512). Copies the first part: head in words until r11 is a multiple of 16, then whole pieces of 128 bytes; at least 16 bytes stay, so nothing behind the
# source is read. r12 = bytes that are done, rounded down to a multiple of 16. 0 when the addresses are no multiples of 4 or the target begins inside the source. r4..r10 are kept, r0, r3, r11,
# the count register, cr0 and v1..v10 change.
vcopy: or 0,3,11
 std 4,-8(1)
 andi. 0,0,3
 subf 0,3,11
 bne- 8f
 cmplw 0,12
 blt- 8f
 std 5,-16(1)
 std 6,-24(1)
 std 7,-32(1)
 mr 7,11
1: andi. 0,11,15
 beq 2f
 lwz 0,0(3)
 addi 3,3,4
 stw 0,0(11)
 addi 11,11,4
 b 1b
2: subf 0,7,11
 std 7,-40(1)
 subf 12,0,12                 # bytes left
 li 4,128
 addi 12,12,-16
 li 5,256
 srwi 12,12,7
 li 6,384
 mtctr 12
 dcbt 4,3
 dcbt 4,11
 dcbt 5,3
 dcbt 5,11
 dcbt 6,3
 dcbt 6,11
 lvsl 1,0,3
 lvx 2,0,3
 li 4,16
 li 5,32
 li 6,48
 li 7,64
 .balign 16
3: addi 0,3,512
 addi 12,11,512
 dcbt 0,0
 dcbt 0,12
 lvx 3,4,3
 lvx 4,5,3
 lvx 5,6,3
 lvx 6,7,3
 addi 3,3,64
 vperm 7,2,3,1
 vperm 8,3,4,1
 vperm 9,4,5,1
 vperm 10,5,6,1
 stvx 7,0,11
 stvx 8,4,11
 stvx 9,5,11
 stvx 10,6,11
 addi 11,11,64
 lvx 3,4,3
 lvx 4,5,3
 lvx 5,6,3
 lvx 2,7,3
 addi 3,3,64
 vperm 7,6,3,1
 vperm 8,3,4,1
 vperm 9,4,5,1
 vperm 10,5,2,1
 stvx 7,0,11
 stvx 8,4,11
 stvx 9,5,11
 stvx 10,6,11
 addi 11,11,64
 bdnz 3b
 ld 7,-40(1)
 ld 4,-8(1)
 subf 12,7,11
 ld 5,-16(1)
 rlwinm 12,12,0,0,27
 ld 6,-24(1)
 ld 7,-32(1)
 blr
8: li 12,0
 blr
