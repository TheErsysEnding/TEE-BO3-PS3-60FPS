# 973dcc(ring struct, search state, entry, callback): next entry of a snapshot: the one of the last snapshot is used again when it is equal, otherwise a copy is
# made.  For everything that did not change the client passes the old entry itself: the old function searches it, compares it with itself (368 bytes) and
# calculates its number by a division.  Here: search, the same address -> use it again.  Everything else: on in the old function behind its search.
# r3: +0 entries in use, +4 entries ever made, +8 size, +16 ring (numbers of 2 bytes, the first 728 are fixed), +20 pool;  r4: +0 first, +4 number, +8 position, +12 valid
 .text
 .align 6
 .globl sn_new
sn_new:
 lbz 0,12(4)
 lwz 7,8(3)
 lwz 9,0(4)
 lwz 8,8(4)
 cmpwi 7,0,0
 lwz 10,4(4)
 addi 7,7,-728
 lwz 11,16(3)
 add 9,9,8
 beq- 7,sn_old
 cmpw 6,8,10
 extsw 9,9
 lwz 12,20(3)
 divw 0,9,7
 bge- 6,sn_old                  # no old entry left
 addi 8,8,1                     # new position
 mullw 0,0,7
 subf 9,0,9
 add 9,9,9
 add 9,11,9
 lhz 10,1456(9)                 # number of the old entry
 lhz 9,1460(9)                  # and of the one after the next
 extsh 10,10
 extsh 9,9
 mulli 0,10,376
 mulli 9,9,376
 add 12,12,0
 lwz 0,20(3)
 add 9,0,9
 cmplw 7,12,5
 addi 0,9,368
 dcbt 0,9
 dcbt 0,0
 bne- 7,sn_2
 lwz 0,0(3)
 addis 9,6,-0xdd
 cmplwi 1,9,0x7238              # the client's callback is an empty function
 cmpw 6,0,7
 lwz 9,4(3)
 bne- 1,sn_old
 bge- 6,sn_old                  # the ring is full
 extsw 9,9                      # entries ever made: NEGATIVE after the start of a map (it begins at -728, the fixed ones are counted too)
 divw 12,9,7
 stw 8,8(4)
 mullw 12,12,7
 addic 6,0,1
 subf 12,12,9
 addi 9,9,1
 add 12,12,12
 lhz 4,374(5)
 add 12,11,12
 stw 9,4(3)
 stw 6,0(3)
 addi 4,4,1
 sth 10,1456(12)
 sth 4,374(5)
 li 3,0
 blr
sn_2: lwz 0,0(12)               # another address
 lwz 9,0(5)
 cmpw 0,0,9
 bne- 0,sn_old
 stw 8,8(4)
 mflr 0
 stdu 1,-176(1)
 std 0,192(1)
 std 31,168(1)
 std 30,160(1)
 std 29,152(1)
 std 28,144(1)
 std 27,136(1)
 std 26,128(1)
 std 25,120(1)
 mr 28,3
 mr 29,5
 mr 30,6
 mr 3,12
 b a973e10
sn_old: stdu 1,-176(1)
 b a973dd0
