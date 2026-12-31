# poly.S of the patch, new: the lines of the openings two and three places further on are asked for (92 bytes per opening, 48 bytes per four corners, both in rows) and the look from behind
# (two of three openings) is decided before the large calculation.
# Openings (doors, windows) against the planes of the view. The original takes plane after plane and corner after corner
# and waits for every single result; here four planes x four corners are calculated together. Same order of calculation.
 .text
 .align 4
 .globl pc_poly
# 3ebd38: r3 opening (byte 1 = done already, +12 own plane, +36 corners, byte 40 their number), r4 planes (x y z d + 4 bytes), r5 number
# -> r3 = 1 not visible (seen from behind, or one plane has all corners behind it)
pc_poly: lbz 6,1(3)
 lbz 7,40(3)
 lwz 8,36(3)
 cmpwi 0,5,4
 li 9,16
 addi 12,3,2*92+24
 li 10,32
 cmpwi 1,7,4
 cmpwi 5,6,0
 dcbt 0,12                     # opening after the next one
 li 11,48
 li 12,64
 li 0,79
 addi 7,8,3*48+16
 bne 5,8f
 dcbt 0,7                      # corners of the third one from here
 li 7,47
 bne 1,9f
 blt 0,9f
 lfs 2,16(3)
 lis 6,0x196                   # the view itself: 1967940
 lfs 6,0x797c(6)
 lfs 1,12(3)
 lfs 5,0x7978(6)
 fmuls 2,2,6
 lvx 8,0,8
 lfs 3,20(3)
 lvx 9,9,8
 lfs 7,0x7980(6)
 lvx 10,10,8
 lfs 4,24(3)
 lvx 11,7,8
 lfs 8,0x7984(6)
 lis 6,0x3f
 lvsl 12,0,8
 fmadds 10,1,5,2
 lfs 9,-0x42d0(6)              # 3ebd30: 0.125
 vspltisw 19,0
 lvx 0,0,4
 vperm 8,8,9,12                # x0 y0 z0 x1
 lvx 1,9,4
 vperm 9,9,10,12               # y1 z1 x2 y2
 lvx 2,10,4
 fmadds 11,3,7,10
 vperm 10,10,11,12             # z2 x3 y3 z3
 lvx 3,11,4
 lvx 4,12,4
 lvx 5,4,0
 lvsl 13,0,4
 addi 4,4,80
 vperm 0,0,1,13
 fmadds 11,4,8,11
 addic 5,5,-4
 vperm 1,1,2,13
 vperm 2,2,3,13
 vperm 3,3,4,13
 vperm 4,4,5,13
 vsldoi 1,1,2,4
 fcmpu 1,11,9
 vsldoi 2,2,3,8
 vsldoi 3,3,4,12
 vmrghw 15,0,2
 vmrghw 16,1,3
 vmrglw 17,0,2
 vmrglw 18,1,3
 cror 6,4,6                    # behind the opening: not visible (two of three)
 bf 6,8f
1: vspltw 11,8,1               # y of the corners
 vmrglw 1,15,16                # y of the planes
 vspltw 12,9,0
 vmrghw 0,15,16                # x
 vspltw 13,9,3
 vspltw 14,10,2
 vmaddfp 4,1,11,19
 vmrghw 2,17,18                # z
 vmaddfp 5,1,12,19
 vmrglw 3,17,18                # d
 vmaddfp 6,1,13,19
 vspltw 11,8,0                 # x
 vmaddfp 7,1,14,19
 vspltw 12,8,3
 vspltw 13,9,2
 vspltw 14,10,1
 cmpwi 7,5,0
 vmaddfp 4,0,11,4
 vmaddfp 5,0,12,5
 vmaddfp 6,0,13,6
 vspltw 11,8,2                 # z
 vmaddfp 7,0,14,7
 vspltw 12,9,1
 vspltw 13,10,0
 vspltw 14,10,3
 vmaddfp 4,2,11,4
 vmaddfp 5,2,12,5
 vmaddfp 6,2,13,6
 vmaddfp 7,2,14,7
 vaddfp 4,4,3
 vaddfp 5,5,3
 vaddfp 6,6,3
 vaddfp 7,7,3
 vcmpgtfp 4,4,19
 vcmpgtfp 5,5,19
 vcmpgtfp 6,6,19
 vcmpgtfp 7,7,19
 vor 4,4,5
 vor 6,6,7
 vor 4,4,6
 vcmpequw. 4,4,19              # a plane without a corner in front of it?
 bf 26,8f
 ble 7,2f
 cmpwi 5,4
 bge 3f
 mulli 6,5,20                  # the rest: the last four planes once more
 addi 4,4,-80
 li 5,4
 add 4,4,6
3: lvx 0,0,4
 lvx 1,9,4
 lvx 2,10,4
 lvx 3,11,4
 lvx 4,12,4
 lvx 5,4,0
 lvsl 13,0,4
 addi 4,4,80
 addic 5,5,-4
 vperm 0,0,1,13
 vperm 1,1,2,13
 vperm 2,2,3,13
 vperm 3,3,4,13
 vperm 4,4,5,13
 vsldoi 1,1,2,4
 vsldoi 2,2,3,8
 vsldoi 3,3,4,12
 vmrghw 15,0,2
 vmrghw 16,1,3
 vmrglw 17,0,2
 vmrglw 18,1,3
 b 1b
2: li 3,0
 blr
8: li 3,1
 blr
9: stdu 1,-64(1)
 b a3ebd3c
