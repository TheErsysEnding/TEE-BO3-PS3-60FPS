# pose (which bones does a ray need: remembered per object; one pose calculation instead of two for a zombie on the server). Made by mkfire.py from pose/pose.S and pose.c, do not edit here.
 .text
 .globl _start
_start:
 .align 4
 .globl .o_hit
.o_hit:                        # the originals: first instruction, then the rest
 stdu 1,-192(1)
 b a630104
 .globl .o_geo
.o_geo:
 stdu 1,-176(1)
 b a630d78
 .globl h_svpose
h_svpose:                      # 5efcb4 instead of bl 38bec4: r3 entity, r4 bits, r30 object, r24 flags of the entity (2 = the hit locations are asked for next)
 lbz 5,506(3); andi. 6,24,2; cmpwi 1,5,2; beq 1f; bne 1,1f
 mflr 0; std 0,16(1); stdu 1,-128(1); std 3,112(1); std 4,120(1)
 mr 3,30
 bl .pb_both
 ld 3,112(1); ld 4,120(1); addi 1,1,128; ld 0,16(1); mtlr 0
1: b a38bec4
 .globl h_clpose
h_clpose:                      # 191ec8 instead of bl 116a20: r3 entity, r4 object, r5 bits, r31 not 0 = the hit locations are asked for next
 cmpwi 31,0; lbz 6,2(3); lbz 7,5(3); beq 1f           # only for a normal zombie: type 18, no ragdoll (+5), no modified body (+28), nothing hanging on its bones (+996).
 lbz 8,28(3); lwz 9,996(3); xori 6,6,18; or 7,7,8; or 6,6,7; or 6,6,9; cmpwi 6,0; bne 1f        # Then the steps in front of the calculation work once per bone only
 mflr 0; std 0,16(1); stdu 1,-144(1); std 3,112(1); std 4,120(1); std 5,128(1)
 mr 3,4; mr 4,5
 bl .pb_both
 ld 3,112(1); ld 4,120(1); ld 5,128(1); addi 1,1,144; ld 0,16(1); mtlr 0
1: b a116a20

	.text
	.align 2
	.globl .same
	.globl .key
	.globl .slot
	.globl .pb_par
	.globl .store
	.globl .look
	.globl .pb_geo
	.globl .pb_hit
	.globl .pb_both
	.align 2
.same:
	std 28,-32(1)
	std 30,-16(1)
	std 29,-24(1)
	std 31,-8(1)
	lhz 0,152(4)
	mr 30,3
	lhz 9,128(4)
	li 28,0
	slwi 0,0,16
	lwz 7,4(3)
	lbz 11,76(3)
	or 0,0,9
	lwz 6,8(3)
	lwz 10,132(4)
	lwz 8,16(3)
	xor 0,0,7
	lwz 9,12(4)
	xor 6,6,10
	lbz 31,154(4)
	xor 8,8,9
	lwz 10,20(3)
	lwz 9,24(3)
	xor 11,31,11
	lwz 5,20(4)
	or 0,0,8
	lwz 7,16(4)
	or 11,11,6
	xor 9,9,5
	lwz 12,8(4)
	xor 10,10,7
	or 0,0,9
	or 11,11,10
	or 3,11,0
	cmpwi 7,3,0
	bne 7,.L4
	slwi 0,31,2
	rldicl 31,31,0,32
	addi 4,30,64
	mtctr 31
	add 5,12,0
	addi 6,30,40
	li 31,0
