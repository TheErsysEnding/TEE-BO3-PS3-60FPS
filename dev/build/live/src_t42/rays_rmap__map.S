# map. Copy of r2_rays/parts/map.S (md5 4219385b) with one check more at the entry (start and end finite), by attack_r2_main.
# The way of a ray through the map: 59a8a8 (tree of planes) with 59a510 (leaf), 59a328 + 5a1e04 (box of a leaf), 599f18 (tree of boxes inside a leaf) and the box tests at the beginning of 5999c8 (brush) and 595574
# (ground, fixed objects) in ONE function with a stack of its own. The same floating point operations with the same rounding in the same order wherever a result is kept (points, fractions), so the same leaves, brushes and
# ground pieces are reached in the same order; whatever a ray really touches is worked on by the original functions 5999c8 and 595974. Nothing else writes the answer.
# New: no value goes through memory on the way (the numbers of an axis are taken out of the vectors), one compare says "above / below / through", the planes of the next nodes and all brushes of a list are asked for
# early, two brushes are tested together. No work memory. Body with a size <= -1/8 (does not exist): original function. Made by map/map.py out of map/map.txt.
 .text
 .globl _start
_start:
 .globl t_tree
 .set TV,112                    # distances of both ends from the plane: a, e, a, e
 .set OT,128                    # 4 x reserve of the plane (1/8 + size of the body), by type of the plane
 .set BT,192                    # 4 x (number just below the reserve, twice; - reserve, twice)
 .set FV,256
 .set NA,272
 .set NE,288
 .set RV,304
 .set SG,320                    # r14 to r31
 .set SV,464                    # v20 to v23
 .set ST,528                    # stack: 48 bytes each: begin, end, node
 .ifndef NST
 .set NST,40
 .endif
 .set FR,ST+48*(NST+1)          # one more than are used, see tfull
 .macro math                    # f1, f2 = distances of begin and end, f4 = reserve -> v2 = end of the first part, v3 = begin of the second part, cr7 lt: the way goes down
 lfs 5,96(24)                   # 1.0
 lfs 7,104(24)                  # 2^-21
 lfs 6,100(24)                  # 0.0
 fsubs 3,2,1
 fneg 9,1
 fabs 8,3
 fcmpu 7,3,6
 fsubs 10,8,7
 fsel 9,3,9,1
 fcmpu 1,8,7
 fsel 8,10,8,5
 fsubs 10,9,4
 fadds 9,4,9
 fdivs 8,5,8
 vsubfp 4,1,0
 li 10,FV
 fmuls 10,10,8
 fmuls 9,9,8
 fsubs 11,5,9
 fsel 10,10,10,6
 fsel 9,11,9,5
 bgt 1,1f
 fmr 9,5                        # both ends (nearly) at the same distance
 fmr 10,6
 crset 28
1: stfs 9,FV(1)
 stfs 10,FV+4(1)
 lvx 5,10,1
 vspltw 6,5,0
 vspltw 7,5,1
 vmaddfp 2,4,6,0
 vmaddfp 3,4,7,0
 .endm
# PRE: which lines are asked for early at a node: 0 none, 1 plane of the next node, 2 = 1 + node line of child 1, 3 = 1 + plane of child 1, 4 = 2 + plane of child 1 when that node lies near (its line is there)
 .ifndef PRE
 .set PRE,2
 .endif
 .macro pre1                    # child 1: r3 = its number or 0, r8 = 12 * number
 .if PRE == 2
 add 7,28,8
 dcbt 0,7
 .endif
 .if PRE == 3
 lwzx 7,28,8
 .endif
 .if PRE == 4
 add 7,28,8
 dcbt 0,7
 subf 3,9,7                     # distance from here
 addi 7,3,-NEAR
 andc 7,7,3
 addi 3,3,-12
 srawi 7,7,31                   # all ones: 0 <= distance < NEAR
 and 7,3,7
 addi 7,7,12
 lwzx 7,9,7                     # plane of child 1 when near, else (once more) that of the next node
 .endif
 .endm
 .macro pre2
 .if PRE >= 3
 dcbt 12,7
 .endif
 .endm
 .ifndef NEAR
 .set NEAR,128
 .endif
 .align 4
