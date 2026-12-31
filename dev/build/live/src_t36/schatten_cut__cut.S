/* cut.S - main program side of the shortened index lists for things that stand still (shadow maps). The program for the job r_draw_depth (cut.c) follows behind it at cut_prog; the part may lie at any place behind
 * bddf90 that can be divided by 128.
 * cut_pool is called instead of "stwx r30,r8,r5" at 40f8cc (a new picture begins, its command pool is empty again): the pool now begins START bytes later, the part in front belongs to the lists and tables.
 * r30 = 0, r8 = block of the picture, r5 = da268 (the word that counts the use of the pool); free here: r0, r3, r4, r6, r7, r9, conditions 0.
 * HEAD = 128 bytes of work memory: +0 switch, +4 START (0 = the jobs keep away from the pool), +28 time (0.82 ms), +96 way of the memory (see below), +100 number of the picture, +112 largest use of a pool so far; the rest belongs to cut.c.
 * Version of the checker (attack_shadow):
 * +96: 0 = the lists have the front part. When a pool was used up to less than NEAR bytes before its end (the end is read from the game's own word, so it follows every other part that takes something there; both pools are looked at,
 * so also the use of the last picture): 1, 2 = no job uses lists any more, the chip still reads the lists of the last picture; from 3 on the game has all of its memory again and calm pictures are counted (used so little that the
 * front part would fit in again with 192 KB to spare). After CALM calm pictures (15 to 20 s) everything begins again (state 0: 24 pictures of waiting, then empty tables). State 9 (somebody else writes into the front part): back to the game for good. */
        .set    START, 0x80000                  /* the same number as in cut.h */
        .set    NEAR, 0x40000                   /* 340000 was attack_models_b's wish with the index lists of 'models' in the build; the end 36fa80 - 40000 = 32fa80 = 1.24 times what the fire scene needs with everything */
        .set    CALM, 900
        .set    BLOCKA, 0x1997400
        .set    BLOCKB, 0x1a8ac80
        .set    POOLEND, 0x1b7e508
        .text
        .global cut_pool, cut_prog, cut_ref
cut_pool:
        lis     9,HEAD@ha
        addi    9,9,HEAD@l
        lis     3,SWITCH@ha
        lwz     3,SWITCH@l(3)
        mftb    4
        lwz     6,100(9)
        srdi    4,4,16
        addi    6,6,1
        stw     3,0(9)
        stw     4,28(9)
        stw     6,100(9)
        lis     7,BLOCKA@ha
        addi    7,7,BLOCKA@l
        cmplw   8,7
        bne     1f
        lis     7,BLOCKB@ha
        addi    7,7,BLOCKB@l
1:      lwzx    4,8,5                           /* how much the picture before the last one used of this pool */
        lwzx    6,7,5                           /* and the last picture of the other one */
        cmplw   4,6
        bge     2f
        mr      4,6
2:      lwz     6,112(9)
        lwz     7,96(9)
        cmplw   4,6
        ble     3f
        stw     4,112(9)
3:      lis     6,POOLEND@ha
        lwz     6,POOLEND@l(6)
        lwz     3,8(9)                          /* state of the jobs */
        cmpwi   7,0
        addis   6,6,-(NEAR >> 16)
        lis     0,START >> 16
        bne     5f
        cmplw   4,6
        bgt     8f
        cmplwi  3,9
        beq     8f
4:      stw     0,4(9)
        b       9f
5:      cmplwi  7,3
        blt     8f
        addis   6,6,-((START >> 16) + 3)        /* without the front part 192 KB more must be free */
        cmplw   4,6
        bgt     7f
        cmplwi  3,9
        beq     7f
        cmplwi  7,3 + CALM
        blt     8f
        stw     30,96(9)                        /* calm for a long time: again from the beginning */
        stw     30,8(9)
        b       4b
7:      li      7,2
8:      addi    7,7,1
        stw     7,96(9)
        stw     30,4(9)
        cmplwi  7,3
        blt     9f
        li      0,0
9:      stwx    0,8,5
        blr
        .balign 128
cut_prog:
        .incbin "@BO3@/build/live/src_t36/schatten_cut__final_prog.bin", 0, 16
        .long   HEAD, 0, 0, 0
        .incbin "@BO3@/build/live/src_t36/schatten_cut__final_prog.bin", 32
        .balign 128
        .set    cut_ref, cut_prog - 0x2070      /* the word at bddf90 is "b cut_ref"; the job adds b8be0000 to it */
