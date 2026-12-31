# Memory of the script machine: the free pieces of each size lie in a tree of 65536 nodes with 20 bytes.
# 19f748 takes the first node of a tree out (its better child moves up, level after level), 19fb58 takes out a
# certain node, 19f1c8 puts a node in.  The old code copies a node with loops of 10 rounds, 2 bytes each, three
# times per level (330 instructions).  Here a node is five words in registers and every word is written once, the
# links already with the numbers that the next level puts into them.  All of it happens under lock 46 (19f9dc,
# 19fe70, 19fff0, 19f424): nobody sees what lies in between.
#
# 0xfa1380: +0 nodes, +384 number of bits set in 0..255, +896 numbers of the first nodes, one per size
# node: +0 data, +4 left child, +6 right child (numbers, 0 = none), +8..+19 data
# value of node n: x = 65536 - n; x - bits(x) + lowest bit of x.  The old code gets the lowest bit out of a second
# table (+128: number of zeros at the end) and a shift by a register, which this processor does very slowly.
.set r0,0; .set r1,1; .set r3,3; .set r4,4; .set r5,5; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r10,10; .set r11,11; .set r12,12
.set r22,22; .set r23,23; .set r24,24; .set r25,25; .set r26,26; .set r27,27; .set r28,28; .set r29,29; .set r30,30; .set r31,31
.set cr1,1
 .text
 .align 4
# x = value of node n; r10 = table of bits, r11 = 65536
.macro VALUE x,n,t,u,w
 subf \x,\n,r11
 clrlwi \t,\x,24
 rlwinm \u,\x,24,24,31
 lbzx \t,r10,\t
 lbzx \u,r10,\u
 neg \w,\x
 and \w,\w,\x
 subf \x,\t,\x
 subf \x,\u,\x
 add \x,\x,\w
.endm
# a = address of node n; r9 = nodes
.macro NODE a,n,t
 rldicr \a,\n,4,59
 rldicr \t,\n,2,61
 add \a,\a,\t
 add \a,\a,r9
 clrldi \a,\a,32
.endm
# n = child of link that moves up, m = -1: the left one, 0: the right one (no child: n = 0)
.macro PICK n,m,link
 rlwinm r27,\link,16,16,31
 clrlwi r26,\link,16
 VALUE r25,r27,r23,r22,r0
 VALUE r24,r26,r23,r22,r0
 addi r23,r27,-1
 addi r22,r26,-1
 sradi r23,r23,63               # no child is worth less than any other
 sradi r22,r22,63
 or r25,r25,r23
 or r24,r24,r22
 subf r24,r25,r24
 addi r24,r24,-1
 sradi \m,r24,63                # left when right <= left
 xor r27,r27,r26
 and r27,r27,\m
 xor \n,r27,r26
.endm
# link = link with number n on side m
.macro HANG link,n,m,t,u
 mr \t,\n
 xori \u,\m,0xffff
 rlwimi \t,\t,16,0,15
 xor \t,\t,\link
 and \t,\t,\u
 xor \link,\link,\t
.endm

 .globl mt_find
mt_find:                        # 19fb58: r3 = node, r4 = size; r3 = 1: was in the tree and is out now, 0: was not
 lis r10,0xfa1380@ha
 rldicr r4,r4,1,62
 addi r10,r10,0xfa1380@l
 clrlwi r3,r3,16
 lwz r5,896(r10)
 lwz r9,0(r10)
 lis r11,1
 addi r10,r10,384
 add r5,r5,r4
 clrldi r5,r5,32                # r5 = place of the link
 lhz r4,0(r5)
 mr r7,r11                      # half of the range, r6 = its middle
 li r6,0
 cmpwi r4,0
 beq 2f
1:
 cmpw r4,r3
 cmpw cr1,r3,r6
 beq mt_out
 beq cr1,2f
 NODE r5,r4,r0
 subf r12,r6,r3
 srwi r7,r7,1
 lwz r8,4(r5)
 sradi r12,r12,63               # -1: left
 addi r5,r5,6
 xor r0,r7,r12
 rlwinm r4,r8,16,16,31
 clrlwi r8,r8,16
 subf r0,r12,r0
 xor r4,r4,r8
 add r6,r6,r0
 and r4,r4,r12
 add r12,r12,r12
 xor r4,r4,r8
 clrlwi r6,r6,16
 cmpwi r4,0
 add r5,r5,r12                  # its left or right link
 bne 1b
2:
 li r3,0
 blr

 .align 4
 .globl mt_take
mt_take:                        # 19f748: r3 = size
 lis r10,0xfa1380@ha
 rldicr r3,r3,1,62
 addi r10,r10,0xfa1380@l
 extsw r3,r3
 lwz r9,0(r10)
 lwz r5,896(r10)
 addi r10,r10,384
 lis r11,1
 add r5,r5,r3
 clrldi r5,r5,32
 lhz r4,0(r5)