t_tree:                         # r3 question, r4 node, r5 begin, r6 end (4 floats each), r7 answer, r8 context
 or 9,3,5
 or 9,9,6
 andi. 9,9,15
 mflr 0
 bne old0                       # not on a 16 byte border (no caller does that): original function
 stdu 1,-FR(1)
 std 0,FR+16(1)
 vspltisw 9,-1
 li 10,64
 vspltisw 8,1
 lbz 0,188(3)
 lvx 2,10,3
 li 9,200
 vspltisw 7,-1
 lvlx 3,9,3
 cmpwi 0,0
 vslw 9,9,9
 vcfsx 8,8,3
 beq 1f
 vxor 3,3,3
1: vspltw 3,3,0
 std 14,SG(1)
 vaddfp 2,2,8
 std 15,SG+8(1)
 vaddfp 3,3,8
 std 16,SG+16(1)
 std 17,SG+24(1)
 std 18,SG+32(1)
 std 19,SG+40(1)
 vspltw 4,2,0
 std 20,SG+48(1)
 vspltw 5,2,1
 std 21,SG+56(1)
 vspltw 6,2,2
 std 22,SG+64(1)
 vminfp 11,6,3
 std 23,SG+72(1)
 vminfp 10,4,5
 std 24,SG+80(1)
 std 25,SG+88(1)
 vminfp 10,10,11
 std 26,SG+96(1)
 std 27,SG+104(1)
 vcmpgtfp. 10,10,9
 std 28,SG+112(1)
 std 29,SG+120(1)
 std 30,SG+128(1)
 std 31,SG+136(1)
 li 9,SV
 li 10,SV+16
 stvx 20,9,1
 stvx 21,10,1
 li 9,SV+32
 li 10,SV+48
 stvx 22,9,1
 li 9,128
 stvx 23,10,1
 li 10,144
 lvx 13,9,3                     # start and end of the question
 bge 6,old
 lvx 14,10,3
 vcfux 12,9,0                   # 2^31: a ray with NaN, infinite or huge numbers is worked on by the original functions, all the way
 vandc 13,13,9
 vandc 14,14,9
 vmaxfp 13,13,14
 vcmpgtfp. 13,12,13
 bge 6,old
 vadduwm 10,4,7
 li 9,OT
 vxor 11,4,9
 stvx 4,9,1
 vadduwm 12,5,7
 li 10,OT+16
 vxor 13,5,9
 stvx 5,10,1
 vsldoi 10,10,11,8
 li 9,OT+32
 vadduwm 14,6,7
 stvx 6,9,1
 vsldoi 12,12,13,8
 li 10,OT+48
 vxor 15,6,9
 stvx 3,10,1
 vadduwm 16,3,7
 addi 20,1,BT
 vxor 17,3,9
 stvx 10,0,20
 li 9,16
 vsldoi 14,14,15,8
 stvx 12,9,20
 li 10,32
 vsldoi 16,16,17,8
 stvx 14,10,20
 li 9,48
 mr 31,3
 stvx 16,9,20
 mr 30,7
 mr 29,8
 lis 9,0xe1
 lvx 0,0,5
 lwz 9,0x38d0(9)                # map
 lvx 1,0,6
 lfs 13,12(5)
 lwz 25,184(3)
 lis 24,cst@ha
 lwz 28,96(9)
 addi 24,24,cst@l
 lwz 27,104(9)
 addi 26,1,ST
 li 14,TV
 li 12,12
walk:                           # r4 = node, or -1 - number of a leaf; v0 = begin, v1 = end, f13 = fraction at the begin
 cmpwi 4,0
 slwi 8,4,1
 add 8,8,4
 slwi 8,8,2
 blt leaf
 add 9,28,8
 .align 4
