# memcpy (947fcc), 1000 places call it, mostly with 16 to 128 bytes and addresses that can be divided by 4.  The old function copies byte by byte until the
# source can be divided by 8 and the rest behind the loops byte by byte again; every loop ends with a wrongly predicted jump.
# Here (source, destination and length can be divided by 4, up to 128 bytes): straight code by size.  The first and the last part are copied with fixed distances
# from the beginning and from the end; in the middle they lie over each other.  Areas that overlap: up to 64 bytes everything is loaded before the first store,
# otherwise the old function.  Only aligned loads and stores of 4 and 8 bytes: this also works in the memory of the graphics chip.  Other cases: old function.
# r0, r4-r12, cr0, cr1, cr5-cr7 are changed as in the old function, r3 is returned.   (written by gen_mc.py)
 .text
 .align 6
 .globl mc_new
mc_new:
 cmpldi 7,5,8
 clrldi 4,4,32                  # the old function takes addresses with something in the upper half as well (the PS3 would stop at such an address)
 cmpldi 1,5,32
 or 6,3,4
 or 7,6,5
 add 11,4,5                     # end of the source
 blt- 7,mc_s
 andi. 0,7,7                    # everything can be divided by 8
 clrldi 3,3,32
 cmpldi 6,5,16
 add 12,3,5                     # end of the destination
 bne 0,mc_4
 bgt 1,mc_33
mc_32: ble 6,mc_16             # 24, 32 bytes
 ld 6,0(4)
 ld 7,-8(11)
 ld 8,8(4)
 ld 9,-16(11)
 std 6,0(3)
 std 7,-8(12)
 std 8,8(3)
 std 9,-16(12)
 blr
mc_16:                          # 8, 16 bytes
 ld 6,0(4)
 ld 7,-8(11)
 std 6,0(3)
 std 7,-8(12)
 blr
 .align 4
mc_33: cmpldi 7,5,64          # 40 to 64 bytes
 bgt 7,mc_65
 ld 6,0(4)
 ld 7,-8(11)
 ld 8,8(4)
 ld 9,16(4)
 ld 10,24(4)
 ld 0,-32(11)
 ld 5,-24(11)
 ld 4,-16(11)
 std 6,0(3)
 std 7,-8(12)
 std 8,8(3)
 std 9,16(3)
 std 10,24(3)
 std 0,-32(12)
 std 5,-24(12)
 std 4,-16(12)
 blr
mc_65: subf 7,4,3               # 72 to 128 bytes: too many for the registers, the areas must not overlap
 add 8,5,5
 add 7,7,5
 cmpldi 6,5,128
 cmplw 1,7,8
 cmpldi 7,5,96
 bgt- 6,mc_old
 blt- 1,mc_old
 ld 6,0(4)
 ld 7,-8(11)
 ld 8,8(4)
 ld 9,16(4)
 std 6,0(3)
 std 7,-8(12)
 std 8,8(3)
 std 9,16(3)
 ld 6,24(4)
 ld 7,32(4)
 ld 8,40(4)
 ld 9,48(4)
 std 6,24(3)
 std 7,32(3)
 std 8,40(3)
 std 9,48(3)
 ld 6,56(4)
 ld 7,-32(11)
 ld 8,-24(11)
 ld 9,-16(11)
 std 6,56(3)
 std 7,-32(12)
 std 8,-24(12)
 std 9,-16(12)
 blelr 7
 ld 6,-64(11)
 ld 7,-56(11)
 ld 8,-48(11)
 ld 9,-40(11)
 std 6,-64(12)
 std 7,-56(12)
 std 8,-48(12)
 std 9,-40(12)
 blr
 .globl mc_old
mc_old: cmpldi 7,5,7            # first word of the old function, then on in it
 b a947fd0
 .align 4
mc_s: cmpldi 6,5,4              # less than 8 bytes
 cmpldi 1,5,0
 andi. 0,6,3
 clrldi 3,3,32
 bne- 6,1f
 bne- 0,mc_old
 lwz 6,0(4)                     # 4 bytes
 stw 6,0(3)
 blr
