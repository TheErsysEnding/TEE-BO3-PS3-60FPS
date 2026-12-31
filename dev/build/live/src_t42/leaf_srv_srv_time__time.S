# Server frame, loop over all objects that lets the time of their animations go on (3285cc..328634 in 328340).
# The old loop calls 5e2250 for each of about 530 objects; 5e2250 looks up the animation tree of the object and gives
# it to 636ce0.  Only every third object has a tree with something in it, but to see that three far lines are read,
# each address known only after the one before.  Here the objects are done in groups of 16 and each step of the way
# (object, tree, first word of its list, first node) is requested for the whole group before anybody waits for it.
#
# Entry: b st_time at 3285cc.  Exit: 328638.  r3 = number of objects, r24 = 0, r25 = objects, r26 = level.
.set r0,0; .set r1,1; .set r3,3; .set r4,4; .set r5,5; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r10,10; .set r11,11; .set r12,12
.set r25,25; .set r26,26; .set r27,27; .set r28,28; .set r29,29; .set r30,30; .set r31,31
.set FR,224
.set LIST,152                   # 16 trees
.set STEP,848
.set N,16

 .text
 .align 4
 .globl st_time
st_time:
 stdu r1,-FR(r1)
 lis r4,0x328330@ha
 addi r4,r4,0x328330@l
 std r27,112(r1)
 std r28,120(r1)
 std r29,128(r1)
 std r30,136(r1)
 std r31,144(r1)
 mr r29,r3                      # objects left
 mr r31,r25
 cmpwi r3,0
 ble st_end
 lfs 31,8(r4)                   # 0.001
 lwz r5,2420(r26)               # time step of the frame, the same for all
 extsw r5,r5
 std r5,216(r1)
 lfd 1,216(r1)
 fcfid 1,1
 frsp 1,1
 fmuls 1,1,31
 stfs 1,216(r1)
st_group:
 li r28,N
 cmpwi r29,N
 bge 1f
 mr r28,r29
1:
 mtctr r28
 li r6,464
 mr r5,r31
2:                              # step 1: the objects
 dcbt 0,r5
 dcbt r5,r6
 addi r5,r5,STEP
 bdnz 2b
 mtctr r28
 lis r11,0x231f470@ha
 lis r12,0x22ce060@ha
 addi r11,r11,0x231f470@l
 addi r12,r12,0x22ce060@l
 addi r7,r1,LIST-4
3:                              # step 2: in use and with a tree -> list, request the tree
 lwz r8,464(r31)
 lwz r9,0(r31)
 addi r31,r31,STEP
 andi. r8,r8,0x40
 rldicr r9,r9,1,62
 extsw r9,r9
 beq 4f
 lhzx r10,r11,r9
 extsh r10,r10
 cmpwi r10,0
 rldicr r8,r10,7,56
 rldicr r10,r10,5,58
 beq 4f
 add r10,r10,r8
 add r10,r10,r12
 clrldi r10,r10,32
 stwu r10,4(r7)
 dcbt 0,r10
4:
 bdnz 3b
 addi r8,r1,LIST-4
 mr r9,r8
 subf r29,r28,r29
5:                              # step 3: request the first word of the tree's list
 cmplw r8,r7
 bge 6f
 lwzu r10,4(r8)
 lwz r11,0(r10)
 cmpwi r11,0
 beq 5b
 stwu r10,4(r9)
 dcbt 0,r11
 b 5b
6:
 addi r8,r1,LIST-4
 mr r7,r8
 lis r12,0x27b38f0@ha
 addi r12,r12,0x27b38f0@l
 li r5,60
7:                              # step 4: request the first node
 cmplw r8,r9
 bge 8f
 lwzu r10,4(r8)
 lwz r11,0(r10)
 lhz r11,4(r11)
 cmpwi r11,0
 beq 7b
 stwu r10,4(r7)
 sldi r11,r11,6
 add r11,r11,r12
 dcbt 0,r11
 dcbt r11,r5
 b 7b
8:
 addi r30,r1,LIST-4
 mr r27,r7
9:                              # step 5: the work itself, in the old order
 cmplw r30,r27
 bge st_more
 lwzu r3,4(r30)
 lfs 1,216(r1)
 bl a636ce0
 b 9b
st_more:
 cmpwi r29,0
 bgt st_group
st_end:
 ld r27,112(r1)
 ld r28,120(r1)
 ld r29,128(r1)
 ld r30,136(r1)
 ld r31,144(r1)
 addi r1,r1,FR
 b a328638