node:
 lwz 10,0(9)                    # plane
 lwz 7,12(9)                    # plane of the next node in memory: mostly child 0
 lwz 6,8(9)
 lwz 5,4(9)
 lvlx 2,12,10
 lbz 0,16(10)
 .if PRE
 dcbt 12,7
 .endif
 srawi 3,6,31
 cmpwi 0,3
 andc 3,6,3
 slwi 11,0,4
 bge obl
 vspltw 2,2,0
 lvx 3,24,11
 lvx 4,20,11
 vperm 5,0,1,3
 slwi 8,3,1
 add 8,8,3
 vsubfp 5,5,2
 slwi 8,8,2
 pre1
 vcmpgtfp. 6,5,4
 stvx 5,14,1
 pre2
dec: cmpwi 6,0
 beq 6,c1
 bge 6,tsplit
 cmpwi 5,0                      # both ends above: child 0
 slwi 8,5,1
 mr 4,5
 add 8,8,5
 slwi 8,8,2
 blt leaf
 add 9,28,8
 b node
c1: mr 4,6
 add 9,28,8
 bge node
 b leaf
 .align 4
obl: li 7,16
 lvlx 8,0,10
 li 8,32
 lvrx 6,7,10
 lvx 3,0,24
 vspltisw 9,-1
 lvx 4,7,24
 vor 8,8,6                      # normal and distance
 lvx 7,8,24
 vslw 9,9,9
 vperm 3,0,1,3                  # x, y, z of both ends
 vperm 4,0,1,4
 vperm 7,0,1,7
 vspltw 5,8,1
 vspltw 6,8,0
 vspltw 2,8,2
 li 11,48
 vmaddfp 4,5,4,9
 vspltw 8,8,3
 slwi 8,3,1
 add 8,8,3
 slwi 8,8,2
 vmaddfp 3,6,3,4
 pre1
 lvx 4,20,11
 vmaddfp 3,2,7,3
 pre2
 vsubfp 5,3,8
 vcmpgtfp. 6,5,4
 stvx 5,14,1
 b dec
 .align 4
tsplit: lfs 0,16(30)            # through the plane: first the part in front of it, then the rest
 addi 8,1,OT
 lfs 1,TV(1)
 lfs 2,TV+4(1)
 fcmpu 0,0,13
 lfsx 4,8,11
 ble pop                        # something was hit in front of here
 math
 li 8,16
 addi 0,1,ST+48*NST
 mr 4,6
 mr 7,5
 bnl 7,1f
 mr 4,5
 mr 7,6
1: stvx 3,0,26
 cmplw 26,0
 stvx 1,8,26
 stw 7,32(26)
 bge tfull
 addi 26,26,48
 vor 1,2,2
 b walk
tfull: addi 5,1,NA              # stack full: call for the first part, as the original
 addi 6,1,NE
 stvx 0,0,5
 stvx 2,0,6
 mr 3,31
 extsw 4,4
 mr 7,30
 mr 8,29
 bl t_tree
 addi 26,26,48
pop: addi 0,1,ST
 li 10,16
 cmplw 26,0
 addi 26,26,-48
 beq done
 lwz 4,32(26)
 lvx 0,0,26
 li 12,12
 lvx 1,10,26
 lfs 13,12(26)
 b walk
done: li 9,SV
 li 10,SV+16
 lvx 20,9,1
 lvx 21,10,1
 li 9,SV+32
 li 10,SV+48
 lvx 22,9,1
 lvx 23,10,1
 ld 0,FR+16(1)
 ld 14,SG(1)
 ld 15,SG+8(1)
 mtlr 0
 ld 16,SG+16(1)
 ld 17,SG+24(1)
 ld 18,SG+32(1)
 ld 19,SG+40(1)
 ld 20,SG+48(1)
 ld 21,SG+56(1)
 ld 22,SG+64(1)
 ld 23,SG+72(1)
 ld 24,SG+80(1)
 ld 25,SG+88(1)
 ld 26,SG+96(1)
 ld 27,SG+104(1)
 ld 28,SG+112(1)
 ld 29,SG+120(1)
 ld 30,SG+128(1)
 ld 31,SG+136(1)
 addi 1,1,FR
 blr
old: ld 0,FR+16(1)              # nothing has changed yet (only v0 to v17, r0, r9, r10)
 mtlr 0
 addi 1,1,FR
old0: stdu 1,-304(1)            # first instruction of 59a8a8
 b a59a8ac
