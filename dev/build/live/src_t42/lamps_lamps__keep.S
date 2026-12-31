/* keep.S: hook in the function that puts the shadow maps of the lamps into the command list (3dc0dc) */
        .machine ppc64
        .text
        .globl  .lk_link
/* 3dc198, was: bl 3cdd34 (take over the finished list of the job); r3 = data of the picture, r4 = record of the list, r27 = number of the lamp (0 to 3), r28 = r3, r29 = view */
.lk_link:
        mflr    0
        std     0,16(1)
        stdu    1,-144(1)
        std     3,112(1)
        std     4,120(1)
        lis     5,15                    /* what 3cdd34 does first: starts what waits in the queue of this picture */
        ori     5,5,6288
        lwzx    3,3,5
        bl      a421594
        ld      3,112(1)
        mr      4,29
        mr      5,27
        ld      6,120(1)
        bl      .lk_same                /* 1 = the map in the chip shows exactly this already */
        cmpwi   3,0
        bne     1f
        ld      3,112(1)
        ld      4,120(1)
        bl      a3e57f0                 /* jump into the list */
1:      addi    1,1,144
        ld      0,16(1)
        mtlr    0
        blr