.L5:
	rldicl 9,12,0,32
	lhz 10,0(4)
	rldicl 7,5,0,32
	lwz 11,0(6)
	addi 12,12,4
	addi 6,6,4
	addi 4,4,2
	lwz 8,0(9)
	addi 5,5,2
	lhz 0,0(7)
	mr 9,8
	xor 10,10,0
	xor 11,11,8
	lwz 0,0(8)
	rlwinm 10,10,0,0xffff
	lwz 8,88(8)
	or 11,3,11
	add 0,31,0
	lwz 7,120(9)
	or 3,10,11
	rlwinm 0,0,7,0xffffffff
	xor 0,0,8
	rlwinm 0,0,11,0xffffffff
	add 31,0,7
	bdnz .L5
	lwz 0,12(30)
	xor 0,31,0
	or 0,3,0
	srawi 11,0,31
	xor 9,11,0
	subf 9,11,9
	addi 9,9,-1
	srwi 28,9,31
.L4:
	rldicl 3,28,0,63
	ld 29,-24(1)
	ld 28,-32(1)
	ld 30,-16(1)
	ld 31,-8(1)
	blr
	.align 2
.key:
	std 30,-16(1)
	lbz 30,154(4)
	li 10,1
	std 29,-24(1)
	slwi 0,30,2
	lwz 29,8(4)
	std 27,-40(1)
	std 28,-32(1)
	mr 27,3
	mr 12,3
	add 28,29,0
	std 31,-8(1)
.L12:
	slwi 11,10,2
	addi 0,10,1
	add 11,11,12
	cmplwi 7,0,19
	rldicl 11,11,0,32
	subfic 0,10,19
	li 9,0
	rldicl 0,0,0,32
	stw 9,0(11)
	mtctr 0
	bgt- 7,.L29
.L14:
	addi 10,10,1
	bdz .L30
.L13:
	addi 0,10,-7
	cmplwi 7,0,2
	bgt 7,.L12
	addi 10,10,1
	bdnz .L13
.L30:
	addi 0,30,-1
	li 9,0
	cmplwi 7,0,5
	stb 9,76(3)
	bgt 7,.L22
	cmpwi 7,30,0
	li 31,0
	beq 7,.L21
	rldicl 0,30,0,32
	li 5,0
	li 6,0
	mtctr 0
.L20:
	add 9,5,29
	add 7,12,5
	rldicl 9,9,0,32
	add 10,6,28
	rldicl 7,7,0,32
	rldicl 10,10,0,32
	add 11,27,6
	lwz 0,0(9)
	addi 5,5,4
	rldicl 11,11,0,32
	mr 9,0
	stw 0,40(7)
	lhz 8,0(10)
	addi 6,6,2
	sth 8,64(11)
	lwz 0,0(9)
	lwz 11,88(9)
	add 0,31,0
	lwz 10,120(9)
	rlwinm 0,0,7,0xffffffff
	xor 0,0,11
	rlwinm 0,0,11,0xffffffff
	add 31,0,10
	bdnz .L20
.L21:
	lwz 0,12(4)
	stw 0,16(3)
	lwz 9,16(4)
	stw 9,20(3)
	lwz 0,20(4)
	stw 31,12(3)
	stw 0,24(3)
	stb 30,76(3)
	lhz 0,152(4)
	lhz 9,128(4)
	slwi 0,0,16
	or 0,0,9
	stw 0,4(3)
	lwz 9,132(4)
	stw 9,8(3)
.L22:
	ld 27,-40(1)
	ld 28,-32(1)
	ld 29,-24(1)
	ld 30,-16(1)
	ld 31,-8(1)
	blr
.L29:
	li 0,1
	mtctr 0
	b .L14
	.align 2
.slot:
	stdu 1,-128(1)
	mflr 0
	std 31,120(1)
	mr 31,3
	std 30,112(1)
	std 0,144(1)
	lis 9,WORK@ha
	addi 9,9,WORK@l
	rldicl 9,9,0,32
	.ifdef SWITCH
	lwz 0,0(9)
	.else
	li 0,1
	.endif
	cmpwi 7,0,0
	lbz 0,154(31)
	bne 7,.L42
.L32:
	li 3,0
.L39:
	ld 0,144(1)
	rldicl 3,3,0,32
	ld 30,112(1)
	ld 31,120(1)
	mtlr 0
	addi 1,1,128
	blr