# --- constants while a leaf is worked on
ldk: li 10,128
 li 11,144
 lvx 19,10,31                   # start
 vspltisw 9,-1
 lvx 7,11,31                    # end
 li 8,112
 li 10,64
 vspltisw 10,1
 lvx 12,8,31                    # half size of the body
 lvx 11,10,24
 vsubfp 18,7,19
 vslw 9,9,9
 vcfsx 10,10,1
 vminfp 14,7,19
 vmaxfp 13,7,19
 vandc 17,18,9
 vperm 16,18,18,11
 vperm 15,17,17,11
 blr
 .align 4
leaf: nor 9,4,4                 # 59a510
 slwi 10,9,1
 add 10,10,9
 lwz 0,16(30)
 slwi 10,10,4
 add 23,27,10
 slwi 0,0,1
 lwz 5,8(23)
 lwz 6,12(23)
 cmpwi 1,0,0
 and 5,5,25
 and 6,6,25
 or 7,5,6
 cmpwi 5,5,0
 cmpwi 7,0
 beq pop                        # nothing for this ray in the leaf
 beq 1,pop                      # fraction 0
 lwz 0,36(29)
 beq 5,ground
 cmpwi 0,0
 bne ground
 bl ldk
 li 5,16                        # 59a328: does the ray up to the nearest hit touch the box around the brushes of the leaf?
 li 6,32
 li 7,28
 li 8,44
 li 9,64
 li 10,48
 lvlx 0,5,23
 lvrx 1,6,23
 lvlx 2,7,23
 lvrx 3,8,23
 lvx 4,9,31
 vor 5,0,1
 lvlx 6,5,30
 lvx 7,10,24
 vor 20,2,3
 vsubfp 21,5,4
 vspltw 22,6,0
 vaddfp 23,20,4
 vmaddfp 0,18,22,19
 vaddfp 1,23,21
 vsubfp 2,23,21
 vminfp 3,0,19
 vmaxfp 5,0,19
 vsubfp 6,3,23
 vsubfp 20,21,5
 vmaddfp 4,1,10,9
 vmaddfp 22,2,10,9
 vmaxfp 0,6,20
 vsubfp 3,19,4
 vperm 23,22,22,11
 vmaddfp 21,22,15,9
 vcmpgtfp 5,9,0
 vmaddfp 1,23,17,9
 vperm 2,3,3,11
 vmaddfp 6,3,16,9
 vmaddfp 20,2,18,9
 vaddfp 4,21,1
 vsubfp 22,6,20
 vandc 0,22,9
 vsubfp 23,4,0
 vcmpgefp 3,23,9
 vand 2,5,3
 vperm 8,2,2,7
 vspltisw 0,-1
 vcmpequw. 0,8,0
 lwz 8,228(31)
 li 5,16
 vspltisw 3,-1
 vxor 4,4,4
 li 10,144
 bge 6,ground
 lvlx 2,5,30
 lvx 1,10,31
 vsldoi 3,3,4,4
 lwz 10,28(8)
 lwz 9,40(23)
 lwz 21,60(8)                   # brushes
 vspltw 2,2,0
 vand 0,19,3                    # begin = start, 0
 slwi 0,9,2
 add 9,9,0
 vsel 1,2,1,3                   # end = end, fraction so far
 slwi 9,9,2
 lfs 13,100(24)
 add 9,10,9
 mr 15,26
bnode: lwz 0,4(9)               # 599f18
 lhz 7,2(9)
 and 0,0,25
 cmpwi 1,7,0
 cmpwi 0,0
 beq bpop                       # nothing for this ray below this node
 beq 1,bsplit
 andi. 0,7,0x8000
 beq list
 li 8,16                        # brushes on both sides stand in the next node: first these, then the node itself
 ori 0,9,1
 addi 10,1,ST+48*NST
 stvx 0,0,26
 cmplw 26,10
 stvx 1,8,26
 stw 0,32(26)
 addi 9,9,20
 bge bfull
 addi 26,26,48
 b bnode
bfull: mr 4,9
 mr 5,26
 addi 6,26,16
bful1: mr 3,31
 mr 7,30
 bl a599f18
 addi 26,26,48
 bl ldk
