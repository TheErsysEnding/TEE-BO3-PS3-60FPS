# wake: the main thread calls sys_lwcond_signal_all about 60 times per picture (after every job for the PPE workers, 19158, and at the start of every wait, 192ec):
# 0.49 ms per picture in the kernel. One call wakes both PPE workers (helper and async worker); every further call before the helper has run again does nothing,
# and at the start of a wait there is mostly no job for a PPE worker in any queue.
# WK (4 bytes): low half of the time base at the last call; 0 = a worker has gone to sleep since then, so the next job needs a call.
# Who writes WK: the caller of the signal (before the call) and the worker (just before it sleeps, with the lock of the workers held).
 .ifndef WKLIM
 .set WKLIM,20000            # 0.25 ms (79.8 MHz): after that a new call is allowed in any case (a call that came a moment before the worker really slept is lost, as before)
 .endif
 .text
 .align 4
# 19338 "bl wk_wait" (was bl p5): start of a wait. Nothing to wake for when all queues of the PPE workers are empty
 .globl wk_wait
wk_wait: lis 12,0xe4
 lwz 0,0x6710(12)            # sleeping PPE workers (helper and async worker)
 lwz 9,0x6800(12)            # queue e467d0: jobs for the PPE only
 lwz 11,0x67c0(12)           # queue e46790
 lwz 7,0x68c0(12)            # queue e46890
 lis 10,0xdf
 lwz 10,-0x2608(10)          # ded9f8 records of the workers, 160 bytes each
 cmpwi 0,2
 or 9,9,11
 blt 8f
 or 9,9,7
 lwz 11,256(10)              # own queue of the helper (record 1, queue at +48, number at +48)
 lwz 7,1376(10)              # own queue of the async worker (record 8)
 or 9,9,11
 or 9,9,7
 cmpwi 9,0
 bne 1f
 b 8f
# 1917c "bl wk_add" (was bl p5): a job for the PPE workers is in a queue
 .globl wk_add
wk_add: lis 12,0xe4
 lwz 0,0x6710(12)
 cmpwi 0,2
 blt 8f                      # the helper is awake: it looks into its queues again before it sleeps
1: lis 12,WK@ha
 lwz 11,WK@l(12)
 mftb 0
 cmpwi 11,0
 ori 0,0,1                   # never 0
 subf 11,11,0
 cmplwi 1,11,WKLIM
 beq 2f
 blt 1,8f                    # called a moment ago and it did not go to sleep again: it is on its way
2: stw 0,WK@l(12)
 b aa3be54
8: std 2,40(1)               # the skipped import stub would have saved the TOC here, the caller reloads it
 blr
# 180ec "bl wk_slp" (was bl a3bc74 = sys_lwcond_wait): a PPE worker goes to sleep. If a job has come in since it looked, it sleeps only 50 us instead of 100 ms
 .globl wk_slp
wk_slp: li 0,0
 lis 12,WK@ha
 li 9,8
 stw 0,WK@l(12)
 lwz 11,-28668(13)           # record of this worker (18434 puts it there)
 sync
 mtctr 9
 cmpwi 11,0
 beq 4f
 lwz 9,96(11)                # its own queue
 addi 10,11,112              # the shared queues it serves: up to 8, the list ends with 0
3: lwz 12,0(10)
 addi 10,10,4
 cmpwi 12,0
 beq 5f
 lwz 0,48(12)
 or 9,9,0
 bdnz 3b
5: cmpwi 9,0
 beq 4f
 li 4,50
4: b aa3bc74
