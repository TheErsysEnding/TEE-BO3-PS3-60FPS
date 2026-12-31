# fig. Made by mk.py from r2_rays/fig/fig.S and fig.c, do not edit here.
 .text
 .globl _start
_start:
 .align 4
 .globl h_fsv
h_fsv:                         # 5efca4 instead of bl 630d74 (r3 object, r4 contents, r5 bones): r21 result, r23 question, r24 flags of the entity (2 = hit locations), r29 = r5, r30 object, r31 entity
 lbz 6,506(31); rlwinm 10,24,0,30,30; ori 10,10,1; cmpwi 6,2; cmpwi 1,10,3; bne 3f; bne 1,3f
 ori 10,10,4                   # only actors with the control function 6aee50 that turns the root only: for them the part pose already asks for both kinds of bones at once
3: mr 4,23; mr 5,31; addi 6,1,152; addi 7,1,164; addi 8,1,280; addi 9,1,248
 bl .fg_test
 cmpwi 3,1; blt 2f; beq 1f
 b a5efd34                     # both results are there: which one is nearer
2: b a5f00e8                   # nothing: end of 5ef8c0
1: mr 3,30; lwz 4,52(23); mr 5,29
 bl a630d74
 b a5efca8
 .align 4
 .globl h_fcl
h_fcl:                         # 191eb4 instead of bl 630d74 (r3 object, r4 contents, r5 bones): r26 = r5, r27 object, r28 question, r29 figure, r30 result, r31 not 0 = hit locations
 cmpwi 31,0; lbz 6,2(29); lbz 7,5(29); li 10,0; beq 3f
 lbz 8,28(29); lwz 9,996(29); li 10,2; xori 6,6,18; or 7,7,8; or 6,6,7; or 6,6,9; cmpwi 6,0; bne 3f
 li 10,6                       # only a normal zombie (as in the part pose): type 18, no ragdoll, no modified body, nothing hanging on its bones
3: mr 4,28; mr 5,29; addi 6,1,176; addi 7,1,188; addi 8,1,268; addi 9,1,236
 bl .fg_test
 cmpwi 3,1; blt 2f; beq 1f
 b a191f44
2: b a192210
1: mr 3,27; lwz 4,52(28); mr 5,26
 bl a630d74
 b a191eb8
 .align 4
 .globl .hit_m
.hit_m:                        # 630288 behind its first instruction (the part hit has its hook there) with a finished list of bones: r3 to r7 as 630288, r8 = list of balls (rounds of 20 bytes: 8 * u16 32 * bone, address), r9 = results (0 = touched), r10 = number | generation of the lists << 8
 mflr 0; std 0,16(1); stdu 1,-416(1); vspltisw 0,0; li 11,112; li 0,12; mtctr 0
4: stvx 0,11,1; addi 11,11,16; bdnz 4b
 clrlwi 0,10,24; stw 10,320(1); mtctr 0; li 12,0; li 11,1
5: lwz 0,0(9); lhz 10,0(8); addi 9,9,4; addi 12,12,1; cmpwi 0,0; srwi 10,10,5; addi 8,8,2; add 10,10,1; bne 7f
 stb 11,112(10)
7: andi. 0,12,7; bne 6f
 addi 8,8,4
6: bdnz 5b
 lwsync                        # was the list still the same while we read the numbers of the bones? (630ba8 has worked for a long time in front of this)
 lwz 0,320(1); lis 9,WORK@ha; lwz 9,WORK@l+4(9); srwi 0,0,8; clrlwi 9,9,8; cmpw 0,9; bne 8f
9: bl 3f; addi 1,1,416; ld 0,16(1); mtlr 0; blr
8: vspltisb 0,1; li 11,112; li 0,12; mtctr 0          # no: every bone, as the original
2: stvx 0,11,1; addi 11,11,16; bdnz 2b
 b 9b
3: stdu 1,-1072(1)
 b a63028c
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

	.text
	.align 2
	.globl .keep
	.globl .same_
	.globl .more
	.globl .build
	.globl .find
	.globl .fg_test
	.align 2
.keep:
	stdu 1,-400(1)
	std 16,272(1)
	addi 16,1,48
	std 17,280(1)
	std 18,288(1)
	std 23,328(1)
	std 19,296(1)
	std 20,304(1)
	std 21,312(1)
	std 22,320(1)
	std 24,336(1)
	std 25,344(1)
	std 26,352(1)
	std 27,360(1)
	std 28,368(1)
	std 29,376(1)
	std 30,384(1)
	std 31,392(1)
	li 9,20
	lwz 24,640(4)
	mr 18,3
	mr 23,3
	mtctr 9
	mr 17,4
	mr 0,16
	li 11,0
	li 10,0
.L2:
	add 9,11,0
	addi 11,11,4
	rldicl 9,9,0,32
	stw 10,0(9)
	bdnz .L2
	cmpwi 7,24,0
	addi 0,23,7168
	stw 0,124(1)
	stw 0,64(1)
	stw 0,84(1)
	stw 0,104(1)
	beq 7,.L4
	addi 20,1,128
	li 25,0
	mr 27,20
	li 21,0
	addi 19,1,64
.L6:
	slwi 9,21,2
	slwi 11,21,4
	slwi 0,25,2
	add 9,9,11
	add 12,17,0
	li 0,0
	stw 0,256(1)
	li 0,8
	lfs 12,256(1)
	mr 22,21
	add 4,9,16
	mtctr 0
	li 29,0
	lis 26,0xbf80
	b .L7
.L59:
	lwz 0,0(5)
	addi 29,29,1
	addi 12,12,4
	sth 0,0(28)
	lfs 0,128(5)
	addi 4,4,2
	stfsx 0,6,31
	lfs 13,256(5)
	stfsx 13,6,3
	lfs 0,384(5)
	stfsx 0,6,30
	lfs 13,512(5)
	stfsx 13,6,11
	bdz .L58
