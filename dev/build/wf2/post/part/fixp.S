# fixp.S: own shorter forms of the full-screen pixel programs (depth copy, colour correction, edge smoothing).
# These programs of the game lie at fixed places in the chip's memory. The stubs stand instead of the draw calls ("bl 3db9a8") of the three passes. At the first draw
# they check with a sum over the whole program that exactly the known program lies there, then write our program over it (it is never longer) and note that in the head of the
# program in main memory (byte 2 = number of registers, taken from there by the game for every draw). When the game ever loads the program again the head is the
# old one again and the exchange happens once more. Everything unknown stays as it is.
# Table per program (at the end of the file, made by mkfix.py): material pointer, old head word, new head word, number of 8 byte words of the old program, its sum (8 bytes), offset of our program, its number of words
# Work memory FIXW: 0 = 1: put the game's own programs back (only with -DTEST), 4 = counter exchanged, 8.. = 4 marks "not ours", 32.. = 16 bytes picture size that is in the edge smoothing program, 64.. = saved programs (TEST)
.text
.globl fix_fz, fix_cc, fix_cn, fix_fx, fix_tab
fix_fz:
    li 12,0
    b fix_go
fix_cc:
    li 12,1
    b fix_go
fix_cn:
    li 12,2
    b fix_go
fix_fx:
    li 12,3
fix_go:
    mflr 0
    std 0,16(1)
    stdu 1,-112(1)
    bcl 20,31,1f
1:  mflr 11
    addi 11,11,fix_tab-1b
    rlwinm 9,12,5,0,26
    add 11,11,9                 # r11 = row of the table (32 bytes)
    lis 10,FIXW@ha
    addi 10,10,FIXW@l           # r10 = work memory
    rlwinm 9,12,2,0,29
    add 9,9,10
    lwz 0,8(9)
    cmpwi 0,0
    bne 9f                      # another program than ours: never touch it
    lwz 3,0(11)
    lwz 3,0(3)                  # material
    cmpwi 3,0
    beq 9f
    lwz 4,24(3)                 # set of techniques
    lwz 4,20(4)                 # the one for flat pictures
    cmpwi 4,0
    beq 9f
    lwz 4,16(4)                 # entry of the pixel program
    lwz 5,4(4)                  # its head in main memory
    lwz 6,8(4)                  # its place in the chip's memory
    lwz 7,0(5)
.ifdef TEST
    lwz 0,0(10)
    cmpwi 0,1
    beq 7f
.endif
    lwz 8,8(11)
    cmplw 7,8
    beq 6f                      # our program is there
    lwz 8,4(11)
    cmplw 7,8
    bne 8f
    lwz 0,12(11)                # sum over the program
    mtctr 0
    lis 3,0x0100
    ori 3,3,0x01b3
    li 7,0
    addi 8,6,-8
2:  ldu 0,8(8)
    xor 7,7,0
    mulld 7,7,3
    bdnz 2b
    ld 0,16(11)
    cmpld 7,0
    bne 8f
.ifdef TEST
    lwz 0,12(11)                # keep the game's program for comparisons
    mtctr 0
    lwz 8,28(11)
    rlwinm 8,8,16,16,31         # (upper half: place in the work memory)
    add 8,8,10
    addi 8,8,-8
    addi 7,6,-8
3:  ldu 0,8(7)
    stdu 0,8(8)
    bdnz 3b
.endif
    lwz 7,28(11)
    rlwinm 7,7,0,16,31
    mtctr 7
    lwz 8,24(11)
    bcl 20,31,4f
4:  mflr 3
    addi 3,3,fix_tab-4b
    add 8,8,3
    addi 8,8,-4
    addi 7,6,-4
5:  lwzu 0,4(8)
    stwu 0,4(7)
    bdnz 5b
    sync
    lwz 0,8(11)
    stw 0,0(5)
    lwz 7,4(10)
    addi 7,7,1
    stw 7,4(10)
    li 0,0                      # the picture size has to be written again
    std 0,32(10)
    std 0,40(10)
6:  cmpwi 12,3
    bne 9f
.ifdef FXN1
    lis 3,0x196                 # edge smoothing: the offsets 0.33 / size and 2 / size are numbers of our program
    addi 3,3,-18448+2048+16*17  # constant 17 = width, height, 1 / width, 1 / height
    ld 0,0(3)
    ld 7,8(3)
    ld 8,32(10)
    ld 9,40(10)
    cmpld 0,8
    cmpld 1,7,9
    bne 5f
    beq 1,9f
