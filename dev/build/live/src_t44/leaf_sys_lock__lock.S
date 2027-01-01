# lock.S: taking and giving back a lock of the game (5ad828 / 5ad8cc with 629648 / 629748 inside), without stack frames and calls.
# Lock n: word a2612c2c+4n (0 free, 1 taken), counter of this thread at r13-28548+4n (how often it owns the lock).
# Object (12 bytes on the stack of the caller): +0 number, +4 taken, +5 given back in between, +8 object below it; r13-28652 = newest object.
# Frequent case here: mode 0 (lock), the lock is free or already owned. Everything else goes to the old functions, nothing is changed before that
# (only the fields of the object, which the old function writes again).
# LOCKISYNC: isync instead of lwsync behind the taking of the lock (both are allowed for that by the architecture). LOCKDEFER: see below.
 .set CNT,-28548
 .set TOP,-28652
 .text
 .align 7
 .globl lk_in
lk_in: cmpwi 5,0
 slwi 6,4,2
 addi 7,13,CNT
 lis 8,0x261
 bne- lk_in_old
 lwzx 9,7,6                  # own counter
 addi 8,8,0x2c2c
 lwz 10,TOP(13)
 li 12,1
 li 0,0x100
 cmpwi 9,0
 addi 9,9,1
 bne- 2f                     # already owned by this thread: only the counter
1: lwarx 11,8,6
 stw 4,0(3)                  # the fields of the object are private: written while the lwarx is on its way
 sth 0,4(3)
 stw 10,8(3)
 cmpwi 11,0
 bne- lk_in_old              # somebody else has it: the old function tries it 200 times and sleeps then
 stwcx. 12,8,6
 bne- 1b
 .ifdef LOCKISYNC
 isync
 .else
 lwsync
 .endif
 stwx 9,7,6
 stw 3,TOP(13)
 mr 3,10
 blr
2: stw 4,0(3)
 sth 0,4(3)
 stw 10,8(3)
 stwx 9,7,6
 stw 3,TOP(13)
 mr 3,10
 blr
lk_in_old: stdu 1,-128(1)
 b a5ad82c

 .align 7
 .globl lk_out
lk_out: lwz 5,TOP(13)
 lwz 7,0(3)
 lhz 6,4(3)
 lwz 8,8(3)
 cmpwi 1,5,0
 addi 4,13,CNT
 slwi 7,7,2
 cmpwi 6,0x100
 beq- 1,lk_out_old           # no object noted for this thread: nothing happens
 lis 10,0x261
 bne- lk_out_old             # not taken, or given back in between
 lwzx 9,4,7
 addi 10,10,0x2c2c
 li 0,0
 cmpwi 9,1
 addi 9,9,-1
 bne- 1f
 lwsync
 stwx 0,10,7
1: stwx 9,4,7
 stw 8,TOP(13)
 mr 3,8
 blr
lk_out_old: stdu 1,-128(1)
 b a5ad8d0
