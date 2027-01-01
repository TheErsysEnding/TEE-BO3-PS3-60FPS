# fixp.S (attack_post; written new after the idea of post): own shorter forms of the full-screen pixel programs (depth copy, colour correction with and without glow, edge smoothing).
# These programs of the game lie at fixed places in the chip's memory.  The stubs stand instead of the draw calls ("bl 3db9a8") of the passes.  When a stub sees its program for the first time it
#  - compares two different sums of 64 bits over the whole old program (every single changed bit changes both), its length is part of them,
#  - writes our program over it, behind it (last 16 bytes of the old place, never executed) a mark: "TEEF" "PROG", length and number, id of our version,
#  - then the head of the program in main memory: word 0 (byte 2 = number of registers, the game takes it from there for every draw) and bytes 14, 15 = 7e, id (the game uses these two bytes only for
#    programs that are not fixed; all fixed programs have 0 there).
# After that every draw only looks at the head: same head, same place, same word, same mark = our program is there.  When the game loads the program again the head is the game's own again: new check, new exchange.
# Work memory lost (part loaded again) or another version of ours in place: the marks tell, our version is written over it.  Only the programs loaded again and not the heads: seen when the numbers of the picture
# size are written (the game's program runs with our head, too: enough registers).  Everything else is unknown: it stays as it is, until the head or the place change.
# The old places are only written before the chip uses the program for the first time (the stubs are there from the start).  When the part is switched on in the running game the chip may be in the middle of the
# old program: at worst one picture has wrong pixels; there is an END in the program at every moment and never too few registers (ours needs at most as many as the game's; the number in the head may be larger,
# the lead measured that more registers = fewer pixels at the same time in work = faster).
# Table per program (made by mkpart.py), 64 bytes: 0 address of the material pointer, 4 old head word, 8 new head word, 12 number of 8 byte words of the old program, 16 sum A, 24 sum B, 32 offset of our program,
#  36 number of its words, 40 place of the saved copy in the work memory (TEST), 44 mark for the head (half word at 46), 48 length << 16 | number, 52 id of our version, 56, 58 offsets of the numbers 0.33 / size and 2 / size (0 = none), 60 free
# Work memory FIXW: 0 = switch: 1 = the game's programs (only with TEST), 4 = counter exchanged, 8 = counter put back, 12 = counter unknown, 16.. = 4 x 16 bytes: head, place, state (1 game's, 2 ours, 3 + 256 * draws unknown, 4 going back), head word seen or
#  countdown; 80, 84 = picture size in the edge smoothing, 96..111 = room for numbers, 128.. = the game's programs (TEST)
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
    stdu 1,-144(1)
    std 31,136(1)
    std 30,128(1)
    std 29,120(1)
    bcl 20,31,1f
1:  mflr 31
    addi 31,31,fix_tab-1b
    rlwinm 9,12,6,0,25
    add 31,31,9                 # r31 = row of the table
    lis 30,FIXW@ha
    addi 30,30,FIXW@l           # r30 = work memory
    rlwinm 9,12,4,0,27
    add 29,30,9
    addi 29,29,16               # r29 = what we know about this program
    lwz 3,0(31)
    lwz 3,0(3)                  # material
    cmpwi 3,0
    beq fix_draw
    lwz 4,24(3)                 # set of techniques
    cmpwi 4,0
    beq fix_draw
    lwz 4,20(4)                 # the one for flat pictures
    cmpwi 4,0
    beq fix_draw
    lwz 4,16(4)                 # entry of the pixel program
    cmpwi 4,0
    beq fix_draw
    lwz 5,4(4)                  # r5 = its head in main memory
    lwz 6,8(4)                  # r6 = its place in the chip's memory
    cmpwi 5,0
    beq fix_draw
    lwz 7,0(5)                  # r7 = head word
    lhz 8,14(5)                 # r8 = mark
    lwz 9,0(29)
    lwz 10,4(29)
    lwz 11,8(29)                # state
    cmplw 9,5
    cmplw 1,10,6
    bne fix_new                 # other head or other place: look at it
    bne 1,fix_new
    cmpwi 11,2
    beq 2f
    rlwinm 0,11,0,24,31
    cmpwi 0,3
    beq 3f
