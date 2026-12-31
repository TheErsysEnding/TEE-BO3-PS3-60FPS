# Is a ball (985658) or a box (985580) outside of one of the planes? About 3800 tests per picture. The original takes one plane after the other and waits for every single
# result; here four planes are calculated together (most objects drop out within the first four). Same order of calculation, same answer.
# r3 centre, f1 radius, r5 planes (x y z d + 4 bytes), r6 their number -> r3 = 1 outside
 .text
 .align 4
 .globl cull_ball
cull_ball: cmpwi 6,4
 lis 7,0x98
 lfs 2,0(3)
 addi 8,3,AHEAD
 lfs 3,4(3)
 lfs 4,8(3)
 lfs 5,0x5650(7)               # 0
 dcbt 0,8                      # one of the next objects
 blt 3f
1: lfs 6,4(5)
 lfs 7,24(5)
 fmuls 6,6,3
 lfs 8,44(5)
 fmuls 7,7,3
 lfs 9,64(5)
 fmuls 8,8,3
 lfs 10,0(5)
 fmuls 9,9,3
 lfs 11,20(5)
 lfs 12,40(5)
 lfs 13,60(5)
 fmadds 6,10,2,6
 fmadds 7,11,2,7
 lfs 10,8(5)
 fmadds 8,12,2,8
 lfs 11,28(5)
 fmadds 9,13,2,9
 lfs 12,48(5)
 lfs 13,68(5)
 fmadds 6,10,4,6
 fmadds 7,11,4,7
 lfs 10,12(5)
 fmadds 8,12,4,8
 lfs 11,32(5)
 fmadds 9,13,4,9
 lfs 12,52(5)
 lfs 13,72(5)
 fadds 6,6,10
 fadds 7,7,11
 fadds 8,8,12
 fadds 9,9,13
 addic 6,6,-4
 fadds 6,6,1
 fadds 7,7,1
 fadds 8,8,1
 fadds 9,9,1
 fcmpu 0,6,5
 fcmpu 1,7,5
 fcmpu 5,8,5
 fcmpu 6,9,5
 crand 1,1,5
 crand 21,21,25
 cmpwi 7,6,0
 crand 1,1,21
 addi 5,5,80
 bf 1,4f                       # not all four in front
 ble 7,2f
 cmpwi 6,4
 bge 1b
 mulli 7,6,20                  # the rest: the last four planes once more
 addi 5,5,-80
 li 6,4
 add 5,5,7
 b 1b
2: li 3,0
 blr
4: li 3,1
 blr
3: li 7,0                      # fewer than four planes: the original
 b a98565c
 .align 4
 .globl cull_box
# r3 smallest, r4 largest corner, r5 planes, r6 their number
cull_box: cmpwi 6,4
 li 7,11
 addi 8,3,AHEAD
 blt 3f
 lvx 0,0,3
 lvx 1,7,3
 lvsl 2,0,3
 lvx 3,0,4
 lvx 4,7,4
 lvsl 5,0,4
 dcbt 0,8
 li 8,16
 li 9,32
 vperm 0,0,1,2
 li 10,48
 vperm 3,3,4,5
 li 11,64
 vspltisw 19,0
 li 12,79
 vspltw 6,0,0
 vspltw 7,0,1
 vspltw 8,0,2
 vspltw 9,3,0
 vspltw 10,3,1
 vspltw 11,3,2
1: lvx 0,0,5
 lvx 1,8,5
 lvx 2,9,5
 lvx 3,10,5
 lvx 4,11,5
 lvx 5,12,5
 lvsl 12,0,5
 addi 5,5,80
 addic 6,6,-4
 vperm 0,0,1,12
 vperm 1,1,2,12
 vperm 2,2,3,12
 vperm 3,3,4,12
 vperm 4,4,5,12
 cmpwi 7,6,0
 vsldoi 1,1,2,4
 vsldoi 2,2,3,8
 vsldoi 3,3,4,12
 vmrghw 12,0,2
 vmrghw 13,1,3
 vmrglw 14,0,2
 vmrglw 15,1,3
 vmrghw 0,12,13                # x of the four planes
 vmrglw 1,12,13
 vmrghw 2,14,15
 vmrglw 3,14,15                # d
 vcmpgefp 12,0,19
 vcmpgefp 13,1,19
 vcmpgefp 14,2,19
 vsel 12,6,9,12                # the corner that lies furthest in front
 vsel 13,7,10,13
 vsel 14,8,11,14
 vmaddfp 3,0,12,3
 vmaddfp 3,1,13,3
 vmaddfp 3,2,14,3
 vcmpgtfp. 3,3,19
 bf 24,4b
 ble 7,2b
 cmpwi 6,4
 bge 1b
 mulli 7,6,20
 addi 5,5,-80
 li 6,4
 add 5,5,7
 b 1b
3: stdu 1,-64(1)
 b a985584
