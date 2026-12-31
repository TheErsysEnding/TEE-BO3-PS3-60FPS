 .machine ppc64
 .text
# instead of 'bl 61e7cc' (wait until all jobs of the picture are finished) at 410700 and 410780: the same wait, then the lists are written again in one piece
 .globl flat_end
flat_end: mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 bl a61e7cc
 bl .flat_all
 addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
