/* view.S - main program side of the own index lists of the figures. cull_view is called at the end of the function that builds the camera of a picture (419978, instead of "ori r3,r30,0"):
 * for the first camera of the picture it copies the matrix (4 rows) and the eye behind the line HEAD in the command memory of the picture, then writes the number of the picture into the second word of HEAD
 * ("camera finished") and starts SWITCH extra jobs of r_model_skin (no surfaces, mark at +52), which write the shortened index lists (cull.c). SWITCH = 0 (or an unknown figure program was loaded): nothing happens, the drawing job uses the lists of the game.
 * cull_new is called instead of memset when the renderer starts again (403930, at every map): the number of the picture starts with 1 again there, so the numbers of the last map in both HEAD lines must go
 * (else a picture with the same number would take the notes, the table and the camera of the last map for its own).
 * The culling program of the job follows behind it at cull_prog (the part may lie at any place that can be divided by 128); with LIVE defined also the two changed job programs (test in the running game). */
        .text
        .global cull_view, cull_new, cull_prog
        .macro  NEWMAP                          /* 56 bytes */
cull_new:                                       /* 4039ac: in front of memset(1975030, 0, 1296); r3 to r5 and the way back stay */
        lis     9,0x1a6
        lwz     9,0x1908(9)                     /* 1997400 + ca508: command memory of the first block, 0 at the first start */
        lis     11,0x1b5
        lwz     11,0x5188(11)                   /* 1a8ac80 + ca508: of the second one */
        li      10,0
        cmpwi   9,0
        beq     1f
        addis   9,9,(HEAD + 0x8000) >> 16
        std     10,((HEAD + 0x8000) & 0xffff) - 0x8000(9)       /* words 0 and 1 */
1:      cmpwi   11,0
        beq     2f
        addis   11,11,(HEAD + 0x8000) >> 16
        std     10,((HEAD + 0x8000) & 0xffff) - 0x8000(11)
2:      b       a953bf4
        .endm
cull_view:                                      /* r30 = camera record, has to come back in r3; everything volatile is free here */
        mflr    0
        std     0,16(1)
        stdu    1,-160(1)
        std     29,136(1)
        std     28,128(1)
        lis     9,SWITCH@ha
        lwz     29,SWITCH@l(9)
        lis     10,0xe1
        lwz     10,-0x41a8(10)                  /* e0be58: block of the picture (fd) */
        addi    11,29,-1
        cmplwi  1,11,3                          /* 1 to 4 jobs */
        addis   11,10,8
        addi    11,11,0x5000                    /* its first camera record */
        cmplw   6,11,30
        addis   8,10,0xd
        lwz     7,-0x5af8(8)                    /* fd + ca508: command memory */
        lwz     6,-0x59f4(8)                    /* fd + ca60c: number of the picture */
        bgt     1,2f
        bne     6,2f
        lis     9,0x1b8                         /* 1b7e508: limit of the command memory. The converters of the vertex programs lower it when a figure program is unknown or moves the corners in another way (vpconv.c, figpos.c): then the shortened lists stay off, too */
        lwz     9,-0x1af8(9)
        lis     12,LIMV@h
        ori     12,12,LIMV@l
        cmplw   9,12
        bne     2f
        cmpwi   7,0
        addis   7,7,(HEAD + 0x8000) >> 16
        addi    7,7,((HEAD + 0x8000) & 0xffff) - 0x8000
        beq     2f
        addi    5,30,128
        li      4,16
        li      3,32
        li      12,48
        li      11,128
        lvx     2,0,5
        lvx     3,5,4
        lvx     4,5,3
        lvx     5,5,12
        lvx     6,5,11
        addi    5,7,128
        li      11,64
        stvx    2,0,5
        stvx    3,5,4
        stvx    4,5,3
        stvx    5,5,12
        stvx    6,5,11
        lwsync
        stw     6,4(7)
        sync
        lis     28,command@ha
        addi    28,28,command@l
1:      lis     3,0xe1
        addi    3,3,-0x31e0                     /* e0ce20: queue of r_model_skin */
        ori     4,28,0
        li      5,0
        bl      a61e378
        addi    29,29,-1
        cmpwi   29,0
        bne     1b
2:      ld      28,128(1)
        ld      29,136(1)
        addi    1,1,160
        ld      0,16(1)
        ori     3,30,0
        mtlr    0
        blr
        .balign 16
command:                                        /* command of r_model_skin (224 bytes) without surfaces: the job reads 16 + 32 bytes from the address (any readable one) and writes nothing itself */
        .long   command, command, 0, 0, 0, 0, 0, 0
        .long   0, 0, 0, 1                      /* origin, number of surfaces 0 */
        .long   0x00100001, 0x0c0a11ed, 0, 0    /* 16 bytes, 1 bone, mark */
        .long   0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
        .balign 128
        .org    0x200
cull_prog:
        .ifdef  LIVE
        .incbin "@BO3@/build/live/src_t42/figs_figlists__live4_cull.bin"
        .org    SKIN - AT
        .incbin "@BO3@/build/live/src_t42/figs_figlists__live4_r_model_skin.bin"
        NEWMAP                                  /* the 64 bytes between the two job programs are free */
        .org    LIT - AT
        .incbin "@BO3@/build/live/src_t42/figs_figlists__live4_r_draw_lit.bin"
        .else
        .incbin "@BO3@/build/live/src_t42/figs_figlists__final_cull.bin"
        NEWMAP
        .endif
