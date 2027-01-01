# 88ce30 (navigation, once per server frame): for 12 pieces of the map and 37 obstacles it takes the record of the pair
# out of a hash table, turns the place of the obstacle into the space of the piece and compares it with the place that
# the record knows.  Nothing has moved, nearly always.  The old loop needs 4000 cycles per pair: 330 instructions, five
# calls, two atomic steps, results that go over the stack, and it waits for every record by itself.
# Here: place 88d238, the head of the inner loop.  Groups of 16 obstacles: first all records are looked up and asked
# for, then the same sums with the same order and rounding, all in registers.  Where nothing is to be done the pair is
# finished; everything else (moved, marked, switched on or off, other class, record without holder) goes through the
# old loop body from its start (nothing is written here), which comes back to the head for the next obstacle.
# r15 list of the obstacles, r17 how many, r18 1 = all anew, r21 piece (+0 map, +8 records), r24 = 4 * r26, r26 number of
# the obstacle, v31 tolerance, 144(r1) turn and 160(r1) place of the piece, 244(r1) marks; r27..r31 are free here
# obstacle: +0 class, +32 turn, +48 place, +127 on; record: +4 holders, +16 turn, +32 place, +56 on before, +57 on now
.set r0,0; .set r1,1; .set r3,3; .set r4,4; .set r5,5; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r10,10; .set r11,11; .set r12,12
.set r15,15; .set r17,17; .set r18,18; .set r21,21; .set r24,24; .set r26,26; .set r27,27; .set r28,28; .set r29,29; .set r30,30; .set r31,31
.set v0,0; .set v1,1; .set v2,2; .set v3,3; .set v4,4; .set v5,5; .set v6,6; .set v7,7; .set v8,8; .set v9,9; .set v10,10; .set v11,11; .set v12,12
.set v13,13; .set v14,14; .set v15,15; .set v16,16; .set v17,17; .set v18,18; .set v19,19; .set v31,31
.set cr1,1; .set cr6,6
.set GO,16                      # obstacles per group
.set PS,-72                     # their records, below the stack pointer (no calls in here)
.set CLASS,0xb04690             # its function 48 is 8699d0: byte 127 of the obstacle not 0
 .text
 .align 4
 .globl nv_loop
nv_loop:
 cmpwi r18,0
 lwz r12,0(r21)
 bne nv_old
 lwz r11,8(r21)                 # records
 cmpwi r26,0
 lwz r7,8(r12)                  # mask
 lwz r10,0(r12)                 # pairs: obstacle, number of the record
 cmpwi cr1,r7,0
 lis r5,0x9f8170@ha
 ble cr1,nv_old
 bne 2f
 addi r6,r7,16                  # first obstacle of a piece: the whole map (1 KB)
 mr r8,r10
 srwi r6,r6,4
 cmpwi r6,16
 ble 1f
 li r6,16
1:
 mtctr r6
 li r9,128
 dcbt 0,r11
 dcbt r11,r9
1:
 dcbt 0,r8
 addi r8,r8,128
 bdnz 1b
2:
 addi r5,r5,0x9f8170@l          # what is the same for all obstacles of the piece
 li r6,16
 li r8,32
 vspltisw v0,0
 lvx v9,0,r5
 lvx v1,r5,r6                   # y z x w
 lvx v7,r5,r8                   # 0 0 0 1s
 li r6,144
 li r8,160
 lis r5,0xe423c0@ha
 lvx v2,r1,r6
 addi r5,r5,0xe423c0@l
 lvx v6,r1,r8                   # place of the piece
 lvx v10,0,r5                   # 0.5
 vspltisw v8,-1
 vxor v2,v2,v9                  # turn back
 lis r27,-25033
 vslw v8,v8,v8                  # signs
 vperm v3,v2,v2,v1
 vspltw v4,v2,3
 ori r27,r27,31153
 vmaddfp v5,v4,v4,v0
 vsubfp v5,v5,v10
nv_group:
 subf r5,r26,r17
 lwz r31,0(r15)
 cmpwi r5,GO
 lwz r6,244(r1)
 ble 1f
 li r5,GO
1:
 add r8,r26,r5
 srwi r9,r26,5
 addi r8,r8,-1
 add r31,r31,r24
 srwi r8,r8,5
 sldi r9,r9,2
 sldi r8,r8,2
 clrldi r31,r31,32
 lwzx r9,r6,r9
 addi r31,r31,-4
 lwzx r8,r6,r8
 mr r0,r5                       # number in this group
 mtctr r5
 mr r3,r31
 addi r12,r1,PS-4
 li r29,16
 or r30,r9,r8                   # not 0 = some obstacles (of these words) are marked
 li r28,56
2:                              # step 1: the records
 lwzu r5,4(r3)
 rlwinm r6,r5,28,4,31
 mullw r6,r6,r27
 dcbt 0,r5
 and r6,r6,r7
 rldicr r8,r6,3,60
 lwzx r9,r10,r8
 add r8,r10,r8
 dcbt r5,r28
 cmpw r9,r5
 beq 4f
