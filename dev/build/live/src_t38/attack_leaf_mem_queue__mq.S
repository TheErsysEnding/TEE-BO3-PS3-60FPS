# Copy of a job (128 bytes) into and out of the queue: replaces the calls of 18d18 and 18cd0 (small frames around memcpy) at 9654ec and 965904.
# r3 destination, r4 source.  Both lie on borders of 16 (checked), otherwise the general function.
 .text
 .align 6
 .globl mq_new
mq_new:
 or 0,3,4
 clrldi 3,3,32                  # like memcpy: only the lower halves count
 andi. 0,0,15
 clrldi 4,4,32
 li 6,16
 li 7,32
 li 8,48
 addi 9,4,64
 bne- 0,mq_old
 lvx 0,0,4
 lvx 1,6,4
 addi 10,3,64
 lvx 2,7,4
 lvx 3,8,4
 lvx 4,0,9
 lvx 5,6,9
 lvx 6,7,9
 lvx 7,8,9
 stvx 0,0,3
 stvx 1,6,3
 stvx 2,7,3
 stvx 3,8,3
 stvx 4,0,10
 stvx 5,6,10
 stvx 6,7,10
 stvx 7,8,10
 blr
mq_old: li 5,128
 b a947fcc
