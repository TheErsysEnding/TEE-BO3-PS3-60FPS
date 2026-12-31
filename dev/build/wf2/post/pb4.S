# pb4.S: like pb2.S, with pb_rework of pb4.c (free commands before and after a draw, draw repeated) behind every draw. Time stamps of the chip before and behind every full-screen draw of the post-processing,
# and an exchange of pixel programs with one call.  Loaded at PBAT, tables behind it are written by pb.py
.text
.globl _start, pb_set, pb_e0, pb_tab, pb_num
_start:
# r3 = number of the variant: first the originals everywhere (variant 0), then the wanted one
pb_set:
    mflr 0
    std 0,16(1)
    stdu 1,-128(1)
    std 3,112(1)
    li 3,0
    bl pb_apply
    ld 3,112(1)
    bl pb_apply
    sync
    ld 0,144(1)
    addi 1,1,128
    mtlr 0
    blr
pb_apply:
    mflr 12
    bcl 20,31,1f
1:  mflr 5                      # own address (the caller's return address is kept in r12)
    addis 5,5,(pb_tab-1b)@ha
    addi 5,5,(pb_tab-1b)@l
    lwz 5,0(5)                  # address of the table of lists
    rlwinm 3,3,2,0,29
    lwzx 5,5,3
3:  lwz 6,0(5)                  # target, 0 = end of the list
    cmplwi 6,0
    beq 5f
    lwz 7,4(5)                  # words
    lwz 8,8(5)                  # source
    addi 5,5,12
    mtctr 7
4:  lwz 9,0(8)
    stw 9,0(6)
    addi 8,8,4
    addi 6,6,4
    bdnz 4b
    b 3b
5:  mtlr 12
    blr
# one entry of 8 bytes per draw of the post-processing (it stands there instead of the game's own call of 3db9a8)
pb_e0:
.set k,0
.rept 18
    li 12,2*k
    b pb_draw
.set k,k+1
.endr
pb_draw:
    mflr 0
    std 0,16(1)
    stdu 1,-208(1)
    std 12,112(1)
    std 3,120(1)
    std 4,128(1)
    bl pb_stamp
    lis 7,0xa8                  # place of the first word of the draw in the command buffer
    lwz 7,-0x642c(7)
    lwz 7,160(7)
    lwz 8,8(7)
    std 8,136(1)
    ld 3,120(1)
    ld 4,128(1)
    bl a3db9a8
    nop
    std 3,120(1)
    lis 3,0xa8
    lwz 3,-0x642c(3)
    lwz 3,160(3)
    ld 4,136(1)
    ld 12,112(1)
    mulli 5,12,10               # 20 bytes for every draw
    bcl 20,31,1f
1:  mflr 6
    add 5,5,6
    addis 5,5,(pb_par-1b)@ha
    addi 5,5,(pb_par-1b)@l
    bl .pb_rework
    nop
    ld 12,112(1)
    addi 12,12,1
    bl pb_stamp
    ld 3,120(1)
    ld 0,224(1)
    addi 1,1,208
    mtlr 0
    blr
pb_stamp:                       # r12 = number of the stamp; r0, r5..r11 are free here (the draw call has no arguments)
    mflr 11
    bcl 20,31,1f
1:  mflr 5
    mtlr 11
    addis 5,5,(pb_num-1b)@ha
    addi 5,5,(pb_num-1b)@l
    lwz 6,0(5)                  # number of the first report, 0 = off
    cmplwi 6,0
    beqlr
    add 6,6,12
    rlwinm 6,6,4,0,27
    oris 6,6,0x0100
    lis 7,0xa8
    lwz 7,-0x642c(7)            # the drawing context, as in the plugin
    cmplwi 7,0
    beqlr
    lwz 7,160(7)
    cmplwi 7,0
    beqlr
    lwz 8,8(7)
    lwz 9,4(7)
    addi 10,8,8
    cmplw 10,9
    bgtlr
    lis 11,4
    ori 11,11,0x1800
    stw 11,0(8)
    stw 6,4(8)
    stw 10,8(7)
    blr
.balign 4
pb_tab: .long 0
pb_num: .long 0
# per draw: width of the strips (0 = whole picture), new word for 1d60 (0 = as it is), old word, width and height of the target
.globl pb_par
pb_par: .space 18*20
