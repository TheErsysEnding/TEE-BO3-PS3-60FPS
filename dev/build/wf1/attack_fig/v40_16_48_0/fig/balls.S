# made by balls.py
 .align 4
 .globl .balls
.balls:                        # r3, r4 start and end of the ray, r5 bones, r6 list (per round 8 * u16 32 * bone, address of the balls), r7 results (one word per ball, 0 = touched), r8 rounds -> r3 = 0: nothing touched
 li 0,-16; stvx 20,1,0
 li 0,-32; stvx 21,1,0
 li 0,-48; stvx 22,1,0
 li 0,-64; stvx 23,1,0
 li 0,-80; stvx 24,1,0
 li 0,-96; stvx 25,1,0
 li 0,-112; stvx 26,1,0
 li 0,-128; stvx 27,1,0
 li 0,-144; stvx 28,1,0
 li 0,-160; stvx 29,1,0
 li 0,-176; stvx 30,1,0
 li 0,-192; stvx 31,1,0
 std 24,-200(1)
 std 25,-208(1)
 std 26,-216(1)
 std 27,-224(1)
 std 28,-232(1)
 std 29,-240(1)
 std 30,-248(1)
 std 31,-256(1)
 mtctr 8; li 8,16; li 9,32; li 10,48; addi 11,5,16; lwz 12,16(6); addi 6,6,20
 lhz 24,-20(6)
 lhz 25,-18(6)
 lhz 26,-16(6)
 lhz 27,-14(6)
 lhz 28,-12(6)
 lhz 29,-10(6)
 lhz 30,-8(6)
 lhz 31,-6(6)
 lvlx 11,0,3
 lvrx 12,8,3
 lvlx 13,0,4
 lvrx 14,8,4
 vspltisw 15,-1
 vor 16,11,12
 vspltisw 17,1
 lvx 18,8,5
 vor 19,13,14
 vspltisw 20,0
 vslw 9,15,15
 vcfsx 21,17,0
 vcfsx 22,17,1
 vsubfp 23,19,16
 vsubfp 24,18,16
 vcfsx 8,17,19
 vor 10,15,15
 vmaddfp 25,23,23,9
 vspltw 26,24,0
 vspltw 27,24,1
 vspltw 28,24,2
 vspltw 29,25,0
 vspltw 30,25,1
 vspltw 31,25,2
 vaddfp 11,29,30
 vaddfp 12,11,31
 vrsqrtefp 13,12
 vmaddfp 14,12,13,9
 vmaddfp 19,13,22,9
 vnmsubfp 18,14,13,21
 vmaddfp 17,18,19,13
 vmaddfp 15,23,17,9
 vmaddfp 24,12,17,9
 vspltw 3,15,0
 vspltw 4,15,1
 vspltw 5,15,2
 vmaddfp 25,26,3,9
 vmaddfp 29,27,4,25
 vmaddfp 30,28,5,29
 vmaxfp 11,30,20
 vminfp 31,11,24
 vmaddfp 22,15,31,16
 vsubfp 6,20,31
 vsubfp 7,24,31
 vspltw 0,22,0
 vspltw 1,22,1
 vspltw 2,22,2
 addi 4,12,64