3:                              # other obstacle: next pair
 cmpwi r9,-1
 addi r6,r6,1
 beq- 5f                        # free: not in the map
 and r6,r6,r7
 rldicr r8,r6,3,60
 lwzx r9,r10,r8
 add r8,r10,r8
 cmpw r9,r5
 bne 3b
4:
 lwz r9,4(r8)
 cmpwi r9,-1
 rlwinm r9,r9,2,0,29
 beq- 5f
 lwzx r9,r11,r9
6:
 stwu r9,4(r12)
 dcbt r9,r29
 dcbt r9,r28
 bdnz 2b
 cmpwi r30,0
 beq 8f
 mtctr r0                       # marked ones go the old way
 addi r12,r1,PS-4
 lwz r6,244(r1)
 mr r5,r26
7:
 srwi r8,r5,5
 clrlwi r9,r5,27
 sldi r8,r8,2
 addi r5,r5,1
 lwzx r8,r6,r8
 lwzu r3,4(r12)
 srw r8,r8,r9
 clrlwi r8,r8,31
 addi r8,r8,-1                  # 0 = marked, -1 = not
 and r3,r3,r8
 stw r3,0(r12)
 bdnz 7b
8:
 mtctr r0
 addi r12,r1,PS-4
 lis r3,CLASS@ha
 li r30,32
 addi r3,r3,CLASS@l
 li r0,48
 li r6,16
                                # step 2: one obstacle after the other; the answer of the comparison (cr6: eq = all
 vcmpequw. v9,v8,v0             # right) is asked when the sums of the next one are under way
nv_one:
 lwzu r29,4(r12)
 lwzu r28,4(r31)
 cmpwi r29,0
 beq- nv_two
 lwz r9,0(r28)
 lwz r8,4(r29)
 lbz r5,127(r28)
 cmpw r9,r3
 clrlwi r8,r8,16
 lhz r9,56(r29)
 cmpwi cr1,r8,0
 bne- nv_two                    # other class
 cmpwi r5,0
 beq- cr1,nv_two                # nobody holds the record
 cmpwi cr1,r9,0x101
 beq- nv_off
 bne- cr1,nv_two                # was off before
 lvx v9,r28,r30                 # turn (9f81a0)
 lvx v10,r28,r0
 vperm v14,v9,v9,v1
 vspltw v15,v9,3
 vsubfp v10,v10,v6
 vmaddfp v13,v2,v9,v0
 vmaddfp v16,v9,v3,v0
 vmaddfp v14,v2,v14,v0
 vmaddfp v17,v4,v15,v0
 vperm v18,v10,v10,v1           # place (9ec2f0)
 vmaddfp v19,v2,v10,v0
 vspltw v11,v13,0
 vspltw v12,v13,1
 vspltw v13,v13,2
 vsubfp v14,v14,v16
 vmaddfp v18,v2,v18,v0
 vmaddfp v16,v10,v3,v0
 vaddfp v11,v11,v12
 vmaddfp v12,v10,v5,v0
 vperm v14,v14,v14,v1
 vspltw v10,v19,0
 vaddfp v11,v11,v13
 vspltw v13,v19,1
 vspltw v19,v19,2
 vsubfp v18,v18,v16
 vmaddfp v14,v9,v4,v14
 vaddfp v10,v10,v13
 vsubfp v17,v17,v11
 lvx v11,r29,r6                 # what the record knows
 vperm v18,v18,v18,v1
 vmaddfp v14,v2,v15,v14
 vaddfp v10,v10,v19
 lvx v9,r29,r30
 vsel v14,v14,v17,v7            # v14 = turn
 vmaddfp v12,v2,v10,v12
 vmaddfp v13,v11,v14,v0
 vmaddfp v12,v18,v4,v12
 vsldoi v15,v13,v13,8
 vaddfp v12,v12,v12             # v12 = place
 vaddfp v13,v13,v15
 vsubfp v9,v9,v12
 vsldoi v15,v13,v13,4
 vandc v9,v9,v8
 vaddfp v13,v13,v15             # sign: q and -q are the same turn
 vcmpgefp v9,v31,v9
 vand v13,v13,v8
 vor v9,v9,v7                   # x y z count
 vxor v14,v14,v13
 vsubfp v11,v11,v14
 vandc v11,v11,v8
 vcmpgefp v11,v31,v11
 bne- cr6,nv_prev               # the one before
 vand v11,v11,v9
 vcmpequw. v11,v11,v0
nv_next:
 addi r26,r26,1
 addi r24,r24,4
 bdnz nv_one
 bne- cr6,nv_prev
 cmpw r26,r17
 blt nv_group
 b a88d53c
nv_off:                         # switched off: nothing to compare when it was off before
 bne- cr6,nv_prev
 cmpwi r9,0
 beq nv_next
 b nv_old
nv_prev:                        # the one before is off by more than the tolerance
 addi r26,r26,-1
 addi r24,r24,-4
 b nv_old
nv_two:
 bne- cr6,nv_prev
nv_old:
 lwz r4,0(r15)
 b a88d23c
5:
 li r9,0
 b 6b
