# The game loads textures and models from the disk while playing. When the memory for them is full it reads the most important missing one,
# finds no place for it, throws it away and starts again with the same one in the next picture: up to 125 useless loads per second, each with a
# search through some thousand entries, a read of 256 KB and the unpacking. Now, after a load without a place, the next search comes only
# after SCANT ticks of the clock (79.8 MHz). As long as there is a place for everything nothing changes.
# 433828 bl 4324d8: r3 = job (+8 state, 0 = nothing found)      SCANW = time of the last load without a place
 .text
 .align 4
 .globl tex_scan
tex_scan: lis 11,SCANW@ha
 mftb 0
 lwz 12,SCANW@l(11)
 cmpwi 12,0
 beq 1f
 subf 12,12,0
 lis 0,SCANT@h
 cmplw 12,0
 bltlr
1: b a4324d8
# 433650, 4336b8 bl 431990: a load is finished; r3 = job (+16 = cancelled), r4 = its part (+28 = memory, 0 = there was no place)
 .globl tex_done
tex_done: lwz 0,28(4)
 cmpwi 0,0
 bne 1f
 lbz 0,16(3)
 cmpwi 0,0
 bne 1f
 lis 11,SCANW@ha
 mftb 0
 ori 0,0,1
 stw 0,SCANW@l(11)
1: b a431990
