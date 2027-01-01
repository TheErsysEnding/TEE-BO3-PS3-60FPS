# Checked version of build/wf1/scene/post.S (attack_scene_a). Changes: 1. after an object that went the original way (scripts may have run) the next two objects are looked up again; 2. same stack frame as
# the original (176 bytes, r24..r31), so the functions below run at the same stack addresses; 3. andi. instead of rlwinm. (microcode). The questions (TEST) are unchanged.
# What is left to do on the PPE for every object after the SPE job of its group (e44ac: 8e240 for objects of the server, e2e50 for the client's own; 8e240 also for every figure, e2e50 also for
# objects without a job): start effects and sounds that wait in the object. For 97 of 100 objects nothing waits, but finding out takes 12 calls and 6 to 8 lines from far memory, one after
# the other. TEST asks all questions of the original at once (they only read), the lines are fetched together, two objects ahead. When anything is to do the original function runs.
# places: e44ac "stdu r1,-176(r1)" -> "b post_job"; 8e240 "stdu r1,-144(r1)" -> "b post_srv"; e2e50 "stdu r1,-128(r1)" -> "b post_own"      (main thread and helper, no global data)
# switch word POSTW: 0 = original way
# object (1592 bytes): +436 kind of movement, +912 and +1524, +1536, +1548, +1560 waiting effects, +951 kind, +1140 + 16 * 0..9 names, +1584 bit 20 known to the scripts
 .text
 .macro FETCH o, m            # lines of object \o, \m = distance of the byte "kind of movement"
 add 0,\o,\m
 dcbt 0,0
 addi 0,\o,912
 dcbt 0,0
 addi 0,\o,1140
 dcbt 0,0
 addi 0,\o,1212
 dcbt 0,0
 addi 0,\o,1285
 dcbt 0,0
 addi 0,\o,1524
 dcbt 0,0
 addi 0,\o,1587
 dcbt 0,0
 addi 0,\o,951
 dcbt 0,0
 .endm
 .macro TEST o, m, busy       # goes to \busy when the original would do something for object \o; uses r0, r5..r10, r12
 lwz 5,912(\o)
 lwz 6,1524(\o)
 lwz 7,1536(\o)
 lwz 8,1548(\o)
 lwz 9,1560(\o)
 or 5,5,6
 or 7,7,8
 or 5,5,9
 lis 12,0x1947874@ha
 or 5,5,7
 lhz 12,0x1947874@l(12)       # name the records are searched for
 lbzx 0,\o,\m
 cmpwi 5,0
 bne- \busy                   # an effect waits
 lbz 10,951(\o)
 addic 0,0,-14
 lhz 5,1140(\o)
 cmplwi 0,2
 lhz 6,1156(\o)
 cmpwi 1,10,1
 lhz 7,1172(\o)
 ble- \busy                   # movement 14..16
 lhz 8,1188(\o)
 beq- 1,\busy                 # player
 lhz 9,1204(\o)
 xor 5,5,12
 xor 6,6,12
 xor 7,7,12
 xor 8,8,12
 xor 9,9,12
 addi 5,5,-1                  # negative when the names are equal
 addi 6,6,-1
 addi 7,7,-1
 addi 8,8,-1
 addi 10,9,-1
 or 5,5,6
 or 7,7,8
 lhz 6,1220(\o)
 or 10,10,5
 lhz 8,1236(\o)
 or 10,10,7
 lhz 9,1252(\o)
 lhz 5,1268(\o)
 lhz 7,1284(\o)
 xor 6,6,12
 xor 8,8,12
 xor 9,9,12
 xor 5,5,12
 xor 7,7,12
 addi 6,6,-1
 addi 8,8,-1
 addi 9,9,-1
 addi 5,5,-1
 addi 7,7,-1
 or 6,6,8
 or 9,9,5
 or 6,6,7
 or 10,10,9
 lis 5,0xf84204@ha
 or 10,10,6
 lwz 5,0xf84204@l(5)          # setting: report new objects to the scripts
 cmpwi 10,0
 lwz 6,1584(\o)
 blt- \busy                   # one of the records
 cmpwi 1,5,0
 andis. 6,6,0x10
 beq- 1,77f
 bne+ 77f                     # is known already
 lbz 6,6(5)
 lbz 7,8(5)
 cmpwi 6,1                    # kind of setting: yes or no
 cmpwi 1,7,0
 bne- \busy
 bne- 1,\busy
