# mask2.S = build/wf2/post/part/mask.S with two additions (attack_cond): the left out clear still sets the counter 1987548 to 0 (cl_check), a clear of colours directly behind a mask (cl_scan)
# mask.S: the HUD draws a mask over the whole picture into the stencil memory (1280 x 1080 pixels, colour mask 0) and clears the stencil memory twice, each time
# with a wait until the chip is idle.  In the running game no element of the HUD asks the stencil memory.  cl_scan looks through the command list of the 2D part
# before it is worked off (one type byte per command, about 100 commands): when no command tests the stencil, cl_check leaves out the masks and the clears of the
# stencil memory alone.  With one single tester (pause menu, lists with a scroll area) everything stays as it was.  The next 3D picture clears depth and stencil itself.
#   command: +0 length, +4 type (0 = end), +5 80 = only for the small extra pictures, type 5 = clear (+8 bits: 1 depth 2 stencil f0 colours),
#   types 22 and 25: +14 stencil level, +15 bit 80 = writes the mask; type 23: +18, +19; type 27: +24, +25
# Work memory MASKW (32 bytes, zero at the start): 0 = leave out in this picture, 4 = switch (1 = as the game does it, 2 = leave out in any case, only for measuring in the pause menu), 8 = commands left out, 12 = pictures with, 16 = pictures without
.text
.globl cl_scan
cl_scan:                        # place 3c69b8 (was: ori r5,r3,0); r3 list, r4 = 0 for the main picture; keeps r3, r4, cr1
    clrldi 5,3,32
    li 8,0                      # result: 0 = nothing is left out
    lis 11,MASKW@ha
    addi 11,11,MASKW@l
    cmpwi 4,0
    lwz 0,4(11)
    bne 8f
    cmpwi 0,0
    li 12,0                     # 1 = a mask was seen and no command of type 23 after it (that one sets the same constants again)
    li 10,512
    beq 1f
    cmpwi 0,2
    bne 8f
    li 8,1                      # measuring: always leave out
    b 8f
1:  lbz 6,4(5)
    lbz 7,5(5)
    dcbt 5,10
    cmpwi 6,0
    lwz 9,0(5)
    beq 6f
    andi. 7,7,0x80              # for another picture, does not run here
    bne 5f
    cmpwi 6,23
    bne 2f
    lbz 7,18(5)
    lbz 0,19(5)
    li 12,0
    b 4f
2:  cmpwi 6,8                   # types 1..8: values, matrices, clear
    bgt 21f
    cmpwi 6,5
    bne 5f
    lbz 0,8(5)                  # attack_cond: a clear of colours directly behind a mask: the mask has locked the colours, without the mask it would really clear them
    andi. 0,0,0xfd
    beq 5f
    cmpwi 12,0
    bne 8f
    b 5f
21: cmpwi 6,29                  # projection
    beq 5f
    cmpwi 12,0                  # any other drawing command directly behind a mask: it could use constants of the mask
    bne 8f
    cmpwi 6,27
    beq 3f
    cmpwi 6,22
    cmpwi 7,6,25
    beq 9f
    bne 7,5f                    # commands without a stencil level
9:  lbz 7,14(5)
    lbz 0,15(5)
    b 4f
3:  lbz 7,24(5)
    lbz 0,25(5)
4:  cmpwi 7,0
    andi. 0,0,0x80
    beq 7f
    li 12,1                     # a mask
    b 5f
7:  cmpwi 7,0                   # level 0: does not ask
    bne 8f                      # asks the stencil: everything stays
5:  add 5,5,9
    clrldi 5,5,32
    b 1b
6:  cmpwi 12,0
    bne 8f
    li 8,1
8:  stw 8,0(11)
    cmpwi 8,0
    li 9,12
    bne 10f
    li 9,16
10: lwzx 7,11,9
    addi 7,7,1
    stwx 7,11,9
    ori 5,3,0
    blr

.globl cl_check
cl_check:                       # place 3c6a24 (was: cmpwi r4,0); r3 command, r4 = 0: does not run here, r5 type; keeps r3, r5; result in cr0: equal = leave out
    cmpwi 4,0
    beqlr
    lis 6,MASKW@ha
    lwz 0,MASKW@l(6)
    cmpwi 0,0
    beq 8f
    cmpwi 5,5
    li 0,19
    bne 1f
    lbz 0,8(3)
    cmpwi 0,2                   # stencil alone
    bne 8f
    li 0,0                      # attack_cond: the command (3ca8dc) also sets this counter back to 0: 3c7100 (output for two views, field dac68 = 2) draws its last
    lis 4,408                   # step only when it is 0, so without this store that step came once and never again
    stw 0,30024(4)              # 1987548
    b 7f
1:  cmpwi 5,23
    beq 2f
    li 0,15
    cmpwi 5,22
    beq 2f
    cmpwi 5,25
    beq 2f
    li 0,25
    cmpwi 5,27
    bne 8f
2:  lbzx 0,3,0
    andi. 0,0,0x80
    beq 8f
7:  addi 6,6,MASKW@l
    lwz 4,8(6)
    addi 4,4,1
    stw 4,8(6)
    cmpw 4,4
    blr
8:  cmpwi 4,0
    blr
