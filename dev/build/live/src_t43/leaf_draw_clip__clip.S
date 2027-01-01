/* cl_poly = 3ebea8(points, number, plane, room): cuts a polygon (openings of the map) at a plane.  In two of three calls nothing is cut: no corner lies behind the plane, the answer is the
 * polygon itself.  The original finds that out corner after corner and waits for every comparison; here four corners at once with the same calculation (5 to 8: two times four), one jump.
 * Three or four corners that are really cut: the distances and sides are put where the old code has them, then its second half runs.  Everything else: the old code. */
 .text
 .align 5
 .globl cl_poly
cl_poly:
 lwz 7,0(4)
 li 8,15
 lvx 0,0,5
 lis 12,0x3ebea0@ha
 lvx 1,8,5
 addi 12,12,0x3ebea0@l
 lvsl 2,0,5
 addi 9,7,-3
 lvx 16,0,12                           # 0.001 -0.001
 cmplwi 9,5
 cmpwi 5,7,3
 li 10,32
 vperm 0,0,1,2                         # plane
 cmpwi 1,7,4
 li 11,47
 li 9,16
 bgt- 9f                               # less than 3 or more than 8 corners
 mr 12,3
 vspltw 17,16,0
 vspltw 18,16,1
 vspltw 12,0,0
 bne 5,1f
 li 11,35                              # three corners: nothing behind them is read
1: vspltw 13,0,1
 vspltw 14,0,2
 vspltw 15,0,3
 vspltisw 11,-1
 vspltisw 10,0
2: lvx 3,0,12
 lvx 4,9,12
 lvx 5,10,12
 lvx 6,11,12
 lvsl 7,0,12
 vperm 3,3,4,7                         # x0 y0 z0 x1
 vperm 4,4,5,7                         # y1 z1 x2 y2
 vperm 5,5,6,7                         # z2 x3 y3 z3
 vsldoi 6,3,4,12                       # x1 y1 z1 x2
 vsldoi 7,4,5,8                        # x2 y2 z2 x3
 vsldoi 8,5,5,4                        # x3 y3 z3 z2
 bne 5,3f
 vor 8,7,7                             # three corners: the last one twice
3: vmrghw 1,3,7                        # x0 x2 y0 y2
 vmrghw 2,6,8                          # x1 x3 y1 y3
 vmrglw 3,3,7                          # z0 z2
 vmrglw 6,6,8                          # z1 z3
 vmrghw 4,1,2                          # x
 vmrglw 5,1,2                          # y
 vmrghw 3,3,6                          # z
 vmaddfp 4,4,12,15
 vmaddfp 4,3,14,4
 vmaddfp 4,5,13,4
 vsubfp 4,4,17
 vcmpgefp 5,4,18                       # not behind
 vcmpgtfp 6,4,17                       # in front
 vand 11,11,5
 vor 10,10,6
 ble 1,4f                              # up to four corners, or the second time
 addi 12,7,-4
 cmpw 1,7,7
 mulli 12,12,12
 add 12,12,3
 b 2b
4: vsldoi 7,10,10,8
 vspltisw 9,-1
 vor 10,10,7
 vsldoi 7,10,10,4
 cmpwi 1,7,4
 vor 10,10,7                           # one in front: all four parts
 vand 11,11,10
 vcmpequw. 11,11,9
 bltlr 6                               # nobody behind and somebody in front: nothing to cut
 bgt 1,9f
 vspltisw 8,0
 vspltisw 7,2
 vcmpequw. 10,10,8
 vspltisw 9,1
 vandc 7,7,6                           # sides: 0 in front, 2 on the plane, 1 behind
 stdu 1,-800(1)
 vsel 7,9,7,5
 std 31,792(1)
 li 8,48
 std 30,784(1)
 vpkuwum 7,7,7
 std 29,776(1)
 li 9,568
 std 28,768(1)
 vpkuhum 7,7,7
 stvx 4,8,1
 mr 31,7
 stvewx 7,9,1
 mr 12,6
 std 27,760(1)
 mr 6,7
 std 26,752(1)
 li 5,0
 blt 6,5f                              # nobody in front
 std 25,744(1)
 cmpwi 6,31,0
 std 24,736(1)
 std 23,728(1)
 std 22,720(1)
 std 21,712(1)
 b a3ebff0
5: ld 31,792(1)
 li 3,0
 stw 5,0(4)
 addi 1,1,800
 blr
9: stdu 1,-800(1)
 b a3ebeac
