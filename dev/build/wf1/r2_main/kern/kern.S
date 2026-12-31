# kern: calls to the system in every picture that change nothing (main thread, 700/850: about 0.5 ms per picture in the kernel)
# KW: work memory, 192 bytes, zero at the start
 .set CBT,KW                 # low half of the time base at the last cellSysutilCheckCallback
 .set MTLS,KW+4              # r13 of the main thread (0 = not known yet)
 .set ACT,KW+32              # 4 pads x 8: time of the last cellPadSetActDirect, the two motor bytes
 .set PST,KW+64              # 4 pads x 8: time stamp of the pad list for which cellPadSetPortSetting was called, its result
 .set TIMW,KW+96             # +0 time base of the last real question, +8 seconds, +16 ticks of the running second at that moment
 .ifndef CBLIM
 .set CBLIM,798000           # 10 ms
 .endif
 .ifndef ACTT
 .set ACTT,7980000           # 100 ms
 .endif
 .text
 .align 4
# ---- 40f5d8 "bl cb_real" (was bl a3a5b4): once per picture the main thread lets the system call its callbacks. Remember when, and which thread is the main thread
 .globl cb_real
cb_real: std 2,40(1)
 mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 bl a5d7610                  # am I the main thread?
 nop
 cmpwi 3,0
 lis 12,KW@ha
 addi 12,12,KW@l
 beq 1f
 stw 13,4(12)
1: mftb 0
 ori 0,0,1
 stw 0,0(12)
 bl aa3a5b4
 ld 2,40(1)
 addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
# ---- 58ef8c (every search for an asset, 246b28) and 4c6390 (every picture, 1 ms after 40f5d8) "bl cb_lim": only if the last time is more than 10 ms ago
 .globl cb_lim
cb_lim: lis 12,CBT@ha
 lwz 11,CBT@l(12)
 mftb 0
 lis 10,CBLIM@h
 ori 0,0,1
 ori 10,10,CBLIM@l
 cmpwi 1,11,0
 subf 11,11,0
 beq 1,2f
 cmplw 11,10
 bge 2f
 std 2,40(1)
 li 3,0
 blr
2: stw 0,CBT@l(12)
 b aa3a5b4
# ---- 61e53c "b w0" (was stdu r1,-144(r1)): wait until a job counter is zero. 61e7cc asks 21 counters one after the other at the end of every picture; for a counter that is
#      zero the old way only asks the system for the thread three times and wakes the helper. Only for the main thread, and only when it does not own the renderer (then the old
#      way gives the renderer free for a moment, 3c7320 / 3c72fc)
 .globl w0
w0: lis 12,MTLS@ha
 ld 0,0(3)
 lwz 11,MTLS@l(12)
 lis 9,0x247
 cmpdi 0,0,0
 bne 1f
 lwz 10,-0x3324(9)           # 246ccdc: low half of the thread that owns the renderer
 lwz 9,-0x33ac(9)            # 246cc54: low half of the main thread
 cmpw 11,13
 cmpw 1,10,9
 bne 1f
 beq 1,1f
 li 3,1
 lwsync
 blr
1: stdu 1,-144(1)
 b a61e540
# ---- 5d63a0 "b ev" (was stdu r1,-128(r1)): wait for an event. An event that has to be reset by hand (+4) and is set (+8) lets everybody pass: the old way takes the
#      semaphore and gives it back (4 calls)
 .globl ev
ev: lwz 0,4(3)
 lwz 12,8(3)
 cmpwi 0,0
 cmpwi 1,12,0
 beq 1f
 beq 1,1f
 li 3,1
 lwsync
 blr
1: stdu 1,-128(1)
 b a5d63a4
# ---- 58c08c and 58c10c "bl act" (was bl a39cb4 = cellPadSetActDirect): the motors of a pad, in every picture. Only when the two bytes changed or after 100 ms
 .globl act
act: lis 12,ACT@ha
 addi 12,12,ACT@l
 cmplwi 3,3
 rlwinm 0,3,3,27,28
 lhz 11,0(4)
 mftb 10
 bgt 3f
 add 12,12,0
 ori 10,10,1
 lwz 9,0(12)
 lwz 8,4(12)
 lis 7,ACTT@h
 cmpwi 9,0
 subf 9,9,10
 ori 7,7,ACTT@l
 cmpw 1,8,11
 beq 2f
 cmplw 6,9,7
 bne 1,2f
 bge 6,2f
 std 2,40(1)
 li 3,0
 blr
