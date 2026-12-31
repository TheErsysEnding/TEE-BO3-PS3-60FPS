/* late.S - trampolines for RSX-timestamp self-switching of own index lists (switch bit 40 of filt.bin).
 * Measures true RSX render time between 3c6160 (after initial RSX state CALL at 3c6158) and 3c640c (start of 3c63e8, BEFORE VSync WaitFlip at 3c65c0).
 *   late_beg: 3c6160 in 3c6024, replaces bl 0x3dcfd4 (48016e75)
 *   late_end: 3c640c in 3c63e8, replaces bl 0x908a5c (48542651)
 * LATEW = 64 bytes of work memory (0 at the start); see late.c for layout. */
        .machine ppc64
        .text
        .balign 16
        .globl  late_set
late_set:                           /* may be changed in the running game (microseconds) */
        .long   2000                /* 2.0 ms RSX headroom -> lists off (ffffffff = always on) */
        .long   800                 /* 0.8 ms RSX headroom -> lists back on at once */
        .long   8                   /* consecutive pictures before turning off */
        .long   0

        .globl  late_beg
late_beg:
        mflr    0
        std     0, 16(1)
        stdu    1, -128(1)
        bl      a3dcfd4             /* displaced call (0 args) */
        lis     3, late_set@h
        ori     3, 3, late_set@l
        bl      .late_on_beg
        addi    1, 1, 128
        ld      0, 16(1)
        mtlr    0
        blr

        .globl  late_end
late_end:
        mflr    0
        std     0, 16(1)
        stdu    1, -128(1)
        bl      a908a5c             /* displaced call (r3, r4 untouched) */
        bl      .late_on_end
        addi    1, 1, 128
        ld      0, 16(1)
        mtlr    0
        blr

        .globl  .late_rep_addr
.late_rep_addr:                     /* cellGcmGetReportDataAddressLocation(0, 1) with TOC r2 saved in own frame */
        mflr    0
        std     0, 16(1)
        stdu    1, -128(1)
        std     2, 40(1)
        li      3, 0
        li      4, 1
        bl      aa39eb4
        ld      2, 40(1)
        addi    1, 1, 128
        ld      0, 16(1)
        mtlr    0
        blr
