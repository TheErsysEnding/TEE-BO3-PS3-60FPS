# loop4.S: last loop of the figure set-up e48d0 over the 512 objects of the client's own: which are calculated where.
# For every object in use the old loop calls e37a4 (0 main thread, 1 PPE job, 2 perhaps SPE) and e431c (SPE possible) and
# these call three more. Here the tests stand in the loop; the lines of the objects are asked for three objects ahead,
# the parent (often the same for six objects in a row) is looked at once.
# Results as before: list for the main thread (old r1 + 18672), list and jobs for the PPE (+12528), list and jobs for the SPE
#
# place: e5710 603b0000 -> b fig_loop4        no work memory
# registers at e5710: 14 = 4 * client, 15 = client, 16 and 17 = numbers for one SPE or PPE job, 21 + 22 = one bit per object,
# 24 = SPE list, 26 = PPE list; end e58ac: as after the old loop
 .set O,4320                    # own frame on top of the old one
 .set L,176                     # address and number of the objects in use, 512 and 3 more
.macro CONST
 li 12,604
 li 11,951
 li 10,1388
.endm
 .globl fig_loop4
fig_loop4:
 lis 3,0xf3
 lwz 3,0x6608(3)                # switch "SPE may calculate objects", asked once instead of for every object
 bl a621b54
 cmpwi 3,0
 beq- 99f                       # off: old loop
 stdu 1,-O(1)
 std 14,112(1)
 add 4,22,21
 std 15,120(1)
 clrldi 4,4,32
 std 16,128(1)
 lwzx 29,31,14                  # r29 = objects of the client
 std 17,136(1)
 li 6,0
 std 21,144(1)
 addis 5,29,0x19
 std 22,152(1)
 addi 5,5,-0x2000               # number 1024
 std 23,160(1)
 addi 30,1,L                    # r30 = objects in use
 mr 9,30
# --- bits -> addresses
10: ld 7,0(4)
 mr 8,5
 mr 10,6
 cmpdi 7,0
 addi 4,4,8
 beq 13f
11: bge 12f
 stw 8,0(9)
 stw 10,4(9)
 addi 9,9,8
12: sldi 7,7,1
 addi 8,8,1592
 cmpdi 7,0
 addi 10,10,1
 bne 11b
13: addi 6,6,64
 addis 5,5,2
 cmpwi 6,512
 addi 5,5,-0x7200               # 64 objects further on
 blt 10b
 ld 6,136(1)
 slwi 3,16,2
 slwi 4,6,2
 add 19,3,24                    # r19, r20 = here the next SPE or PPE job starts (r24, r26 = next place in the lists)
 add 20,4,26
 cmplw 9,30
 addi 27,1,O+18672              # r27 = next place in the list of the main thread
 mr 17,9                        # r17 = end
 beq- 71f
 lwz 3,-8(9)
 ld 4,O+24848(1)                # state of the client
 lis 5,8
 stw 3,0(9)                     # the last one three times more
 ori 6,5,0xebd0
 stw 3,8(9)
 ori 5,5,0xebb0
 stw 3,16(9)
 lwzx 6,4,6
 lwzx 28,4,5                    # r28 = number of the own figure
 andi. 6,6,6
 bne+ 0f
 lis 28,1                       # not in use (no parent has this number; -1 would be the parent ffff)
0: li 21,-1                      # r21, r23 = the parent looked at last and what was found
 li 14,1584
 li 15,1032
 li 16,868
 li 18,436
 li 25,780
 CONST
 lwz 3,0(30)
 lwz 4,8(30)
 lwz 5,16(30)
 dcbt 11,3
 dcbt 11,4
 dcbt 11,5
 dcbt 12,3
 dcbt 12,4
 dcbt 12,5
 dcbt 14,3
 dcbt 14,4
 dcbt 14,5
# --- three objects ahead: ask for all lines
1: lwz 3,24(30)
 lwz 22,0(30)                   # r22 = object
 lwz 31,4(30)                   # r31 = its number (0..511)
 dcbt 11,3
 lbz 6,951(22)
 dcbt 14,3
 lwz 7,604(22)
 dcbt 12,3
 lwz 4,1584(22)
 dcbt 16,3
 cmpwi 6,6
 dcbt 15,3
 addi 30,30,8
 dcbt 18,3
 dcbt 25,3
 dcbt 10,3
 lhz 9,946(22)
 rlwinm 5,4,12,31,31
 bne 30f                        # other kinds: main thread
 cmpw 1,9,21
 cmpwi 5,0
 beq- 30f                       # +1584 & 100000 must be set (before the parent is read, as in the old function)
 bne 1,40f
# --- e37a4
3: lwz 6,1032(22)
 rlwinm 5,4,0,28,29             # +1584 & 12
 lwz 9,780(22)
 lwz 8,992(22)
 or 5,5,6
 rlwinm 9,9,6,28,31
 or 5,5,23
 lwz 0,1000(22)
 rlwinm 6,7,0,23,23             # +604 & 100
 or 5,5,9
 lwz 3,868(22)
 cmpwi 1,8,0
 or 5,5,6
 clrlwi 4,4,31
 bne 1,34f
