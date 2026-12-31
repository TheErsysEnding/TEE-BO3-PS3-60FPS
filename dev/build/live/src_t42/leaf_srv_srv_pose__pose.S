# 63e720 makes the matrices (quaternion + position) of the bones somebody asks for.  At its end it fills the bones that
# no animation has set with the rest position of the model; for that the old code tests every bone of every model with
# 20 instructions, one of them a shift by a register (very slow on this processor), although nearly all bones are
# already done or not wanted.  Here the end goes only to the bones that are still open, in the same order.
# The start (masks of 6 words, 192 bones) is written straight, and a call that wants nothing new ends without the
# frame of 37136 bytes.
# info: +8 models, +44 matrices (32 bytes per bone), +48 done (6 words), +154 number of models, +156 flags
# model: +12 rest quaternions (4 x s16, not for the root bones), +188 number of bones, +189 number of root bones
# 1 in the masks = nothing to do; bone 0 = highest bit
.set r0,0; .set r1,1; .set r3,3; .set r4,4; .set r5,5; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r10,10; .set r11,11; .set r12,12
.set r24,24; .set r25,25; .set r26,26; .set r27,27; .set r28,28; .set r29,29; .set r30,30; .set r31,31
.set v0,0; .set v1,1; .set v2,2; .set v3,3; .set v4,4; .set v5,5; .set v6,6
.set M,36976-65536              # mask of this call in the frame, from r1 + 65536
 .text
 .align 4
 .globl ps_start
ps_start:                       # 63e720: r3 = info, r4 = wanted bones (6 words)
 lwz r5,0(r4)
 lwz r6,4(r4)
 lwz r0,48(r3)
 lwz r7,8(r4)
 lwz r11,52(r3)
 lwz r8,12(r4)
 lwz r12,56(r3)
 andc r5,r5,r0                  # wanted and not done
 lwz r9,16(r4)
 andc r6,r6,r11
 lwz r0,60(r3)
 andc r7,r7,r12
 lwz r10,20(r4)
 or r12,r5,r6
 lwz r11,64(r3)
 andc r8,r8,r0
 lwz r0,68(r3)
 or r12,r12,r7
 andc r9,r9,r11
 or r12,r12,r8
 andc r10,r10,r0
 or r12,r12,r9
 or r12,r12,r10
 cmpwi r12,0
 bne 1f
 blr
1:                              # frame like in the old code
 mr r11,r1
 lis r12,-1
 ori r12,r12,28400
 stdux r1,r1,r12
 mflr r0
 std r0,16(r11)
 stfd 31,-8(r11)
 std r30,-24(r11)
 std r29,-32(r11)
 mr r30,r3
 std r31,-16(r11)
 std r28,-40(r11)
 li r29,0
 std r27,-48(r11)
 std r26,-56(r11)
 std r25,-64(r11)
 std r24,-72(r11)
 addis r4,r1,1
 addi r31,r3,44
 clrldi r31,r31,32
 lwz r24,48(r3)
 lwz r25,52(r3)
 lwz r26,56(r3)
 lwz r27,60(r3)
 lwz r28,64(r3)
 lwz r0,68(r3)
 or r24,r24,r5
 or r25,r25,r6
 or r26,r26,r7
 or r27,r27,r8
 or r28,r28,r9
 or r0,r0,r10
 nor r5,r5,r5
 nor r6,r6,r6
 stw r24,48(r3)
 nor r7,r7,r7
 stw r25,52(r3)
 nor r8,r8,r8
 stw r26,56(r3)
 nor r9,r9,r9
 stw r27,60(r3)
 nor r10,r10,r10
 stw r28,64(r3)
 stw r0,68(r3)
 stw r5,M(r4)
 stw r6,M+4(r4)
 stw r7,M+8(r4)
 stw r8,M+12(r4)
 stw r9,M+16(r4)
 stw r10,M+20(r4)
 stw r5,M+24(r4)
 stw r6,M+28(r4)
 stw r7,M+32(r4)
 stw r8,M+36(r4)
 stw r9,M+40(r4)
 stw r10,M+44(r4)
 stb r29,M+48(r4)
 stw r29,M+64(r4)
 b a63e8fc

 .align 4
 .globl ps_fill
ps_fill:                        # 63ea14: r4 = matrices, r5 = models, r7 = number of models (not 0), r29 = r31 = 0
 andi. r0,r4,15
 addis r8,r1,1
 li r28,-32                     # number of the first bone of the word
 bne 9f                         # never seen: matrices that are not on 16 bytes
 li r0,6
 li r24,0                       # first bone behind the present model
 addi r8,r8,M-4
 lis r11,-32768
 mtctr r0
1:
 lwzu r9,4(r8)
 addi r28,r28,32
 nor r9,r9,r9
 cmpwi r9,0
 bne 2f
 bdnz 1b
 b a63ebc0
2:                              # r9 = open bones of this word
 cntlzw r10,r9
 srw r12,r11,r10
 add r10,r10,r28                # number of the bone
 xor r9,r9,r12
3:
 cmpw r10,r24
 blt 5f
 cmpwi r7,0
 beq 8f                         # behind the last bone
 lwz r27,0(r5)                  # next model
 addi r5,r5,4
 addi r7,r7,-1
 mr r25,r24                     # its first bone
 clrldi r27,r27,32
 lbz r3,189(r27)
 lbz r6,188(r27)
 subf r12,r6,r3
 sradi r12,r12,63
 subf r0,r3,r6
 and r0,r0,r12
 add r0,r0,r3                   # the greater one of the two
 add r24,r24,r0
 b 3b
5:
 subf r6,r25,r10                # bone within the model
 sldi r12,r10,5
 cmpw r6,r3
 add r12,r12,r4
 vspltisw v0,0
 clrldi r12,r12,32
 addi r26,r12,16
 blt 6f
 lwz r0,12(r27)
 subf r6,r3,r6
 lis r3,0x63e714@ha
 sldi r6,r6,3
 addi r3,r3,0x63e714@l
 add r6,r6,r0
 li r0,4
 clrldi r6,r6,32
 lvlx v2,r3,r0
 lis r3,0xab4100@ha
 li r0,7
 addi r3,r3,0xab4100@l
 lvx v4,0,r6
 lvsl v5,0,r6
 lvx v6,r6,r0
 lvx v3,0,r3
 vspltw v2,v2,0
 vperm v4,v4,v6,v5
 lbz r3,189(r27)
 vupkhsh v4,v4
 vcfsx v4,v4,0
 vmaddfp v4,v2,v4,v3
 stvx v4,0,r12
 b 7f
6:                              # root bone: 0 0 0 1
 vspltisw v1,1
 vcfsx v1,v1,0
 vsldoi v1,v0,v1,4
 stvx v1,0,r12
7:
 cmpwi r9,0
 stvx v0,0,r26
 bne 2b
 bdnz 1b
8:
 b a63ebc0
9:
 lis r3,100
 b a63ea18
