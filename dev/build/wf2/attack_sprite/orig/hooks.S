# hooks.S: marks PER DRAW for the effect programs of fxp (build/wf2/fx/pd/c/fxp.c), used by the loop that draws the effect surfaces (3ddd78..3de1a4).
# The SPE job fx_draw (17 changed words, spe.json) writes one byte into every surface entry (+15), and begins a new surface when it changes:
#   10 = the elements of the surface have an animated picture, 2 = with two pictures blended, 4 = played backwards, 20 = fade distance 0 (nobody asks for a soft edge).  0 = unknown (trails, surfaces of the main processor).
# The programs read two numbers of constant 0 of the material ('desaturation'), which stand in the command state (+1264): z 1 = one picture is enough, w 1 = blended with the source alpha, w -1 = that and no soft edge.
# fxd_draw writes the numbers of this draw there, just before the draw is finished; the loop sets the numbers of the material anew at every start (420788), so nothing has to be put back.
# Only materials with w = 1 are touched: fxp sets that only when all programs of the material are effect_simple.
 .machine ppc64
 .text
 .globl .fxd_join
 .globl .fxd_draw
# in: r21 surface entry, r30 command state.  out: r9, r10 = numbers z, w for this draw; cr1 equal = they stand there already, or the material is not ours.  changes r0, r3..r11, ctr, cr0, cr1
.fxd_want:
 lis 3,FXPW@ha
 lwz 3,FXPW@l(3)
 andi. 3,3,8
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
3: rlwimi 10,7,26,0,0        # bit 20 -> sign of w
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
.fxd_join:
 bne 5f
 bl .fxd_want
 bne 1,5f
 li 4,0
 lwz 5,120(1)
 b a3de0d8
5: b a3ddfa0
# 3de0d0, before: lhz r4,10(r21)
.fxd_draw:
 mflr 12
 bl .fxd_want
 beq 1,6f
 stw 9,1272(30)
 stw 10,1276(30)
 lwz 3,1232(30)              # constant 0 has changed
 oris 3,3,0x8000
 stw 3,1232(30)
 li 3,1
 stb 3,1202(30)
6: mtlr 12
 lhz 4,10(21)
 blr
