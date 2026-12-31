# Server frame: 327090 collects the notes (marks) in the animations of all objects and hands them to the scripts.
# The old code calls 38bb40 for each of about 530 objects: 276 instructions, two times the emptying of an empty list and
# a copy of a config text, and for most objects there is no animation at all.  Here the objects are done in groups of 16,
# each step of the way object -> tree -> list -> node is requested for the whole group, and objects without a node are
# done with one look.  For the others the short way of 38bb40 is written out; what follows after a note is the same.
#
# Entry: b sn_note at 327090 (whole function).  38bb40 itself stays for its other caller and for the second loop.
.set r0,0; .set r1,1; .set r3,3; .set r4,4; .set r5,5; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r10,10; .set r11,11; .set r12,12
.set r19,19; .set r20,20; .set r21,21; .set r22,22; .set r23,23; .set r24,24; .set r25,25; .set r26,26; .set r27,27; .set r28,28; .set r29,29; .set r30,30; .set r31,31
.ifndef FR
.set FR,288
.endif
.set LIST,224                   # 16 trees
.set STEP,848
.set N,16

 .text
 .align 4
 .globl sn_note
sn_note:
 mflr r0
 stdu r1,-FR(r1)
 std r0,FR+16(r1)
 std r19,112(r1)
 std r20,120(r1)
 std r21,128(r1)
 std r22,136(r1)
 std r23,144(r1)
 std r24,152(r1)
 std r25,160(r1)
 std r26,168(r1)
 std r27,176(r1)
 std r28,184(r1)
 std r29,192(r1)
 std r30,200(r1)
 std r31,208(r1)
 lis r26,0x1744a00@ha
 lis r31,0x17bb2e8@ha
 lis r27,0xe3a618@ha            # list of the notes found: address, places, number
 lis r25,0x231f470@ha           # object -> tree
 lis r24,0x22ce060@ha           # trees
 lis r23,0x27b38f0@ha           # nodes
 lis r22,0xdda218@ha
 lis r21,0x38bb38@ha
 addi r26,r26,0x1744a00@l
 addi r31,r31,0x17bb2e8@l
 addi r27,r27,0xe3a618@l
 addi r25,r25,0x231f470@l
 addi r24,r24,0x22ce060@l
 addi r23,r23,0x27b38f0@l
 addi r22,r22,0xdda218@l
 addi r21,r21,0x38bb38@l
 lwz r29,12(r26)
 li r30,0
sn_group:                       # r30 = number, r31 = object, r29 = number of objects
 subf r28,r30,r29
 cmpwi r28,0
 ble sn_second
 cmpwi r28,N
 ble 1f
 li r28,N
1:
 mtctr r28
 li r6,464
 li r7,519
 mr r5,r31
2:                              # step 1: the objects
 dcbt 0,r5
 dcbt r5,r6
 dcbt r5,r7
 addi r5,r5,STEP
 bdnz 2b
 mtctr r28
 mr r5,r31
 addi r7,r1,LIST-4
 add r28,r28,r30                # end of the group
3:                              # step 2: the trees
 lwz r8,464(r5)
 lwz r4,516(r5)
 lwz r9,0(r5)
 addi r5,r5,STEP
 xori r8,r8,0x40
 rlwinm r4,r4,0,17,17
 rlwinm r8,r8,0,25,25
 rldicr r9,r9,1,62
 or r8,r8,r4                    # 0 = in use and not marked 0x4000
 extsw r9,r9
 cmpwi r8,0
 bne 4f
 lhzx r10,r25,r9
 extsh r10,r10
 cmpwi r10,0
 rldicr r8,r10,7,56
 rldicr r10,r10,5,58
 beq 4f
 add r10,r10,r8
 add r10,r10,r24
 clrldi r10,r10,32
 stwu r10,4(r7)
 dcbt 0,r10
4:
 bdnz 3b
 addi r8,r1,LIST-4
 mr r9,r8
5:                              # step 3: the lists
 cmplw r8,r7
 bge 6f
 lwzu r10,4(r8)
 lwz r11,0(r10)
 cmpwi r11,0
 beq 5b
 stwu r11,4(r9)
 dcbt 0,r11
 b 5b
6:
 addi r8,r1,LIST-4
 li r5,60
7:                              # step 4: the nodes
 cmplw r8,r9
 bge sn_loop
 lwzu r11,4(r8)
 lhz r11,4(r11)
 cmpwi r11,0
 beq 7b
 sldi r11,r11,6
 add r11,r11,r23
 dcbt 0,r11
 dcbt r11,r5
 b 7b
 .align 4
sn_loop:                        # step 5: all questions again, object after object (what a script did in between counts)
 lwz r4,464(r31)
 lwz r5,516(r31)
 lwz r9,0(r31)
 andi. r0,r4,0x40
 rlwinm r4,r5,0,17,17
 beq sn_next                    # not in use
 cmpwi r4,0
 lwz r7,8(r27)
 bne sn_next                    # 0x4000
 rldicr r9,r9,1,62
 cmpwi r7,0
 extsw r9,r9
 lwz r12,476(r31)
 bne sn_old                     # there are still notes in the list (never seen)
 andis. r0,r5,4
 lhzx r10,r25,r9
 rlwinm r5,r5,0,14,12
 beq 1f
 stw r5,516(r31)                # mark 0x40000 off
