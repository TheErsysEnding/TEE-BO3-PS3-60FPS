# fx.S: four short loops which walk over long lists and wait for one cache line per entry: the same loops with the lines asked for some entries ahead.
# places: 27955c 57230d7c -> b fig_fx1      effects: which have to be updated in this view (list = ring of 1024 numbers at +48, first at +24, end at +28; effect = [2280] + 32 * number)
#         279764 54a30d7c -> b fig_fx2      effects: sum of the sizes, a job for every 256
#         27fb90 7c7de814 -> b fig_fx3      models of the map, entries of 140 bytes: which are visible
#         27fc8c 7ba32ea4 -> b fig_fx4      the same for the other kind, entries of 92 bytes
# no work memory
 .globl fig_fx1
fig_fx1:                        # r7 = list, r25 = place in the list, r26 = bit of the view, r27, r28 = for the call, r29 = effect system
 lwz 12,2280(29)
 li 11,166
 li 10,267
1: addi 9,25,8
 rlwinm 8,25,1,21,30
 rlwinm 9,9,1,21,30
 addi 8,8,48
 addi 9,9,48
 lhzx 3,7,8
 lhzx 9,7,9
 slwi 3,3,5
 slwi 9,9,5
 add 4,12,3
 add 9,12,9
 lbz 3,267(4)
 dcbt 10,9
 lhz 8,166(4)
 dcbt 11,9
 and 3,3,26
 cmplwi 1,8,0xffff
 cmpwi 3,0
 bne 2f                         # already done
 beq 1,2f                       # nothing hangs on this effect: the called function would return at once
 lwz 7,2332(29)
 mr 5,4
 mr 3,29
 li 6,1
 mr 8,28
 mr 9,27
 extsw 7,7
 bl a27937c
 lwz 7,2504(29)
 lwz 12,2280(29)
 li 11,166
 li 10,267
2: lwz 3,28(7)
 addi 25,25,1
 cmpw 25,3
 bne 1b
 mr 6,7
 b a2795c8

 .globl fig_fx2
fig_fx2:                        # r4 = first of this job, r5 = place in the list, r27 = end, r28 = sum, r30 = effect system
 lwz 12,2504(30)
 li 10,212
 lwz 11,2280(30)
1: addi 8,5,8
 rlwinm 3,5,1,21,30
 rlwinm 8,8,1,21,30
 addi 3,3,48
 addi 8,8,48
 lhzx 3,12,3
 lhzx 8,12,8
 slwi 3,3,5
 slwi 8,8,5
 add 3,11,3
 add 8,11,8
 lwz 6,212(3)
 dcbt 10,8
 lwz 3,220(3)
 add 28,28,6
 add 28,28,3
 cmpwi 28,256
 bgt- 2f
 addi 5,5,1
 cmpw 5,27
 bne 1b
 mr 21,5
 b a2797fc
2: addi 21,5,1
 b a2797a4

 .globl fig_fx3
fig_fx3:                        # r18 = list, r19: number of nodes at +4, r17 = visible flags, r29 = i
 mulli 22,29,140
 lis 12,445
 add 22,22,18
 lwz 4,4(19)
 clrldi 22,22,32
 li 11,130+140*6
1: lhz 21,130(22)
 dcbt 11,22
 cmplw 21,4
 bge 2f
 lbzx 3,17,29
 andi. 3,3,1
 bne 3f
2: lwz 3,-1516(12)
 addi 29,29,1
 addi 22,22,140
 cmpw 29,3
 bne 1b
 addi 22,22,-140               # as the old loop leaves it
 b a27fc68
3: b a27fbcc

 .globl fig_fx4
fig_fx4:                        # r20 = list, r19: number of nodes at +4, r18 = visible flags, r29 = i
 mulli 28,29,92
 lis 12,447
 add 28,28,20
 lwz 4,4(19)
 clrldi 28,28,32
 li 11,82+92*10
1: lhz 22,82(28)
 dcbt 11,28
 cmplw 22,4
 bge 2f
 lbzx 3,18,29
 andi. 3,3,1
 bne 3f
2: lwz 3,17948(12)
 addi 29,29,1
 addi 28,28,92
 cmpw 29,3
 bne 1b
 addi 28,28,-92
 b a27fd88
3: b a27fcc4
