# ik. Made by mk.py from r2_server/ik/ik.S, do not edit here.
# ik: "are the feet of this object being put on the ground" (68c7cc), the short way. The function is asked about 200 times per picture under fire (in front of every search for the
# bones of a ray, every pose calculation) and nearly always takes the same way through nine small functions, on which it only reads: everything in order, not time for a new decision yet
# (word 1356 of the state >= time of the picture), decision taken (flag 8 of the object) -> the answer is flag 16 of the object. This way stands here in one piece, in the same order.
# Whatever else (no state yet, time for a new decision, flags to be set, first call of all) goes to the original function from its beginning. Nothing is written here, no table, no switch.
# in: r3 object. out: r3 = 0 / 1. Uses r0, r4 to r12, cr0, cr1, like any called function may.
# object: +4 state, +148 number of the entity + 1, +155 client (negative or flag 1 = object of the server), +156 flags. State: +0 flags (1 = in use), +2 entity, +4 client, +1356 time
 .text
 .globl _start
_start:
 .align 5
 .globl ik_ask
ik_ask:
 lhz 4,148(3)
 lhz 5,156(3)
 lbz 7,155(3)
 lis 9,a2830f38@ha
 addi 4,4,-1
 andi. 0,5,128
 extsh 4,4                     # r4 = number of the entity
 bne 0,9f                      # switched off for this object: 0
 cmplwi 0,4,1024
 lbz 9,a2830f38@l(9)
 bge 0,9f                      # no such entity: 0
 extsb 7,7                     # r7 = client
 andi. 10,5,1                  # an object of the server?
 cmpwi 1,9,0
 cmpwi 6,7,0
 beq 1,8f                      # the very first call
 bne 0,1f
 blt 6,1f
# object of the client: entity behind word f373f4 (+ 0x90000 + 6712 = the player himself) or in the table f373fc
 lis 9,af373f4@ha
 lwz 9,af373f4@l(9)
 lwz 10,0(9)
 addis 11,9,9
 cmpw 0,10,4
 addi 10,11,6712
 beq 0,2f
 lwz 12,-5168(11)              # + 0x80000 + 60368
 andi. 12,12,6
 beq 0,3f
 lwz 12,-5200(11)              # + 0x80000 + 60336
 cmpw 0,12,4
 beq 0,2f
3: lis 11,af373fc@ha
 rlwinm 12,7,2,0,29
 addi 11,11,af373fc@l
 mulli 10,4,1592
 lwzx 11,11,12
 add 10,10,11
2: clrldi 10,10,32
 lbz 9,951(10)
 cmpwi 0,9,1
 beq 0,7f
 cmpwi 0,9,18
 bne 0,8f
 lwz 9,672(10)
 cmpwi 0,9,32
 blt 0,7f
 b 8f
1: mulli 10,4,848              # entity of the server
 lis 9,a17bb2e8@ha
 addi 9,9,a17bb2e8@l
 add 10,10,9
 lbz 9,359(10)
 cmpwi 0,9,1
 cmpwi 1,9,18
 beq 0,7f
 lwz 9,472(10)
 bne 1,8f
 cmpwi 0,9,0
 beq 0,8f
7: lwz 6,4(3)                  # the state
 lis 9,a22c7bcc@ha
 cmplwi 0,6,0
 lwz 9,a22c7bcc@l(9)
 beq 0,8f                      # none yet
 lhz 10,0(6)
 lhz 11,2(6)
 lbz 12,4(6)
 lwz 0,1356(6)
 andi. 10,10,1
 extsh 11,11
 beq 0,8f
 extsb 12,12
 xor 11,11,4
 xor 12,12,7
 cmpw 1,0,9
 or 11,11,12
 andi. 10,5,8
 cmpwi 6,11,0
 beq 0,8f                      # no decision yet
 blt 1,8f                      # time for a new decision
 bne 6,8f                      # the state belongs to another object
 rlwinm 3,5,28,31,31           # flag 16
 blr
8: stdu 1,-160(1)              # the original function
 b a68c7d0
9: li 3,0
 blr
