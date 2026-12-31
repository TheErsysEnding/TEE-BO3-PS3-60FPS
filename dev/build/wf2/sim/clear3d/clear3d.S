# clear3d.S: the small pictures of the HUD (step 46) lie together in one target of 1024 x 544 pixels, which is cleared in every picture (557,056 pixels). The game works out the
# rectangle around all windows in use (2 pixels more on every side: 33,348 pixels) and hands it to its clear function, but the function of this version of the game ignores it and
# clears the whole target. Every drawing into the target is limited to its window, so only the windows of the last time are not zero any more: it is enough to clear the
# rectangle around the windows of the last time and of this time, then the WHOLE target is zero again, exactly as before.
# The first time, and when the last time is more than 0.1 s ago (loading, menus), the whole target is cleared as before, also when there is no room for three more words.
# Behind the clear the game sets the scissor for every window itself and opens it again at the end.
# Work memory CLW (32 bytes, zero at the start): 0 switch (0 = on, 1 = everything as in the game, for measuring), 4 left, 6 top, 8 right, 10 bottom of the last windows (16 bit),
#                                                16 time of the last call, 20 number of small clears, 24 number of whole clears
.text
.globl cl_rect
cl_rect:                        # place 43d538 (was: bl 427994); r3 = state, r8 = rectangle x, y, width, height (16 bit each); r4, r5, r7, f1 belong to the clear
    clrldi 8,8,32
    lis 12,CLW@ha
    addi 12,12,CLW@l
    lha 9,0(8)
    lha 10,2(8)
    lha 11,4(8)
    lha 0,6(8)
    add 11,11,9                 # right and bottom
    add 0,0,10
    srawi 6,9,31                # left and top not below zero
    andc 9,9,6
    srawi 6,10,31
    andc 10,10,6
    mftb 6
    lwz 8,16(12)
    stw 6,16(12)
    subf 8,8,6
    lis 6,122                   # 0.1 s
    cmplw 8,6                   # cr0: less = the last call was just now
    lhz 8,8(12)
    sth 11,8(12)
    cmpwi 1,8,0                 # cr1: equal = nothing known yet
    subf 6,11,8                 # right = the larger one
    srawi 8,6,31
    andc 6,6,8
    add 11,11,6
    lhz 8,10(12)
    sth 0,10(12)
    subf 6,0,8                  # bottom = the larger one
    srawi 8,6,31
    andc 6,6,8
    add 0,0,6
    lhz 8,4(12)
    sth 9,4(12)
    subf 6,9,8                  # left = the smaller one
    srawi 8,6,31
    and 6,6,8
    add 9,9,6
    lhz 8,6(12)
    sth 10,6(12)
    subf 6,10,8                 # top = the smaller one
    srawi 8,6,31
    and 6,6,8
    add 10,10,6
    bge 2f
    beq 1,2f
    lwz 6,0(12)
    lwz 8,160(3)                # command list: +4 end, +8 cursor
    cmpwi 6,0
    clrldi 8,8,32
    bne 2f
    subf 11,9,11                # width, height
    rlwimi 9,11,16,0,15
    subf 0,10,0
    rlwimi 10,0,16,0,15
    lwz 6,8(8)
    lwz 11,4(8)
    addi 0,6,12
    cmplw 0,11
    bgt 2f
    lis 11,8
    ori 11,11,0x8c0
    stw 11,0(6)                 # scissor x | width << 16, y | height << 16
    stw 9,4(6)
    stw 10,8(6)
    stw 0,8(8)
    lwz 11,20(12)
    addi 11,11,1
    stw 11,20(12)
    b a427994
2:  lwz 11,24(12)
    addi 11,11,1
    stw 11,24(12)
    b a427994
