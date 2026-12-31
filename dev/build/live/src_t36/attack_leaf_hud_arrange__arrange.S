# The first walk over the tree of display elements (795c64 and 795d70 call each other): it looks for elements whose rectangle has to be computed again.  630 of 665 elements are
# settled in a normal picture, and the old way needs three function calls with 25 saved registers for each of them.  Here one loop walks through all settled elements without a call.
# Settled = flag 2 set, no animation, the parent settled, no update function of its own.
# Everything else goes to the old functions exactly as before (they come back to this walk for the children).
# The elements lie one after the other in the pool in most cases, so the one after the next two is fetched into the cache early.
#  r3 = number of the player, r4 = first element, r5, r6, r7 are only handed on, r8 = Lua state
 .text
 .align 4
 .set FR,464
 .set STK,208                    # elements that are still open, 60 places
 .set AHEAD,3*288
 .globl ar_walk
ar_walk: mflr 0
 stdu 1,-FR(1)
 std 0,FR+16(1)
 std 21,112(1)
 std 22,120(1)
 std 23,128(1)
 std 20,200(1)
 std 19,448(1)
 std 24,136(1)
 std 25,144(1)
 std 26,152(1)
 std 27,160(1)
 std 28,168(1)
 std 29,176(1)
 std 30,184(1)
 std 31,192(1)
 mr 31,4
 cmpwi 4,0
 extsb 24,3
 mr 25,5
 mr 26,6
 mr 27,7
 mr 28,8
 li 23,AHEAD+8
 addi 22,1,STK-4
 li 20,AHEAD+136
 li 19,AHEAD+212
 li 30,-1                        # r30 = parent whose flags are in r29 (-1: none)
 mr 21,22
 li 29,0
 beq 9f
1: lwz 7,176(31)                 # next brother
 dcbt 23,31
 lwz 5,12(31)                    # lower half of the flags
 dcbt 20,31
 lwz 11,168(31)                  # parent
 dcbt 19,31
 lwz 6,188(31)                   # update function
 lwz 9,180(31)                   # first child
 addi 3,7,8
 addi 4,7,168
 addi 12,7,204
 dcbt 0,3
 dcbt 0,4
 dcbt 0,12
 lhz 10,34(31)                   # opacity
 lwz 8,204(31)                   # animation
 cmpw 11,30
 bne- 6f
2: and 0,5,29                    # flag 2 of the element and of its parent
 andi. 4,5,1
 xori 0,0,2
 extsh 10,10
 cmpwi 6,10,4                    # visible (4/32767 is the first one above 0.0001)
 rlwinm 0,0,0,30,30
 cmpwi 7,9,0
 or 0,0,8
 beq- 5f                         # flag 1 missing
3: or 4,0,6
 cmpwi 4,0
 bne- 7f
 blt 6,4f                        # nothing below an invisible element is looked at
 beq 7,4f
 mr 30,31                        # down to the children
 mr 29,5
 stwu 31,4(22)
 addi 4,21,240
 mr 31,9
 cmplw 22,4
 blt+ 1b
 b 8f
4: cmpwi 7,0                     # the next one
 mr 31,7
 bne 1b
 cmplw 22,21                     # end of the list: back up to the parent and on to its brother
 beq 9f
 lwz 31,0(22)
 addi 22,22,-4
 lwz 7,176(31)
 b 4b
5: ori 5,5,1
 stw 5,12(31)
 b 3b
6: mr 30,11                      # another parent: its flags
 li 29,2
 cmpwi 11,0
 beq 2b
 lwz 29,12(11)
 b 2b
7: cmpwi 6,6,0                  # the old functions
 mr 3,24
 mr 4,31
 mr 5,25
 mr 9,6
 mr 6,26
 mr 7,27
 mr 8,28
 bne 6,72f
 bl a795d70
 b 73f
72: lwz 10,0(9)
 std 2,40(1)
 mtctr 10
 lwz 2,4(9)
 bctrl
 ld 2,40(1)
73: li 30,-1                     # the functions may have changed flags and links
 lwz 7,176(31)
 b 4b
8: addi 22,22,-4                 # more than 60 levels: the children with a new frame
 mr 4,31
 mr 3,24
 lwz 31,4(22)
 mr 5,25
 mr 6,26
 mr 7,27
 mr 8,28
 bl ar_walk
 b 73b
9: ld 0,FR+16(1)
 mr 3,24
 ld 21,112(1)
 ld 22,120(1)
 mtlr 0
 ld 23,128(1)
 ld 20,200(1)
 ld 19,448(1)
 ld 24,136(1)
 ld 25,144(1)
 ld 26,152(1)
 ld 27,160(1)
 ld 28,168(1)
 ld 29,176(1)
 ld 30,184(1)
 ld 31,192(1)
 addi 1,1,FR
 blr