bpop: cmplw 26,15
 li 10,16
 addi 26,26,-48
 beq bdone
 lwz 9,32(26)
 lvx 0,0,26
 lvx 1,10,26
 andi. 0,9,1
 lfs 13,12(26)
 beq bnode
 addi 9,9,-1
 .align 4
bsplit: lbz 0,0(9)
 li 8,8
 li 10,24
 lvlx 2,8,9
 addi 7,1,OT
 lvrx 3,10,9
 slwi 11,0,4
 lhz 5,16(9)
 vor 2,2,3                      # middle, half width of the gap
 lvx 3,24,11
 lvx 4,7,11
 lhz 6,18(9)
 vspltw 6,2,0
 vperm 5,0,1,3
 vspltw 7,2,1
 slwi 0,5,2
 slwi 8,6,2
 vsubfp 5,5,6
 add 5,5,0
 add 6,6,8
 vsubfp 4,4,7
 slwi 5,5,2
 slwi 6,6,2
 li 10,RV
 add 5,9,5
 add 6,9,6
 vxor 8,4,9
 vcmpgefp 6,5,4
 stvx 5,14,1
 vcmpgtfp 7,5,8
 stvx 4,10,1
 vspltisw 8,-1
 vsldoi 6,6,7,8
 vcmpequw. 6,6,8
 mr 9,5
 blt 6,bnode                    # above
 mr 9,6
 beq 6,bnode                    # below
 lfs 4,RV(1)
 lfs 6,100(24)
 lfs 1,TV(1)
 lfs 2,TV+4(1)
 fcmpu 0,4,6
 bgt bsp
 fsubs 3,2,1                    # children with a gap between them
 fsubs 7,1,2
 fneg 10,4
 fsel 8,3,1,2
 fsel 9,7,1,2
 fcmpu 0,4,8
 fcmpu 1,9,10
 bgt 1f
 mr 9,5
 bgt 1,bnode
 b bpop                         # in the gap: neither
1: ble 1,bnode
bsp: lfs 0,16(30)
 fcmpu 0,0,13
 ble bpop
 math
 li 8,16
 addi 0,1,ST+48*NST
 mr 9,6
 mr 7,5
 bnl 7,1f
 mr 9,5
 mr 7,6
1: stvx 3,0,26
 cmplw 26,0
 stvx 1,8,26
 stw 7,32(26)
 bge bfull2
 addi 26,26,48
 vor 1,2,2
 b bnode
bfull2: addi 5,1,NA
 addi 6,1,NE
 mr 4,9
 stvx 0,0,5
 stvx 2,0,6
 b bful1
 .align 4
list: lwz 19,8(9)
 mtctr 7
 mr 22,7
 mr 10,19
2: lhz 5,0(10)
 addi 10,10,2
 slwi 5,5,5
 slwi 0,5,1
 add 5,5,0
 dcbt 21,5
 bdnz 2b
 li 8,16
 li 7,80
lp: lhz 5,0(19)
 cmpwi 22,1
 mr 6,5
 ble 3f
 lhz 6,2(19)