2: stw 10,0(12)
 stw 11,4(12)
3: b aa39cb4
# ---- 58c9d0 "bl pst" (was bl a39c54 = cellPadSetPortSetting(port, 2)): in every picture for every pad. Only once for every pad list that was really fetched (100 ms, pad_info of poll.S,
#      PADT = its time stamp), in between the last result
 .globl pst
pst: lis 11,PADT@ha
 lis 12,PST@ha
 lwz 11,PADT@l(11)
 addi 12,12,PST@l
 cmplwi 3,3
 rlwinm 0,3,3,27,28
 bgt 2f
 add 12,12,0
 cmpwi 11,0
 lwz 10,0(12)
 beq 2f
 cmpw 10,11
 std 2,40(1)
 bne 1f
 lwz 3,4(12)
 extsw 3,3
 blr
1: mflr 0
 std 0,16(1)
 stdu 1,-0x90(1)
 std 12,0x70(1)
 std 11,0x78(1)
 bl aa39c54
 ld 2,40(1)
 ld 12,0x70(1)
 ld 11,0x78(1)
 stw 3,4(12)
 stw 11,0(12)
 addi 1,1,0x90
 ld 0,16(1)
 mtlr 0
 blr
2: b aa39c54
# ---- 4ca23c and 4c9f54 "bl tim" (was bl 953208 = time(0)): seconds of the clock, 18 us per question. The time base goes on from the last real question, which is at most 1 s old
 .globl tim
tim: lis 12,TIMW@ha
 addi 12,12,TIMW@l
 ld 10,0(12)
 mftb 11
 lwsync
 ld 6,8(12)
 ld 7,16(12)
 lwsync
 ld 5,0(12)
 lis 8,79800000@h
 ori 8,8,79800000@l
 subf 9,10,11
 cmpdi 10,0
 cmpd 1,10,5
 cmpld 6,9,8
 beq 3f
 bne 1,3f
 bge 6,3f
 add 9,9,7
 mr 3,6
 cmpld 9,8
 bltlr
 addi 3,3,1
 blr
3: li 11,145                 # sys_time_get_current_time(sec, nsec)
 addi 3,1,-48
 addi 4,1,-40
 sc
 lis 12,TIMW@ha
 cmpwi 3,0
 addi 12,12,TIMW@l
 bne 4f
 ld 3,-48(1)
 ld 4,-40(1)
 mftb 11
 li 0,0
 std 0,0(12)                 # not valid while it changes
 lwsync
 mulli 4,4,798               # nanoseconds -> ticks: 79.8 MHz
 li 5,10000
 divdu 4,4,5
 std 3,8(12)
 std 4,16(12)
 lwsync
 std 11,0(12)
 blr
4: li 3,-1
 blr
# ---- 282acc "bl sp_fx" and 633c88 "bl sp_tr" (were bl 5d60e0 = sleep 50 us): two short locks (order of new effects, animation tree). Look again for some microseconds before sleeping
 .ifndef SPN
 .set SPN,300                # about 10 us
 .endif
 .globl sp_fx
sp_fx: li 0,SPN
 mtctr 0
1: lwz 0,0(29)               # number whose turn it is
 cmpw 0,30
 beqlr
 or 31,31,31                 # db16cyc: the other thread gets the core
 or 31,31,31
 or 31,31,31
 or 31,31,31
 bdnz 1b
 b a5d60e0
 .globl sp_tr
sp_tr: li 0,SPN
 mtctr 0
1: lwz 0,0(31)               # 0 = free
 cmpwi 0,0
 beqlr
 or 31,31,31
 or 31,31,31
 or 31,31,31
 or 31,31,31
 bdnz 1b
 b a5d60e0
# ---- 5102a4 "bl lob" (was bl 50feb4): the state of the online lobby as text (names, addresses, ids) for a display of the developers, twice in every picture.
#      The text is only read by 5116a0 and 511960, both draw nothing while the switch 1f2c674 ("ui_lobbyDebugVis") is 0. So nothing is written then either
 .globl lob
lob: lis 12,0x1f3
 lwz 12,-0x398c(12)
 cmpwi 12,0
 beq 1f
 lbz 0,6(12)
 lwz 11,8(12)
 cmpwi 0,6
 cmpwi 1,11,0
 bne 1f
 beqlr 1
1: b a50feb4