.L7:
	rlwinm 9,29,0,30,31
	add 0,25,29
	slwi 11,9,2
	rlwinm 8,29,4,0,25
	cmplw 7,0,24
	addi 10,11,32
	addi 0,11,16
	add 8,8,20
	extsw 31,11
	addi 11,11,48
	rldicl 5,12,0,32
	rldicl 28,4,0,32
	rldicl 6,8,0,32
	extsw 3,0
	extsw 30,10
	extsw 11,11
	blt 7,.L59
	stwx 26,6,11
	stfsx 12,6,30
	addi 29,29,1
	stfsx 12,6,3
	addi 12,12,4
	stfsx 12,6,31
	addi 4,4,2
	bdnz .L7
.L58:
	lwz 6,12(18)
	cmpwi 7,6,0
	beq 7,.L12
	li 5,0
	addi 7,23,7168
.L14:
	li 9,32
	li 8,0
	mtctr 9
	b .L15
.L16:
	bdz .L19
.L15:
	add 9,8,7
	add 11,8,27
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 8,8,4
	lwz 10,0(9)
	lwz 0,0(11)
	cmpw 7,10,0
	beq 7,.L16
	addi 5,5,2
	addi 7,7,128
	cmplw 7,6,5
	bgt 7,.L14
.L19:
	cmpw 7,6,5
	beq 7,.L60
.L20:
	addi 21,21,1
	slwi 9,5,6
	rldicl 10,19,0,32
	slwi 0,21,3
	addi 9,9,7168
	cmplw 7,0,24
	add 9,23,9
	slwi 11,22,3
	stw 9,0(10)
	addi 25,11,8
	addi 19,19,20
	blt 7,.L6
.L4:
	lwz 5,8(18)
	mr 6,16
	li 3,0
	cmpwi 7,5,0
	li 9,0
	beq 7,.L28
	addi 7,23,5888
.L29:
	li 9,20
	li 8,0
	mtctr 9
	b .L30
.L31:
	bdz .L41
.L30:
	add 9,8,7
	add 11,8,6
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 8,8,4
	lwz 10,0(9)
	lwz 0,0(11)
	cmpw 7,10,0
	beq 7,.L31
	addi 3,3,1
	addi 7,7,80
	cmpw 7,5,3
	bne 7,.L29
	cmpwi 7,3,16
	beq 7,.L22
	slwi 9,3,2
	slwi 0,3,4
	add 9,9,0
.L28:
	li 0,20
	slwi 10,9,2
	li 8,0
	mtctr 0
.L38:
	add 9,8,6
	add 11,23,10
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	addi 8,8,4
	lwz 0,0(9)
	stw 0,5888(11)
	bdnz .L38
	addi 0,3,1
	stw 0,8(18)
	b .L35
.L60:
	addi 7,5,2
	cmplwi 7,7,48
	bgt 7,.L22
.L23:
	li 0,32
	slwi 10,6,6
	li 8,0
	mtctr 0
.L24:
	add 9,8,27
	add 11,23,10
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	addi 8,8,4
	lwz 0,0(9)
	stw 0,7168(11)
	bdnz .L24
	stw 7,12(18)
	b .L20
.L12:
	li 5,0
	li 7,2
	b .L23
.L41:
	addi 0,3,1
.L35:
	rldicl 3,0,0,32
	ld 16,272(1)
	ld 17,280(1)
	ld 18,288(1)
	ld 19,296(1)
	ld 20,304(1)
	ld 21,312(1)
	ld 22,320(1)
	ld 23,328(1)
	ld 24,336(1)
	ld 25,344(1)
	ld 26,352(1)
	ld 27,360(1)
	ld 28,368(1)
	ld 29,376(1)
	ld 30,384(1)
	ld 31,392(1)
	addi 1,1,400
	blr
.L22:
	li 0,0
	b .L35
	.align 2
.same_:
	std 30,-16(1)
	std 31,-8(1)
	lwz 10,16(4)
	mr 30,3
	lwz 11,24(4)
	lwz 0,12(4)
	lwz 9,20(4)
	or 0,0,10
	lwz 10,28(4)
	or 9,9,11
	lwz 11,32(4)
	or 0,0,10
	or 9,9,11
	or 0,0,9
	cmpwi 7,0,0
	bne 7,.L62
	lhz 9,152(4)
	slwi 10,5,7
	lhz 0,128(4)
	slwi 9,9,16
	lwz 11,8(3)
	lwz 8,132(4)
	or 9,9,0
	lbz 7,154(4)
	lwz 0,4(3)
	xor 11,11,8
	or 10,7,10
	xor 9,9,0
	lbz 0,52(3)
	lwz 3,8(4)
	or 9,9,11
	xor 0,0,10
	or 31,0,9
	cmpwi 7,31,0
	bne 7,.L62
	lis 9,0xe1
	slwi 0,7,2
	ori 9,9,14544
	li 10,0
	add 5,3,0
	ori 10,10,40503
	rldicl 7,7,0,32
	lwz 11,0(9)
	addi 4,30,40
	addi 12,30,16
	mtctr 7
	lwz 0,84(11)
	lwz 9,88(11)
	mullw 0,0,10
	add 6,0,9
.L65:
	rldicl 9,3,0,32
	lhz 8,0(4)
	rldicl 7,5,0,32
	lwz 11,0(12)
	addi 3,3,4
	addi 12,12,4
	addi 4,4,2
	lwz 10,0(9)
	addi 5,5,2
	lhz 0,0(7)
	mr 9,10
	xor 8,8,0
	xor 11,11,10
	lwz 0,88(10)
	rlwinm 8,8,0,0xffff
	lwz 10,120(10)
	or 11,31,11
	add 0,6,0
	lwz 7,96(9)
	lwz 6,112(9)
	or 31,8,11
	rlwinm 0,0,7,0xffffffff
	xor 0,0,10
	rlwinm 0,0,11,0xffffffff
	add 0,0,7
	rlwinm 0,0,5,0xffffffff
	xor 6,0,6
	bdnz .L65
	lwz 0,12(30)
	ld 30,-16(1)
	xor 0,6,0
	or 0,31,0
	ld 31,-8(1)
	cntlzw 0,0
	srwi 0,0,5
	rldicl 3,0,0,63
	blr
