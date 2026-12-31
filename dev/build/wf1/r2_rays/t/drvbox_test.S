# drvbox. Made by mk.py from r2_rays/drvbox/drvbox.S, do not edit here.
# test driver: r3 cases (80 bytes each), r4 answers (16 bytes each: answer and time of the old function, answer and time of the new one), r5 number
 .text
 .globl _start
_start: mflr 0
 std 0,16(1)
 stdu 1,-160(1)
 std 29,120(1)
 std 30,128(1)
 std 31,136(1)
 mr 31,3
 mr 30,4
 mr 29,5
1: mr 3,31
 addi 4,31,16
 addi 5,31,32
 addi 6,31,48
 addi 7,31,64
 addi 8,30,4
 bl ad3edac
 stw 3,0(30)
 mr 3,31
 addi 4,31,16
 addi 5,31,32
 addi 6,31,48
 addi 7,31,64
 addi 8,30,12
 bl ad3ed00
 stw 3,8(30)
 addi 31,31,80
 addi 30,30,16
 addi 29,29,-1
 cmpwi 29,0
 bne 1b
 ld 29,120(1)
 ld 30,128(1)
 ld 31,136(1)
 addi 1,1,160
 ld 0,16(1)
 mtlr 0
 blr
