# ndz_hooks.S: places in the game's code for ndz.c, and the marks per draw (fx's hooks.S with one more number: w = 2)
#   surface entry +15 (written by the SPE job fx_draw with fx's 17 changed words, else 0 = unknown): 10 = the elements of the surface have an animated picture, 2 = two pictures blended, 4 = backwards, 20 = fade distance 0 (nobody asks for a soft edge)
#   The programs read two numbers of constant 0 of the material ('desaturation'), which stand in the command state (+1264): z 1 = one picture is enough,
#   w 1 = blended with the source alpha, w 2 = that, and the surface is not in the depth range of the weapon in the hand (bit 16 of the key), sign of w = no soft edge.
#   ndz_draw writes the numbers of this draw there, just before the draw is finished; the loop sets the numbers of the material anew at every start (420788), so nothing has to be put back.
#   Only materials with w = 1 are touched: ndz.c sets that only when all programs of the material are effect_simple.
 .machine ppc64
 .text
 .globl .ndz_end
 .globl .ndz_copy
 .globl .ndz_key
 .globl .ndz_bar
 .globl .ndz_join
 .globl .ndz_draw
 .globl .ndz_call
 .globl .ndz_test
# 24a86c: end of a batch of files
.ndz_end:
 mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 lis 3,ndz_items@h
 ori 3,3,ndz_items@l
 bl .ndz_load
9: addi 1,1,112
 ld 0,16(1)
 mtlr 0
 blr
# mcall with r3 = mode (test in the running game)
.ndz_test:
 mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 lis 4,ndz_items@h
 ori 4,4,ndz_items@l
 bl .ndz_mode
 b 9b
# 3cdc78, before: rlwinm r3,r30,0,30,30 (r29 view, r30 parts of the copy function)
.ndz_copy:
 mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 clrldi 3,29,32
 clrldi 4,30,32
 bl .ndz_want
 b 9b
# 3ce7a0, before: lwz r3,1904(r26) (r26 view; beginning of the drawing of a view, all volatile registers are free): picture 15 = depth buffer of this view.  Every list starts with a copy of this block; the game itself sets the number only for the copy (3cdce0, the same value)
.ndz_key:
 lwz 5,1908(26)
 lis 4,0xa0
 lbz 0,1916(26)
 ori 4,4,0x61
 lwz 3,1904(26)
 rlwimi 4,0,24,0,7
 stw 4,3960(5)
 blr
# 3d001c, before: ori r3,r29,0 (r29 source, low half of r30 state; lists 19 and 20, right behind the surface).  Only for the test (mode 20): wait until everything before is drawn
.ndz_bar:
 ori 3,29,0
 lis 4,NDZW@ha
 lwz 4,NDZW@l(4)
 andi. 4,4,32
 beqlr
 clrldi 9,30,32
 lwz 5,160(9)                # context: 4 end, 8 writing position
 lwz 6,8(5)
 lwz 7,4(5)
 addi 8,6,8
 cmplw 8,7
 bgtlr
 lis 4,4
 ori 4,4,0x110               # wait for idle
 stw 4,0(6)
 li 4,0
 stw 4,4(6)
 stw 8,8(5)
 blr
.ndz_call:
 mtctr 5
 bctr
# in: r21 surface entry, r27 key of the group, r30 command state.  out: r9, r10 = numbers z, w for this draw; cr1 equal = they stand there already, or the material is not ours.  changes r0, r3..r11, ctr, cr0, cr1
.ndz_mark:
 lis 3,NDZW@ha
 lwz 3,NDZW@l(3)
 andi. 3,3,9
 bne 4f                      # switched off
 lwz 3,344(30)               # material
 lwz 4,20(3)
 rlwinm. 4,4,28,26,31        # number of constants
 lwz 5,32(3)
 beq 4f
 mtctr 4
 lis 6,0x5daf
 ori 6,6,0xfd11
1: lwz 7,0(5)
 cmplw 7,6
 beq 2f
 addi 5,5,32
 bdnz 1b
 b 4f
