# measuring only: once per picture on the main thread (call site 16e030 -> 418dec) one line of 32 bytes into a ring of 512:
# time, magazine, health of the watched zombie, server time, score, three free words.   RING: +0 number, +4 address of the health word, +8 address of a further word
 .text
 .globl _start
_start:
 .globl tl
tl: lis 11,RING@ha
 addi 11,11,RING@l
 lwz 12,0(11)
 addi 0,12,1
 stw 0,0(11)
 rlwinm 12,12,5,18,26
 mr 0,11
 add 11,11,12
 mftb 12
 stw 12,32(11)
 lis 12,0x18c
 lwz 12,0x4868(12)
 stw 12,36(11)
 mr 12,0
 lwz 12,4(12)
 lwz 12,0(12)
 stw 12,40(11)
 lis 12,0x174
 ori 12,12,0x536c
 lwz 12,0(12)
 stw 12,44(11)
 mr 12,0
 lwz 12,8(12)
 lwz 12,0(12)
 stw 12,48(11)
 b a418dec
