/* cut.S - main program side of the shortened index lists for things that stand still (shadow maps). The program for the job r_draw_depth (cut.c) follows behind it at cut_prog; the part may lie at any place behind
 * bddf90 that can be divided by 128.
 * cut_pool is called instead of "stwx r30,r8,r5" at 40f8cc (a new picture begins, its command pool is empty again): the pool now begins START bytes later, the part in front belongs to the lists and tables.
 * r30 = 0, r8 = block of the picture, r5 = da268 (the word that counts the use of the pool); free here: r0, r3, r4, r6, r7, r9, conditions.
 * HEAD = 128 bytes of work memory: +0 switch, +4 START (0 = the jobs keep away from the pool), +28 time (0.82 ms), +96 pictures since the game needed nearly the whole pool itself (0 = never); the rest belongs to cut.c */
        .set    START, 0x80000                  /* the same number as in cut.h */
        .set    ROOM, 0x2f0000                  /* used pool (with START) above this: the game gets everything back. Most seen: 17c000 without START; the pool ends at 379b00 (36fb00 with the lists of the figures) */
        .text
        .global cut_pool, cut_prog, cut_ref
cut_pool:
        lis     9,HEAD@ha
        addi    9,9,HEAD@l
        lis     3,SWITCH@ha
        lwz     3,SWITCH@l(3)
        lwzx    4,8,5                           /* how much the picture before the last one used of this pool */
        lwz     7,96(9)
        lis     6,ROOM >> 16
        lis     0,START >> 16
        cmplw   4,6
        cmpwi   6,7,0
        stw     3,0(9)
        mftb    4
        srdi    4,4,16
        stw     4,28(9)
        bgt     1f
        beq     6,2f
1:      addi    7,7,1                           /* first no job uses lists any more, the memory goes back when the chip has finished the pictures that still read them */
        stw     7,96(9)
        stw     30,4(9)
        cmplwi  7,4
        ble     3f
        li      0,0
        b       3f
2:      stw     0,4(9)
3:      stwx    0,8,5
        blr
        .balign 128
cut_prog:
        .incbin "@BO3@/build/wf2/shadow/cut/part/final/prog.bin", 0, 16
        .long   HEAD, 0, 0, 0
        .incbin "@BO3@/build/wf2/shadow/cut/part/final/prog.bin", 32
        .balign 128
        .set    cut_ref, cut_prog - 0x2070      /* the word at bddf90 is "b cut_ref"; the job adds b8be0000 to it */
