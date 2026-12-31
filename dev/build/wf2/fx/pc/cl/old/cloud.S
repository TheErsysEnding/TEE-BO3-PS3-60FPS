# cloud.S: stub in place of "bl 424890" at 3df5d8 (function 3df310, draws one particle cloud): r3 command state, r4 streams, r5 numbers of the draw, r29 source state
 .machine ppc64
 .text
 .globl .cld_draw
 .globl cld_tab
.cld_draw:
 mflr 0
 std 0,16(1)
 stdu 1,-160(1)
 std 3,112(1)
 std 4,120(1)
 std 5,128(1)
 mr 6,29
 addi 7,1,136
 bl .cld_list
 cmpwi 3,0
 beq 2f                       # no drop inside of the view: nothing to draw
 mr 6,3
 ld 3,112(1)
 ld 4,120(1)
 ld 5,128(1)
 blt 1f
 lwz 6,4(4)                   # address of the index list for this draw
 stw 6,152(1)
 lwz 6,148(1)
 stw 6,4(4)
 addi 5,1,136
 bl a424890
 ld 4,120(1)
 lwz 6,152(1)
 stw 6,4(4)
 b 2f
1: bl a424890
2: addi 1,1,160
 ld 0,16(1)
 mtlr 0
 blr
 .balign 16
cld_tab:                      # 16 bit numbers of 8 drops out of three vectors: first step (A, B), second step (that, C)
 .byte 0,1,6,7,12,13,18,19,24,25,30,31,0,1,0,1
 .byte 0,1,2,3,4,5,6,7,8,9,10,11,20,21,26,27
 .byte 2,3,8,9,14,15,20,21,26,27,0,1,0,1,0,1
 .byte 0,1,2,3,4,5,6,7,8,9,16,17,22,23,28,29
 .byte 4,5,10,11,16,17,22,23,28,29,0,1,0,1,0,1
 .byte 0,1,2,3,4,5,6,7,8,9,18,19,24,25,30,31
