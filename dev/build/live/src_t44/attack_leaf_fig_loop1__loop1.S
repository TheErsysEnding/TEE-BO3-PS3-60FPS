# loop1.S: first loop of the figure set-up e48d0: which of the objects of the picture are calculated where.
# For every entry of the snapshot the old loop calls e2f80 (1 = nothing special, a job can do it) and e431c (1 = the SPE
# can do it) and these call three more. Here the tests stand in the loop, with one branch for the usual object, and the
# lines of the objects are asked for three entries ahead. Unusual objects: the old functions are asked.
# Results as before: list for the main thread (old r1 + 6384), list and jobs for the PPE (+240), list and jobs for the SPE
#
# place: e4c04 3ba00000 -> b fig_loop1        no work memory
# registers at e4c04: 14 = 4 * client, 15 = client, 17 = number of entries (> 0), 22 = SPE list; end e4e18: as after the old loop
 .set O,2624                    # own frame on top of the old one
 .set L,176                     # addresses of the objects, 600 and 3 more
.macro CONST
 li 12,604
 li 11,951
.endm
 .globl fig_loop1
fig_loop1:
 lis 3,0xf3
 lwz 3,0x6608(3)                # switch "SPE may calculate objects", asked once instead of for every object
 bl a621b54
 cmpwi 3,0
 cmplwi 1,17,600
 beq- 99f                       # off: old loop
 bgt- 1,99f
 stdu 1,-O(1)
 std 14,112(1)
 std 15,120(1)
 std 16,128(1)
 std 18,144(1)
 std 23,152(1)
 std 25,160(1)
 ld 9,O+24848(1)                # state of the client
 lis 4,0xf3
 lis 5,8
 addi 4,4,0x73fc
 ori 6,5,0xebd0
 lwzx 29,4,14                   # r29 = objects of the client
 ori 5,5,0xebb0
 lwz 10,36(9)                   # snapshot
 lwzx 6,9,6
 lis 7,9
 lwzx 28,9,5                    # r28 = number of the own figure
 ori 7,7,0x1a38
 andi. 6,6,6
 add 27,9,7                     # r27 = own figure, calculated ahead
 bne+ 0f
 lis 28,-0x8000                 # not in use
0: addi 10,10,11936              # number of the entry
 mtctr 17
 addi 30,1,L                    # r30 = addresses of the objects
 li 12,376*6
 mr 9,30
# --- numbers -> addresses
2: lwz 3,0(10)
 dcbt 12,10
 cmpw 3,28
 mulli 5,3,1592
 addi 10,10,376
 add 5,5,29
 beq- 80f
3: stw 5,0(9)
 addi 9,9,4
 bdnz 2b
 stw 5,0(9)                     # the last one three times more
 stw 5,4(9)
 stw 5,8(9)
 ld 7,120(1)
 lis 23,0x232
 lwz 3,O+24836(1)
 extsb 7,7
 lwz 4,O+24844(1)
 addi 23,23,-0x1798
 mulli 7,7,3074
 lis 28,0x22d
 lis 27,0xef46
 add 23,23,7                    # r23 = handle number of every object (231e868, 1537 per client)
 addi 28,28,-0x1fa0             # r28 = handles (22ce060, 160 bytes each)
 ori 27,27,0xc0f7               # r27 = 1/199: (object - objects) / 8 * this = number
 mr 24,22                       # r24 = next place in the SPE list
 addi 25,1,O+240                # r25 = ... of the PPE
 addi 26,1,O+6384               # r26 = ... of the main thread
 slwi 20,3,2                    # numbers for one job
 slwi 21,4,2
 add 20,20,25                   # r20, r21 = here the next job starts
 add 21,21,24
 lis 19,0x10
 li 14,1588
 sldi 19,19,32
 li 15,1032
 oris 19,19,0x2000              # r19 = bits of +1584 and +1588
 li 16,868
 li 18,436
 CONST
 li 31,0                        # r31 = entry
 lwz 3,0(30)
 lwz 4,4(30)
 lwz 5,8(30)
 dcbt 11,3
 dcbt 11,4
 dcbt 11,5
 dcbt 12,3
 dcbt 12,4
 dcbt 12,5
 dcbt 14,3
 dcbt 14,4
 dcbt 14,5