5:  std 0,32(10)
    std 7,40(10)
    bcl 20,31,4f
4:  mflr 4
    addi 4,4,fix_num-4b
    lfs 1,8(3)
    lfs 2,12(3)
    lfs 3,0(4)
    fmuls 4,1,3                 # 0.33 / width
    fmuls 5,2,3
    lfs 3,4(4)
    fmuls 6,1,3                 # 2 / width
    fmuls 7,2,3
    addi 7,6,FXN1
    bl fix_four
    fmr 4,6
    fmr 5,7
    addi 7,6,FXN2
    bl fix_four
    sync
.endif
    b 9f
.ifdef TEST
7:  lwz 8,8(11)                 # switch 1: the game's program back, when ours is there
    cmplw 7,8
    bne 9f
    lwz 0,12(11)
    mtctr 0
    lwz 8,28(11)
    rlwinm 8,8,16,16,31
    add 8,8,10
    addi 8,8,-8
    addi 7,6,-8
3:  ldu 0,8(8)
    stdu 0,8(7)
    bdnz 3b
    sync
    lwz 0,4(11)
    stw 0,0(5)
    b 9f
.endif
8:  rlwinm 9,12,2,0,29          # unknown program: leave it for ever
    add 9,9,10
    li 0,1
    stw 0,8(9)
9:  ld 0,128(1)
    addi 1,1,112
    mtlr 0
    b a3db9a8
.ifdef FXN1
fix_four:                       # f4, f5, -f4, -f5 to r7 in the word order of the chip
    fneg 0,4
    fneg 3,5
    stfs 4,48(10)
    stfs 5,52(10)
    stfs 0,56(10)
    stfs 3,60(10)
    lwz 0,48(10)
    rlwinm 0,0,16,0,31
    stw 0,0(7)
    lwz 0,52(10)
    rlwinm 0,0,16,0,31
    stw 0,4(7)
    lwz 0,56(10)
    rlwinm 0,0,16,0,31
    stw 0,8(7)
    lwz 0,60(10)
    rlwinm 0,0,16,0,31
    stw 0,12(7)
    blr
fix_num:
    .float 0.33, 2.0
.endif
    .balign 8
fix_tab:
    .long 0x1987148, 0x0f440200, 0x0f440500, 40, 0x5a642686, 0x51a575e0, 128, 0x0040002c        # fz: 8 instructions instead of 14
    .long 0x198723c, 0x0f040200, 0x0f040300, 56, 0x81eba9b4, 0x57ddad51, 304, 0x0180005c        # cc: 16 instructions instead of 19
    .long 0x1987244, 0x0f040200, 0x0f040300, 44, 0xcd025c5c, 0xe47565f3, 672, 0x03400048        # cn: 13 instructions instead of 15
    .long 0x1987140, 0x0f040700, 0x0f040800, 110, 0x50fcf5cd, 0xc7482893, 960, 0x04a000b4        # fx: 37 instructions instead of 45
# fz
#   TEX R0.xyw, f[TEX0] tex0
#   MAD R0.w, R0, {255.0, -126.5, 0.0, 0.0}.x, {255.0, -126.5, 0.0, 0.0}.y
#   DP2A R0.x, R0, {0.9961089491844177, 0.0038910505827516317, 1.0, 0.0}, {0.9961089491844177, 0.0038910505827516317, 1.0, 0.0}.z
#   FLR R0.w, R0.w
#   EX2 R0.w, R0.w
#   MUL_sat R0.y, R0.x, R0.w
#   MUL R0.w, R0.x, R0.w
#   MAD R0, R0.w, {9.999999682655225e-20, 0.0, 0.0, 0.0}.x, R0.y
    .long 0x96001700, 0xc8011c9d, 0xc8000001, 0xc8003fe1, 0x10000400, 0xc8001c9d, 0x00020000, 0xaa020000
    .long 0x0000437f, 0x0000c2fd, 0x00000000, 0x00000000, 0x02002e00, 0xc8001c9d, 0xc8020001, 0x54020001
    .long 0x00ff3f7f, 0x00ff3b7f, 0x00003f80, 0x00000000, 0x10001100, 0xfe001c9d, 0xc8000001, 0xc8000001
    .long 0x10001c00, 0xfe001c9d, 0xc8000001, 0xc8000001, 0x04008200, 0x00001c9c, 0xfe000001, 0xc8000001
    .long 0x10000200, 0x00001c9c, 0xfe000001, 0xc8000001, 0x1e010400, 0xfe001c9d, 0x00020000, 0xaa000000
    .long 0x1e4a1fec, 0x00000000, 0x00000000, 0x00000000