.L62:
	li 0,0
	ld 30,-16(1)
	ld 31,-8(1)
	rldicl 3,0,0,63
	blr
	.align 2
.more:
	stdu 1,-352(1)
	mflr 0
	std 24,288(1)
	std 30,336(1)
	std 31,344(1)
	std 23,280(1)
	std 25,296(1)
	std 26,304(1)
	std 27,312(1)
	std 28,320(1)
	std 29,328(1)
	std 0,368(1)
	mr 31,3
	lwz 29,0(3)
	mr 24,5
	mr 12,3
	lis 30,WORK@ha
	addi 30,30,WORK@l
	mftb 9
	rldicl 28,30,0,32
	lwz 0,20(28)
	subf 0,0,9
	cmplwi 7,0,39999
	ble 7,.L84
	stw 9,20(28)
	lwsync
	addi 3,1,136
	li 0,32
	mr 7,31
	mr 8,3
	mtctr 0
	li 10,0
.L74:
	add 9,10,7
	add 11,10,8
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	lwz 0,0(9)
	stw 0,0(11)
	bdnz .L74
	lwsync
	rlwinm 23,29,0,31,31
	cmpwi 7,23,0
	bne 7,.L84
	rldicl 9,12,0,32
	lwz 0,0(9)
	cmpw 7,29,0
	beq 7,.L87
.L84:
	ld 0,368(1)
	ld 23,280(1)
	ld 24,288(1)
	mtlr 0
	ld 25,296(1)
	ld 26,304(1)
	ld 27,312(1)
	ld 28,320(1)
	ld 29,328(1)
	ld 30,336(1)
	ld 31,344(1)
	addi 1,1,352
	blr
.L87:
	rldicl 25,6,0,32
	rldicl 26,3,0,32
	rldicl 27,4,0,32
	mr 3,26
	mr 4,27
	mr 5,25
	bl .same_
	cmpwi 7,3,0
	beq 7,.L84
	mr 3,27
	rldicl 4,24,0,32
	addi 5,1,112
	bl a630d74
	nop
	lwsync
	mr 3,26
	mr 4,27
	mr 5,25
	bl .same_
	cmpwi 7,3,0
	beq 7,.L84
	li 0,1
	lwarx 9,0,30
 cmpwi 9,0
 bne- 1f
 stwcx. 0,0,30
 bne- 1f
 li 9,1
 isync
 b 2f
1: li 9,0
2:
	cmpwi 7,9,0
	bne 7,.L80
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,52
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L84
.L80:
	lwz 0,0(31)
	cmpw 7,29,0
	beq 7,.L88
.L82:
	lwsync
	stw 23,0(28)
	b .L84
.L88:
	addi 0,29,1
	stw 0,0(31)
	lwsync
	lwz 0,192(1)
	lwz 9,112(1)
	lwz 11,116(1)
	and 0,24,0
	lwz 10,120(1)
	lwz 8,124(1)
	lwz 7,128(1)
	lwz 6,132(1)
	stw 0,60(31)
	stw 9,88(31)
	stw 11,92(31)
	stw 10,96(31)
	stw 8,100(31)
	stw 7,104(31)
	stw 6,108(31)
	lwsync
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,72
	addi 0,29,2
	rldicl 9,9,0,32
	stw 0,0(31)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L82
	.align 2
.build:
	lis 9,0xe1
	mflr 0
	stdu 1,-1136(1)
	ori 9,9,14544
	stfd 26,1088(1)
	std 0,1152(1)
	addi 0,1,136
	stfd 27,1096(1)
	std 14,944(1)
	std 16,960(1)
	std 17,968(1)
	std 18,976(1)
	std 21,1000(1)
	std 29,1064(1)
	std 31,1080(1)
	std 7,920(1)
	stfd 28,1104(1)
	li 10,0
	stfd 29,1112(1)
	mr 17,3
	stfd 30,1120(1)
	ori 10,10,40503
	stfd 31,1128(1)
	mr 16,5
	std 15,952(1)
	std 19,984(1)
	std 20,992(1)
	std 22,1008(1)
	std 23,1016(1)
	std 24,1024(1)
	std 25,1032(1)
	std 26,1040(1)
	std 27,1048(1)
	std 28,1056(1)
	std 30,1072(1)
	std 0,928(1)
	lwz 11,0(9)
	mr 14,3
	stw 4,912(1)
	lbz 19,154(3)
	li 7,0
	lwz 28,8(3)
	slwi 9,19,2
	lwz 0,84(11)
	lwz 8,88(11)
	add 29,28,9
	stw 6,916(1)
	ld 9,928(1)
	li 11,0
	mullw 0,0,10
	lis 18,WORK@ha
	addi 18,18,WORK@l
	mr 21,9
	li 9,32
	add 31,0,8
	mtctr 9
.L90:
	add 9,11,21
	addi 11,11,4
	rldicl 9,9,0,32
	stw 7,0(9)
	bdnz .L90
	cmpwi 7,19,0
	beq 7,.L92
	ld 0,928(1)
	rldicl 9,19,0,32
	li 5,0
	li 6,0
	mtctr 9
	mr 30,0
.L94:
	add 8,5,28
	add 10,21,5
	rldicl 8,8,0,32
	add 9,6,29
	rldicl 10,10,0,32
	rldicl 9,9,0,32
	add 11,30,6
	lwz 0,0(8)
	addi 5,5,4
	rldicl 11,11,0,32
	stw 0,16(10)
	lhz 7,0(9)
	addi 6,6,2
	sth 7,40(11)
	lwz 9,0(8)
	lwz 0,88(9)
	lwz 11,120(9)
	add 0,31,0
	lwz 10,96(9)
	lwz 8,112(9)
	rlwinm 0,0,7,0xffffffff
	xor 0,0,11
	rlwinm 0,0,11,0xffffffff
	add 0,0,10
	rlwinm 0,0,5,0xffffffff
	xor 31,0,8
	bdnz .L94
