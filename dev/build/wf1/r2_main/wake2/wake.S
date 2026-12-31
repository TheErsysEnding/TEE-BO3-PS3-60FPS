# wake: the main thread calls sys_lwcond_signal_all about 60 times per picture (after every job for the PPE workers, 19158, and at the start of every wait, 192ec):
# 0.49 ms per picture in the kernel. One call wakes both PPE workers (helper and async worker); every further call before the helper has run again does nothing,
# and at the start of a wait there is mostly no job for a PPE worker in any queue.
# The old part p5 looked at the NUMBER of sleeping workers (e46710): while the async worker is awake (streaming) and the helper sleeps, nobody called the helper.
# Now every worker says itself when it sleeps. WK+0 helper, WK+4 async worker: 0 = awake, 1 = goes to sleep or sleeps and was not called since, other = time (odd) of the last call since then.
# Who writes: the worker (1 before it sleeps, 0 behind the wait), the caller of the signal (time, only over a value that is not 0)
 .ifndef WKLIM
 .set WKLIM,20000            # 0.25 ms (79.8 MHz): after that a new call is allowed in any case (a call that came a moment before the worker really slept is lost, as before)
 .endif
 .text
 .align 4
# 19338 "bl wk_wait" (was bl p5): start of a wait. Nothing to call for when the queues of a sleeping worker are empty
 .globl wk_wait
wk_wait: lis 12,0xe4
 lis 10,0xdf
 lwz 9,0x6800(12)            # queue e467d0: jobs for the PPE only
 lwz 11,0x67c0(12)           # queue e46790
 lwz 7,0x68c0(12)            # queue e46890
 lwz 10,-0x2608(10)          # ded9f8 records of the workers, 160 bytes each
 or 9,9,11
 or 9,9,7
 lwz 11,256(10)              # own queue of the helper (record 1, queue at +48, number at +48)
 lwz 7,1376(10)              # own queue of the async worker (record 8)
 or 9,9,11                   # r9: something for the helper, r7: something for the async worker
 b 1f
# 1917c "bl wk_add" (was bl p5): a job for the PPE workers is in a queue
 .globl wk_add
wk_add: lis 10,0xdf
 li 9,1
 lwz 10,-0x2608(10)
 lwz 7,1376(10)
1: lis 12,WK@ha
 lis 10,0xe4
 addi 12,12,WK@l
 mftb 0
 lwz 10,0x6710(10)           # number of sleeping workers
 ori 0,0,1
 lwz 8,0(12)                 # helper
 lwz 5,4(12)                 # async worker
 cmpwi 0,9,0
 cmpwi 1,8,1
 cmpwi 5,8,0
 subf 11,8,0
 beq 0,3f                    # nothing for the helper
 cmplwi 6,11,WKLIM
 beq 1,5f                    # sleeps, not called yet
 beq 5,2f                    # awake
 bge 6,5f                    # called long ago and still not awake
 b 3f
2: cmpwi 6,10,2              # it says awake, but both sleep: this part was switched on while it slept
 bge 6,5f
3: cmpwi 0,7,0
 cmpwi 1,5,1
 cmpwi 5,5,0
 subf 11,5,0
 beq 0,8f                    # nothing for the async worker
 cmplwi 6,11,WKLIM
 beq 1,5f
 beq 5,4f
 bge 6,5f
 b 8f
4: cmpwi 6,10,2
 blt 6,8f
5: cmpwi 0,8,0               # call: both hear it
 cmpwi 1,5,0
 beq 0,6f
 stw 0,0(12)
6: beq 1,7f
 stw 0,4(12)
7: b aa3be54
8: std 2,40(1)               # the skipped import stub would have saved the TOC here, the caller reloads it
 blr
# 180ec "bl wk_slp" (was bl a3bc74 = sys_lwcond_wait): a PPE worker goes to sleep. If a job has come in since it looked, it sleeps only 50 us instead of 100 ms
 .globl wk_slp
wk_slp: lwz 11,-28668(13)    # record of this worker (18434 puts it there)
 mflr 0
 std 2,40(1)                 # the caller reloads it from there
 std 0,16(1)
 lis 12,WK@ha
 stdu 1,-0x80(1)
 cmpwi 0,11,0
 addi 12,12,WK@l
 beq 0,6f
 lwz 10,40(11)               # number of the worker: 1 helper, 8 async worker
 cmpwi 1,10,1
 cmpwi 6,10,8
 beq 1,2f
 bne 6,6f
 addi 12,12,4
2: li 0,1
 li 9,8
 stw 0,0(12)
 mtctr 9
 sync
 lwz 9,96(11)                # its own queue
 addi 10,11,112              # the shared queues it serves: up to 8, the list ends with 0
3: lwz 8,0(10)
 addi 10,10,4
 cmpwi 0,8,0
 beq 0,4f
 lwz 0,48(8)
 or 9,9,0
 bdnz 3b
4: cmpwi 0,9,0
 beq 0,5f
 li 4,50
5: std 12,0x70(1)
 bl aa3bc74
 ld 2,40(1)
 ld 12,0x70(1)
 li 0,0
 stw 0,0(12)
 b 7f
6: bl aa3bc74
 ld 2,40(1)
7: addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