4: cmpwi 5,0
 cmpwi 1,4,0
 rlwinm 7,7,0,2,2               # +604 & 20000000
 rlwinm 3,3,0,8,15              # +869
 bne- 35f                       # something found: 0 or 1
 beq 1,36f
# --- e431c
5: lbz 8,436(22)
 or 0,0,7
 lwz 6,592(22)
 or 0,0,3
 addi 8,8,-14
 cmpwi 0,0
 cmplwi 1,8,2
 cmpwi 6,6,1024
 bne- 31f
 ble- 1,31f                     # +436 = 14..16
 blt- 6,33f
# --- into the list for the SPE
32: stw 31,0(24)
 addi 24,24,4
 cmplw 1,30,17
 cmplw 24,19
 bge- 90f
 blt 1,1b
 b 71f
# --- into the list for the main thread
35: bne 1,31f
30: stw 31,0(27)
 addi 27,27,4
 cmplw 30,17
 blt 1b
# --- end: everything as the old loop leaves it
71: lwz 7,O+120(1)
 addi 4,1,O
 lwz 8,O+228(1)
 subf 7,7,26                    # numbers for the next job
 ld 3,O+24872(1)
 subf 8,8,24
 srwi 7,7,2
 srwi 8,8,2
 stw 7,O+124(1)
 subf 28,3,24
 stw 8,O+232(1)
 addi 5,4,12528
 srwi 19,28,2
 subf 5,5,26
 addi 6,4,18672
 srwi 18,5,2
 ld 14,112(1)
 subf 6,6,27
 ld 15,120(1)
 add 25,4,5
 ld 16,128(1)
 srwi 20,6,2
 ld 17,136(1)
 add 27,4,6
 ld 21,144(1)
 lis 29,0xc
 ld 22,152(1)
 li 30,512
 ld 23,160(1)
 ori 29,29,0x7000
 ld 31,O+24816(1)
 addi 1,1,O
 b ae58ac
# --- into the list for the PPE
31: stw 31,0(26)
 addi 26,26,4
 cmplw 1,30,17
 cmplw 26,20
 bge- 91f
 blt 1,1b
 b 71b
# --- list full: start the job
91: lwz 3,O+120(1)
 ld 6,136(1)
 subf 3,3,26
 slwi 6,6,2
 srwi 3,3,2
 add 20,26,6
 stw 3,O+124(1)
 addi 4,1,O+116
 ld 3,O+24824(1)
 li 5,0
 bl a61e378
 stw 26,O+120(1)
92: CONST
 cmplw 30,17
 blt 1b
 b 71b
90: lwz 3,O+228(1)
 ld 6,128(1)
 subf 3,3,24
 slwi 6,6,2
 srwi 3,3,2
 add 19,24,6
 stw 3,O+232(1)
 addi 4,1,O+192
 ld 3,O+24864(1)
 li 5,0
 bl a61e378
 stw 24,O+228(1)
 b 92b
# --- number below 1024: the old function
33: ld 3,120(1)
 mr 4,22
 bl ae431c
 cmpwi 3,0
 CONST
 beq 31b
 b 32b
# --- +992: three pairs must be equal
34: lwz 8,1388(22)
 lwz 9,928(22)
 lhz 6,1400(22)
 slwi 10,8,1
 cmpw 8,9
 lhz 8,940(22)
 lis 9,-0x100
 xor 6,6,8
 cmplw 1,10,9                   # NaN is not equal to itself
 lwz 8,1384(22)
 or 5,5,6
 lwz 9,924(22)
 li 10,1388
 xor 8,8,9
 or 5,5,8
 bne- 37f
 ble+ 1,4b
37: lfs 1,1388(22)
 lfs 2,928(22)
 fcmpu 0,1,2
 beq 4b
 li 5,1
 b 4b
# --- +1584 & 1 not set: +1004 decides
36: lwz 6,1004(22)
 cmpwi 6,0
 beq 5b
 lwz 6,48(6)
 cmpwi 6,1023
 beq 5b
 b 30b
# --- another parent (r4 and r7 stay)
40: addi 6,9,-1022
 mr 21,9
 cmplwi 1,6,1
 extsh 6,9
 li 23,0
 ble 1,3b                       # 1022, 1023 = none
 cmpw 1,6,28
 mulli 6,6,1592
 add 6,6,29
 beq- 1,42f
41: lwz 3,1584(6)
 lwz 8,604(6)
 rlwinm 3,3,2,31,31
 rlwinm 8,8,17,31,31
 and 23,3,8
 b 3b
42: ld 6,O+24848(1)
 addis 6,6,9
 addi 6,6,0x1a38
 b 41b
99: mr 27,1
 b ae5714
