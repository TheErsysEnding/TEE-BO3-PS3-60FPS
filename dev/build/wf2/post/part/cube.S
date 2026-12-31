# cube.S: the colour cube (32 x 1024 pixels at chip memory 2e50000, 60 instructions per pixel) is calculated again in every picture, but its inputs stay
# the same as long as the map does not change its colour settings.  This stub stands instead of the draw call of that pass (3d488c, "bl 3db9a8").
# It compares everything the pass reads with what was used for the last drawn cube: the code constants 34..36 and 108..123 (state block 195b7f0 + 2048 + 16 * n),
# the material and the picture with the colour table.  When all is equal the draw is left out; every 16th picture it is drawn in any case.
# Work memory CUBEW (416 bytes, zero at the start): 0 = pictures that may still be left out, 4 = switch (1 = always draw), 8 = counter left out, 12 = counter drawn,
# 16.. = copy: material, picture, 6 words of the picture, 48 bytes constants 34..36, 256 bytes constants 108..123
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
    addi 6,11,16                # copy
    lwz 0,0(6)
    lwz 7,4(6)
    xor 0,0,4
    xor 7,7,5
    or 10,0,7                   # r10 = 0 as long as everything is equal
    li 8,3
    mtctr 8
    addi 8,5,0                  # words +8 .. +28 of the picture: address, format, swizzle, filter, size
    addi 9,6,0
1:  ld 0,8(8)
    ld 7,8(9)
    addi 8,8,8
    addi 9,9,8
    xor 0,0,7
    or 10,10,0
    bdnz 1b
    li 8,6
    mtctr 8
    addi 8,3,2592               # constants 34..36
2:  ld 0,0(8)
    ld 7,8(9)
    addi 8,8,8
    addi 9,9,8
    xor 0,0,7
    or 10,10,0
    bdnz 2b
    li 8,32
    mtctr 8
    addi 8,3,3776               # constants 108..123
3:  ld 0,0(8)
    ld 7,8(9)
    addi 8,8,8
    addi 9,9,8
    xor 0,0,7
    or 10,10,0
    bdnz 3b
    cmpdi 10,0
    lwz 0,0(11)
    lwz 7,4(11)
    bne 4f
    cmpwi 0,0
    beq 4f
    cmpwi 7,0
    bne 4f
    addic 0,0,-1                # equal: no draw; the queued corners are thrown away as the draw function does it at its end
    stw 0,0(11)
    lwz 7,8(11)
    addi 7,7,1
    stw 7,8(11)
    li 0,0
    lis 8,0x196
    stw 0,-27352(8)             # [1959528] indices
    stw 0,-27348(8)             # [195952c] corners
    blr
4:  li 0,15
    stw 0,0(11)
    lwz 7,12(11)
    addi 7,7,1
    stw 7,12(11)
    stw 4,0(6)
    stw 5,4(6)
    li 8,3
    mtctr 8
    addi 8,5,0
    addi 9,6,0
5:  ld 0,8(8)
    addi 8,8,8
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