1:
 extsh r10,r10
 cmpwi r10,0
 rldicr r8,r10,7,56
 rldicr r10,r10,5,58
 beq sn_none
 add r10,r10,r8
 add r10,r10,r24
 clrldi r20,r10,32
 lwz r11,0(r20)
 cmpwi r11,0
 beq sn_none
 lhz r19,4(r11)
 cmpwi r19,0
 bne sn_tree
sn_none:                        # no node: nothing can be found
 cmpwi r12,0
 beq sn_next
 lwz r5,472(r31)
 lwz r6,484(r31)
 or r5,r5,r6
 cmpwi r5,0
 bne sn_ai
sn_next:
 addi r30,r30,1
 addi r31,r31,STEP
 cmpw r30,r29
 cmpw cr1,r30,r28
 bge sn_second
 blt cr1,sn_loop
 b sn_group
sn_old:                         # the whole old function
 mr r3,r31
 li r4,1
 mr r5,r22
 bl a38bb40
 lwz r29,12(r26)
 b sn_next

sn_tree:                        # r20 = tree, r19 = node
 lwz r5,468(r31)
 lfs 1,0(r21)                   # 0.05 s, the time of a server frame
 lis r6,0x24917ca@ha
 cmpwi r5,0
 bne 1f                         # clients always
 lhz r6,0x24917ca@l(r6)         # config text 15: not "0" = everything stands still
 lis r7,270
 cmpwi r6,0
 beq sn_old                     # no text at all (never seen)
 lwz r7,6052(r7)
 rldicr r8,r6,4,59
 rldicr r6,r6,2,61
 add r7,r7,r8
 add r7,r7,r6
 clrldi r7,r7,32
 lbz r6,4(r7)
 cmpwi r6,0x30
 beq 1f
 lwz r5,12(r31)
 rlwinm r5,r5,0,24,24
 cmpwi r5,0
 bne 1f
 lfs 1,4(r21)                   # 0
1:
 mr r3,r20
 mr r4,r19
 li r6,1
 bl a637c38
 lwz r5,8(r27)
 lwz r12,476(r31)
 cmpwi r5,0
 cmpwi cr1,r12,0
 bgt sn_found
 beq cr1,sn_next                # the usual end
 lwz r5,472(r31)
 lwz r6,484(r31)
 or r5,r5,r6
 cmpwi r5,0
 beq sn_next
sn_ai:
 lwz r3,476(r31)                # the zombie
 mr r4,r27
 bl a2dd5e8
sn_empty:
 lwz r5,8(r27)
 cmpwi r5,0
 beq 1f
 bl a638094                     # empties the list
1:
 lwz r29,12(r26)
 b sn_next
sn_found:                       # hand over the notes
 li r19,0
 li r20,0
1:
 lwz r4,0(r27)
 mr r3,r31
 mr r7,r22
 add r8,r4,r20
 clrldi r8,r8,32
 lhz r4,4(r8)
 lhz r5,6(r8)
 lhz r6,8(r8)
 bl a38b570
 lwz r3,8(r27)
 addi r19,r19,1
 addi r20,r20,20
 cmpw r19,r3
 blt 1b
 lwz r12,476(r31)
 cmpwi r12,0
 beq sn_empty
 lwz r5,472(r31)
 lwz r6,484(r31)
 or r5,r5,r6
 cmpwi r5,0
 bne sn_ai
 b sn_empty

sn_second:                      # objects that got a new mark while the scripts ran: again, at most 1280 looks
 lis r20,0x17514b8@ha
 lbz r3,0x17514b8@l(r20)
 lis r31,0x17bb2e8@ha
 li r28,0                       # looks
 cmpwi r3,0
 addi r31,r31,0x17bb2e8@l
 beq sn_end
sn_again:                       # (like in the old code r31 does not go back to the first object in a second round)
 li r3,0
 li r30,0
 li r23,8*STEP+464
 li r24,8*STEP+516
 stb r3,0x17514b8@l(r20)
 lwz r29,12(r26)
1:
 cmpwi cr1,r28,1280
 cmpw r30,r29
 bge cr1,3f
 bge 3f
 dcbt r31,r23
 dcbt r31,r24
 lwz r3,464(r31)
 lwz r4,516(r31)
 andi. r3,r3,0x40
 rlwinm r5,r4,0,13,13
 rlwinm r4,r4,0,17,17
 beq 2f
 xoris r5,r5,4                  # 0 = marked
 or r4,r4,r5
 cmpwi r4,0
 bne 2f
 mr r3,r31
 li r4,1
 mr r5,r22
 bl a38bb40
 lwz r29,12(r26)
2:
 addi r31,r31,STEP
 addi r30,r30,1
 addi r28,r28,1
 clrldi r31,r31,32
 b 1b
3:
 lbz r3,0x17514b8@l(r20)
 cmpwi r3,0
 bne sn_again
sn_end:
 ld r0,FR+16(r1)
 ld r19,112(r1)
 ld r20,120(r1)
 ld r21,128(r1)
 ld r22,136(r1)
 ld r23,144(r1)
 ld r24,152(r1)
 ld r25,160(r1)
 ld r26,168(r1)
 ld r27,176(r1)
 mtlr r0
 ld r28,184(r1)
 ld r29,192(r1)
 ld r30,200(r1)
 ld r31,208(r1)
 addi r1,r1,FR
 blr
