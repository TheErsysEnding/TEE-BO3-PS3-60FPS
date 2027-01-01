# fxl.S: the piece for the job r_draw_lit (made by mkpiece.py from piece.c, SPE code) and the calls of cldset.c
 .machine ppc64
 .text
 .balign 128
 .globl fxl_prog
fxl_prog:
 .incbin "@BO3@/build/live/src_t44/fxl_fxl__pc_piece.bin", 0, 4
 .long CLW
 .incbin "@BO3@/build/live/src_t44/fxl_fxl__pc_piece.bin", 8
# the word at b99d90 (part of the job program) is "b fxl_ref": it only tells the job where fxl_prog lies
 .globl fxl_ref
 .set fxl_ref, fxl_prog + 0x9d90
 .globl .cld_new
 .globl .cld_live
# in place of "ld r0,352(r1)" at 3e5260 (end of the function that makes the buffer of the drops): r30 = buffer, 6144 bytes more behind its 12304 (size at 3e4f44)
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