# --- three entries ahead: ask for all lines
1: lwz 3,12(30)
 lwz 5,4(30)
 lwz 4,8(30)
 dcbt 11,3
 lwz 22,0(30)                   # r22 = object
 dcbt 14,3
 addi 30,30,4
 dcbt 12,3
 lbz 7,951(5)
 dcbt 16,3
 lbz 6,951(4)
 dcbt 15,3
 cmpwi 1,7,22
 dcbt 18,3
 lwz 8,992(5)
 cmpwi 6,22
 beq 1,50f                      # one entry ahead a figure made of parts: the parts
5: cmpwi 6,8,0
 beq 40f                        # two entries ahead: list of the parts
4: lbz 6,951(22)
 bne 6,60f
6: lwz 7,604(22)
 cmpwi 6,6
 ld 3,1584(22)
 bne 20f
# --- the usual kind
 andi. 0,7,0x8100
 lwz 4,868(22)
 andc 3,19,3                    # both bits must be set
 bne- 30f
 lwz 9,1004(22)
 lwz 0,1032(22)
 or 3,3,9
 lhz 6,946(22)
 or 3,3,0
 clrlwi 9,4,16                  # +870
 xori 6,6,1023                  # +946 = 1022 or 1023
 or 3,3,9
 rlwinm 6,6,0,0,30
 lwz 5,1000(22)
 or 3,3,6
 lwz 6,992(22)
 rlwinm 0,7,0,2,2               # +604 & 20000000
 rlwinm 4,4,0,8,15              # +869
 cmpdi 3,0
 lbz 8,436(22)
 or 5,5,0
 cmpwi 1,6,0
 or 5,5,4
 bne- 33f
 bne 1,34f
12: addi 8,8,-14
 cmpwi 5,0
 cmplwi 1,8,2
 bne- 31f
 ble- 1,31f                     # +436 = 14..16
# --- into the list for the SPE
32: stw 31,0(24)
 addi 24,24,4
 addi 31,31,1
 cmplw 24,21
 cmpw 1,31,17
 bge- 90f
 blt 1,1b
 b 71f
# --- into the list for the main thread
30: stw 31,0(26)
 addi 26,26,4
70: addi 31,31,1
 cmpw 31,17
 blt 1b
# --- end: everything as the old loop leaves it
71: ld 3,O+24872(1)
 addi 4,1,O
 lwz 7,O+132(1)
 mr 30,22
 lwz 8,O+180(1)
 subf 28,3,24
 addi 5,4,6384
 mr 22,24
 srwi 21,28,2
 subf 5,5,26
 addi 6,4,240
 subf 7,7,25                    # numbers for the next job
 add 27,4,5
 subf 8,8,24
 srwi 19,5,2
 srwi 7,7,2
 mr 26,25
 srwi 8,8,2
 subf 6,6,25
 stw 7,O+136(1)
 stw 8,O+184(1)
 ld 14,112(1)
 add 24,4,6
 ld 15,120(1)
 srwi 20,6,2
 ld 16,128(1)
 mulli 29,17,376
 mr 31,17
 ld 18,144(1)
 ld 23,152(1)
 ld 25,160(1)
 addi 1,1,O
 b ae4e18
# --- into the list for the PPE
31: stw 31,0(25)
 addi 25,25,4
 addi 31,31,1
 cmplw 25,20
 cmpw 1,31,17
 bge- 91f
 blt 1,1b
 b 71b
# --- list full: start the job
91: lwz 3,O+132(1)
 lwz 6,O+24836(1)
 subf 3,3,25
 slwi 6,6,2
 srwi 3,3,2
 add 20,25,6
 stw 3,O+136(1)
 addi 4,1,O+128
 ld 3,O+24856(1)
 li 5,0
 bl a61e378
 stw 25,O+132(1)
92: CONST
 cmpw 31,17
 blt 1b
 b 71b
90: lwz 3,O+180(1)
 lwz 6,O+24844(1)
 subf 3,3,24
 slwi 6,6,2
 srwi 3,3,2
 add 21,24,6
 stw 3,O+184(1)
 addi 4,1,O+144
 ld 3,O+24864(1)
 li 5,0
 bl a61e378
 stw 24,O+180(1)
 b 92b
# --- not the usual object: the old functions
33: ld 3,120(1)
 mr 4,22
 bl ae2f80
 cmpwi 3,0
 CONST
 beq 30b
 ld 3,120(1)
 mr 4,22
 bl ae431c
 cmpwi 3,0
 CONST
 beq 31b
 b 32b