.L42:
	rlwinm 30,0,0,0xff
	addi 0,30,-1
	cmplwi 7,0,5
	bgt 7,.L32
	lhz 0,152(31)
	cmplwi 7,0,96
	bgt 7,.L32
	bl a68c7cc
	nop
	cmpwi 7,3,0
	bne 7,.L32
	lwz 0,12(31)
	rldicl 30,30,0,32
	lwz 9,16(31)
	lwz 11,20(31)
	mtctr 30
	add 0,0,9
	lwz 3,8(31)
	add 0,0,11
.L37:
	rldicl 9,3,0,32
	rlwinm 11,0,3,0xffffffff
	addi 3,3,4
	lwz 0,0(9)
	add 0,11,0
	bdnz .L37
	lis 9,0x85eb
	lis 11,WORK@ha
	addi 11,11,WORK@l
	ori 9,9,51819
	mullw 9,0,9
	rldicl 9,9,48,58
	slwi 9,9,7
	addi 9,9,128
	add 3,11,9
	b .L39
	.align 2
.pb_par:
	stdu 1,-192(1)
	mflr 0
	std 29,168(1)
	std 31,184(1)
	std 22,112(1)
	std 23,120(1)
	std 24,128(1)
	std 25,136(1)
	std 26,144(1)
	std 27,152(1)
	std 28,160(1)
	std 30,176(1)
	std 0,208(1)
	lwz 0,12(4)
	mr 31,4
	lwz 9,16(4)
	rldicl 29,3,0,32
	lwz 11,20(4)
	or 0,0,9
	lwz 26,0(4)
	lwz 27,4(4)
	or 0,0,11
	lwz 28,8(4)
	cmpwi 7,0,0
	beq 7,.L64
.L44:
	mr 3,29
	rldicl 4,31,0,32
	bl a633204
	nop
.L62:
	ld 0,208(1)
	ld 22,112(1)
	ld 23,120(1)
	mtlr 0
	ld 24,128(1)
	ld 25,136(1)
	ld 26,144(1)
	ld 27,152(1)
	ld 28,160(1)
	ld 29,168(1)
	ld 30,176(1)
	ld 31,184(1)
	addi 1,1,192
	blr
.L64:
	mr 3,29
	bl .slot
	cmpwi 7,3,0
	mr 25,3
	beq 7,.L44
	rldicl 3,3,0,32
	lwz 24,0(25)
	lwsync
	rlwinm 0,24,0,31,31
	cmpwi 7,0,0
	bne 7,.L44
	mr 4,29
	bl .same
	cmpwi 7,3,0
	beq 7,.L44
	lbz 5,79(25)
	addi 6,25,80
	li 22,0
	srwi 0,5,3
	li 23,0
	cmpwi 7,0,0
	li 12,0
	li 3,0
	beq 7,.L51
	lwz 22,28(25)
	lwz 23,32(25)
	lwz 12,36(25)
	xor 0,26,22
	xor 9,27,23
	xor 11,28,12
	or 0,0,9
	or 0,0,11
	srawi 11,0,31
	xor 9,11,0
	subf 9,11,9
	addi 9,9,-1
	srwi 3,9,31
.L51:
	li 4,0
.L52:
	rlwinm 0,5,0,31,31
	cmpwi 1,4,2
	cmpwi 7,0,0
	srwi 5,5,1
	addi 4,4,1
	beq 7,.L53
	lwz 9,4(6)
	lwz 8,8(6)
	lwz 7,12(6)
	or 0,22,9
	or 11,23,8
	xor 9,26,9
	xor 8,27,8
	or 10,12,7
	or 9,9,8
	xor 7,28,7
	xor 0,26,0
	xor 11,27,11
	or 9,9,7
	or 0,0,11
	xor 10,28,10
	cmpwi 7,9,0
	or 0,0,10
	cmpwi 6,0,0
	beq 7,.L55
	beq 6,.L55