.ifdef TEST
    cmpwi 11,4
    beq fix_back
    cmpwi 11,1
    bne fix_new
    lwz 9,4(31)                 # the game's program was put back: stays as long as the switch is 1
    cmplw 7,9
    bne fix_new
    lwz 0,0(30)
    cmpwi 0,1
    beq fix_draw
.endif
    b fix_new
3:  lwz 9,12(29)                # unknown program: leave it alone as long as its head word is the same; after 4096 draws look again (another map may have loaded the right one with the same head word)
    cmplw 7,9
    bne fix_new
    addi 11,11,256
    stw 11,8(29)
    srwi. 0,11,20
    beq fix_draw
    b fix_new
2:  lwz 9,8(31)                 # ours: still there?
    lhz 10,46(31)
    cmplw 7,9
    cmplw 1,8,10
    bne fix_new
    bne 1,fix_new
.ifdef TEST
    lwz 0,0(30)
    cmpwi 0,1
    bne fix_size
    lwz 9,4(31)                 # back to the game's program: first only its number of registers (commands that already lie in the list must not get too few), the program itself 8 draws later
    stw 9,0(5)
    li 0,4
    stw 0,8(29)
    li 0,8
    stw 0,12(29)
    b fix_draw
fix_back:
    lwz 9,4(31)
    lhz 10,46(31)
    cmplw 7,9
    cmplw 1,8,10
    bne fix_new
    bne 1,fix_new
    lwz 0,0(30)
    cmpwi 0,1
    bne fix_head                # switched again: our program is still there
    lwz 9,12(29)
    addi 9,9,-1
    stw 9,12(29)
    cmpwi 9,0
    bgt fix_draw
    lwz 8,40(31)
    add 8,8,30                  # the saved copy: is it really the game's program? (the work memory may have been cleared)
    bl fix_sum
    bne fix_head
    lwz 0,12(31)
    mtctr 0
    lwz 8,40(31)
    add 8,8,30
    rlwinm 9,0,3,0,28
    add 8,8,9
    add 7,6,9
1:  ldu 0,-8(8)                 # from the end to the beginning: in this order no half written state holds a jump (t_mix.py)
    stdu 0,-8(7)
    bdnz 1b
    sync
    li 0,0
    sth 0,14(5)
    li 0,1
    stw 0,8(29)
    lwz 9,8(30)
    addi 9,9,1
    stw 9,8(30)
    sync
    b fix_draw
.endif
# ---- look at the program: r4 = entry, r5 = head, r6 = place, r7 = head word, r8 = mark
fix_new:
    stw 5,0(29)
    stw 6,4(29)
    stw 7,12(29)
    li 0,3
    stw 0,8(29)                 # unknown until we have seen it
    lbz 0,15(4)
    andi. 0,0,0x80              # a fixed program?
    beq fix_unk
    rlwinm 0,6,4,28,31
    cmpwi 0,12                  # in the chip's memory?
    bne fix_unk
    andi. 0,6,15
    bne fix_unk
    lhz 0,14(5)
    rlwinm 9,0,24,24,31
    cmpwi 9,0x7e
    bne 1f
    lhz 9,48(31)                # one of our versions is there?
    add 9,9,6
    lwz 0,-16(9)
    lis 10,0x5445
    ori 10,10,0x4546            # "TEEF"
    cmplw 0,10
    bne fix_prog                # no: has somebody loaded the programs again, but not the heads?
    lwz 0,-12(9)
    lis 10,0x5052
    ori 10,10,0x4f47            # "PROG"
    cmplw 0,10
    bne fix_prog
    lwz 0,-8(9)
    lwz 10,48(31)
    cmplw 0,10
    bne fix_prog
    lwz 0,-4(9)
    lwz 10,52(31)
    cmplw 0,10
    bne fix_write               # another version of ours: write this one over it
    b fix_head
1:  cmpwi 0,0
    bne fix_unk
    lwz 0,4(31)
    cmplw 7,0
    bne fix_unk
fix_prog:
    ori 8,6,0
    bl fix_sum
    bne fix_unk
