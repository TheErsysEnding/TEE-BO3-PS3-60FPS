# 9b503c(place in the entity table, client data): makes the server's snapshot of all entities: 470 of them, each compared with its entry in the last snapshot
# (368 bytes) and almost always equal.  The old way: a call of 973dcc per entity, in it calls of 973c74 (search), 953cc8 (compare, 8 bytes at a time), 973bb4,
# 973b68, a callback, several divisions, and a wait for the memory because the line with the test fields of the next entity was not fetched.
# Here everything for an equal entity is in one loop with the state of the ring in registers; the compare takes 16 bytes at a time.  An entity that changed or
# is new goes on in the old function 973dcc behind its search and compare (973e54).
# ring struct 2491600: +0 entries in use, +4 entries ever made, +8 size, +16 ring (numbers of 2 bytes, the first 728 are fixed), +20 pool (376 bytes each)
 .text
 .align 6
 .globl ss_new
ss_new:
 lis 6,0x24a
 lis 9,0x249
 lwz 7,-11312(6)                # entities
 lwz 8,-11308(6)                # size of one
 lwz 10,0x1600+20(9)            # pool
 addi 7,7,8
 or 8,8,7
 add 10,10,10
 or 8,8,10
 andi. 0,8,15                   # the entities lie 8 bytes behind a border of 16, the pool on a border of 8
 bne- 0,ss_old
 mflr 0
 stdu 1,-256(1)
 std 0,272(1)
 std 17,128(1)
 std 18,136(1)
 std 19,144(1)
 std 20,152(1)
 std 21,160(1)
 std 22,168(1)
 std 23,176(1)
 std 24,184(1)
 std 25,192(1)
 std 26,200(1)
 std 27,208(1)
 std 28,216(1)
 std 29,224(1)
 std 30,232(1)
 std 31,240(1)
 addi 31,9,0x1600
 mr 29,3
 lwz 3,4(4)
 addi 3,3,-2
 rlwinm 3,3,5,26,26
 add 3,4,3
 addi 4,1,112
 lwz 5,8(3)
 lwz 6,24(3)
 mr 3,31
 extsw 5,5
 extsw 6,6
 bl a9740ac                     # search state for the last snapshot
 mr 3,29
 bl a5ec0a4                     # first entity
 lwz 27,4(29)
 lwz 26,8(29)
 li 28,0
 cmpw 0,27,26
 bge- 0,ss_ret
 lis 6,0x24a
 lwz 30,0(29)
 lwz 25,-11308(6)
 lwz 24,8(31)
 lwz 23,16(31)
 lwz 22,20(31)
 add 17,25,25
 add 0,24,24
 addi 24,24,-728
 addi 5,23,1456
 lwz 4,4(31)
 add 23,23,0                    # end of the ring
 extsw 4,4                      # entries ever made: NEGATIVE after the start of a map (it begins at -728, the fixed ones are counted too)
 divw 0,4,24
 lwz 6,112(1)
 mullw 0,0,24
 extsw 6,6
 lwz 20,116(1)                  # old entries left
 subf 4,0,4
 divw 0,6,24
 add 4,4,4
 lbz 7,124(1)
 mullw 0,0,24
 add 19,5,4                     # place for the next entry
 subf 6,0,6
 cmpwi 0,7,0
 add 6,6,6
 add 21,5,6                     # place of the next old entry
 bne+ 0,1f
 li 20,0                        # there is no last snapshot
1: lis 4,0x51eb
 lis 6,0x249
 ori 4,4,0x851f
 lwz 6,0x15e8(6)                # time
 mulhw 4,4,6
 srawi 4,4,4
 srwi 6,4,31
 add 4,4,6                      # / 50
 addi 4,4,-1
 clrlwi 4,4,27
 li 0,1
 slw 18,0,4                     # bit of this snapshot in the history +368, which the callback 9b5234 deletes
ss_con:
 li 5,16
 li 6,32
 li 7,48
 li 8,128
 li 9,256
 li 10,368
ss_loop:
 cmpwi 0,20,0
 ble- 0,ss_none
 lhz 3,0(21)                    # number of the old entry
 lhz 4,4(21)                    # and of the one after the next (behind the end of the ring some other number: only a useless fetch)
 extsh 3,3
 extsh 4,4
 mulli 11,3,376
 mulli 4,4,376
 lwz 12,0(30)
 add 4,22,4
 add 11,22,11
 dcbt 0,4
 dcbt 8,4
 dcbt 9,4
 dcbt 10,4
 lwz 0,0(11)
 lhz 4,372(30)
 cmpw 7,0,12
 li 0,5
 andi. 4,4,1
 bne- 7,ss_other
 bne- 0,ss_flag
 mtctr 0
 andi. 0,11,8
 addi 12,30,-8                  # the entity in pieces of 16 bytes: half a one, 22, half a one
 lvx 0,0,12
 lvx 4,5,12
 lvx 6,6,12
 beq 0,ss_shift
 addi 4,11,-8
 lvx 1,10,12
 lvx 3,10,4
 lvx 2,0,4
 lvx 5,5,4
 lvx 7,6,4
 vxor 1,1,3
 vxor 0,0,2
 vxor 4,4,5
 vxor 6,6,7
 vsldoi 0,0,1,8                 # the two valid halves
 vor 4,4,6
 addi 12,12,48
 addi 4,4,48
 vor 0,0,4