.L53:
	addi 6,6,16
	bne 1,.L52
	lwsync
	cmpwi 7,3,0
	beq 7,.L44
	lwz 0,0(25)
	cmpw 7,24,0
	bne 7,.L44
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,24
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L62
.L55:
	li 3,1
	b .L53
	.align 2
.store:
	stdu 1,-288(1)
	mflr 0
	std 29,264(1)
	mr 29,3
	std 0,304(1)
	li 0,6
	std 14,144(1)
	std 23,216(1)
	mtctr 0
	std 24,224(1)
	std 25,232(1)
	std 26,240(1)
	std 27,248(1)
	std 28,256(1)
	std 31,280(1)
	mr 3,4
	mr 28,7
	mr 31,6
	mr 14,5
	mr 23,29
	mr 26,6
	mr 27,7
	mr 24,29
	mr 25,7
	li 10,0
	addi 4,1,112
	std 15,152(1)
	std 16,160(1)
	std 17,168(1)
	std 18,176(1)
	std 19,184(1)
	std 20,192(1)
	std 21,200(1)
	std 22,208(1)
	std 30,272(1)
.L66:
	add 9,10,26
	add 11,10,4
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	lwz 0,0(9)
	stw 0,0(11)
	bdnz .L66
	rldicl 30,3,0,32
	mr 3,30
	bl a633204
	nop
	lwz 20,8(31)
	lwz 16,0(31)
	lwz 18,4(31)
	lwz 15,112(1)
	lwz 17,116(1)
	lwz 19,120(1)
	lwz 21,124(1)
	lwz 22,128(1)
	lwz 31,132(1)
	lwsync
	lbz 0,76(28)
	rldicl 3,27,0,32
	cmpwi 7,0,0
	bne 7,.L105
.L91:
	ld 0,304(1)
	ld 14,144(1)
	ld 15,152(1)
	mtlr 0
	ld 16,160(1)
	ld 17,168(1)
	ld 18,176(1)
	ld 19,184(1)
	ld 20,192(1)
	ld 21,200(1)
	ld 22,208(1)
	ld 23,216(1)
	ld 24,224(1)
	ld 25,232(1)
	ld 26,240(1)
	ld 27,248(1)
	ld 28,256(1)
	ld 29,264(1)
	ld 30,272(1)
	ld 31,280(1)
	addi 1,1,288
	blr
.L105:
	mr 4,30
	bl .same
	cmpwi 7,3,0
	beq 7,.L91
	lis 10,WORK@ha
	addi 10,10,WORK@l
	li 11,1
	addi 9,10,4
	lwarx 0,0,9
 cmpwi 0,0
 bne- 1f
 stwcx. 11,0,9
 bne- 1f
 li 0,1
 isync
 b 2f
1: li 0,0
2:
	cmpwi 7,0,0
	beq 7,.L106
	lwz 5,0(29)
	addi 0,5,1
	stw 0,0(29)
	lwsync
	lbz 0,76(29)
	li 7,1
	lbz 9,76(28)
	xor 0,0,9
	rlwinm 6,0,0,0xff
.L73:
	slwi 9,7,2
	addi 0,7,1
	add 11,25,9
	add 9,24,9
	rldicl 11,11,0,32
	rldicl 9,9,0,32
	cmplwi 7,0,19
	subfic 10,7,19
	lwz 8,0(11)
	rldicl 10,10,0,32
	lwz 0,0(9)
	mtctr 10
	xor 0,0,8
	or 6,6,0
	bgt- 7,.L107
.L75:
	addi 7,7,1
	bdz .L108
.L74:
	addi 0,7,-7
	cmplwi 7,0,2
	bgt 7,.L73
	addi 7,7,1
	bdnz .L74
.L108:
	cmpwi 7,6,0
	li 8,1
	bne 7,.L79