.ifdef TEST
    lwz 0,0(30)
    cmpwi 0,1
    bne 1f
    lwz 0,4(31)                 # the game's program is there and is wanted
    stw 0,0(5)
    li 0,0
    sth 0,14(5)
    li 0,1
    stw 0,8(29)
    b fix_draw
1:  lwz 0,12(31)                # keep it for comparisons
    mtctr 0
    lwz 8,40(31)
    add 8,8,30
    addi 8,8,-8
    addi 7,6,-8
3:  ldu 0,8(7)
    stdu 0,8(8)
    bdnz 3b
.endif
fix_write:
    lwz 0,36(31)
    mtctr 0
    lwz 8,32(31)
    bcl 20,31,4f
4:  mflr 3
    addi 3,3,fix_tab-4b
    add 8,8,3
    addi 8,8,-4
    addi 7,6,-4
5:  lwzu 0,4(8)
    stwu 0,4(7)
    bdnz 5b
    lhz 9,48(31)                # mark behind our program, in the last 16 bytes of the old place
    add 9,9,6
    lis 10,0x5445
    ori 10,10,0x4546
    stw 10,-16(9)
    lis 10,0x5052
    ori 10,10,0x4f47
    stw 10,-12(9)
    lwz 10,48(31)
    stw 10,-8(9)
    lwz 10,52(31)
    stw 10,-4(9)
    sync
    lwz 9,4(30)
    addi 9,9,1
    stw 9,4(30)
fix_head:
    lwz 0,8(31)
    stw 0,0(5)
    lhz 0,46(31)
    sth 0,14(5)
    li 0,2
    stw 0,8(29)
    lhz 0,56(31)
    cmpwi 0,0
    beq 1f
    li 0,0                      # the picture size has to be written again
    stw 0,80(30)
    stw 0,84(30)
1:  sync
# ---- numbers of the picture size in our program
fix_size:
    lhz 0,56(31)
    cmpwi 0,0
    beq fix_draw
    lis 3,0x196
    addi 3,3,-18448             # state block 195b7f0: +7300, +7304 = width and height of the target of this draw
    lwz 7,7300(3)
    lwz 8,7304(3)
    lwz 9,80(30)
    lwz 10,84(30)
    cmplw 7,9
    cmplw 1,8,10
    bne 5f
    beq 1,fix_draw
5:  lhz 9,48(31)                # is it really our program that gets the numbers?
    add 9,9,6
    lwz 0,-16(9)
    lis 10,0x5445
    ori 10,10,0x4546
    cmplw 0,10
    lwz 0,-4(9)
    lwz 10,52(31)
    cmplw 1,0,10
    bne 6f
    beq 1,7f
6:  li 0,0                      # no: look at it again at the next draw
    stw 0,8(29)
    b fix_draw
7:  stw 7,80(30)
    stw 8,84(30)
    extsw 7,7
    extsw 8,8
    std 7,96(30)
    std 8,104(30)
    lfd 1,96(30)
    lfd 2,104(30)
    fcfid 1,1
    fcfid 2,2
    frsp 1,1
    frsp 2,2
    bcl 20,31,4f
4:  mflr 4
    addi 4,4,fix_num-4b
    lfs 3,8(4)
    fdivs 1,3,1                 # 1 / width, 1 / height as the game calculates them (426d50)
    fdivs 2,3,2
    lfs 3,0(4)
    fmuls 4,1,3                 # 0.33 / width
    fmuls 5,2,3
    lfs 3,4(4)
    fmuls 6,1,3                 # 2 / width
    fmuls 7,2,3
    lhz 7,56(31)
    add 7,7,6
    bl fix_four
    fmr 4,6
    fmr 5,7
    lhz 7,58(31)
    add 7,7,6
    bl fix_four
    sync
    b fix_draw
fix_unk:
    lwz 9,12(30)
    addi 9,9,1
    stw 9,12(30)
fix_draw:
    ld 31,136(1)
    ld 30,128(1)
    ld 29,120(1)
    addi 1,1,144
    ld 0,16(1)
    mtlr 0
    b a3db9a8