.L92:
	lhz 0,152(17)
	slwi 9,16,7
	lhz 11,128(17)
	slwi 0,0,16
	lwz 10,132(17)
	or 9,9,19
	or 0,0,11
	stw 31,148(1)
	stb 9,188(1)
	stw 0,140(1)
	stw 10,144(1)
	lwsync
	cmpwi 7,16,0
	li 12,0
	stw 12,904(1)
	beq 7,.L95
	cmpwi 7,19,0
	beq 7,.L97
	addi 4,1,152
	lwz 20,144(1)
	lis 0,0x3d80
	stw 0,936(1)
	lfs 9,936(1)
	lis 9,0x3f88
	li 24,0
	li 22,0
	stw 9,936(1)
	mr 26,4
	lfs 10,936(1)
	addi 25,1,112
	lis 23,0x4080
.L99:
	rldicl 11,26,0,32
	srw 0,20,24
	rlwinm 0,0,0,31,31
	lwz 9,0(11)
	cmpwi 7,0,0
	lwz 11,88(9)
	lbz 27,188(9)
	bne 7,.L100
	cmpwi 7,27,0
	beq 7,.L100
	rldicl 0,27,0,32
	addi 6,11,36
	slwi 5,22,5
	mtctr 0
.L103:
	rldicl 9,6,0,32
	lwz 0,0(9)
	lfs 0,0(9)
	cmpwi 7,0,0
	beq 7,.L104
	stw 23,936(1)
	lfs 13,936(1)
	addi 0,6,-12
	fcmpu 7,0,13
	addi 9,6,-8
	addi 11,6,-4
	rldicl 10,0,0,32
	rldicl 30,9,0,32
	rldicl 29,11,0,32
	blt 7,.L104
	lwz 7,904(1)
	lfs 11,0(10)
	slwi 9,7,2
	lfs 13,0(30)
	cmplwi 7,7,31
	lfs 12,0(29)
	addi 8,9,512
	addi 0,9,128
	addi 11,9,256
	addi 10,9,384
	extsw 11,11
	extsw 10,10
	extsw 9,9
	extsw 0,0
	extsw 8,8
	add 28,25,9
	add 31,25,0
	add 9,25,11
	addi 12,7,1
	add 11,25,10
	add 10,25,8
	bgt 7,.L107
	fmadds 0,0,9,0
	stfs 11,152(31)
	stfs 13,152(9)
	stfs 12,152(11)
	stw 5,152(28)
	fadds 0,0,10
	stfs 0,152(10)
.L107:
	stw 12,904(1)
.L104:
	addi 6,6,44
	addi 5,5,32
	bdnz .L103
.L100:
	addi 24,24,1
	addi 26,26,4
	cmpw 7,19,24
	beq 7,.L109
	add 22,22,27
	b .L99
.L95:
	cmpwi 7,19,0
	li 0,0
	stb 0,190(1)
	beq 7,.L111
	li 15,0
	lwz 12,904(1)
	addi 4,1,152
	addi 25,1,112
.L113:
	mr 23,4
	li 27,0
	li 28,0
	li 24,1
	li 22,0
.L115:
	rldicl 9,23,0,32
	lwz 4,0(9)
	lwz 0,120(4)
	cmpwi 7,0,0
	beq 7,.L116
	rldicl 9,0,0,32
	li 0,0
	lfs 0,40(9)
	stw 0,936(1)
	lfs 13,936(1)
	fcmpu 7,0,13
	cror 30,28,30
	beq 7,.L116
	lbz 20,32(9)
	lwz 29,80(4)
	cmpwi 7,20,0
	lwz 9,72(9)
	beq 7,.L116
	lis 0,0x3f00
	stw 0,936(1)
	lfs 28,936(1)
	addi 30,9,21
	lis 9,0x3d80
	stw 9,936(1)
	lfs 26,936(1)
	lis 0,0x4188
	li 26,0
	stw 0,936(1)
	lfs 27,936(1)
.L120:
	rldicl 9,30,0,32
	lbz 0,0(9)
	cmpwi 7,0,0
	beq 7,.L121
	rldicl 0,0,0,32
	mtctr 0
	b .L123
.L179:
	li 24,0
	addi 29,29,36
	bdz .L121
.L123:
	rldicl 5,29,0,32
	lwz 11,24(4)
	lbz 9,188(4)
	cmplwi 6,12,31
	lwz 7,24(5)
	slwi 0,7,5
	cmplw 7,9,7
	add 0,0,11
	rldicl 6,0,0,32
	lfs 29,28(6)
	ble 7,.L179
	slwi 9,12,2
	lfs 31,0(6)
	add 7,7,27
	lfs 30,20(5)
	addi 0,9,128
	lfs 1,4(6)
	addi 8,9,512
	lfs 2,8(6)
	addi 11,9,256
	lfs 3,12(6)
	addi 10,9,384
	lfs 8,0(5)
	extsw 0,0
	lfs 9,12(5)
	extsw 11,11
	lfs 0,4(5)
	extsw 10,10
	lfs 10,16(5)
	extsw 8,8
	lfs 11,8(5)
	extsw 9,9
	lfs 4,16(6)
	add 31,25,0
	lwz 0,28(5)
	add 3,25,11
	lfs 12,20(6)
	add 9,25,9
	lfs 13,24(6)
	add 10,25,10
	add 11,25,8
	addi 12,12,1
	slwi 7,7,5
	or 28,28,0
	bgt 6,.L127
	fadds 5,8,9
	stw 7,152(9)
	fadds 7,0,10
	fadds 6,11,30
	fsubs 10,10,0
	fsubs 9,9,8
	fsubs 11,30,11
	fmsubs 5,28,5,4
	fmsubs 7,28,7,12
	fmsubs 6,28,6,13
	fmuls 10,28,10
	fmuls 9,28,9
	fmuls 11,28,11
	fmuls 12,5,1
	fmuls 0,7,2
	fmuls 13,6,31
	fmuls 8,6,3
	fmuls 10,10,10
	fmuls 4,5,3
	fmuls 3,7,3
	fmsubs 12,7,31,12
	fmsubs 0,6,1,0
	fmsubs 13,5,2,13
	fmadds 9,9,9,10
	fsubs 12,12,8
	fsubs 0,0,4
	fsubs 13,13,3
	fmadds 11,11,11,9
	fmuls 10,31,12
	fmuls 9,1,0
	fmuls 8,2,13
	fmadds 11,11,26,11
	fmsubs 0,2,0,10
	fmsubs 13,31,13,9
	fmsubs 12,1,12,8
	fadds 11,11,27
	fmadds 0,29,0,7
	fmadds 13,29,13,6
	fmadds 12,29,12,5
	stfs 11,152(11)
	stfs 0,152(3)
	stfs 13,152(10)
	stfs 12,152(31)
