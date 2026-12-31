 .machine ppc64
 .text
 .globl _start
_start:
 .globl h_pmove
h_pmove:                       # instead of the call of the movement, r3 = its record, first word = player state
 mflr 0; std 0,16(1); stdu 1,-128(1); std 3,112(1)
 bl a73cdb8
 ld 3,112(1); clrldi 3,3,32; lwz 3,0(3)
 bl .pred_after
 addi 1,1,128; ld 0,16(1); mtlr 0; blr
 .align 4
 .globl h_snap
h_snap:                        # instead of 'li r3,744' in front of the copy: r24 client data, r18 server's state, r19 predicted state
 mflr 0; std 0,16(1); stdu 1,-128(1)
 ori 3,24,0; ori 4,18,0; ori 5,19,0
 bl .pred_snap
 addi 1,1,128; ld 0,16(1); cmpwi 3,0; mtlr 0; bne 1f
 li 3,744; blr
1: b a118e8c