mt_out:                         # node r4 out of the tree, r5 = the link it hangs on
 std r31,-8(r1)
 std r30,-16(r1)
 std r29,-24(r1)
 std r28,-32(r1)
 std r27,-40(r1)
 std r26,-48(r1)
 NODE r3,r4,r6
 std r25,-56(r1)
 std r24,-64(r1)
 std r23,-72(r1)
 std r22,-80(r1)
 lwz r8,4(r3)                   # r7, r8, r12, r31, r30 = contents that look for a new place, r8 = the links
 lwz r7,0(r3)
 lwz r12,8(r3)
 lwz r31,12(r3)
 lwz r30,16(r3)
 PICK r4,r6,r8
 cmpwi r4,0
 sth r4,0(r5)
 beq 2f
 .align 4
1:                              # node r4 gets these contents, its own go on
 NODE r3,r4,r5
 mr r28,r6
 lwz r29,4(r3)
 PICK r5,r6,r29
 HANG r8,r5,r28,r23,r22
 lwz r27,0(r3)
 lwz r26,8(r3)
 lwz r25,12(r3)
 lwz r24,16(r3)
 cmpwi r5,0
 stw r7,0(r3)
 stw r8,4(r3)
 stw r12,8(r3)
 stw r31,12(r3)
 stw r30,16(r3)
 mr r4,r5
 mr r7,r27
 mr r8,r29
 mr r12,r26
 mr r31,r25
 mr r30,r24
 bne 1b
2:
 ld r31,-8(r1)
 li r3,1
 ld r30,-16(r1)
 ld r29,-24(r1)
 ld r28,-32(r1)
 ld r27,-40(r1)
 ld r26,-48(r1)
 ld r25,-56(r1)
 ld r24,-64(r1)
 ld r23,-72(r1)
 ld r22,-80(r1)
 blr

 .align 4
 .globl mt_put
mt_put:                         # 19f1c8: r3 = node, r4 = size
 lis r10,0xfa1380@ha
 rldicr r4,r4,1,62
 addi r10,r10,0xfa1380@l
 clrlwi r3,r3,16
 lwz r5,896(r10)
 lwz r9,0(r10)
 lis r11,1
 addi r10,r10,384
 add r5,r5,r4
 clrldi r5,r5,32                # r5 = place of the link
 std r31,-8(r1)
 std r30,-16(r1)
 lhz r6,0(r5)                   # r6 = node that hangs there now
 std r29,-24(r1)
 std r28,-32(r1)
 cmpwi r6,0
 std r27,-40(r1)
 std r26,-48(r1)
 li r7,0                        # r7 = middle of the numbers below this place, r8 = half of their range
 mr r8,r11
 beq 3f
 VALUE r12,r3,r31,r30,r29
1:                              # look for the first node that is worth less
 VALUE r4,r6,r31,r30,r29
 NODE r28,r6,r31
 cmpw r12,r4
 srwi r8,r8,1
 bgt 4f
 lwz r31,4(r28)
 subf r4,r7,r3
 addi r28,r28,6
 sradi r4,r4,63                 # -1: left
 rlwinm r30,r31,16,16,31
 clrlwi r31,r31,16
 xor r29,r8,r4
 xor r30,r30,r31
 subf r29,r4,r29
 and r30,r30,r4
 add r7,r7,r29
 xor r6,r30,r31
 add r4,r4,r4
 cmpwi r6,0
 clrlwi r7,r7,16
 add r5,r28,r4                  # its left or right link
 bne 1b
3:                              # the end of the tree: a node without children
 sth r3,0(r5)
 NODE r28,r3,r31
 li r0,0
 stw r0,4(r28)
 b 6f
4:                              # from here on every node moves down one place
 sth r3,0(r5)
 mr r30,r28                     # r30 = node whose contents move, r5 = where they go
 NODE r5,r3,r31
5:
 lwz r3,4(r30)
 lwz r28,0(r30)
 cmpwi r6,0
 lwz r27,8(r30)
 lwz r26,12(r30)
 lwz r29,16(r30)
 stw r28,0(r5)
 stw r27,8(r5)
 stw r26,12(r5)
 stw r29,16(r5)
 beq 7f                         # nothing hangs there: contents of node 0 like in the old code
 subf r4,r7,r6
 rlwinm r12,r3,16,16,31
 sradi r4,r4,63                 # -1: left
 clrlwi r11,r3,16
 xor r29,r8,r4
 xor r12,r12,r11
 subf r29,r4,r29
 and r12,r12,r4
 add r7,r7,r29
 HANG r3,r6,r4,r28,r27
 clrlwi r7,r7,16
 stw r3,4(r5)
 mr r5,r30
 xor r6,r12,r11                 # the node that hung there
 srwi r8,r8,1
 NODE r30,r6,r31
 b 5b
7:
 stw r3,4(r5)
6:
 ld r31,-8(r1)
 ld r30,-16(r1)
 ld r29,-24(r1)
 ld r28,-32(r1)
 ld r27,-40(r1)
 ld r26,-48(r1)
 blr