.L127:
	stw 12,904(1)
	addi 29,29,36
	bdnz .L123
.L121:
	addi 26,26,1
	addi 30,30,112
	cmpw 7,20,26
	bne 7,.L120
.L116:
	addi 22,22,1
	lbz 0,188(4)
	addi 23,23,4
	cmplw 7,19,22
	add 27,27,0
	bgt 7,.L115
	lwz 0,912(1)
	and 9,28,0
.L114:
	lhz 0,152(17)
	cmpw 7,0,27
	beq 7,.L180
.L130:
	li 24,0
.L133:
	rldicl 31,14,0,32
	rldicl 29,25,0,32
	subf 0,15,12
	mr 3,31
	mr 4,29
	stb 0,191(1)
	stw 9,196(1)
	stw 28,192(1)
	bl a630100
	nop
	lwz 0,112(1)
	lwz 9,116(1)
	mr 5,29
	stw 0,200(1)
	stw 9,204(1)
	lwz 0,120(1)
	mr 3,31
	lwz 9,124(1)
	li 4,0
	stw 0,208(1)
	stw 9,212(1)
	lwz 0,128(1)
	lwz 9,132(1)
	stw 0,216(1)
	stw 9,220(1)
	bl a630d74
	nop
	lwz 9,112(1)
	lis 0,0x8000
	cmpw 7,9,0
	beq 7,.L181
.L134:
	lwz 4,912(1)
	mr 5,25
	mr 3,31
	bl a630d74
	nop
	lwz 0,112(1)
	lwz 9,116(1)
	stw 0,224(1)
	stw 9,228(1)
	lwz 0,120(1)
	lwz 9,124(1)
	stw 0,232(1)
	stw 9,236(1)
	lwz 0,128(1)
	lwz 9,132(1)
	stw 0,240(1)
	stw 9,244(1)
	lwsync
	addi 3,1,136
	mr 4,31
	rldicl 5,16,0,32
	bl .same_
	cmpwi 7,3,0
	beq 7,.L160
	li 0,1
	lwarx 9,0,18
 cmpwi 9,0
 bne- 1f
 stwcx. 0,0,18
 bne- 1f
 li 9,1
 isync
 b 2f
1: li 9,0
2:
	cmpwi 7,9,0
	bne 7,.L139
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,52
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
.L160:
	ld 0,1152(1)
	ld 14,944(1)
	ld 15,952(1)
	mtlr 0
	ld 16,960(1)
	ld 17,968(1)
	ld 18,976(1)
	ld 19,984(1)
	ld 20,992(1)
	ld 21,1000(1)
	ld 22,1008(1)
	ld 23,1016(1)
	ld 24,1024(1)
	ld 25,1032(1)
	ld 26,1040(1)
	ld 27,1048(1)
	ld 28,1056(1)
	ld 29,1064(1)
	ld 30,1072(1)
	ld 31,1080(1)
	lfd 26,1088(1)
	lfd 27,1096(1)
	lfd 28,1104(1)
	lfd 29,1112(1)
	lfd 30,1120(1)
	lfd 31,1128(1)
	addi 1,1,1136
	blr
.L180:
	cmplwi 7,27,192
	bgt 7,.L130
	cmplwi 7,12,32
	ble 7,.L133
	b .L130
.L109:
	lwz 12,904(1)
	mr 15,12
	stb 12,190(1)
	b .L113
.L139:
	cmpwi 7,24,0
	rldicl 31,18,0,32
	beq 7,.L141
	lwz 0,904(1)
	cmpwi 7,0,0
	beq 7,.L143
	lis 28,0x4c1
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,56
	ori 28,28,42687
	rldicl 30,9,0,32
	li 29,0
	addi 26,1,264
	li 27,0
.L145:
	mr 3,31
	rldicl 4,26,0,32
	bl .keep
	rlwinm 0,3,0,0xff
	stb 3,189(1)
	cmpwi 7,0,0
	bne 7,.L143
	cmpwi 7,29,0
	bne 7,.L141
	mftb 0
	lwz 9,24(31)
	subf 0,9,0
	cmplw 7,0,28
	ble 7,.L141
	mftb 0
	lwz 9,4(31)
	stw 0,24(31)
	addi 9,9,1
	stw 9,4(31)
	lwsync
	li 9,40
	li 7,0
	addi 8,18,768
	mtctr 9
	li 0,0
.L149:
	add 11,7,18
	rldicl 10,8,0,32
	rldicl 11,11,0,32
	sth 0,128(11)
	lwz 9,0(10)
	addi 9,9,1
	stw 9,0(10)
	lwsync
	stb 0,52(10)
	lwsync
	lwz 9,0(10)
	addi 7,7,2
	addi 8,8,128
	addi 9,9,1
	stw 9,0(10)
	bdnz .L149
	stw 27,12(31)
	stw 27,8(31)
	.ifdef STAT
	lwz 9,0(30)
	addi 9,9,1
	stw 9,0(30)
	.endif
	lwsync
	lwz 9,4(31)
	addi 9,9,1
	stw 9,4(31)
	lwsync
	li 29,1
	b .L145
.L141:
	li 0,128
	stw 0,248(1)
.L143:
	li 0,40
	addi 11,18,128
	li 7,0
	mtctr 0
	b .L151
.L152:
	addi 7,7,1
	bdz .L161
.L151:
	rldicl 9,11,0,32
	addi 11,11,2
	lhz 0,0(9)
	cmpwi 7,0,0
	bne 7,.L152
