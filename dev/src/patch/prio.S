# 18434 runs PPE jobs. A thread that waits for jobs (192ec, "one round": r31 = 1) asks for its id and priority every round, and when the job found
# is not ready yet it lowers its own priority to 1014, behind server (1010), job helper (1012) and streaming (1013), sleeps 50 us and goes back.
# With both hardware threads busy the main thread then stands still until one of the others is done (up to 1 ms per picture in a full crowd).
# The caller 192ec sleeps 50 us anyway, so for "one round": no priority change, no second sleep. The endless loop of the job helper stays as it is.
 .text
 .align 4
# 18528 "bl prio_a" (was bl a3bcd4 = sys_ppu_thread_get_id)
 .globl prio_a
prio_a: cmpwi 31,0
 beq 1f
 .ifdef PRIOSW
 lis 11,PRIOSW@ha
 lwz 11,PRIOSW@l(11)
 cmpwi 11,0
 beq 1f
 .endif
 li 11,-1
 stw 11,248(1)               # mark in place of the own priority: nothing is changed in this call
 b a18544
1: b aa3bcd4
# 1875c "b prio_b" (was bne 1877c after cmpwi r26,0)
 .globl prio_b
prio_b: lwz 11,248(1)
 cmpwi 11,-1
 beq 2f
 cmpwi 26,0
 bne 3f
 b a18760
2: b a18788
3: b a1877c
# 19430 "b nap" (was li r11,141): the waiting loop of 192ec. It slept 50 us after every round, also when the thread itself had just run the last job
# and the counter (0(r29), wanted value r31) was already there. Now: look first, then sleep.
 .globl nap
nap: 
 .ifdef NAPW
 lis 11,NAPW@ha
 lwz 11,NAPW@l(11)
 cmpwi 11,0
 beq 4f
 ld 3,0(29)
 cmpld 3,31
 ble 5f
 mr 3,11
 li 11,141
 sc
 b a1935c
4: li 11,141
 li 3,50
 sc
 b a1935c
 .else
 ld 3,0(29)
 cmpld 3,31
 ble 5f
 li 11,141
 li 3,50
 sc
 b a1935c
 .endif
5: b a19440
