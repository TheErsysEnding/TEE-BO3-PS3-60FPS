# pb5.S: like pb.S, but the exchange waits until the chip has just finished the edge smoothing of a picture (then nobody reads the programs for several ms).
# Test help for the running game. Time stamps of the chip before and behind every full-screen draw of the post-processing,
# and an exchange of pixel programs with one call.  Loaded at PBAT, tables behind it are written by pb.py
.text
.globl _start, pb_set, pb_e0, pb_tab, pb_num, pb_rep
_start:
# r3 = number of the variant: first the originals everywhere (variant 0), then the wanted one
pb_set:
    mflr 0
    std 0,16(1)
    stdu 1,-128(1)
    std 3,112(1)
    bl pb_wait
    li 3,0
    bl pb_apply
    ld 3,112(1)
    bl pb_apply
    sync
    ld 0,144(1)
    addi 1,1,128
    mtlr 0
    blr
# waits until one of the two time stamps "edge smoothing finished" changes; gives up after 60 ms (then the chip has nothing to do: also safe)
pb_wait:
    mflr 12
    bcl 20,31,1f
1:  mflr 5
    mtlr 12
    addis 5,5,(pb_rep-1b)@ha
    addi 5,5,(pb_rep-1b)@l
    lwz 6,0(5)                  # address of the first stamp, 0 = do not wait
    cmplwi 6,0
    beqlr
    lwz 7,0(6)
    lwz 8,32(6)                 # the second place of the edge smoothing, two reports later
    mftb 9
    lis 11,0x49                 # 4,784,128 ticks of 79.8 MHz = 60 ms
2:  lwz 10,0(6)
    cmplw 10,7
    bnelr
    lwz 10,32(6)
    cmplw 10,8
    bnelr
    mftb 10
    subf 10,9,10
    cmpld 10,11
    blt 2b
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
.rept 17
    li 12,2*k
    b pb_draw
.set k,k+1
.endr
pb_draw:
    mflr 0
    std 0,16(1)
    stdu 1,-144(1)
    std 12,112(1)
    std 3,120(1)
    std 4,128(1)
    bl pb_stamp
    ld 3,120(1)
    ld 4,128(1)
    bl a3db9a8
    nop
    std 3,120(1)
    ld 12,112(1)
    addi 12,12,1
    bl pb_stamp
    ld 3,120(1)
    ld 0,160(1)
    addi 1,1,144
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
pb_rep: .long 0
