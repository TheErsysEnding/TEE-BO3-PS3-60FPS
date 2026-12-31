/* late.S - main program side of the late job (late.c): late_end is called instead of "bl 61e7cc" (wait until all drawing jobs of the picture are finished) at 410700 and 410780, the two ways to the end of a picture's preparation.
 * After the wait it starts LJOBS jobs of an own kind. They write the finished lists again beside the old ones; nobody waits for them, only here in the next picture (they are through for a long time then;
 * the command memory they write into is used again only two pictures later).
 * Work memory W (320 bytes, zero at the start, address can be divided by 128): +0 line that the jobs share (word 0 = next place, then counters), +80 record of the job kind for the game's function 61e378 (at +90), +c0 record of the program,
 * +100 with LIVE: number of jobs (0 = off), +104 lists that are left alone (bit = number of the list), +108 switches of late.c */
        .text
        .global late_end, late_prog
late_end:
        mflr    0
        std     0,16(1)
        stdu    1,-176(1)
        std     31,168(1)
        std     30,160(1)
        bl      a61e7cc
        lis     31,W@ha
        addi    31,31,W@l
        .ifdef  LIVE
        lwz     30,0x100(31)
        addi    9,30,-1
        cmplwi  9,5
        bgt     9f
        .else
        li      30,LJOBS
        .endif
        lis     8,0xe1
        lwz     8,-0x41a8(8)                    /* e0be58: data of the picture (fd) */
        cmpwi   8,0
        beq     9f
        addis   7,8,0xd
        lwz     6,-0x5af8(7)                    /* fd + ca508: its command memory, 0 before the first start of the renderer */
        cmpwi   6,0
        beq     9f
        ld      3,0xd8(31)                      /* jobs of the last picture: waiting and running */
        cmpdi   3,0
        beq     1f
        addi    3,31,0xd8
        bl      a61e53c
        lis     8,0xe1
        lwz     8,-0x41a8(8)
1:      li      0,0
        lis     9,late_prog@ha
        addi    9,9,late_prog@l
        stw     9,0xcc(31)                      /* program: address and size */
        li      10,late_fin - late_prog
        stw     10,0xd0(31)
        lis     11,name@ha
        addi    11,11,name@l
        stw     11,0xc0(31)
        addi    10,31,0xc0
        stw     10,0x90(31)                     /* job kind: program, size of the command, own address, queue of the SPEs */
        li      10,20
        stw     10,0x94(31)
        addi    10,31,0x80
        stw     10,0xa0(31)
        lis     10,0xe4
        ori     10,10,0x6810
        stw     10,0xa4(31)
        stw     0,0(31)                         /* first place in the order of the lists */
        stw     8,112(1)                        /* command: picture, lists, end of the command memory, switches, shared line */
        .ifdef  LIVE
        lwz     10,0x104(31)
        lis     9,0xe200
        addi    9,9,-1                          /* e1ffffff: all but the lists of the lamps (25 to 28) */
        andc    10,9,10
        lwz     11,0x108(31)
        .else
        lis     10,(LMASK + 0x8000) >> 16
        addi    10,10,((LMASK + 0x8000) & 0xffff) - 0x8000
        li      11,0
        .endif
        stw     10,116(1)
        stw     11,124(1)
        lis     9,0x1b8
        lwz     9,-0x1af8(9)                    /* 1b7e508: end of the command memory, never above 36c000 */
        lis     10,0x36
        ori     10,10,0xc000
        cmplw   9,10
        ble     2f
        mr      9,10
2:      addis   9,9,-1                          /* 64 KB stay for the commands that the main processor still writes into it */
        stw     9,120(1)
        stw     31,128(1)
        lwsync
3:      addi    3,31,0x90
        addi    4,1,112
        li      5,0
        bl      a61e378
        addi    30,30,-1
        cmpwi   30,0
        bne     3b
9:      ld      30,160(1)
        ld      31,168(1)
        addi    1,1,176
        ld      0,16(1)
        mtlr    0
        blr
        .balign 4
name:   .asciz  "r_flat"
        .balign 128
late_prog:
        .incbin "@BO3@/build/wf2/mem/flat/late/late.bin"
late_fin:
