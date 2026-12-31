/* ce_bsp = 3e6d18(point): number of the cell a point lies in (walk through a tree of planes, 66 to 88 levels, about 18 times per picture on the main thread, most of the points close together).
 * Every walk also works out a box around the point in which every other point takes exactly the same way: for every plane that was passed the way towards the plane is limited to
 * (|d|*15/16 - 3/4) / (|nx|+|ny|+|nz|).  Next time a point in one of the boxes has its answer at once.  Boxes hold for one picture and one tree only.
 * Memory BSPW: two times 256 bytes, each belongs to one thread (the first two that ask, word 0 = its r13): 0 thread, 4 picture, 8 world, 12 nodes, 16 planes, 20 cells, 24 number
 * of boxes, 28 next box; 32: seven boxes, smallest corner, answer, largest corner, -. */
 .text
 .align 5
 .globl ce_bsp
ce_bsp:
 lis 4,0x198714c@ha
 li 5,11
 lwz 4,0x198714c@l(4)                  # world
 lis 6,0x1ca9b48@ha
 lvx 0,0,3
 lvx 1,5,3
 lis 11,BSPW@ha
 lvsl 2,0,3
 addi 11,11,BSPW@l
 lwz 6,0x1ca9b48@l(6)                  # picture
 vperm 0,0,1,2
 lwz 9,380(4)                          # nodes
 vspltisw 1,-1
 lwz 8,372(4)                          # cells
 vspltisw 2,0
 lwz 7,376(4)                          # planes
 vcfsx 3,1,0
 li 12,2
 vsldoi 4,2,1,4                        # last part only
1: lwz 0,0(11)
 cmplw 0,13
 cmpwi 1,0,0
 beq 2f
 bne 1,0f
 lwarx 0,0,11                          # free: take it
 cmpwi 0,0
 bne 0f
 stwcx. 13,0,11
 beq 2f
0: addi 12,12,-1
 addi 11,11,256
 cmpwi 12,0
 bne 1b
 li 11,0                               # no room for this thread: only the walk
 b .Lwalk
2: lwz 0,4(11)
 lwz 5,8(11)
 lwz 10,12(11)
 xor 0,0,6
 lwz 12,16(11)
 xor 5,5,4
 or 0,0,5
 lwz 5,20(11)
 xor 10,10,9
 xor 12,12,7
 or 0,0,10
 xor 5,5,8
 or 0,0,12
 lwz 12,24(11)
 or 0,0,5
 cmpwi 0,0
 vsel 0,0,3,4                          # x y z -1
 bne .Lnew
 cmpwi 12,0
 addi 10,11,32
 mtctr 12
 li 5,16
 beq .Lwalk
3: lvx 5,0,10
 lvx 6,5,10
 vcmpgtfp 5,0,5
 vcmpgtfp 6,6,0
 addi 10,10,32
 vand 5,5,6
 vor 5,5,4
 vcmpequw. 5,5,1
 blt 6,4f
 bdnz 3b
 b .Lwalk
4: lwz 3,-20(10)
 extsw 3,3
 blr
.Lnew: li 0,0                          # another picture: all boxes away
 stw 6,4(11)
 stw 4,8(11)
 stw 9,12(11)
 stw 7,16(11)
 stw 8,20(11)
 stw 0,24(11)
 stw 0,28(11)
.Lwalk:
 lis 5,0x3e6d14@ha
 vslw 5,1,1                            # signs
 lfs 0,0(3)
 vsel 0,0,3,4
 lfs 1,4(3)
 vspltisw 8,15
 lfs 2,8(3)
 vandc 6,1,5
 lfs 3,0x3e6d14@l(5)
 vspltisw 9,-3
 addi 8,8,1
 vcfsx 8,8,4                           # 15/16
 li 12,15
 vspltisw 10,8
 vspltisw 11,14
 vsldoi 7,6,2,4                        # x y z without sign
 vcfsx 9,9,2                           # -3/4
 vslw 10,10,11
 vcfsx 11,10,0                         # largest corner: 131072
 vxor 10,11,5                          # smallest corner
 vor 12,11,11                          # smallest distance
5: lhz 10,0(9)
 subf 6,8,10
 cmpwi 6,0
 slwi 5,6,4
 slwi 6,6,2
 add 5,5,7
 blt- 7f
 add 6,5,6
 lhz 5,2(9)
 lfs 4,4(6)
 lvx 13,0,6
 lfs 5,0(6)
 lvx 14,12,6
 fmuls 4,1,4
 lvsl 15,0,6
 lfs 6,8(6)
 slwi 5,5,1
 lfs 7,12(6)
 vperm 13,13,14,15                     # plane
 fmadds 4,0,5,4
 vmaddfp 14,13,0,2
 vand 15,13,7
 vsldoi 16,15,15,8
 fmadds 4,2,6,4
 vaddfp 15,15,16
 vsldoi 17,14,14,8
 vaddfp 14,14,17
 fsubs 4,4,7
 vsldoi 16,15,15,4
 vaddfp 15,15,16                       # |nx|+|ny|+|nz|
 vsldoi 17,14,14,4
 vaddfp 14,14,17                       # distance d
 vrefp 15,15
 fcmpu 0,4,3
 vand 16,14,6
 li 4,4
 vmaddfp 18,13,14,2
 vmaddfp 17,16,8,9
 vminfp 12,12,16
 vcmpgtfp 16,18,2                      # plane lies below the point in this direction
 vmaddfp 17,17,15,2                    # so far towards the plane
 vcmpgtfp 18,2,18
 bgt 6f
 mr 4,5
6: add 9,9,4
 vsubfp 19,0,17
 vaddfp 17,0,17
 vsel 19,10,19,16
 vsel 17,11,17,18
 vmaxfp 10,10,19
 vminfp 11,11,17
 b 5b
7: cmpwi 11,0
 addi 3,10,-1
 beqlr
 vspltisw 13,1
 vcmpgtfp 14,0,10
 vcmpgtfp 15,11,0
 vcfsx 13,13,0
 vand 14,14,15
 vcmpgtfp 13,12,13                     # every plane more than 1 away, the point itself in the box
 vor 14,14,4
 lwz 5,28(11)
 vand 13,13,14
 vcmpequw. 13,13,1
 slwi 6,5,5
 lwz 7,24(11)
 add 6,6,11
 addi 5,5,1
 bgelr 6
 addi 8,6,32
 li 10,16
 cmpw 5,7
 stvx 10,0,8
 stvx 11,10,8
 stw 3,12(8)
 ble 8f
 stw 5,24(11)
8: cmpwi 5,7
 bne 9f
 li 5,0
9: stw 5,28(11)
 blr