1:
 lvx 11,5,24
 lvx 12,5,25
 lvx 13,5,26
 lvx 14,5,27
 lvx 15,5,28
 lvx 16,5,29
 lvx 17,5,30
 lvx 18,5,31
 vmrglw 19,11,13
 vmrglw 20,12,14
 vmrglw 21,15,17
 vmrglw 22,16,18
 lvx 23,9,12
 vmrglw 24,19,20
 lvx 25,9,4
 vmrglw 26,21,22
 vmrghw 27,11,13
 vmaddfp 28,24,23,9
 vmrghw 29,12,14
 vmrghw 30,15,17
 vmaddfp 31,26,25,9
 vmrghw 11,16,18
 lvx 13,0,12
 vmrghw 12,27,29
 lvx 14,8,12
 vmrghw 15,30,11
 lvx 17,0,4
 vmaddfp 16,24,13,9
 lvx 18,8,4
 vmaddfp 24,24,14,9
 vmrglw 27,27,29
 vmrghw 29,19,20
 vmaddfp 19,26,17,9
 vmrglw 20,30,11
 vmaddfp 30,12,14,28
 vmrghw 11,21,22
 vmaddfp 28,26,18,9
 lvx 21,11,24
 vmaddfp 22,15,18,31
 lvx 26,11,25
 lvx 31,11,26
 vmaddfp 16,27,23,16
 vmaddfp 24,29,13,24
 vmaddfp 19,20,25,19
 vnmsubfp 13,27,13,30
 lvx 30,11,27
 vmaddfp 28,11,17,28
 vnmsubfp 17,20,17,22
 lvx 22,11,28
 vnmsubfp 14,29,14,16
 lvx 16,11,29
 vnmsubfp 23,12,23,24
 lvx 24,11,30
 vnmsubfp 18,11,18,19
 lvx 19,11,31
 vnmsubfp 25,15,25,28
 vmrghw 28,21,31
 vmrglw 21,21,31
 vmaddfp 31,27,13,9
 vnmsubfp 31,29,23,31
 vmaddfp 29,29,14,9
 vmaddfp 23,12,23,9
 vnmsubfp 12,12,13,29
 lvx 13,8,12
 vmaddfp 29,20,17,9
 vnmsubfp 27,27,14,23
 lvx 14,9,12
 vmaddfp 23,11,18,9
 vnmsubfp 11,11,25,29
 vmrghw 29,26,30
 vmrglw 26,26,30
 vmaddfp 30,15,25,9
 vmrghw 25,22,24
 vnmsubfp 15,15,17,23
 vmrghw 17,16,19
 vmrglw 23,22,24
 vmrglw 22,16,19
 vmrghw 24,28,29
 vmrglw 16,21,26
 lvx 19,0,12
 vmrglw 28,28,29
 vmrghw 29,25,17
 vsubfp 24,24,0
 vmrglw 25,25,17
 vmaddfp 17,16,12,13
 vmrglw 12,23,22
 vmaddfp 13,16,31,19
 lvx 31,0,4
 vsubfp 19,28,1
 vsubfp 28,29,0
 lvx 29,8,4
 vnmsubfp 20,20,18,30
 vmrghw 18,21,26
 vsubfp 30,25,1
 vmrghw 21,23,22
 vmaddfp 26,12,11,31
 lvx 25,9,4
 vmaddfp 23,12,15,29
 lvx 22,10,12
 vsubfp 11,18,2
 lvx 31,10,4
 vmaddfp 15,16,27,14
 vsubfp 29,21,2
 vaddfp 18,24,13
 vaddfp 16,19,17
 vmaddfp 27,12,20,25
 vaddfp 14,28,26
 vaddfp 21,30,23
 vaddfp 24,11,15
 vmaddfp 13,18,3,9
 vmaddfp 19,18,18,9
 vaddfp 17,29,27
 vmaddfp 12,14,3,9
 vmaddfp 20,14,14,9
 vmaddfp 25,16,4,13
 vmaddfp 28,16,16,19
 vmaddfp 26,21,4,12
 vmaddfp 30,21,21,20
 vmaddfp 23,24,5,25
 vmaddfp 11,24,24,28
 vmaddfp 15,17,5,26
 vmaddfp 18,17,17,30
 vmaxfp 29,23,6
 vaddfp 27,23,23
 vnmsubfp 14,11,8,11
 vmaxfp 13,15,6
 vaddfp 16,15,15
 vminfp 19,29,7
 vnmsubfp 12,18,8,18
 vminfp 21,13,7
 vsubfp 20,27,19
 vsubfp 25,16,21
 vnmsubfp 24,19,20,14
 vnmsubfp 28,21,25,12
 vcmpgtfp 26,24,22
 vcmpgtfp 17,28,31
 stvx 26,0,7
 vand 30,26,17
 stvx 17,8,7
 vand 10,10,30
 lhz 24,0(6)
 lhz 25,2(6)
 lhz 26,4(6)
 lhz 27,6(6)
 lhz 28,8(6)
 lhz 29,10(6)
 lhz 30,12(6)
 lhz 31,14(6)
 lwz 12,16(6); addi 7,7,32; addi 6,6,20; addi 4,12,64
 bdnz 1b
 vspltisw 0,-1
 vcmpequw. 0,10,0
 li 3,1
 bc 4,24,2f
 li 3,0
2:
 li 0,-16; lvx 20,1,0
 li 0,-32; lvx 21,1,0
 li 0,-48; lvx 22,1,0
 li 0,-64; lvx 23,1,0
 li 0,-80; lvx 24,1,0
 li 0,-96; lvx 25,1,0
 li 0,-112; lvx 26,1,0
 li 0,-128; lvx 27,1,0
 li 0,-144; lvx 28,1,0
 li 0,-160; lvx 29,1,0
 li 0,-176; lvx 30,1,0
 li 0,-192; lvx 31,1,0
 ld 24,-200(1)
 ld 25,-208(1)
 ld 26,-216(1)
 ld 27,-224(1)
 ld 28,-232(1)
 ld 29,-240(1)
 ld 30,-248(1)
 ld 31,-256(1)
 blr
