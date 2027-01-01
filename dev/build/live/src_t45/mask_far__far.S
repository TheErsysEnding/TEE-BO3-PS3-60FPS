# far.S: the colour of the scene is not cleared any more at the start of the picture (mem's word at 3cec20: 243 -> 3, only depth and stencil), and the pixels that no
# surface covers get their black from the triangle that the game draws anyway: directly behind the depth pass the game draws one triangle over the whole picture on the
# far plane (3c81a0, material 'stencilshadow', no colour, no depth write, passes only where nothing has been drawn).  Here it also writes colour: 0 * new + 0 * old =
# black with alpha 0 = the colour of the clear (43daac gives 0 0 0 0).  So a pixel without any surface (map without sky, hole, outside of the map, menu picture) is black
# as before and never shows the last picture.
# Work memory CWORK (8 bytes, zero at the start): 0 = switch (0 = new, 1 = as the game does it), 4 = 1: this picture was not cleared, the triangle has to paint
.text
.globl c_mask
c_mask:                         # place 3cec20 (was: li r4,243, bits of the clear); keeps r3
    lis 11,CWORK@ha
    addi 11,11,CWORK@l
    lwz 12,0(11)
    li 4,243
    cmpwi 12,0
    bne 1f
    lis 12,408
    lwz 12,28852(12)            # material of the triangle; none = 3c81a0 draws nothing, then the clear stays
    cmpwi 12,0
    beq 1f
    lwz 12,24(12)               # its set of techniques, number 2 (the one 3c81a0 asks for); missing = the game draws nothing either
    lwz 12,20(12)
    cmpwi 12,0
    beq 1f
    li 4,3
    li 12,1
    b 2f
1:  li 12,0
2:  stw 12,4(11)
    blr

.globl c_paint
c_paint:                        # place 3db884 (was: nop), in the function that draws collected corners (3db670), behind 421110 = state and programs of the material; r31 = record of the chip state
    lis 11,CWORK@ha
    addi 11,11,CWORK@l
    lwz 12,4(11)
    cmpwi 12,0
    beqlr
    lwz 3,344(31)               # material of this draw
    lis 4,408
    lwz 4,28852(4)
    cmpw 3,4
    bnelr
    li 12,0
    stw 12,4(11)                # once per picture
    mflr 0
    std 0,16(1)
    stdu 1,-128(1)
    lwz 4,1144(31)              # first state word: factors and operation out, colour and alpha are written, blending 0 * new + 0 * old
    rlwinm 4,4,0,0,20
    oris 4,4,0x1800
    ori 4,4,0x111
    clrldi 4,4,32
    std 4,112(1)
    ori 3,31,0
    bl a425580                  # to the chip
    nop
    ld 4,112(1)
    stw 4,1144(31)              # the next material compares with this and sets back what it needs
    addi 1,1,128
    ld 0,16(1)
    mtlr 0
    blr
