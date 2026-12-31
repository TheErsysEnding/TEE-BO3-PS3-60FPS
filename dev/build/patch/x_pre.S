# Look-ahead for the loops over the objects of the picture.
# Every picture the game walks a dozen times through the list of its objects (up to some 460 entries of
# 376 bytes in the snapshot) and picks up a few words of each client entity (1592 bytes). List and entities
# together are twice as large as the L2 cache, so nearly every load waits for the memory, one after the other.
# Each hook replaces the first instruction of a loop with a jump to a stub which asks for the entry some
# steps ahead and for the lines of the entity a few steps ahead, then does the replaced instruction.
# Only dcbt and registers which the loop overwrites before it reads them (checked with live.py).
#
# hook     loop
.ifndef K1
.set K1,6                       # tight loops: entity so many entries ahead
.set K2,3                       # loops with more work per entity
.set KE,5                       # the list entry this much further ahead
.endif
.set NUMB,11936                 # entry i of the snapshot's list: 11936 + 376*i, first word = number
.macro ENT t,b,e,k              # t = client entity of entry i+k, e = snapshot + 376*i; asks for entry i+k+KE
 li \t,NUMB+376*(\k+KE)
 dcbt \e,\t
 lis \b,0xf3
 lwz \t,NUMB+376*(\k)(\e)
 lwz \b,0x73fc(\b)              # entities of the first player on this console
 clrlwi \t,\t,21
 mulli \t,\t,1592
 add \t,\t,\b
.endm
.macro TOUCH t,b,off
 li \b,\off
 dcbt \t,\b
.endm

 .text
 .align 4
# 16b90c lwz r3,36(r24): animation of the figures. Entry number -> table 231e868 -> figure (160 bytes, 22ce060) -> its tree -> first record (64 bytes, 27b38f0)
.macro FIG k                    # r12 = figure of entry i+k (number 0 stands for none), r11 = snapshot + 376*i
 lwz 12,NUMB+376*\k(11)
 lis 4,0x232
 clrlwi 12,12,21
 addi 4,4,-0x1798
 add 12,12,12
 lhzx 12,4,12
 lis 4,0x22d
 addi 4,4,-0x1fa0
 mulli 12,12,160
 add 12,12,4
.endm
l_16b: lwz 3,36(24)
 add 11,3,23
 li 12,NUMB+376*12
 dcbt 11,12
 FIG 7
 li 4,124
 dcbt 0,12
 dcbt 12,4
 FIG 4
 lwz 12,0(12)
 dcbt 0,12
 FIG 2
 lwz 12,0(12)
 cmpwi 12,0
 lis 4,0x27b
 beq 1f
 lhz 12,4(12)
 addi 4,4,0x38f0
 rldicr 12,12,6,57
 dcbt 4,12
1: b a16b910
# 16ba6c dcbt r0,r3 (r3 = entity + 951): the entity three further on
l_16c: dcbt 0,3
 addi 3,3,3*1592+592-951
 dcbt 0,3
 b a16ba70
# 37754 addc r4,r3,r29: 592..600, 951, 1584
l_377: add 12,3,29
 ENT 11,10,12,K1
 TOUCH 11,10,592
 TOUCH 11,10,951
 TOUCH 11,10,1584
 addc 4,3,29
 b a37758
# 10c544 li r3,0: 951
l_10c: ENT 3,4,29,K1
 TOUCH 3,4,951
 li 3,0
 b a10c548
# 14e524 addc r3,r24,r28: 740, 568
l_14e: add 5,24,28
 ENT 3,4,5,K1
 TOUCH 3,4,740
 TOUCH 3,4,568
 addc 3,24,28
 b a14e528
# 116d24 li r27,0: 951 (r25-r27 are overwritten in the loop, no call in here)
l_116: ENT 27,26,30,K1
 TOUCH 27,26,951
 li 27,0
 b a116d28
# ce878 lis r3,243: 951
l_ce8: add 5,4,27
 ENT 3,6,5,K1
 TOUCH 3,6,951
 lis 3,243
 b ace87c
# d86a4 lis r3,243: 951, 1500, 1588
l_d86: ENT 3,4,18,K1
 TOUCH 3,4,951
 TOUCH 3,4,1500
 TOUCH 3,4,1588
 lis 3,243
 b ad86a8
# d70ac lis r3,243: 951, 1584
l_d70: ENT 3,4,28,K1
 TOUCH 3,4,951
 TOUCH 3,4,1584
 lis 3,243
 b ad70b0
# 14ffec addic r26,r15,11936: 428, 592, 951
l_14f: ENT 3,4,15,K2
 TOUCH 3,4,436
 TOUCH 3,4,592
 TOUCH 3,4,951
 addic 26,15,11936
 b a14fff0
# 152bf8 lis r3,243: 740, 568
l_152: ENT 3,4,30,K2
 TOUCH 3,4,740
 TOUCH 3,4,568
 lis 3,243
 b a152bfc
# e4c28 lis r3,243: what e2f80 and e37a4 ask for
l_e4c: ld 3,24848(1)
 lwz 3,36(3)
 add 4,3,29
 ENT 3,5,4,K2
 TOUCH 3,5,436
 TOUCH 3,5,604
 TOUCH 3,5,780
 TOUCH 3,5,951
 TOUCH 3,5,1020
 TOUCH 3,5,1400
 TOUCH 3,5,1584
 lis 3,243
 b ae4c2c
# e5b18 lis r4,243: 951, 1584, 592
l_e5b: add 5,3,30
 ENT 4,6,5,K1
 TOUCH 4,6,951
 TOUCH 4,6,1584
 TOUCH 4,6,592
 lis 4,243
 b ae5b1c
# e576c dcbt r0,r3 (r3 = entity four further on + 1584): the other lines which 726150 and e37a4 ask for
l_e57: dcbt 0,3
 TOUCH 3,4,436-1584
 TOUCH 3,4,604-1584
 TOUCH 3,4,780-1584
 TOUCH 3,4,1020-1584
 TOUCH 3,4,1400-1584
 b ae5770
# 1c8b74 lhz r3,0(r3): new snapshot, 376 bytes per object from the ring (r5) to the list (r7)
l_1c8: lhz 8,6(3)
 addi 12,7,3*376
 mulli 8,8,376
 dcbt 0,12
 add 8,8,5
 li 27,128
 dcbt 0,8
 dcbt 12,27
 dcbt 8,27
 li 27,256
 dcbt 12,27
 dcbt 8,27
 li 27,372
 dcbt 8,27
 lhz 3,0(3)
 b a1c8b78
# 15364c addc r5,r4,r7: state of the entities, +600 to +428 (172 bytes)
l_153: add 12,4,7
 ENT 11,10,12,K2
 TOUCH 11,10,428
 TOUCH 11,10,556
 TOUCH 11,10,600
 TOUCH 11,10,728
 addc 5,4,7
 b a153650
