.text
.align 4
# ---- pdat: 58cb00 "bl pdat" (was bl a39c74, cellPadGetData): the game asks all four places in every picture; a place without a controller (list of cellPadGetInfo2 at caller r1+124 = r4-112, since r4=caller r1+236, read by the same function just before)
#      has no data, the answer of the system is "no device" and the game goes on with the next one. Now it is not asked at all. Using r4 instead of r1 stays valid even when gen.py wraps cb_pad with a stack frame. r3 = place 0..3, r4 = buffer
 .globl pdat
pdat: slwi 5,3,2
 add 5,5,4
 lwz 0,-112(5)
 andi. 0,0,1                 # connected?
 beq 1f
 b aa39c74
1: lis 3,0x8012              # CELL_PAD_ERROR_NO_DEVICE 80121107
 ori 3,3,0x1107
 extsw 3,3
 blr
.align 4
