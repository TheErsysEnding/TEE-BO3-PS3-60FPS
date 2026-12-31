# cloud.S: hooks of cloud.c
 .machine ppc64
 .text
 .globl .cld_draw
 .globl .cld_new
 .globl .cld_live
 .globl cld_tab
# in place of "bl 424890" at 3df5d8 (function 3df310, draws one particle cloud): r3 command state, r4 streams, r5 numbers of the draw, r29 source state
.cld_draw:
 mflr 0
 stdu 1,-144(1)
 std 0,160(1)
 std 3,112(1)
 std 4,120(1)
 std 5,128(1)
 mr 6,29
 bl .cld_list
 ld 0,160(1)
 cmpwi 3,0
 ld 3,112(1)
 ld 4,120(1)
 ld 5,128(1)
 mtlr 0
 addi 1,1,144
 bnelr
 b a424890
# in place of "ld r0,352(r1)" at 3e5260 (end of the function that makes the buffer): r30 = buffer, 6144 bytes more behind its 12304 (size at 3e4f44)
.cld_new:
 mr 3,30
 addi 4,30,12304
 bl .cld_setup
 ld 0,352(1)
 b a3e5264
# only for the test in the running game: the buffer is there already, the copy goes to the address in r3 (mcall)
.cld_live:
 lis 4,0x196
 mr 0,3
 ori 4,4,0x78ec
 lwz 3,0(4)
 mr 4,0
 clrlwi 3,3,1
 addis 3,3,0x3000
 b .cld_setup
 .balign 16
cld_tab:
 .byte 0,1,2,3,0,1,2,3,4,5,6,7,4,5,6,7        # x x y y
 .long 0,0x80000000,0,0x80000000                # + - + -
 .float 0.5,2.0,0.125,0.25                      # half, reserve in units, half a block in x (and one step in z), half a block in y (and one step in x)
 .float -0.875,-0.75,-0.9375,0.0625             # middle of the first block, half a block in z
 .float 0,1,2,3
 .float -1e6,1e6,15.0,0.01                      # no limit, no limit, last cell, smallest step
 .long 0xff000000,0xff0000c0,0xff000180,0xff000240       # 192 numbers per column, minus 1 in the top byte
 .long 768,768,768,768
