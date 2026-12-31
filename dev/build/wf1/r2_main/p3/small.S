# two small things of the main thread behind and before the scene
 .text
 .align 4
# ---- np_due: dc8244 "bl np_due" (was bl poll_due, in our own part poll.S): the network status (sceNpManagerGetStatus, 0.2 to 0.3 ms for one call) is asked every 500 ms instead of every 100 ms.
#      r30 = {time of the last question, answer ..}; cr7 = eq: ask now (time renewed), ne: old answer
 .set NPT,39900000
 .globl np_due
np_due: lwz 4,0(30)
 mftb 5
 clrldi 5,5,32
 cmpwi 0,4,0
 beq 0,7f
 subf 6,4,5
 clrldi 6,6,32
 lis 7,NPT@h
 ori 7,7,NPT@l
 cmpld 0,6,7
 bge 0,7f
 li 4,1
 cmpwi 7,4,0
 blr
7: cmpwi 0,5,0
 bne 8f
 li 5,1
8: stw 5,0(30)
 cmpw 7,5,5
 blr
# ---- pdat: 58cb00 "bl pdat" (was bl a39c74, cellPadGetData): the game asks all four places in every picture; a place without a controller (list of cellPadGetInfo2 at 124(r1), read by the same function just before)
#      has no data, the answer of the system is "no device" and the game goes on with the next one. Now it is not asked at all. r3 = place 0..3, r4 = buffer
 .globl pdat
pdat: slwi 5,3,2
 add 5,5,1
 lwz 0,124(5)
 andi. 0,0,1                 # connected?
 beq 1f
 b aa39c74
1: lis 3,0x8012              # CELL_PAD_ERROR_NO_DEVICE 80121107
 ori 3,3,0x1107
 extsw 3,3
 blr