1: lvx 2,0,12
 lvx 3,0,4
 lvx 4,5,12
 lvx 5,5,4
 vxor 2,2,3
 lvx 6,6,12
 lvx 7,6,4
 vxor 4,4,5
 lvx 8,7,12
 lvx 9,7,4
 vxor 6,6,7
 addi 12,12,64
 vor 2,2,4
 addi 4,4,64
 vxor 8,8,9
 vor 0,0,2
 vor 6,6,8
 vor 0,0,6
 bdnz 1b
 b ss_test
ss_shift:                       # the old entry lies on a border of 16
 lvx 8,7,12
 lvx 2,0,11
 lvx 3,5,11
 lvx 5,6,11
 vsldoi 0,0,4,8
 vsldoi 4,4,6,8
 vsldoi 6,6,8,8
 vxor 0,0,2
 vxor 4,4,3
 vxor 6,6,5
 addi 12,12,64
 vor 0,0,4
 addi 4,11,48
 vor 0,0,6
1: lvx 2,0,12
 lvx 3,0,4
 vsldoi 11,8,2,8
 lvx 4,5,12
 lvx 5,5,4
 vsldoi 2,2,4,8
 vxor 11,11,3
 lvx 6,6,12
 lvx 7,6,4
 vsldoi 4,4,6,8
 vxor 2,2,5
 lvx 8,7,12
 lvx 9,7,4
 vsldoi 6,6,8,8
 vxor 4,4,7
 addi 12,12,64
 vor 2,2,11
 addi 4,4,64
 vxor 6,6,9
 vor 0,0,2
 vor 4,4,6
 vor 0,0,4
 bdnz 1b
ss_test:
 vxor 1,1,1
 lwz 4,0(31)
 vcmpequw. 0,0,1
 lwz 12,4(31)
 cmpw 7,4,24
 lhz 0,374(11)
 bnl- 6,ss_diff
 bge- 7,ss_flag                 # the ring is full
 addi 4,4,1
 addi 12,12,1
 lwz 7,368(11)
 addic 0,0,1
 stw 12,4(31)
 stw 4,0(31)
 andc 7,7,18
 sth 3,0(19)
 addi 19,19,2
 addi 21,21,2
 sth 0,374(11)                  # used once more
 addi 20,20,-1
 cmplw 0,19,23
 cmplw 1,21,23
 stw 7,368(11)
 stw 7,368(30)
 li 7,48
 beq- 0,ss_w1
2: beq- 1,ss_w2
ss_next:
 addi 28,28,1
1: addi 27,27,1
 add 30,30,25
 cmpw 7,27,26
 add 4,30,17
 bge- 7,ss_end
 addi 12,4,464                  # the entity after the next one
 dcbt 0,4
 dcbt 8,4
 dcbt 9,4
 dcbt 10,4
 lwz 0,356(30)
 dcbt 0,12
 lwz 12,464(30)
 srwi 4,0,16
 rlwinm 0,0,24,24,31
 cmplwi 1,4,0xffff
 rlwinm 4,12,0,16,23
 cmplwi 7,0,255
 andis. 12,12,1
 cmpwi 6,4,0
 beq- 1,1b
 beq- 7,1b
 bne- 0,1b
 beq- 6,1b
 cmpwi 7,28,728
 blt+ 7,ss_loop
ss_end:
 stw 30,0(29)
 stw 27,4(29)
ss_ret:
 mr 3,28
 ld 0,272(1)
 ld 17,128(1)
 ld 18,136(1)
 ld 19,144(1)
 mtlr 0
 ld 20,152(1)
 ld 21,160(1)
 ld 22,168(1)
 ld 23,176(1)
 ld 24,184(1)
 ld 25,192(1)
 ld 26,200(1)
 ld 27,208(1)
 ld 28,216(1)
 ld 29,224(1)
 ld 30,232(1)
 ld 31,240(1)
 addi 1,1,256
 blr
ss_w1: lwz 19,16(31)            # behind the last place comes place 728
 addi 19,19,1456
 b 2b
ss_w2: lwz 21,16(31)
 addi 21,21,1456
 b ss_next
ss_other:                       # another number
 bgt 7,ss_none                  # higher: this entity is new
 addi 21,21,2                   # smaller: that one is gone
 addi 20,20,-1
 cmplw 1,21,23
 bne+ 1,ss_loop
 lwz 21,16(31)
 addi 21,21,1456
 b ss_loop
ss_none:
 lhz 4,372(30)
 li 11,0
 li 9,1
 andi. 4,4,1
 beq 0,ss_call
 li 9,0
 b ss_call
ss_diff: li 9,1                 # it changed
 b 1f
ss_flag: li 9,0                 # not compared or ring full
1: addi 21,21,2
 addi 20,20,-1
 cmplw 1,21,23
 bne+ 1,ss_call
 lwz 21,16(31)
 addi 21,21,1456
ss_call:                        # r9 = make a new one, r11 = old entry
 bl ss_go
 addi 19,19,2
 cmplw 0,19,23
 li 5,16
 li 6,32
 li 7,48
 li 8,128
 li 9,256
 li 10,368
 beq- 0,ss_w3
 b ss_next
ss_w3: lwz 19,16(31)
 addi 19,19,1456
 b ss_next
ss_go: mflr 0
 lis 6,0xde
 stdu 1,-176(1)
 addi 6,6,0x24e0                # descriptor of the callback
 std 0,192(1)
 std 31,168(1)
 std 30,160(1)
 std 29,152(1)
 std 28,144(1)
 std 27,136(1)
 std 26,128(1)
 std 25,120(1)
 mr 28,31
 mr 29,30
 mr 30,6
 mr 26,11
 mr 27,9
 li 31,0
 b a973e54
ss_old: stdu 1,-160(1)
 b a9b5040