.L154:
	slwi 9,7,7
	addi 9,9,768
	add 8,18,9
	rldicl 6,8,0,32
	lwz 9,0(6)
	addi 9,9,1
	stw 9,0(6)
	lwsync
	li 0,31
	li 10,1
	mtctr 0
	stw 9,136(1)
.L158:
	slwi 9,10,2
	addi 10,10,1
	add 11,9,21
	add 9,9,8
	rldicl 11,11,0,32
	rldicl 9,9,0,32
	lwz 0,0(11)
	stw 0,0(9)
	bdnz .L158
	slwi 9,7,1
	lwz 0,916(1)
	addi 9,9,128
	extsw 9,9
	sthx 0,31,9
	ld 9,920(1)
	stb 7,0(9)
	lwsync
	lwz 9,136(1)
	addi 9,9,1
	stw 9,0(6)
	lwsync
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,48
	li 0,0
	rldicl 9,9,0,32
	stw 0,0(31)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L160
.L181:
	lwz 0,120(1)
	lwz 10,116(1)
	lwz 9,124(1)
	or 10,10,0
	lwz 11,132(1)
	lwz 0,128(1)
	or 10,10,11
	or 9,9,0
	or 9,9,10
	cmpwi 7,9,0
	bne 7,.L134
	li 0,1
	stw 0,248(1)
	b .L134
.L97:
	li 27,0
	li 28,0
	li 24,1
	li 15,0
	li 9,0
	li 12,0
	addi 25,1,112
	stb 19,190(1)
	b .L114
.L111:
	li 27,0
	lwz 12,904(1)
	li 28,0
	li 24,1
	li 15,0
	li 9,0
	addi 25,1,112
	b .L114
.L161:
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,64
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	lwz 7,16(31)
	addi 0,7,1
	cmplwi 7,0,39
	ble 7,.L156
	li 0,0
.L156:
	stw 0,16(31)
	b .L154
	.align 2
.find:
	stdu 1,-208(1)
	mflr 0
	std 20,112(1)
	std 21,120(1)
	std 22,128(1)
	std 23,136(1)
	std 24,144(1)
	std 26,160(1)
	std 25,152(1)
	std 27,168(1)
	std 28,176(1)
	std 29,184(1)
	std 30,192(1)
	std 31,200(1)
	std 0,224(1)
	lwz 0,132(3)
	mr 22,6
	lbz 9,154(3)
	mr 26,5
	mr 21,4
	lwz 10,8(3)
	mr 24,3
	mtctr 9
	add 11,5,0
	mr 20,6
	lis 23,WORK@ha
	addi 23,23,WORK@l
.L183:
	rldicl 9,10,0,32
	rlwinm 11,11,3,0xffffffff
	addi 10,10,4
	lwz 0,0(9)
	add 11,11,0
	bdnz .L183
	lis 0,0x85eb
	addi 31,23,128
	ori 0,0,51819
	li 30,0
	addi 27,23,768
	mullw 0,11,0
	srwi 0,0,17
	ori 25,0,32768
	b .L185
.L186:
	cmpdi 7,30,40
	beq 7,.L199
.L185:
	rldicl 9,31,0,32
	slwi 0,30,7
	mr 28,30
	add 29,0,27
	rldicl 4,24,0,32
	lhz 0,0(9)
	rldicl 5,26,0,32
	rldicl 3,29,0,32
	cmpw 7,25,0
	addi 31,31,2
	addi 30,30,1
	bne 7,.L186
	bl .same_
	cmpwi 7,3,0
	beq 7,.L186
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,60
	mr 0,29
	rldicl 9,9,0,32
	stb 28,0(22)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L189
.L199:
	mftb 11
	rldicl 9,23,0,32
	lwz 0,20(9)
	subf 0,0,11
	cmplwi 7,0,39999
	bgt 7,.L191
	lis 9,WORK@ha
	addi 9,9,WORK@l
	li 0,0
	addi 9,9,68
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
.L189:
	rldicl 3,0,0,32
	ld 0,224(1)
	ld 20,112(1)
	ld 21,120(1)
	mtlr 0
	ld 22,128(1)
	ld 23,136(1)
	ld 24,144(1)
	ld 25,152(1)
	ld 26,160(1)
	ld 27,168(1)
	ld 28,176(1)
	ld 29,184(1)
	ld 30,192(1)
	ld 31,200(1)
	addi 1,1,208
	blr
.L191:
	rldicl 3,24,0,32
	rldicl 4,21,0,32
	rldicl 5,26,0,32
	rldicl 6,25,0,48
	rldicl 7,20,0,32
	stw 11,20(9)
	bl .build
	li 0,0
	b .L189
	.align 2
.fg_test:
	stdu 1,-464(1)
	mflr 0
	std 14,320(1)
	std 15,328(1)
	std 17,344(1)
	std 18,352(1)
	std 19,360(1)
	std 20,368(1)
	std 21,376(1)
	std 24,400(1)
	std 27,424(1)
	std 28,432(1)
	std 16,336(1)
	std 22,384(1)
	std 23,392(1)
	std 25,408(1)
	std 26,416(1)
	std 29,440(1)
	std 30,448(1)
	std 31,456(1)
	std 0,480(1)
	mr 19,9
	lbz 9,154(3)
	mr 28,3
	addi 9,9,-1
	mr 20,8
	cmplwi 7,9,5
	mr 21,4
	mr 15,5
	mr 18,6
	mr 17,7
	mr 27,10
	mr 14,8
	stw 19,308(1)
	lis 24,WORK@ha
	addi 24,24,WORK@l
	bgt 7,.L204
	lwz 10,16(3)
	lwz 11,24(3)
	lwz 0,12(3)
	lwz 9,20(3)
	or 0,0,10
	lwz 10,28(3)
	or 9,9,11
	lwz 11,32(3)
	or 0,0,10
	or 9,9,11
	or 0,0,9
	cmpwi 7,0,0
	bne- 7,.L204
	rldicl 23,3,0,32
	mr 3,23
	bl a68c7cc
	nop
	cmpwi 7,3,0
	bne- 7,.L204
	addis 9,28,0xfdd3
	addi 0,24,256
	addi 9,9,8096
	rldicl 11,24,0,32
	srwi 9,9,5
	rldicl 22,27,63,63
	mulli 9,9,205
	rlwinm 9,9,0,23,31
	lwz 16,4(11)
	add 0,0,9
	rldicl 25,0,0,32
	lbz 9,0(25)
	slwi 9,9,7
	addi 9,9,768
	add 3,24,9
	rldicl 30,3,0,32
	lwz 26,0(30)
	lwsync
	rlwinm 0,26,0,31,31
	cmpwi 7,0,0
	bne 7,.L283
	lhz 0,152(28)
	addi 31,3,40
	lhz 9,128(28)
	addi 3,3,16
	slwi 0,0,16
	lbz 7,154(28)
	lwz 10,4(30)
	or 0,0,9
	lwz 11,8(30)
	lwz 8,132(28)
	slwi 9,22,7
	xor 10,10,0
	lbz 0,52(30)
	xor 11,11,8
	lwz 12,8(28)
	or 9,7,9
	or 10,10,11
	xor 0,0,9
	or 29,0,10
	cmpwi 7,29,0
	beq 7,.L289
