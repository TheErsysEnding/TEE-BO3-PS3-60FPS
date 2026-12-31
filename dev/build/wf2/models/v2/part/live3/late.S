/* late.S - trampolines for RSX-timestamp self-switching of own index lists (switch bit 40 of filt.bin).
 * Measures true 3D RSX render time between 3c6160 (after initial RSX state CALL at 3c6158) and 3cdf9c (entry of VSync/idle wait, called every 3D frame from 3cf798).
 *   late_beg: 3c6160 in 3c6024, replaces bl 0x3dcfd4 (48016e75)
 *   late_end: 3cdf9c entry, replaces stdu 1, -192(1) (f821ff41) with b late_end
 * LATEW = 64 bytes of work memory (0 at the start); see late.c for layout. */
        .machine ppc64
        .text
        .balign 16
        .globl  late_set
late_set:                           /* may be changed in the running game (microseconds; includes ~3.5 ms post+2D after 3cdf9c at 500/650) */
        .long   4400                /* 4.40 ms slack -> lists off (ffffffff = always on) */
        .long   3950                /* 3.95 ms slack -> lists back on */
        .long   4                   /* consecutive pictures >= set[0] before turning off */
        .long   4                   /* consecutive pictures < set[1] before turning on (0/1 = immediate) */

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
        std     3, 80(1)
        std     4, 88(1)
        bl      .late_on_end
        ld      3, 80(1)
        ld      4, 88(1)
        addi    1, 1, 128
        ld      0, 16(1)
        mtlr    0
        stdu    1, -192(1)          /* displaced instruction at 3cdf9c */
        b       a3cdfa0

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
