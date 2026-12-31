# pad2.S: in every picture the game switches the pressure mode of the controller on again (58c9d0 cellPadSetPortSetting) and sends the same vibration again (58c08c, 58c10c cellPadSetActDirect);
# both let the main thread sleep for a moment. Now: at once when the value changes, otherwise every 100 ms (a controller that was connected again gets its setting then).
# places: 58c9d0 -> "bl pd_set", 58c08c and 58c10c -> "bl pd_act".  PADW: 256 bytes, zero at the start: per port 16 bytes {time, value | 80000000, result}, from +128 on for the vibration
 .machine ppc64
 .text
 .macro ONCE name, fn, off, get:vararg
 .globl \name
\name:
 std 2,40(1)                       # the import stub would have done this, the caller loads it back
 lis 11,(PADW+\off)@ha
 clrlwi 9,3,29
 slwi 9,9,4
 la 11,(PADW+\off)@l(11)
 \get
 add 11,11,9
 oris 10,10,0x8000
 lwz 12,4(11)
 mftb 0
 lwz 9,0(11)
 cmplw 12,10
 subf 9,9,0
 lis 12,7980000@ha
 addi 12,12,7980000@l
 cmplw 6,9,12
 bne- 1f
 bge- 6,1f
 lwa 3,8(11)
 blr
1: mflr 9
 std 9,16(1)
 stdu 1,-0x90(1)
 std 31,0x80(1)
 std 30,0x78(1)
 mr 31,11
 mr 30,10
 stw 0,0(11)
 bl \fn
 ld 2,0x90+40(1)
 stw 30,4(31)
 stw 3,8(31)
 ld 31,0x80(1)
 ld 30,0x78(1)
 addi 1,1,0x90
 ld 9,16(1)
 mtlr 9
 blr
 .endm
 ONCE pd_set, aa39c54, 0, clrlwi 10,4,16
 ONCE pd_act, aa39cb4, 128, lhz 10,0(4)