1: bne+ 1,mc_old
 blr                            # nothing
 .align 4
mc_4: andi. 0,7,3
 clrlwi 7,6,29                  # 4: an address cannot be divided by 8, otherwise only the length: last word first
 bne- 0,mc_old
 cmpwi 5,7,0
 subf 7,3,4
 bne 5,mc_w
 cmplw 1,7,5
 lwz 0,-4(11)
 blt- 1,mc_old                  # source behind the destination and overlapping
 addi 5,5,-4
 stw 0,-4(12)
 cmpldi 7,5,32
 addi 11,11,-4
 cmpldi 6,5,16
 addi 12,12,-4
 bgt 7,mc_33
 b mc_32
mc_w: bgt 1,mc_w33
 ble 6,mc_w16                   # words, 20 to 32 bytes
 lwz 6,0(4)
 lwz 7,-4(11)
 lwz 8,4(4)
 lwz 9,8(4)
 lwz 10,12(4)
 lwz 0,-16(11)
 lwz 5,-12(11)
 lwz 4,-8(11)
 stw 6,0(3)
 stw 7,-4(12)
 stw 8,4(3)
 stw 9,8(3)
 stw 10,12(3)
 stw 0,-16(12)
 stw 5,-12(12)
 stw 4,-8(12)
 blr
mc_w16: lwz 6,0(4)             # 8 to 16 bytes
 lwz 7,-4(11)
 lwz 8,4(4)
 lwz 9,-8(11)
 stw 6,0(3)
 stw 7,-4(12)
 stw 8,4(3)
 stw 9,-8(12)
 blr
mc_w33: subf 7,4,3              # words, 36 to 128 bytes
 add 8,5,5
 add 7,7,5
 cmpldi 6,5,128
 cmplw 1,7,8
 cmpldi 7,5,64
 bgt- 6,mc_old
 blt- 1,mc_old
 lwz 6,0(4)
 lwz 7,-4(11)
 lwz 8,4(4)
 lwz 9,8(4)
 stw 6,0(3)
 stw 7,-4(12)
 stw 8,4(3)
 stw 9,8(3)
 lwz 6,12(4)
 lwz 7,16(4)
 lwz 8,20(4)
 lwz 9,24(4)
 stw 6,12(3)
 stw 7,16(3)
 stw 8,20(3)
 stw 9,24(3)
 lwz 6,28(4)
 lwz 7,-32(11)
 lwz 8,-28(11)
 lwz 9,-24(11)
 stw 6,28(3)
 stw 7,-32(12)
 stw 8,-28(12)
 stw 9,-24(12)
 lwz 6,-20(11)
 lwz 7,-16(11)
 lwz 8,-12(11)
 lwz 9,-8(11)
 stw 6,-20(12)
 stw 7,-16(12)
 stw 8,-12(12)
 stw 9,-8(12)
 blelr 7
 lwz 6,32(4)
 lwz 7,36(4)
 lwz 8,40(4)
 lwz 9,44(4)
 stw 6,32(3)
 stw 7,36(3)
 stw 8,40(3)
 stw 9,44(3)
 lwz 6,48(4)
 lwz 7,52(4)
 lwz 8,56(4)
 lwz 9,60(4)
 stw 6,48(3)
 stw 7,52(3)
 stw 8,56(3)
 stw 9,60(3)
 lwz 6,-64(11)
 lwz 7,-60(11)
 lwz 8,-56(11)
 lwz 9,-52(11)
 stw 6,-64(12)
 stw 7,-60(12)
 stw 8,-56(12)
 stw 9,-52(12)
 lwz 6,-48(11)
 lwz 7,-44(11)
 lwz 8,-40(11)
 lwz 9,-36(11)
 stw 6,-48(12)
 stw 7,-44(12)
 stw 8,-40(12)
 stw 9,-36(12)
 blr