.L283:
	rldicl 31,22,0,32
	lwz 4,52(21)
	mr 6,25
	mr 3,23
	mr 5,31
	bl .find
	cmpwi 7,3,0
	beq 7,.L204
	rldicl 30,3,0,32
	lwz 26,0(30)
	lwsync
	rlwinm 0,26,0,31,31
	cmpwi 7,0,0
	beq 7,.L290
.L204:
	li 30,1
.L224:
	ld 0,480(1)
	rldicl 3,30,0,32
	ld 14,320(1)
	ld 15,328(1)
	mtlr 0
	ld 16,336(1)
	ld 17,344(1)
	ld 18,352(1)
	ld 19,360(1)
	ld 20,368(1)
	ld 21,376(1)
	ld 22,384(1)
	ld 23,392(1)
	ld 24,400(1)
	ld 25,408(1)
	ld 26,416(1)
	ld 27,424(1)
	ld 28,432(1)
	ld 29,440(1)
	ld 30,448(1)
	ld 31,456(1)
	addi 1,1,464
	blr
.L290:
	mr 5,31
	mr 3,30
	mr 4,23
	bl .same_
	cmpwi 7,3,0
	beq 7,.L204
.L213:
	lwz 10,112(30)
	rlwinm 0,16,0,31,31
	lwz 5,52(21)
	rlwinm 9,10,0,24,24
	or 0,0,9
	lwz 9,56(30)
	cmpwi 7,0,0
	bne- 7,.L204
	and 11,5,9
	lwz 0,60(30)
	cmpw 7,11,0
	beq 7,.L291
	cmpwi 6,11,0
	bne 6,.L221
	rlwinm 0,10,0,31,31
	cmpwi 7,0,0
	beq 7,.L221
	lis 0,0x8000
	stw 11,116(1)
	stw 0,112(1)
	stw 11,132(1)
	stw 11,128(1)
	stw 11,124(1)
	stw 11,120(1)
.L220:
	rlwinm 0,27,0,29,29
	cmpwi 7,0,0
	beq 7,.L225
	lwz 9,64(30)
	lwz 0,112(1)
	or 0,0,9
	stw 0,112(1)
	lwz 9,68(30)
	lwz 0,116(1)
	or 0,0,9
	stw 0,116(1)
	lwz 9,72(30)
	lwz 0,120(1)
	or 0,0,9
	stw 0,120(1)
	lwz 9,76(30)
	lwz 0,124(1)
	or 0,0,9
	stw 0,124(1)
	lwz 9,80(30)
	lwz 0,128(1)
	or 0,0,9
	stw 0,128(1)
	lwz 9,84(30)
	lwz 0,132(1)
	or 0,0,9
	stw 0,132(1)
.L227:
	lbz 31,53(30)
	lbz 10,54(30)
	slwi 9,31,4
	lbz 11,55(30)
	slwi 0,31,6
	add 9,9,0
	addi 9,9,5888
	add 6,24,9
	beq 6,.L229
	mr 25,11
.L231:
	lwsync
	lwz 0,0(30)
	cmpw 7,26,0
	bne- 7,.L204
	rlwinm 26,10,0,0xff
	lwz 5,44(28)
	addi 6,6,-80
	addi 0,26,7
	cmpwi 7,5,0
	add 0,11,0
	stw 6,304(1)
	srwi 0,0,3
	stw 0,300(1)
	beq 7,.L233
	cmpwi 7,31,0
	bne 7,.L292
.L233:
	rlwinm 0,27,0,31,31
	cmpwi 7,0,0
	beq 7,.L237
	rldicl 29,15,0,32
	addi 4,1,112
	mr 3,29
	bl a38bec4
	nop
.L239:
	rlwinm 0,27,0,29,29
	lfs 0,0(20)
	stfs 0,0(19)
	rldicl 20,14,0,32
	cmpwi 7,0,0
	lwz 5,44(28)
	bne 7,.L240
	cmpwi 7,22,0
	beq 7,.L240
	cmpwi 7,25,0
	li 30,0
	bne 7,.L293
.L245:
	rlwinm 0,27,0,31,31
	cmpwi 7,0,0
	beq 7,.L246
	mr 3,29
	addi 4,1,136
	bl a38bec4
	nop
.L248:
	lwz 5,44(28)
	li 25,0
	b .L249
.L289:
	lis 10,0xe1
	slwi 0,7,2
	ori 10,10,14544
	li 8,0
	add 4,12,0
	ori 8,8,40503
	rldicl 7,7,0,32
	lwz 9,0(10)
	mtctr 7
	addi 11,9,84
	addi 9,9,88
	rldicl 11,11,0,32
	rldicl 9,9,0,32
	lwz 0,0(11)
	lwz 10,0(9)
	mullw 0,0,8
	add 5,0,10
