# wake (corrected copy of r2_main/parts/wake.S): the main thread calls sys_lwcond_signal_all only when a PPE worker that is needed really sleeps.
# Every worker says itself when it sleeps. WK+0 helper, WK+4 async worker: 0 = awake, 1 = goes to sleep or sleeps and was not called since, other = time (odd) of the last call since then.
# Who writes: the worker (1 before it sleeps, 0 behind the wait), the caller of the signal (time, only over a value that is not 0)
# Changed against the first version:
#  1. a call that comes in the moment between "I sleep" and the real sleep in the kernel is lost. The wait of the main thread called only once, at its start, and not at all within 0.25 ms after the last
#     call: a job that only the worker may do (its own queue) could stay for 100 ms. Now the waiting loop looks again (1942c, every 50 us): new call 0.1 ms after the lost one
#  2. "awake" is looked at a second time behind a full sync: the job must be in the queue for everybody before the word of the worker is read (the worker does it the other way round)
#  3. the worker takes its record out of r23 of 18434 and not out of r13 - 28668: jobs that open a small worker of their own (188a4, 178d0) leave 0 there
#  4. a sleeper that did not say so (part switched on while it slept) is found by the number of sleepers: more sleepers than words that are not 0
 .ifndef WKLIM
 .set WKLIM,20000            # 0.25 ms (79.8 MHz)
 .endif
 .ifndef WKLIM2
 .set WKLIM2,8000            # 0.1 ms: in the waiting loop, where a call costs nothing
 .endif
 .text
 .align 4
# 1942c "bl wk_loop" (was nop): the main thread waits for jobs and had nothing to do itself in this round
 .globl wk_loop
wk_loop: mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 lis 3,0xe5
 addi 3,3,-0x7650            # e489b0, the same argument as at 19334
 li 4,WKLIM2
 bl 9f
 ld 2,40(1)
 addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
# 19338 "bl wk_wait" (was bl p5): start of a wait. Nothing to call for when the queues of a sleeping worker are empty
 .align 4
 .globl wk_wait
wk_wait: li 4,WKLIM
9: lis 12,0xe4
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
 or. 0,9,7
 bne 1f
 std 2,40(1)
 blr
# 1917c "bl wk_add" (was bl p5): a job for the PPE workers is in a queue
 .globl wk_add
wk_add: li 4,WKLIM
 lis 10,0xdf
 li 9,1
 lwz 10,-0x2608(10)
 lwz 7,1376(10)
1: lis 12,WK@ha
 lis 10,0xe4
 addi 12,12,WK@l
 mftb 0
 lwz 8,0(12)                 # helper
 lwz 5,4(12)                 # async worker
 ori 0,0,1
 cmpwi 0,9,0
 cmpwi 1,8,0
 cmpwi 5,5,0
 cmpwi 6,7,0
 crandc 2,6,2                # helper needed and awake
 crandc 26,22,26             # async worker needed and awake
 cror 2,2,26
 bne 0,2f                    # everybody who is needed sleeps
 sync
 lwz 8,0(12)
 lwz 5,4(12)
2: lwz 10,0x6710(10)         # number of sleeping workers
 neg 6,8
 neg 11,5
 or 6,6,8
 or 11,11,5
 srwi 6,6,31                 # 1 = the word is not 0
 srwi 11,11,31
 add 6,6,11
 cmpw 6,10,6
 cmpwi 0,9,0
 cmpwi 1,8,0
 cmpwi 5,8,1
 bgt 6,5f                    # more sleepers than words: somebody sleeps who did not say so
 subf 11,8,0
 beq 0,3f                    # nothing for the helper
 beq 1,3f                    # awake
 beq 5,5f                    # sleeps, not called yet
 cmplw 6,11,4
 bge 6,5f                    # called long ago and still not awake
3: cmpwi 0,7,0
 cmpwi 1,5,0
 cmpwi 5,5,1
 subf 11,5,0
 beq 0,8f                    # nothing for the async worker
 beq 1,8f
 beq 5,5f
 cmplw 6,11,4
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
 .align 4
 .globl wk_slp
wk_slp: lis 10,0xdf          # r23: record of this worker (1807c has only one caller, 1884c in 18434, and does not change r23)
 mflr 0
 lwz 10,-0x2608(10)          # ded9f8 records of the workers
 std 0,16(1)
 lis 12,WK@ha
 stdu 1,-0x80(1)
 addi 8,10,160               # the helper
 addi 9,10,1280              # the async worker
 addi 12,12,WK@l
 cmpw 1,23,8
 cmpw 6,23,9
 beq 1,2f
 bne 6,6f                    # somebody else: wait as before
 addi 12,12,4
2: li 0,1
 li 9,8
 mtctr 9
 sync
 lwz 9,96(23)                # its own queue
 addi 10,23,112              # the shared queues it serves: up to 8, the list ends with 0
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
 li 0,1
 stw 0,0(12)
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
