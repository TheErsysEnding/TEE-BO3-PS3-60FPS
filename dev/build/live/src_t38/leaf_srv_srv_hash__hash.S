# 9ee1b8: record of a key in a set (r3 = set, r4 = key; r3 = record or 0).  Called 444 times in a server frame
# from 88d250.  The old code holds the record in a temporary counted pointer: one atomic step up and one down
# again (sync, lwarx, stwcx., isync each), without any effect that stays, because the set itself holds the record.
# Here the counter is only read.  The rare case in which the step down would find 0 (a record that nobody holds,
# the old code destroys it) goes to the old code.
# set: +0 map, +8 records; map: +0 pairs (key, index), +8 mask, key ffffffff = free
# object: +4 = size << 16 | number of holders, size 0 = not counted
.set r0,0; .set r1,1; .set r3,3; .set r4,4; .set r5,5; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r10,10; .set r11,11; .set r12,12
.set cr1,1
 .text
 .align 4
 .globl hs_get
hs_get:
 lwz r6,0(r3)
 rlwinm r8,r4,28,4,31
 lis r7,-25033
 lwz r5,8(r3)
 ori r7,r7,31153
 mullw r8,r8,r7
 lwz r9,8(r6)
 lwz r10,0(r6)
 cmpwi r9,0
 ble- 3f
1:
 and r8,r8,r9
 rlwinm r11,r8,3,0,28
 add r11,r10,r11
 clrldi r11,r11,32
 lwz r12,0(r11)
 addi r8,r8,1
 cmpwi r12,-1
 cmpw cr1,r12,r4
 beq- 3f
 bne- cr1,1b
 lwz r7,4(r11)
 cmpwi r7,-1
 rlwinm r7,r7,2,0,29
 beq- 3f
 add r7,r5,r7
 clrldi r7,r7,32
 lwz r9,0(r7)
 cmpwi r9,0
 beq- 3f
 lwz r8,4(r9)
 clrlwi r10,r8,16
 cmpwi cr1,r8,0
 cmpwi r10,0
 beq- 4f
2:
 mr r3,r9
 blr
3:
 li r3,0
 blr
4:
 beq cr1,2b                     # no size: not counted
 stdu r1,-128(r1)
 b a9ee1bc