# --- +992: three pairs must be equal
34: lhz 6,1400(22)
 lhz 3,940(22)
 lwz 0,1388(22)
 lwz 9,928(22)
 xor 6,6,3
 lwz 3,1384(22)
 xor 9,9,0
 lwz 10,924(22)
 or 6,6,9
 xor 3,3,10
 slwi 0,0,1
 lis 9,-0x100
 or 6,6,3
 cmplw 1,0,9                    # NaN is not equal to itself
 cmpwi 6,0
 bgt- 1,33b
 beq 12b
 b 33b
# --- figure made of parts (e2f80 for kind 22): all parts at rest and with an animation tree? then a PPE job
20: cmpwi 1,6,22
 andi. 0,7,0x8000
 bne 1,30b
 bne- 30b
 rldicl 3,3,12,63
 lwz 4,1028(22)
 cmpwi 3,0
 cmpwi 1,4,0
 beq- 30b
 lwz 6,672(22)
 beq- 1,30b
 lbz 3,1(4)
 slwi 6,6,2
 mr 7,22
 cmpwi 3,0
 extsw 6,6
 bne- 30b                       # list is new: the kind is not looked at, as in the old function
 addis 5,6,0xf9
 li 10,0
 lwz 6,-0x541c(5)               # f8abe4 = table of the kinds
 lwz 6,4(6)
 lwz 6,52(6)                    # number of parts
 cmpwi 6,0
 mtctr 6
 ble- 31b
21: lbz 3,676(7)
 lbz 5,677(7)
 lhz 8,44(4)
 rlwinm 3,3,31,30,30
 lhz 9,48(4)
 addi 5,5,1
 srwi 5,5,8
 addi 6,3,2
 add 5,5,3
 slwi 6,6,7                     # animation 1 or 2 (flag 4), "new" = 0
 addi 5,5,1
 xor 9,9,6
 clrlwi 5,5,30
 or 10,10,9
 rlwimi 5,5,8,16,23             # state wanted = state now
 lwz 6,8(4)
 xor 8,8,5
 addi 4,4,48
 lwz 6,592(6)
 or 10,10,8
 addi 7,7,2
 slwi 6,6,1
 lhzx 6,23,6
 extsh 6,6
 cmpwi 6,0
 mulli 6,6,160
 beq- 22f
 lwzx 6,28,6
 cmpwi 6,0
 beq- 30b
22: bdnz 21b
 cmpwi 10,0
 bne- 30b
 b 31b
# --- two entries ahead is a figure made of parts: its list
40: li 10,672
 lwz 6,1028(4)
 dcbt 10,4
 addi 9,6,128
 dcbt 0,6
 addi 10,6,256
 dcbt 0,9
 dcbt 0,10
 b 4b
# --- one entry ahead is a figure made of parts: number and handle of every part (r4, r5, r8 and cr0 stay)
# the kind may only be used under the conditions of the old function: a figure without a list can have any number there (no entry in the table = address 0)
50: lwz 7,604(5)
 lwz 9,1584(5)
 lwz 6,1028(5)
 rlwinm 7,7,17,31,31            # +604 & 8000 must not be set
 rlwinm 9,9,12,31,31            # +1584 & 100000 must be set
 cmpwi 1,6,0
 xori 9,9,1
 lwz 3,672(5)
 or 7,7,9
 cmpwi 6,7,0
 beq- 1,5b
 slwi 3,3,2
 bne- 6,5b
 lbz 7,1(6)
 extsw 3,3
 cmpwi 1,7,0
 bne- 1,5b                      # list is new
 addis 7,3,0xf9
 li 10,592
 lwz 3,-0x541c(7)
 lwz 3,4(3)
 lwz 3,52(3)
 addi 7,3,-1
 mtctr 3
 cmplwi 1,7,7
 bgt- 1,5b
51: lwz 7,8(6)
 addi 6,6,48
 dcbt 10,7
 subf 7,29,7
 srwi 7,7,3
 mullw 7,7,27
 clrlwi 7,7,21
 slwi 7,7,1
 lhzx 7,23,7
 mulli 7,7,160
 dcbt 28,7
 bdnz 51b
 b 5b
# --- one entry ahead has +992
60: li 3,1388
 dcbt 3,5
 b 6b
80: mr 5,27
 b 3b
99: li 29,0
 b ae4c08
