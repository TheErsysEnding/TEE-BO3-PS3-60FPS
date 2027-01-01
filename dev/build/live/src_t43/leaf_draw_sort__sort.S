/* so_rt = 3f1ce0(keys, n): sorts n numbers of 64 bits (the smallest first).  The original is a quicksort whose jumps are wrong half of the time.  Here: runs of one or two numbers, then
 * two runs at a time are put together from both ends at once, without a jump that depends on the numbers (carry of a subtraction = which one is smaller).  The runs of a round are
 * n/2^k long: their borders are counted in 16.16 fixed point.  Second place for the numbers: on the stack.  More than 512 numbers: the old one. */
 .text
 .align 5
 .globl so_rt
so_rt:
 cmpwi 4,512
 cmpwi 1,4,2
 bgt- 9f
 bltlr 1
 slwi 10,4,3
 cntlzw 5,4
 addi 10,10,79
 slwi 7,4,16                           # r7 end, 16.16
 rlwinm 10,10,0,0,27
 addi 8,5,-15
 neg 10,10
 andi. 5,5,1
 stdux 1,1,10                          # back chain, 7 registers, second place
 mr 9,3
 slw 6,4,8                             # r6 length of a run, 16.16: 1 up to 2
 std 25,8(1)
 std 26,16(1)
 std 27,24(1)
 std 28,32(1)
 std 29,40(1)
 std 30,48(1)
 std 31,56(1)
 addi 4,1,64
 bne 1f                                # number of rounds even: starts and ends in the old place
 mr 3,4
 mr 4,9
1: li 5,0
2: rlwinm 8,5,19,13,28                 # runs of one or two
 add 5,5,6
 rlwinm 10,5,19,13,28
 ldx 11,9,8
 addi 10,10,-8
 cmpw 5,7
 ldx 12,9,10
 subfc 31,11,12
 subfe 30,30,30
 and 31,31,30
 add 11,11,31
 subf 12,31,12
 stdx 11,3,8
 stdx 12,3,10
 bne 2b
 li 0,8
3: li 5,0                              # one round: from r3 to r4
4: rlwinm 12,5,19,13,28                # start
 add 9,5,6
 add 5,9,6
 rlwinm 9,9,19,13,28                   # middle
 rlwinm 11,5,19,13,28                  # end
 add 8,3,12                            # next one of the first run
 subf 10,12,11
 add 12,4,12                           # target from the front
 rlwinm 10,10,28,4,31
 add 31,4,11                           # target from the back
 mtctr 10
 add 9,3,9                             # next one of the second run
 add 11,3,11
 addi 10,9,-8                          # last one of the first run
 addi 11,11,-8                         # last one of the second run
 addi 31,31,-8
 subf 8,12,8                           # first run from the front and second run from the back: counted from the targets
 subf 11,31,11
5: ldx 30,8,12
 addi 12,12,8
 ld 29,0(9)
 ld 27,0(10)
 ldx 26,11,31
 addi 31,31,-8
 subfc 29,30,29
 subfe 28,28,28                        # 0: the first run has the smaller one, -1: the second
 subfc 27,27,26
 and 29,29,28
 subfe 25,25,25                        # 0: the second run has the larger one, -1: the first
 and 28,28,0
 add 30,30,29
 and 27,27,25
 add 9,9,28
 std 30,-8(12)
 subf 8,28,8
 and 25,25,0
 subf 26,27,26
 add 11,11,25
 std 26,8(31)
 subf 10,25,10
 bdnz 5b
 add 8,8,12                            # odd number: one is left, in the first run (if r8 <= r10) or in the second
 add 11,11,31
 subfc 28,8,10
 cmpw 5,7
 subfe 28,28,28
 subf 29,10,11
 and 29,29,28
 ldx 30,10,29
 std 30,0(12)
 std 26,8(31)                          # even number: the last one from the back once more
 bne 4b
 add 6,6,6
 mr 9,3
 cmpw 6,7
 mr 3,4
 mr 4,9
 bne 3b
 ld 25,8(1)
 ld 26,16(1)
 ld 27,24(1)
 ld 28,32(1)
 ld 29,40(1)
 ld 30,48(1)
 ld 31,56(1)
 ld 1,0(1)
 blr
9: stdu 1,-320(1)
 b a3f1ce4
