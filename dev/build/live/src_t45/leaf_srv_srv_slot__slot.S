# 6d71cc(x, mask): the next one behind x in the list of 58 living things (players, zombies) that belongs to one of the
# teams in mask (or to team 0).  Every zombie asks this in every server frame about all others, and the old code waits
# for three cache lines of every single one of them, one after the other.
# Here the first candidate is looked at like before (players follow each other); after that groups of 16 places:
# ask for all of their lines at once, then for the objects, then look.  The team is asked before the client, so that
# the third line is only read for those that can be meant at all.  Only reads, the result is the same.
# x: +0 object, +14 byte: place in the list, +16 flags (0x20000 = counts); object: +362 team << 12, +468 client;
# client: +23808 not 0 = does not count
.set r0,0; .set r1,1; .set r3,3; .set r4,4; .set r5,5; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r10,10; .set r11,11; .set r12,12
.set cr1,1
.set N,58
.set GO,16                      # places per group
.set XS,-136                    # below the stack pointer: their x
.set ES,-72                     # and their objects
 .text
 .align 4
 .globl sl_next
sl_next:
 lbz r12,14(r3)
 lis r11,0x1744a34@ha
 li r3,0
 addi r12,r12,1
 lwz r11,0x1744a34@l(r11)
 cmpwi r12,N
 rlwinm r8,r12,2,0,29
 add r11,r11,r8
 clrldi r11,r11,32              # r11 = next place, r12 = its number
 bgelr
 lwz r3,0(r11)                  # the first one alone
 addi r12,r12,1
 addi r11,r11,4
 cmpwi r3,0
 beq 2f
 lwz r5,16(r3)
 lwz r6,0(r3)
 andis. r5,r5,2
 beq 2f
 lhz r5,362(r6)
 li r7,1
 rlwinm r5,r5,20,28,31
 slw r7,r7,r5
 cmpwi r5,0
 and r7,r7,r4
 cmpwi cr1,r7,0
 beq 1f                         # team 0
 beq cr1,2f                     # not in the mask
1:
 lwz r7,468(r6)
 cmpwi r7,0
 beqlr
 lwz r7,23808(r7)
 cmpwi r7,0
 beqlr
2:                              # next group
 subfic r5,r12,N
 li r3,0
 cmpwi cr1,r5,0
 cmpwi r5,4
 blelr cr1                      # end of the list: 0
 blt 3f
 lwz r6,0(r11)                  # four empty places at once (most of the list); words, because the list is only
 lwz r7,4(r11)                  # aligned to 4 bytes
 lwz r8,8(r11)
 lwz r9,12(r11)
 or r6,r6,r7
 or r8,r8,r9
 or r6,r6,r8
 cmpwi r6,0
 bne 3f
 addi r11,r11,16
 addi r12,r12,4
 b 2b
3:
 cmpwi r5,GO
 ble 3f
 li r5,GO
3:
 mtctr r5
 addi r7,r1,XS-4
 li r6,16
 add r12,r12,r5
4:                              # step 1: ask for all x
 lwz r3,0(r11)
 addi r11,r11,4
 cmpwi r3,0
 beq 5f
 stwu r3,4(r7)
 dcbt r3,r6
 dcbt 0,r3
5:
 bdnz 4b
 addi r8,r1,XS-4
 li r10,362
 cmplw r8,r7
 mr r9,r8
 bge 2b                         # only empty places
6:                              # step 2: ask for the objects of those that count
 lwzu r3,4(r8)
 lwz r5,16(r3)
 lwz r6,0(r3)
 cmplw cr1,r8,r7
 andis. r5,r5,2
 beq 7f
 stwu r3,4(r9)
 stw r6,ES-XS(r9)
 dcbt r6,r10
7:
 blt cr1,6b
 addi r8,r1,XS-4
 li r10,-1                      # team that was looked at last, r0 = its answer
 cmplw r8,r9
 bge 2b
8:                              # step 3: the questions
 lwzu r3,4(r8)
 lwz r6,ES-XS(r8)
 cmplw cr1,r8,r9
 lhz r5,362(r6)
 rlwinm r5,r5,20,28,31
 cmpw r5,r10
 beq 9f
 li r7,1
 mr r10,r5
 slw r0,r7,r5
 cmpwi r5,0
 and r0,r0,r4
 bne 9f
 mr r0,r7                       # team 0: always
9:
 cmpwi r0,0
 beq 10f
 lwz r7,468(r6)
 cmpwi r7,0
 beqlr
 lwz r7,23808(r7)
 cmpwi r7,0
 beqlr
10:
 blt cr1,8b
 b 2b
