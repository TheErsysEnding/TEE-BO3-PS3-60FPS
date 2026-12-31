# pbox. Made by mk.py from r2_rays/pbox/pbox.S, do not edit here.
# 966828 (physics: does the moving box A touch box B during this step, and when?): r3, r4 box A, r5 its way, r6, r7 box B, r8 -> time. The old function divides six times and compares step by step.
# Nearly every call is clear without a division: the boxes stay apart along one axis from beginning to end (answer 0), or they overlap along all axes from beginning to end (answer 1, time 0). Both are asked
# here with a distance of 2^-20 x (1 + way) in reserve; every other case (touches on the way, close to a border, not a number) and boxes that do not lie on 16 bytes go to the old function. Made by pbox/pbox.py.
 .text
 .globl _start
_start:
 .globl t_box
 .align 4
t_box: or 9,3,4
 or 10,5,6
 lvx 2,0,3
 vxor 0,0,0
 lvx 3,0,4
 lvx 4,0,6
 or 9,9,7
 or 9,9,10
 andi. 9,9,15
 bne old
 lvx 5,0,7
 vspltisw 6,1
 lvx 7,0,5
 vsubfp 8,4,3
 vspltisw 1,-1
 vsubfp 9,5,2
 vcfsx 10,6,20
 vmaxfp 11,7,0
 vslw 12,1,1
 vminfp 13,7,0
 vandc 4,7,12
 vsubfp 3,8,11
 vsubfp 5,13,9
 vsubfp 2,8,13
 vsubfp 6,11,9
 vmaddfp 7,4,10,10
 vmaxfp 8,3,5
 vmaxfp 13,2,6
 vxor 11,7,12
 vcmpgtfp 9,8,7
 vcmpgtfp 4,11,13
 vsldoi 2,0,9,12
 vsldoi 3,1,4,12
 vcmpequw. 4,2,0                # 0 or no gap in x, y, z
 bge 6,no
 vcmpequw. 5,3,1                # overlap at both ends in x, y, z
 li 0,0
 bge 6,old
 li 3,1
 stw 0,0(8)                     # time 0
 blr
no: li 3,0
 blr
old: stdu 1,-80(1)              # first instruction of 966828
 b a96682c