3: slwi 5,5,5
 slwi 6,6,5
 slwi 0,5,1
 slwi 9,6,1
 add 5,5,0
 add 6,6,9
 add 17,21,5
 add 18,21,6
 lvx 0,0,17
 lvx 1,8,17
 lvx 2,0,18
 lvx 3,8,18
 vsubfp 4,0,12
 lvx 5,7,24
 vaddfp 6,1,12
 vsubfp 7,2,12
 vaddfp 20,3,12
 vsubfp 21,4,13
 vaddfp 22,6,4
 vsubfp 23,6,4
 vaddfp 0,20,7
 vsubfp 1,20,7
 vsubfp 2,14,6
 vsubfp 3,14,20
 vsubfp 4,7,13
 vmaddfp 6,22,10,9
 vmaddfp 20,23,10,9
 vmaddfp 7,0,10,9
 vmaddfp 22,1,10,9
 vmaxfp 23,2,21
 vmaxfp 0,3,4
 vcmpgtfp 1,9,23
 vsubfp 2,19,6
 vperm 21,20,20,11
 vmaddfp 3,20,15,9
 vsubfp 4,19,7
 vperm 23,22,22,11
 vmaddfp 6,22,15,9
 vcmpgtfp 20,9,0
 vmaddfp 7,21,17,9
 vmaddfp 22,23,17,9
 vperm 0,2,2,11
 vmaddfp 21,2,16,9
 vperm 23,4,4,11
 vmaddfp 2,4,16,9
 vmaddfp 4,0,18,9
 vaddfp 0,3,7
 vmaddfp 3,23,18,9
 vaddfp 7,6,22
 vsubfp 23,21,4
 vsubfp 6,2,3
 vandc 22,23,9
 vandc 21,6,9
 vsubfp 4,0,22
 vsubfp 2,7,21
 vcmpgefp 3,4,9
 vcmpgefp 23,2,9
 vand 6,1,3
 vand 0,20,23
 vperm 8,6,0,5
 vspltisw 0,-1
 vcmpequw. 0,8,0
 addi 22,22,-2
 addi 19,19,4
 bne 6,hit                      # is one of the two touched?
nx: cmpwi 22,0
 bgt lp
 b bpop
hit: stvx 8,14,1
 lwz 0,12(17)
 lwz 5,TV(1)
 lwz 16,TV+4(1)
 and 0,0,25
 cmpwi 5,-1
 cmpwi 1,0,0
 bne 4f
 beq 1,4f
 mr 3,31
 mr 4,17
 mr 5,30
 bl a5999c8
4: cmpwi 16,-1
 cmpwi 1,22,0
 lwz 0,12(18)
 bne 5f
 blt 1,5f                       # the last one of an odd number was there twice
 and 0,0,25
 cmpwi 0,0
 beq 5f
 mr 3,31
 mr 4,18
 mr 5,30
 bl a5999c8
5: bl ldk
 li 8,16
 li 7,80
 b nx
 .align 4
bdone: addi 26,26,48
ground: lwz 6,12(23)            # rest of 59a510: ground and fixed objects of the leaf
 lwz 22,4(23)
 lwz 0,16(30)
 and 6,6,25
 lis 8,0xe1
 slwi 0,0,1
 cmpwi 6,0
 cmpwi 1,22,0
 cmpwi 5,0,0
 beq pop
 beq 1,pop
 beq 5,pop
 lwz 8,0x38d0(8)
 lwz 19,0(23)
 lwz 8,140(8)
 slwi 19,19,5
 add 19,19,8
 dcbt 0,19
gl: li 10,64
 vspltisw 9,-1
 li 11,48
 li 8,16
 lvx 4,10,31
 lvx 3,8,31
 vslw 9,9,9
 lvx 2,11,31
 lvx 10,11,24
 li 7,128
g1: lvx 5,0,19
 lvx 6,8,19
 addi 22,22,-1
 dcbt 7,19
 vsubfp 5,3,5
 vaddfp 6,6,4
 cmpwi 22,0
 vandc 5,5,9
 vaddfp 6,6,2
 vperm 5,5,5,10
 vperm 6,6,6,10
 vcmpgtfp. 5,5,6
 beq 6,gh
 addi 19,19,32
 bne g1
 b pop
gh: mr 3,31
 mr 4,19
 mr 5,30
 bl a595974
 lwz 0,16(30)
 cmpwi 1,22,0
 slwi 0,0,1
 cmpwi 0,0
 addi 19,19,32
 beq pop
 bne 1,gl
 b pop
 .balign 16
cst: .long 0x00010203,0x10111213,0x00010203,0x10111213      # number of an axis out of begin and end
 .long 0x04050607,0x14151617,0x04050607,0x14151617
 .long 0x08090a0b,0x18191a1b,0x08090a0b,0x18191a1b
 .long 0x00010203,0x04050607,0x08090a0b,0x08090a0b          # x y z z
 .long 0x04050607,0x08090a0b,0x00010203,0x0c0d0e0f          # y z x
 .long 0x00040808,0x10141818,0x00040808,0x10141818          # two brushes, one word each
 .float 1.0,0.0
 .long 0x35000000,0
