# places and ways for loops.c. LPSW: word, 0 = original way (only assembled with LPSWITCH = 1)
 .machine ppc64
 .ifndef LPSWITCH
 .set LPSWITCH,0
 .endif
 .text
 .globl _start
_start: nop
 .globl .o_shape
.o_shape: b a3f14dc
 .globl .o_off
.o_off: b a9c52c
 .globl .o_box
.o_box: b a985580
 .globl .o_spots
.o_spots: b a40e300
 .globl .o_spot
.o_spot: b a423250
 .globl .o_fig
.o_fig: b a40adb0
 .globl .o_mod
.o_mod: b a40ad5c
 .macro sw to
 .if LPSWITCH
 lis 11,LPSW@ha
 lwz 11,LPSW@l(11)
 cmpwi 7,11,0
 beq- 7,\to
 .endif
 .endm
 .globl h_sun
h_sun:                         # 41a49c instead of bl 3eb054
 sw 1f
 b .lp_sun
1: b a3eb054
 .globl h_spot
h_spot:                        # 41e51c instead of bl 40e300
 sw 1f
 b .lp_spot
1: b a40e300
 .globl h_note
h_note:                        # 423834 instead of bl 423250: comes later, for all lights at once
 sw 1f
 ld 11,0(1)                    # frame of 40e300
 lis 12,0x41e520@ha
 ld 11,0(11)                   # frame of the function that has called it
 addi 12,12,0x41e520@l
 ld 11,0x10(11)
 cmpld 7,11,12                 # the original call at 41e51c (the words are being changed just now): lp_spot does not come afterwards
 beq- 7,1f
 blr
1: b a423250
 .globl h_seen
h_seen:                        # 3e94b0 instead of beq 3e9824 (cr0: no figures): both loops, then on with the brushes
 sw 1f
 mr 3,24
 bl .lp_seen
 b a3e9c04
1: beq 2f
 b a3e94b4
2: b a3e9824
 .globl h_scan
h_scan:                        # 3e9f08 instead of lbzx r6,r25,r22: r22 number, r27 how many, r25 r24 r23 bytes of the three views
 sw 1f
 mr 3,22
 mr 4,27
 li 5,0
 mr 6,25
 mr 7,24
 mr 8,23
 bl .lp_scan
 clrldi 22,3,32
 cmplw 22,27
 bge 2f
 b a3e9f54
2: b a3ea04c
1: lbzx 6,25,22
 b a3e9f0c