2: lwz 10,28(5)              # w of the material
 lis 8,0x3f80
 cmplw 10,8
 bne 4f
 lwz 9,24(5)                 # z of the material
 lbz 7,15(21)
 andi. 0,7,0x16
 cmpwi 0,0x10
 bne 3f
 ori 9,8,0
3: andis. 0,27,1             # bit 16 of the key: weapon in the hand
 bne 5f
 lis 10,0x4000               # 2
5: rlwimi 10,7,26,0,0        # bit 20 -> sign of w
 lwz 3,1272(30)
 lwz 4,1276(30)
 xor 3,3,9
 xor 4,4,10
 or 3,3,4
 cmpwi 1,3,0
 blr
4: cmpw 1,3,3
 blr
# 3ddf9c, before: beq 3de0d8 (the surface continues the last one: same draw): only when the numbers are the same too
.ndz_join:
 bne 5f
 bl .ndz_mark
 bne 1,5f
 li 4,0
 lwz 5,120(1)
 b a3de0d8
5: b a3ddfa0
# 3de0d0, before: lhz r4,10(r21); beginning of a new draw, everything else of the state is set.  All volatile registers are free here
.ndz_draw:
 mflr 12
 bl .ndz_mark
 beq 1,6f
 stw 9,1272(30)
 stw 10,1276(30)
 lwz 3,1232(30)              # constant 0 has changed
 oris 3,3,0x8000
 stw 3,1232(30)
 li 3,1
 stb 3,1202(30)
# every group of surfaces begins with the numbers of the material (420788), so constant 0 is 'changed' there each time.  When the draw needs exactly the program of the last record, that record is enough, as in the game:
# same program (1201 = 0), nothing changed but constant 0 (mask 1232..1247), constant 0 is what stands in the last record, and nobody else has written a record since (writing position of the context, 36)
6: lis 8,(NDZW+1120)@ha
 addi 8,8,(NDZW+1120)@l      # 0 state, 4 writing position at the last draw, 8 a record was due, 16 constant 0
 lwz 3,160(30)
 lwz 11,36(3)                # writing position now
 lbz 7,1201(30)
 lbz 6,1202(30)
 lwz 5,1232(30)
 xoris 5,5,0x8000            # 0 = only constant 0
 lwz 4,1236(30)
 or 5,5,4
 lwz 4,1240(30)
 or 5,5,4
 lwz 4,1244(30)
 or 5,5,4
 or 5,5,7                    # another program: a complete record is needed
 lwz 3,0(8)
 xor 3,3,30
 or 5,5,3
 lwz 4,1264(30)              # constant 0
 lwz 3,16(8)
 stw 4,16(8)
 xor 3,3,4
 or 5,5,3
 lwz 4,1268(30)
 lwz 3,20(8)
 stw 4,20(8)
 xor 3,3,4
 or 5,5,3
 lwz 4,1272(30)
 lwz 3,24(8)
 stw 4,24(8)
 xor 3,3,4
 or 5,5,3
 lwz 4,1276(30)
 lwz 3,28(8)
 stw 4,28(8)
 xor 3,3,4
 or 5,5,3
 lwz 4,4(8)                  # where the record of the last draw stands, if there was one
 lwz 3,8(8)
 cmpwi 3,0
 beq 7f
 lbz 3,0(4)                  # kind of the record: ca
 xori 3,3,0xca
 or 5,5,3
 lbz 3,6(4)                  # number of constants in it
 slwi 3,3,4
 add 4,4,3
 addi 4,4,32
7: xor 4,4,11
 or 5,5,4
 cntlzw 5,5
 srwi 5,5,5                  # 1 = all equal
 neg 5,5
 andc 6,6,5                  # then: nothing to record because of constants
 or 7,7,6
 lwz 3,1232(30)
 clrlwi 5,5,31
 slwi 5,5,31
 andc 3,3,5                  # and the bit of constant 0 goes
 stw 3,1232(30)
 stb 6,1202(30)
 stw 30,0(8)
 stw 11,4(8)
 stw 7,8(8)
 mtlr 12
 lhz 4,10(21)
 blr
