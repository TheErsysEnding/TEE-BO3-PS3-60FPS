# 4a8bb0 looks through 1152 entries of 64 bytes (72 KB, 577 cache lines) for the few that are in use; 4/5 of its time
# it waits for the next line.  Here the search asks for the lines 8 ahead and looks at two entries at once.
# Place: 4a8c1c, the head of the loop.  r31 = entry, r23 = number of the entry; found: 4a8c38 with r24 = entry,
# r25 = its +16; the old body comes back to the head with r31 and r23 one further.  End: 4a8e40.
# entry: +4 byte: 0 = free, +16: object of the physics or 0
.set r3,3; .set r6,6; .set r7,7; .set r8,8; .set r9,9; .set r23,23; .set r24,24; .set r25,25; .set r31,31
.set cr1,1
.ifndef AHEAD
.set AHEAD,8
.endif
.set N,1152
 .text
 .align 4
 .globl sc_next
sc_next:
 cmpwi r23,0
 li r6,128*AHEAD
 bne 1f
 li r7,AHEAD                    # at the start: the first lines
 mr r8,r31
 mtctr r7
0:
 dcbt 0,r8
 addi r8,r8,128
 bdnz 0b
1:
 lwz r25,16(r31)
 lwz r8,80(r31)
 dcbt r31,r6
 or r9,r25,r8
 cmpwi r9,0
 bne 3f                         # one of the two is in use (behind the last entry: just a look, no harm)
 addi r23,r23,2
 addi r31,r31,128
2:
 cmpwi r23,N
 blt 1b
 b a4a8e40
3:
 lbz r3,4(r31)
 cmpwi r25,0
 cmpwi cr1,r3,0
 beq 4f
 bne cr1,5f
4:                              # not this one: one further
 addi r23,r23,1
 addi r31,r31,64
 b 2b
5:
 clrldi r24,r31,32
 b a4a8c38