# cc
#   TEX H0.xyz, f[TEX0] tex2
#   TEX H1.xyz, f[TEX0] tex0
#   MAD.X H0.xyz, H0, {4.0, 0.0, 0.0, 0.0}.x, H1
#   MUL.X H0.xyz, H0, {-1.2998046875, 0.0, 0.0, 0.0}.x
#   EX2.X H1.x, H0.x
#   ADD_sat.X H0.w, -H1.x, {1.0, 0.0, 0.0, 0.0}.x
#   EX2.X H1.y, H0.y
#   DIVSQ.X H0.x, |H0.w|, H0.w
#   ADD_sat.X H0.w, -H1.y, {1.0, 0.0, 0.0, 0.0}.x
#   EX2.X H1.z, H0.z
#   DIVSQ.X H0.y, |H0.w|, H0.w
#   ADD_sat.X H0.w, -H1.z, {1.0, 0.0, 0.0, 0.0}.x
#   DIVSQ.X H0.z, |H0.w|, H0.w
#   MAD.X H0.xyz, H0, {0.96875, 0.015625, 0.0, 0.0}.x, {0.96875, 0.015625, 0.0, 0.0}.y
#   TEX H0.xyz, H0 tex1
#   DP3 H0.w, H0, {0.29899999499320984, 0.5870000123977661, 0.11400000005960464, 0.0}
    .long 0x8e801704, 0xc8011c9d, 0xc8000001, 0xc8003fe1, 0x8e821700, 0xc8011c9d, 0xc8000001, 0xc8003fe1
    .long 0x0e800440, 0xc9001c9d, 0x00020000, 0xc9040001, 0x00004080, 0x00000000, 0x00000000, 0x00000000
    .long 0x0e800240, 0xc9001c9d, 0x00020000, 0xc8000001, 0x6000bfa6, 0x00000000, 0x00000000, 0x00000000
    .long 0x02821c40, 0x01001c9c, 0xc8000001, 0xc8000001, 0x10808340, 0x01041c9e, 0x00020000, 0xc8000001
    .long 0x00003f80, 0x00000000, 0x00000000, 0x00000000, 0x04821c40, 0xab001c9c, 0xc8000001, 0xc8000001
    .long 0x02803b40, 0xff003c9d, 0xff000001, 0xc8000001, 0x10808340, 0xab041c9e, 0x00020000, 0xc8000001
    .long 0x00003f80, 0x00000000, 0x00000000, 0x00000000, 0x08821c40, 0x55001c9d, 0xc8000001, 0xc8000001
    .long 0x04803b40, 0xff003c9d, 0xff000001, 0xc8000001, 0x10808340, 0x55041c9f, 0x00020000, 0xc8000001
    .long 0x00003f80, 0x00000000, 0x00000000, 0x00000000, 0x08803b40, 0xff003c9d, 0xff000001, 0xc8000001
    .long 0x0e800440, 0xc9001c9d, 0x00020000, 0xaa020000, 0x00003f78, 0x00003c80, 0x00000000, 0x00000000
    .long 0x0e801702, 0xc9001c9d, 0xc8000001, 0xc8000001, 0x10810500, 0xc9001c9d, 0xc8020001, 0xc8000001
    .long 0x16873e99, 0x45a23f16, 0x78d53de9, 0x00000000