.L77:
	cmpwi 7,14,0
	beq 7,.L83
	lbz 6,78(29)
	li 0,0
	cmpwi 7,6,2
	beq 7,.L87
	addi 0,6,1
.L87:
	slwi 9,6,4
	stb 0,78(29)
	addi 9,9,80
	rldicl 11,23,0,32
	extsw 0,9
	add 9,23,9
	addi 8,9,4
	stwx 14,11,0
.L88:
	li 10,0
.L89:
	add 9,10,26
	add 11,10,8
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	cmpwi 7,10,8
	addi 10,10,4
	lwz 0,0(9)
	stw 0,0(11)
	bne 7,.L89
	xor 11,17,18
	lbz 8,79(29)
	xor 0,15,16
	xor 9,19,20
	or 0,0,11
	or 9,9,22
	or 0,0,21
	li 10,-2
	or 0,0,31
	rlwnm 10,10,6,0xffffffff
	or 9,9,0
	and 10,10,8
	srawi 0,9,31
	lis 8,WORK@ha
	addi 8,8,WORK@l
	xor 11,0,9
	addi 9,8,12
	subf 11,0,11
	rldicl 9,9,0,32
	addi 11,11,-1
	srwi 11,11,31
	slw 11,11,6
	or 10,10,11
	stb 10,79(29)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	lwsync
	addi 0,5,2
	stw 0,0(29)
	lwsync
	rldicl 8,8,0,32
	li 0,0
	stw 0,4(8)
	b .L91
.L106:
	addi 9,10,20
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L91
.L79:
	slwi 9,8,2
	addi 10,8,1
	add 11,25,9
	add 9,24,9
	rldicl 11,11,0,32
	rldicl 9,9,0,32
	subfic 0,8,19
	cmplwi 7,10,19
	rldicl 0,0,0,32
	lwz 10,0(11)
	mtctr 0
	stw 10,0(9)
	bgt- 7,.L109
.L81:
	addi 8,8,1
	bdz .L110
	addi 0,8,-7
	cmplwi 7,0,2
	ble 7,.L81
	b .L79
.L83:
	li 0,1
	addi 8,23,28
	li 6,3
	stb 0,77(29)
	b .L88
.L110:
	li 0,0
	stw 0,80(29)
	stw 0,96(29)
	stw 0,112(29)
	lbz 9,76(28)
	stb 0,77(29)
	stb 9,76(29)
	stb 0,79(29)
	stb 0,78(29)
	b .L77
.L107:
	li 0,1
	mtctr 0
	b .L75
.L109:
	li 0,1
	mtctr 0
	b .L81
	.align 2
.look:
	mfcr 12
	stdu 1,-304(1)
	std 24,240(1)
	std 26,256(1)
	std 28,272(1)
	std 29,280(1)
	std 30,288(1)
	std 31,296(1)
	mr 24,5
	std 25,248(1)
	std 27,264(1)
	mr 28,3
	mr 29,4
	mr 26,24
	stw 12,312(1)
	mflr 0
	std 0,320(1)
	bl .slot
	cmpwi 3,3,0
	mr 31,3
	mr 30,3
	beq 3,.L135
	addi 27,3,28
	lwz 25,0(31)
	rldicl 3,3,0,32
	lwsync
	rlwinm 0,25,0,31,31
	cmpwi 4,29,0
	cmpwi 7,0,0
	bne 7,.L114
	mr 4,28
	bl .same
	cmpwi 7,3,0
	beq 7,.L114
	beq 4,.L117
	mr 9,31
	li 11,3
	lwzu 0,80(9)
	cmpw 7,29,0
	beq 7,.L121
	mr 9,31
	li 11,2
	lwzu 0,96(9)
	cmpw 7,29,0
	beq 7,.L121
	mr 9,31
	li 11,1
	lwzu 0,112(9)
	cmpw 7,29,0
	beq 7,.L121
	addi 9,31,128
	li 11,0
