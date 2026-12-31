# cube.S (checked and repaired version, attack_post): the colour cube (32 x 1024 pixels at chip memory 2e50000, 60 instructions per pixel) is calculated again in
# every picture, but its inputs stay the same as long as the map does not change its colour settings.  This stub stands instead of the draw call of that pass
# (3d488c, "bl 3db9a8").  It compares everything the pass reads with what was used for the last drawn cube: the code constants 34..36 and 108..123 (state block
# 195b7f0 + 2048 + 16 * n), the material, the picture with the colour table and its whole description (+0 .. +31: name, place in memory (+4), format, order, size)
# and the place of the target.  When all is equal the draw is left out; every 16th picture it is drawn in any case.
# New against the version of post: +4 of the picture (the place of its pixels) was not compared; a gap (the pass did not run in the picture before: loading, menu, video,
# map change, switching this part on; or more than 0.25 s went by) makes the next 64 passes draw in any case, because the memory of the cube or the pixels of the
# table may have been used for something else and the table may still be on its way.
# Work memory CUBEW (416 bytes, zero at the start): 0 = pictures that may still be left out, 4 = switch (1 = always draw), 8 = counter left out, 12 = counter drawn,
# 16.. = copy: material, picture, place of the target, 0, 32 bytes of the picture, 48 bytes constants 34..36, 256 bytes constants 108..123;
# 368 = number of the picture at the last pass, 372 = time of the last pass, 376 = passes that have to be drawn in any case, 380 = counter of the gaps
.text
.globl cube_draw
cube_draw:
    lis 11,CUBEW@ha
    addi 11,11,CUBEW@l
    lis 3,0x196
    addi 3,3,-18448             # state block 195b7f0
    lis 4,408
    lwz 4,29004(4)              # [198714c] setting with the material
    lwz 4,992(4)                # material
    lwz 5,28(4)
    lwz 5,12(5)                 # its picture
    lis 6,0x1b9
    lwz 6,-7100(6)              # [1b8e444] place of the target 70 in the chip's memory
# --- was there a gap since the last pass
    lis 8,0xe1
    lwz 9,-18500(8)             # [e0b7bc] number of the picture (3c63e8 adds one at every change of the picture)
    lwz 0,368(11)
    stw 9,368(11)
    subf 0,0,9
    cmplwi 1,0,1                # 0 = second view of the same picture, 1 = next picture
    mftb 9
    lwz 0,372(11)
    stw 9,372(11)
    subf 0,0,9
    lis 8,0x130                 # 0.25 s of the 79.8 MHz clock
    cmplw 6,0,8
    bgt 1,8f
    bgt 6,8f
# --- compare
9:  lwz 0,16(11)
    lwz 7,20(11)
    lwz 8,24(11)
    xor 0,0,4
    xor 7,7,5
    xor 8,8,6
    or 10,0,7
    or 10,10,8                  # r10 = 0 as long as everything is equal
    li 8,4
    mtctr 8
    addi 8,5,-8                 # the picture, +0 .. +31
    addi 9,11,24
1:  ldu 0,8(8)
    ldu 7,8(9)
    xor 0,0,7
    or 10,10,0
    bdnz 1b
    li 8,6
    mtctr 8
    addi 8,3,2584               # constants 34..36
2:  ldu 0,8(8)
    ldu 7,8(9)
    xor 0,0,7
    or 10,10,0
    bdnz 2b
    li 8,32
    mtctr 8
    addi 8,3,3768               # constants 108..123
3:  ldu 0,8(8)
    ldu 7,8(9)
    xor 0,0,7
    or 10,10,0
    bdnz 3b
    lwz 8,376(11)               # passes that have to be drawn after a gap
    cmpwi 5,8,0
    beq 5,2f
    addi 8,8,-1
    stw 8,376(11)
    b 4f
2:  cmpdi 10,0
    lwz 0,0(11)
    lwz 7,4(11)
    bne 4f
    cmpwi 0,0
    beq 4f
    cmpwi 7,0
    bne 4f
    lwz 7,0(11)                 # equal: no draw; the queued corners are thrown away as the draw function does it at its end
    addi 7,7,-1
    stw 7,0(11)
    lwz 7,8(11)
    addi 7,7,1
    stw 7,8(11)
    li 0,0
    lis 8,0x196
    stw 0,-27352(8)             # [1959528] indices
    stw 0,-27348(8)             # [195952c] corners
    blr
8:  li 0,64                     # a gap (or the very first pass)
    stw 0,376(11)
    lwz 9,380(11)
    addi 9,9,1
    stw 9,380(11)
    b 9b
4:  li 0,15
    stw 0,0(11)
    lwz 7,12(11)
    addi 7,7,1
    stw 7,12(11)
    stw 4,16(11)
    stw 5,20(11)
    stw 6,24(11)
    li 8,4
    mtctr 8
    addi 8,5,-8
    addi 9,11,24
5:  ldu 0,8(8)
    stdu 0,8(9)
    bdnz 5b
    li 8,6
    mtctr 8
    addi 8,3,2584
6:  ldu 0,8(8)
    stdu 0,8(9)
    bdnz 6b
    li 8,32
    mtctr 8
    addi 8,3,3768
7:  ldu 0,8(8)
    stdu 0,8(9)
    bdnz 7b
    b a3db9a8