# cn
#   TEX H0.xyz, f[TEX0] tex0
#   MUL.X H0.xyz, H0, {-5.19921875, 0.0, 0.0, 0.0}.x
#   EX2.X H1.x, H0.x
#   ADD_sat.X H0.w, -H1.x, {1.0, 0.0, 0.0, 0.0}.x
#   EX2.X H1.y, H0.y
#   DIVSQ.X H0.x, |H0.w|, H0.w
#   ADD_sat.X H0.w, -H1.y, {1.0, 0.0, 0.0, 0.0}.x
#   EX2.X H1.z, H0.z
#   DIVSQ.X H0.y, |H0.w|, H0.w
#   ADD_sat.X H0.w, -H1.z, {1.0, 0.0, 0.0, 0.0}.x
#   DIVSQ.X H0.z, |H0.w|, H0.w
#   MAD.X H0.xyz, H0, {0.96875, 0.015625, 0.0, 0.0}.x, {0.96875, 0.015625, 0.0, 0.0}.y
#   TEX H0, H0 tex1
    .long 0x8e801700, 0xc8011c9d, 0xc8000001, 0xc8003fe1, 0x0e800240, 0xc9001c9d, 0x00020000, 0xc8000001
    .long 0x6000c0a6, 0x00000000, 0x00000000, 0x00000000, 0x02821c40, 0x01001c9c, 0xc8000001, 0xc8000001
    .long 0x10808340, 0x01041c9e, 0x00020000, 0xc8000001, 0x00003f80, 0x00000000, 0x00000000, 0x00000000
    .long 0x04821c40, 0xab001c9c, 0xc8000001, 0xc8000001, 0x02803b40, 0xff003c9d, 0xff000001, 0xc8000001
    .long 0x10808340, 0xab041c9e, 0x00020000, 0xc8000001, 0x00003f80, 0x00000000, 0x00000000, 0x00000000
    .long 0x08821c40, 0x55001c9d, 0xc8000001, 0xc8000001, 0x04803b40, 0xff003c9d, 0xff000001, 0xc8000001
    .long 0x10808340, 0x55041c9f, 0x00020000, 0xc8000001, 0x00003f80, 0x00000000, 0x00000000, 0x00000000
    .long 0x08803b40, 0xff003c9d, 0xff000001, 0xc8000001, 0x0e800440, 0xc9001c9d, 0x00020000, 0xaa020000
    .long 0x00003f78, 0x00003c80, 0x00000000, 0x00000000, 0x1e811702, 0xc9001c9d, 0xc8000001, 0xc8000001