.L121:
	cmpwi 7,11,0
	addi 27,9,4
	bne 7,.L138
.L114:
	addi 3,1,112
	mr 4,28
	bl .key
	lwsync
	bne 4,.L139
.L130:
	rldicl 31,26,0,32
	mr 3,28
	mr 4,31
	bl .o_hit
	nop
.L132:
	beq 3,.L134
	rldicl 3,30,0,32
	mr 4,28
	rldicl 5,29,0,32
	mr 6,31
	addi 7,1,112
	bl .store
.L134:
	lwz 12,312(1)
	ld 0,320(1)
	ld 24,240(1)
	mtcrf 16,12
	ld 25,248(1)
	mtlr 0
	ld 26,256(1)
	mtcrf 8,12
	ld 27,264(1)
	ld 28,272(1)
	ld 29,280(1)
	ld 30,288(1)
	ld 31,296(1)
	addi 1,1,304
	blr
.L139:
	rldicl 31,26,0,32
	mr 3,28
	rldicl 4,29,0,32
	mr 5,31
	bl .o_geo
	nop
	b .L132
.L117:
	lbz 11,77(31)
	cmpwi 7,11,0
	beq 7,.L114
.L138:
	addi 9,27,8
	lwz 10,0(27)
	addi 11,27,4
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	lwz 8,0(9)
	lwz 11,0(11)
	lwsync
	lwz 0,0(31)
	cmpw 7,25,0
	bne 7,.L114
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,8
	li 0,0
	rldicl 9,9,0,32
	stw 10,0(24)
	stw 0,12(26)
	stw 11,4(26)
	stw 8,8(26)
	stw 0,20(26)
	stw 0,16(26)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L134
.L135:
	cmpwi 4,29,0
	beq 4,.L130
	b .L139
	.align 2
.pb_geo:
	mr 11,4
	mflr 0
	stdu 1,-112(1)
	cmpwi 7,11,0
	std 0,128(1)
	mr 9,5
	mr 0,3
	li 4,0
	rldicl 3,3,0,32
	rldicl 5,5,0,32
	beq 7,.L141
	ld 0,128(1)
	rldicl 4,11,0,32
	addi 1,1,112
	mtlr 0
	b .look
.L141:
	rldicl 3,0,0,32
	rldicl 5,9,0,32
	bl .o_geo
	nop
	ld 0,128(1)
	addi 1,1,112
	mtlr 0
	blr
	.align 2
.pb_hit:
	mr 5,4
	li 4,0
	b .look
	.align 2
.pb_both:
	stdu 1,-176(1)
	mflr 0
	std 30,160(1)
	std 29,152(1)
	std 31,168(1)
	std 0,192(1)
	lis 9,WORK@ha
	addi 9,9,WORK@l
	rldicl 9,9,0,32
	.ifdef SWITCH
	lwz 0,0(9)
	.else
	li 0,1
	.endif
	cmpwi 7,0,0
	mr 30,4
	bne 7,.L156
.L153:
	ld 0,192(1)
	ld 29,152(1)
	ld 30,160(1)
	mtlr 0
	ld 31,168(1)
	addi 1,1,176
	blr
.L156:
	rldicl 31,3,0,32
	mr 3,31
	bl a68c7cc
	nop
	cmpwi 7,3,0
	bne 7,.L153
	addi 29,1,112
	mr 3,31
	li 4,0
	mr 5,29
	bl .look
	li 0,6
	li 8,0
	mtctr 0
.L151:
	add 10,8,30
	add 11,8,29
	rldicl 10,10,0,32
	rldicl 11,11,0,32
	addi 8,8,4
	lwz 0,0(10)
	lwz 9,0(11)
	or 0,0,9
	stw 0,0(10)
	bdnz .L151
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,16
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	ld 0,192(1)
	ld 29,152(1)
	ld 30,160(1)
	mtlr 0
	ld 31,168(1)
	addi 1,1,176
	blr