.L210:
	rldicl 9,12,0,32
	rldicl 11,3,0,32
	rldicl 7,31,0,32
	rldicl 6,4,0,32
	addi 12,12,4
	lwz 0,0(9)
	addi 3,3,4
	lwz 8,0(11)
	addi 31,31,2
	mr 10,0
	lhz 11,0(7)
	xor 8,8,0
	lhz 9,0(6)
	addi 4,4,2
	xor 11,11,9
	or 8,29,8
	lwz 0,88(10)
	rlwinm 11,11,0,0xffff
	lwz 9,120(10)
	add 0,5,0
	lwz 7,96(10)
	or 29,11,8
	rlwinm 0,0,7,0xffffffff
	xor 0,0,9
	lwz 9,112(10)
	rlwinm 0,0,11,0xffffffff
	add 0,0,7
	rlwinm 0,0,5,0xffffffff
	xor 5,0,9
	bdnz .L210
	lwz 0,12(30)
	xor 0,5,0
	or 0,29,0
	cmpwi 7,0,0
	beq+ 7,.L213
	b .L283
.L240:
	li 30,0
.L249:
	cmpwi 7,5,0
	beq- 7,.L224
	cmpwi 7,31,0
	bne 7,.L294
.L251:
	li 31,0
.L262:
	lwsync
	addi 9,24,4
	rldicl 9,9,0,32
	lwz 0,0(9)
	cmpw 7,16,0
	bne- 7,.L295
.L269:
	rlwinm 0,30,0,31,31
	cmpwi 7,0,0
	bne 7,.L296
.L274:
	cmpwi 7,31,0
	bne 7,.L297
.L276:
	or 0,30,31
	li 30,2
	cmpwi 7,0,0
	bne 7,.L224
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,36
	li 30,0
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L224
.L221:
	mr 3,30
	mr 4,23
	rldicl 5,5,0,32
	rldicl 6,22,0,63
	li 30,1
	bl .more
	b .L224
.L291:
	lwz 9,88(30)
	cmpwi 6,11,0
	stw 9,112(1)
	lwz 0,92(30)
	stw 0,116(1)
	lwz 9,96(30)
	stw 9,120(1)
	lwz 0,100(30)
	stw 0,124(1)
	lwz 9,104(30)
	stw 9,128(1)
	lwz 0,108(30)
	stw 0,132(1)
	b .L220
.L229:
	li 25,0
	b .L231
.L225:
	cmpwi 7,22,0
	beq 7,.L227
	lwz 0,64(30)
	stw 0,136(1)
	lwz 9,68(30)
	stw 9,140(1)
	lwz 0,72(30)
	stw 0,144(1)
	lwz 9,76(30)
	stw 9,148(1)
	lwz 0,80(30)
	stw 0,152(1)
	lwz 9,84(30)
	stw 9,156(1)
	b .L227
.L237:
	rldicl 29,15,0,32
	mr 4,23
	mr 3,29
	addi 5,1,112
	bl a116a20
	nop
	b .L239
.L294:
	lwz 0,300(1)
	addi 29,1,160
	rldicl 5,5,0,32
	lwz 6,304(1)
	rldicl 8,0,0,57
	rldicl 3,18,0,32
	rldicl 4,17,0,32
	mr 7,29
	bl .balls
	nop
	cmpwi 7,3,0
	beq 7,.L251
	cmpwi 7,26,0
	beq 7,.L254
	lwz 0,160(1)
	addi 11,1,164
	cmpwi 7,0,0
	rldicl 0,26,0,32
	mtctr 0
	bne 7,.L258
	b .L256
.L259:
	lwz 0,0(9)
	cmpwi 7,0,0
	beq 7,.L256
.L258:
	rldicl 9,11,0,32
	addi 11,11,4
	bdnz .L259
.L254:
	li 31,0
.L261:
	cmpwi 7,25,0
	beq 7,.L262
	slwi 9,26,2
	rldicl 0,25,0,32
	add 9,9,29
	mtctr 0
	rldicl 11,9,0,32
	addi 7,9,4
	lwz 0,0(11)
	cmpwi 7,0,0
	beq 7,.L264
.L268:
	rldicl 9,7,0,32
	addi 7,7,4
	bdz .L262
	lwz 0,0(9)
	cmpwi 7,0,0
	bne 7,.L268
.L264:
	ori 30,30,1
	b .L262
.L292:
	rldicl 0,0,0,32
	rldicl 7,6,0,32
	mtctr 0
.L236:
	rldicl 9,7,0,32
	addi 7,7,20
	lhz 8,12(9)
	lhz 10,0(9)
	lhz 11,4(9)
	lhz 0,8(9)
	dcbt 5,10
	dcbt 5,11
	dcbt 5,0
	dcbt 5,8
	bdnz .L236
	b .L233
.L297:
	cmpwi 7,31,2
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,40
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	beq- 7,.L298
	slwi 10,16,8
	lwz 6,60(21)
	mr 3,23
	lwz 7,308(1)
	or 10,26,10
	lwz 8,304(1)
	rldicl 4,18,0,32
	rldicl 5,17,0,32
	rldicl 10,10,0,32
	addi 9,1,160
	bl .hit_m
	nop
	b .L276
.L296:
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,44
	mr 7,20
	rldicl 9,9,0,32
	mr 3,23
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	rldicl 4,18,0,32
	lwz 6,52(21)
	rldicl 5,17,0,32
	bl a630ba8
	nop
	b .L274
.L246:
	mr 3,29
	mr 4,23
	addi 5,1,136
	bl a116a20
	nop
	b .L248
.L293:
	mr 3,23
	lwz 6,52(21)
	rldicl 4,18,0,32
	rldicl 5,17,0,32
	mr 7,20
	li 30,2
	bl a630ba8
	nop
	b .L245
.L256:
	li 31,1
	b .L261
.L295:
	srawi 9,25,31
	xor 0,9,25
	subf 0,0,9
	neg 9,26
	srwi 0,0,31
	rlwinm 31,9,2,30,30
	or 30,30,0
	b .L269
.L298:
	mr 3,23
	lwz 6,60(21)
	rldicl 4,18,0,32
	lwz 7,308(1)
	rldicl 5,17,0,32
	bl a630288
	nop
	b .L276