# fx
#   TEX H0.w, f[TEX0].zyxx tex0 @n
#   ADD.X H0.z, H0.w, {0.001953125, 0.0, 0.0, 0.0}.x
#   TEX H1.w, f[TEX0].xwxx tex0 @n
#   ADD.X H1.x, H1.w, -H0.z
#   MIN.X H2.w, H0.z, H1.w
#   MIN.X H2.z, -H0.z, -H1.w
#   TEX H0.w, f[TEX0] tex0 @n
#   MAD.X H1.xy, H0.w, {-1.0, 1.0, 0.0, 0.0}, H1.x
#   MIN.X H2.w, H2.w, H0.w
#   MIN.X H2.z, H2.z, -H0.w
#   TEX H0.w, f[TEX0].zwzz tex0 @n
#   MAD.X H3.zw, H0.w, {1.0, -1.0, 0.0, 0.0}.xxxy, H1.xxxy
#   MIN.X H2.x, H2.w, H0.w
#   MIN.X H2.w, H2.z, -H0.w
#   TEX H1, f[TEX1] tex0 @n
#   DP2.X H3.x, H3.zwzz, H3.zwzz
#   MAD_sat.X H0.zw, H1.w, {-1.0, 1.0, 0.0, 0.0}.xxxy, -H2.wwwx
#   DIVSQ.X H3.xy, H3.zwzz, H3.x
#   MOV R2.zw, f[TEX1].xxxy @n
#   MIN_x8.X H3.z, |H3.x|, |H3.y|
#   ADD_x4.X H3.w, H0.z, H0.w
#   DIV.H H4.xy, H3, H3.z @m2d
#   ADD CC -.w, H3.w, H2.w
#   MAD R3, H3.xyxy, {0.0003437500272411853, 0.0004583333502523601, -0.0003437500272411853, -0.0004583333502523601}, R2.zwzw
#   TEX H0, R3 tex0
#   MAD R2, H4.xyxy, {0.0020833334419876337, 0.0027777778450399637, -0.0020833334419876337, -0.0027777778450399637}, R2.zwzw
#   TEX H3, R3.zwzz tex0
#   ADD_d2.X H0, H3, H0
#   TEX H3, R2.zwzz tex0
#   MOV.X H1, H0 (GE.wwww)
#   MOV.X H2.w, {2.0, 0.0, 0.0, 0.0}.x (LT.wwww)
#   TEX H0, R2 tex0
#   ADD_d2.X H3, H3, H0
#   ADD_d2.X H0, H3, H1
#   MAD CC -.xy, H0.w, {-1.0, 1.0, 0.0, 0.0}, H2.xwxx
#   MOV.X H0, H1 (GT.xxxx)
#   MOV.X H0, H1 (GT.yyyy)
    .long 0x90801700, 0x0c011c9c, 0xc8000001, 0xc800bfe1, 0x08800340, 0xff001c9d, 0x00020000, 0xc8000001
    .long 0x00003b00, 0x00000000, 0x00000000, 0x00000000, 0x90821700, 0x18011c9c, 0xc8000001, 0xc800bfe1
    .long 0x02820340, 0xff041c9d, 0x55000003, 0xc8000001, 0x10840840, 0x55001c9d, 0xff040001, 0xc8000001
    .long 0x08840840, 0x55001c9f, 0xff040003, 0xc8000001, 0x90801700, 0xc8011c9d, 0xc8000001, 0xc800bfe1
    .long 0x06820440, 0xff001c9d, 0xc8020001, 0x01040000, 0x0000bf80, 0x00003f80, 0x00000000, 0x00000000
    .long 0x10840840, 0xff081c9d, 0xff000001, 0xc8000001, 0x08840840, 0x55081c9d, 0xff000003, 0xc8000001
    .long 0x90801700, 0x5c011c9d, 0xc8000001, 0xc800bfe1, 0x18860440, 0xff001c9d, 0x80020000, 0x81040000
    .long 0x00003f80, 0x0000bf80, 0x00000000, 0x00000000, 0x02840840, 0xff081c9d, 0xff000001, 0xc8000001
    .long 0x10840840, 0x55081c9d, 0xff000003, 0xc8000001, 0xbe821700, 0xc8011c9d, 0xc8000001, 0xc800bfe1
    .long 0x02863840, 0x5d0c1c9d, 0x5d0c0001, 0xc8000001, 0x18808440, 0xff041c9d, 0x80020000, 0x7f080002
    .long 0x0000bf80, 0x00003f80, 0x00000000, 0x00000000, 0x06863b40, 0x5d0c1c9d, 0x010c0000, 0xc8000001
    .long 0xb8040100, 0x80011c9c, 0xc8000001, 0xc800bfe1, 0x08860840, 0x010c3c9c, 0xab0c3004, 0xc8000001
    .long 0x10860340, 0x55001c9d, 0xff002001, 0xc8000001, 0x06883a80, 0xc90c1c9d, 0x550c0169, 0xc8000001
    .long 0x117e4300, 0xff0c1c9d, 0xff080001, 0xc8000001, 0x1e060400, 0x890c1c9c, 0xc8020001, 0xdc080001
    .long 0x395939b4, 0x4c7639f0, 0x3959b9b4, 0x4c76b9f0, 0x1e801700, 0xc80c1c9d, 0xc8000001, 0xc8000001
    .long 0x1e040400, 0x89101c9c, 0xc8020001, 0xdc080001, 0x88893b08, 0x0b613b36, 0x8889bb08, 0x0b61bb36
    .long 0x1e861700, 0x5c0c1c9d, 0xc8000001, 0xc8000001, 0x1e800340, 0xc90c1c9d, 0xc9005001, 0xc8000001
    .long 0x1e861700, 0x5c081c9d, 0xc8000001, 0xc8000001, 0x1e820140, 0xc9001ff9, 0xc8000001, 0xc8000001
    .long 0x10840140, 0x00021fe4, 0xc8000001, 0xc8000001, 0x00004000, 0x00000000, 0x00000000, 0x00000000
    .long 0x1e801700, 0xc8081c9d, 0xc8000001, 0xc8000001, 0x1e860340, 0xc90c1c9d, 0xc9005001, 0xc8000001
    .long 0x1e800340, 0xc90c1c9d, 0xc9045001, 0xc8000001, 0x077e4400, 0xff001c9d, 0xc8020001, 0x19080000
    .long 0x0000bf80, 0x00003f80, 0x00000000, 0x00000000, 0x1e800140, 0xc9040011, 0xc8000001, 0xc8000001
    .long 0x1e810140, 0xc9040ab1, 0xc8000001, 0xc8000001