fix_sum:                        # two sums over the program at r8; cr0 = equal when both are right
    lwz 0,12(31)
    mtctr 0
    addi 8,8,-8
    lis 3,0x9e37
    ori 3,3,0x79b9
    rldicl 3,3,0,32
    lis 9,0x0100
    ori 9,9,0x01b3
    li 7,0
    li 10,0
2:  ldu 0,8(8)
    xor 7,7,0
    add 10,10,0
    rotldi 7,7,23
    rotldi 10,10,41
    mulld 7,7,9
    mulld 10,10,3
    bdnz 2b
    ld 0,16(31)
    xor 7,7,0
    ld 0,24(31)
    xor 10,10,0
    or. 0,7,10
    lwz 7,0(5)
    blr
fix_four:                       # f4, f5, -f4, -f5 to r7 in the word order of the chip
    fneg 0,4
    fneg 3,5
    stfs 4,96(30)
    stfs 5,100(30)
    stfs 0,104(30)
    stfs 3,108(30)
    lwz 0,96(30)
    rlwinm 0,0,16,0,31
    stw 0,0(7)
    lwz 0,100(30)
    rlwinm 0,0,16,0,31
    stw 0,4(7)
    lwz 0,104(30)
    rlwinm 0,0,16,0,31
    stw 0,8(7)
    lwz 0,108(30)
    rlwinm 0,0,16,0,31
    stw 0,12(7)
    blr
fix_num:
    .float 0.33, 2.0, 1.0
    .balign 16
fix_tab:
    .long 0x1987148, 0x0f440200, 0x0f440500, 40, 0xe84da7ce, 0x1cbc9b7e, 0x0d7968c6, 0x4f1f3c6d, 256, 44, 128, 0x7e96, 0x01400000, 0xb214cc96, 0x00000000, 0        # fz: 8 instructions instead of 14, 5 registers instead of 2 (needs 1)
    .long 0x198723c, 0x0f040200, 0x0f040300, 56, 0x405ee010, 0x01e50fa1, 0x64911a40, 0x46fad8c6, 432, 92, 448, 0x7e2d, 0x01c00001, 0xa0fc0b2d, 0x00000000, 0        # cc: 16 instructions instead of 19, 3 registers instead of 2 (needs 1)
    .long 0x1987244, 0x0f040200, 0x0f040300, 44, 0xfba87748, 0xc05fb178, 0x7715f82b, 0xc063a178, 800, 72, 896, 0x7e1e, 0x01600002, 0xa9b6831e, 0x00000000, 0        # cn: 13 instructions instead of 15, 3 registers instead of 2 (needs 1)
    .long 0x1987140, 0x0f040700, 0x0f040800, 110, 0x514c51ba, 0x8b07ed0f, 0xf631e498, 0x809e9c11, 1088, 180, 1248, 0x7e41, 0x03700003, 0x2f256a41, 0x01c001f0, 0        # fx: 37 instructions instead of 45, 8 registers instead of 7 (needs 4)
# fz
#   TEX R0.xyw, f[TEX0] tex0
#   MAD R0.xyw, R0, {255.0, 0.5, -126.5, 0.0}.x, {255.0, 0.5, -126.5, 0.0}.yyyz
#   FLR R0.xyw, R0
#   DP2A R0.x, R0, {0.003906309604644775, 1.5259021893143654e-05, 1.0, 0.0}, {0.003906309604644775, 1.5259021893143654e-05, 1.0, 0.0}.z
#   EX2 R0.w, R0.w
#   MUL_sat R0.y, R0.x, R0.w
#   MUL R0.w, R0.x, R0.w
#   MAD R0, R0.w, {9.999999682655225e-20, 0.0, 0.0, 0.0}.x, R0.y
    .long 0x96001700, 0xc8011c9d, 0xc8000001, 0xc8003fe1, 0x16000400, 0xc8001c9d, 0x00020000, 0x2a020001
    .long 0x0000437f, 0x00003f00, 0x0000c2fd, 0x00000000, 0x16001100, 0xc8001c9d, 0xc8000001, 0xc8000001
    .long 0x02002e00, 0xc8001c9d, 0xc8020001, 0x54020001, 0x00803b80, 0x00803780, 0x00003f80, 0x00000000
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
