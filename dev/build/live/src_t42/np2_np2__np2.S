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
 .align 4