77:
 .endm
 .macro OBJ i                 # r5 = object of entry \i of the list; uses r6, r7, cr0
 slwi 5,\i,2
 lwzx 5,28,5
 cmpwi 24,436
 bne 1f
 mulli 5,5,376                # entry of the server's picture: number of the object
 lis 6,8
 lwzx 5,31,5
 ori 7,6,0xebd0
 lwzx 7,25,7
 ori 6,6,0xebb0
 lwzx 6,25,6
 andi. 7,7,6                 # (rlwinm. would run from the microcode memory and stop both threads)
 beq- 2f
 cmpw 6,5
 bne+ 2f
 addis 5,25,9                 # own player: predicted object
 addi 5,5,0x1a38
 b 3f
1: addi 5,5,1024
2: mulli 5,5,1592
 add 5,5,26
3:
 .endm
 .macro ENTRY i               # line of the server's picture that OBJ is going to need
 slwi 5,\i,2
 lwzx 5,28,5
 mulli 5,5,376
 dcbt 31,5
 .endm

 .globl post_srv
post_srv: li 11,436
 b 1f
 .globl post_own
post_own: li 11,951           # the client's own objects are not asked for their movement: the kind of object stands in for it (14..16 only means the original way)
1: lis 12,POSTW@ha
 lwz 12,POSTW@l(12)
 cmpwi 12,0
 beq- 9f
 FETCH 4, 11
 TEST 4, 11, 9f
 blr
9: cmpwi 11,436
 bne o_own
o_srv: stdu 1,-144(1)
 b a8e244
o_own: stdu 1,-128(1)
 b ae2e54
o_post: stdu 1,-176(1)
 b ae44b0

 .globl post_job
post_job: lis 12,POSTW@ha     # r4: +0 kind (0 = own objects), +1 client, +4 list, +8 number.  Same stack frame as the original (176 bytes, r24..r31), so everything below it runs at the same stack addresses
 lwz 12,POSTW@l(12)
 cmpwi 12,0
 beq- o_post
 mflr 0
 stdu 1,-176(1)
 std 0,192(1)
 std 24,112(1)
 std 25,120(1)
 std 26,128(1)
 std 27,136(1)
 std 28,144(1)
 std 29,152(1)
 std 30,160(1)
 std 31,168(1)
 lbz 5,0(4)
 lbz 27,1(4)
 lwz 28,4(4)
 lwz 29,8(4)
 extsb 27,27                  # client
 lis 7,0xf373fc@ha
 sldi 6,27,2
 lwz 25,0xf373f4@l(7)         # cg
 addi 7,7,0xf373fc@l
 li 24,951
 lwzx 26,7,6                  # objects
 cmpwi 5,0
 beq 11f
 li 24,436
 lwz 31,36(25)
 addi 31,31,11936             # entries of the server's picture
 li 30,0
10: cmpw 30,29
 bge 11f
 ENTRY 30
 addi 30,30,1
 cmpwi 30,6
 blt 10b
11: li 30,0
 cmpwi 29,0
 ble 20f
 OBJ 30
 mr 4,5                       # r4 = this object, r3 = the next one, r11 = the one after it
 FETCH 4, 24
 cmpwi 29,1
 ble 13f
 li 8,1
 OBJ 8
 mr 3,5
 FETCH 3, 24
13: addi 8,30,2
 cmpw 8,29
 bge 15f
 OBJ 8
 mr 11,5
 FETCH 11, 24
 addi 8,30,6
 cmpw 8,29
 cmpwi 1,24,436
 bge 15f
 bne 1,15f
 ENTRY 8
15: TEST 4, 24, 17f
16: addi 30,30,1
 mr 4,3
 mr 3,11
 cmpw 30,29
 blt 13b
20: li 3,0
 ld 0,192(1)
 ld 24,112(1)
 ld 25,120(1)
 ld 26,128(1)
 ld 27,136(1)
 mtlr 0
 ld 28,144(1)
 ld 29,152(1)
 ld 30,160(1)
 ld 31,168(1)
 addi 1,1,176
 blr
17: mr 3,27                   # r4 = object
 cmpwi 24,436
 bne 18f
 bl o_srv
 b 19f
18: bl o_own
19: addi 30,30,1              # scripts may have run: the next two objects are looked up again, like the original does it for every object at its turn
 cmpw 30,29
 bge 20b
 OBJ 30
 mr 4,5
 addi 8,30,1
 cmpw 8,29
 bge 13b
 OBJ 8
 mr 3,5
 b 13b
