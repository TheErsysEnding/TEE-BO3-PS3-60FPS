# pose2. Made by mk.py from r2_server/pose2/pose2.S and pose2.c, do not edit here.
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
	.globl .find
	.globl .pb_par
	.globl .store
	.globl .look
	.globl .pb_both
	.globl .pb_geo
	.globl .pb_hit
	.align 2
.same:
	std 31,-8(1)
	mr 31,4
	std 28,-32(1)
	std 30,-16(1)
	std 29,-24(1)
	lhz 4,152(4)
	mr 30,3
	lhz 11,128(31)
	mr 28,3
	slwi 0,4,16
	lwz 6,4(3)
	lbz 9,64(3)
	cmplwi 7,4,96
	or 0,0,11
	lwz 7,8(3)
	lwz 10,132(31)
	lwz 8,16(3)
	xor 0,0,6
	lwz 11,12(31)
	xor 7,7,10
	lbz 29,154(31)
	xor 8,8,11
	lwz 10,20(3)
	lwz 11,24(3)
	xor 9,29,9
	lwz 6,16(31)
	or 0,0,8
	lwz 5,20(31)
	or 9,9,7
	xor 10,10,6
	lwz 12,8(31)
	xor 11,11,5
	or 9,9,10
	or 0,0,11
	or 3,9,0
	ble 7,.L2
	lwz 9,24(31)
	lwz 0,124(30)
	xor 0,0,9
	or 3,3,0
.L2:
	cmpwi 7,3,0
	li 0,0
	bne 7,.L6
	slwi 0,29,2
	rldicl 29,29,0,32
	addi 4,28,52
	add 5,12,0
	mtctr 29
	addi 6,28,28
	li 31,0
.L7:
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
	bdnz .L7
	lwz 0,12(30)
	xor 0,31,0
	or 0,3,0
	srawi 11,0,31
	xor 9,11,0
	subf 9,11,9
	addi 9,9,-1
	srwi 0,9,31
.L6:
	rldicl 3,0,0,63
	ld 28,-32(1)
	ld 29,-24(1)
	ld 30,-16(1)
	ld 31,-8(1)
	blr
	.align 2
.key:
	std 30,-16(1)
	lbz 30,154(4)
	li 10,0
	std 31,-8(1)
	slwi 0,30,2
	lwz 31,8(4)
	std 29,-24(1)
	add 29,31,0
	li 0,15
	std 27,-40(1)
	std 28,-32(1)
	mtctr 0
	mr 28,3
	mr 27,3
	addi 11,3,4
.L14:
	rldicl 9,11,0,32
	addi 11,11,4
	stw 10,0(9)
	bdnz .L14
	addi 0,30,-1
	stb 10,64(3)
	cmplwi 7,0,5
	bgt 7,.L25
	cmpwi 7,30,0
	li 12,0
	beq 7,.L21
	rldicl 0,30,0,32
	li 5,0
	li 6,0
	mtctr 0
.L20:
	add 9,5,31
	add 7,27,5
	rldicl 9,9,0,32
	add 10,6,29
	rldicl 7,7,0,32
	rldicl 10,10,0,32
	add 11,28,6
	lwz 0,0(9)
	addi 5,5,4
	rldicl 11,11,0,32
	mr 9,0
	stw 0,28(7)
	lhz 8,0(10)
	addi 6,6,2
	sth 8,52(11)
	lwz 0,0(9)
	lwz 11,88(9)
	add 0,12,0
	lwz 10,120(9)
	rlwinm 0,0,7,0xffffffff
	xor 0,0,11
	rlwinm 0,0,11,0xffffffff
	add 12,0,10
	bdnz .L20
.L21:
	lwz 9,12(4)
	li 11,0
	stw 9,16(3)
	lwz 0,16(4)
	stw 0,20(3)
	lwz 9,20(4)
	stw 12,12(3)
	stw 9,24(3)
	stb 30,64(3)
	lhz 0,152(4)
	lhz 9,128(4)
	slwi 0,0,16
	or 0,0,9
	stw 0,4(3)
	lwz 9,132(4)
	stw 9,8(3)
	lhz 0,152(4)
	cmplwi 7,0,96
	bgt 7,.L29
.L23:
	stw 11,124(3)
.L25:
	ld 27,-40(1)
	ld 28,-32(1)
	ld 29,-24(1)
	ld 30,-16(1)
	ld 31,-8(1)
	blr
.L29:
	lwz 11,24(4)
	b .L23
	.align 2
.find:
	stdu 1,-176(1)
	mflr 0
	std 26,128(1)
	mr 26,4
	lis 10,WORK@ha
	addi 10,10,WORK@l
	rldicl 9,26,48,60
	std 24,112(1)
	slwi 11,9,9
	slwi 9,9,4
	addi 11,11,384
	addi 9,9,128
	std 25,120(1)
	std 27,136(1)
	std 29,152(1)
	std 30,160(1)
	mr 24,5
	mr 25,3
	add 30,10,11
	add 27,10,9
	li 29,0
	std 28,144(1)
	std 31,168(1)
	std 0,192(1)
.L31:
	add 9,29,27
	rldicl 31,30,0,32
	rldicl 9,9,0,32
	lwz 0,0(9)
	cmpw 7,0,26
	bne 7,.L32
	lwz 28,0(31)
	lwsync
	rlwinm 0,28,0,31,31
	mr 3,31
	cmpwi 7,0,0
	rldicl 4,25,0,32
	beq 7,.L40
.L32:
	cmpwi 7,29,12
	addi 30,30,128
	addi 29,29,4
	bne 7,.L31
	li 31,0
.L36:
	ld 0,192(1)
	mr 3,31
	ld 24,112(1)
	ld 25,120(1)
	mtlr 0
	ld 26,128(1)
	ld 27,136(1)
	ld 28,144(1)
	ld 29,152(1)
	ld 30,160(1)
	ld 31,168(1)
	addi 1,1,176
	blr
.L40:
	bl .same
	cmpwi 7,3,0
	beq 7,.L32
	stw 28,0(24)
	b .L36
	.align 2
.pb_par:
	stdu 1,-224(1)
	mflr 0
	std 29,200(1)
	std 30,208(1)
	std 31,216(1)
	std 21,136(1)
	std 22,144(1)
	std 23,152(1)
	std 24,160(1)
	std 25,168(1)
	std 26,176(1)
	std 27,184(1)
	std 28,192(1)
	std 0,240(1)
	lwz 0,16(4)
	mr 30,4
	lwz 9,20(4)
	mr 31,3
	rldicl 29,3,0,32
	or 0,0,9
	cmpwi 7,0,0
	beq 7,.L89
.L42:
	mr 3,29
	rldicl 4,30,0,32
	bl a633204
	nop
.L81:
	ld 0,240(1)
	ld 21,136(1)
	ld 22,144(1)
	mtlr 0
	ld 23,152(1)
	ld 24,160(1)
	ld 25,168(1)
	ld 26,176(1)
	ld 27,184(1)
	ld 28,192(1)
	ld 29,200(1)
	ld 30,208(1)
	ld 31,216(1)
	addi 1,1,224
	blr
.L89:
	mr 3,29
	bl a68c7cc
	nop
	cmpwi 7,3,0
	bne 7,.L42
	lbz 9,154(31)
	lwz 10,8(31)
	addi 9,9,-1
	cmplwi 7,9,5
	bgt 7,.L42
	lhz 0,152(31)
	cmplwi 7,0,128
	bgt 7,.L42
	cmplwi 7,0,96
	lwz 8,12(31)
	lwz 0,16(31)
	li 4,0
	lwz 7,20(31)
	ble 7,.L49
	lwz 4,24(31)
.L49:
	add 0,8,0
	addi 9,9,1
	add 0,0,7
	rldicl 9,9,0,32
	add 0,4,0
	mtctr 9
.L50:
	rldicl 9,10,0,32
	rlwinm 11,0,3,0xffffffff
	addi 10,10,4
	lwz 0,0(9)
	add 0,11,0
	bdnz .L50
	lis 4,0x85eb
	addi 5,1,112
	ori 4,4,51819
	mr 3,29
	mullw 4,0,4
	ori 4,4,1
	rldicl 4,4,0,32
	bl .find
	cmpwi 7,3,0
	mr 22,3
	mr 5,3
	beq 7,.L42
	lhz 0,4(3)
	cmplwi 7,0,96
	bgt 7,.L53
	lbz 28,67(3)
	addi 27,3,84
	lwz 21,12(30)
	li 25,3
	srwi 0,28,7
	li 4,12
	li 23,3
.L55:
	cmpwi 6,0,0
	bne 6,.L56
	li 24,0
.L58:
	cmpwi 7,25,0
	beq 7,.L63
	rldicl 12,5,0,32
	addi 26,4,4
	li 3,0
	cmpwi 1,23,0
.L65:
	rlwinm 0,28,0,31,31
	cmpwi 7,0,0
	beq 7,.L66
	beq 1,.L68
	rldicl 0,23,0,32
	mr 8,27
	mr 10,30
	mtctr 0
	li 4,0
	li 31,0
	li 5,64
.L70:
	rldicl 11,8,0,32
	lwz 0,0(10)
	extsw 9,5
	li 6,0
	add 7,12,9
	lwz 9,0(11)
	xor 0,9,0
	or 4,4,0
	beq 6,.L73
	lwz 6,4(7)
.L73:
	rldicl 11,10,0,32
	or 9,6,9
	addi 5,5,4
	addi 8,8,4
	addi 10,10,4
	lwz 0,0(11)
	xor 9,9,0
	or 31,31,9
	bdnz .L70
	cmpwi 7,4,0
	beq 7,.L68
	cmpwi 7,31,0
	beq 7,.L68
.L66:
	addi 3,3,1
	cmpw 7,25,3
	beq 7,.L63
	add 27,27,26
	srwi 28,28,1
	b .L65
.L68:
	li 24,1
	b .L66
.L63:
	lwsync
	cmpwi 7,24,0
	beq 7,.L42
	cmpwi 7,21,0
	bne 7,.L42
	lwz 0,0(22)
	lwz 9,112(1)
	cmpw 7,0,9
	bne 7,.L42
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,24
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L81
.L56:
	cmpwi 7,23,0
	li 24,1
	beq 7,.L58
	rldicl 0,23,0,32
	mr 10,30
	li 7,0
	mtctr 0
	rldicl 6,5,0,32
	li 8,64
.L61:
	extsw 9,8
	lwz 11,0(10)
	addi 8,8,4
	add 9,6,9
	addi 10,10,4
	lwz 0,4(9)
	xor 0,0,11
	or 7,7,0
	bdnz .L61
	srawi 0,7,31
	xor 9,0,7
	subf 9,0,9
	addi 9,9,-1
	srwi 24,9,31
	b .L58
.L53:
	lbz 28,67(3)
	addi 27,3,88
	li 21,0
	srwi 0,28,7
	li 25,2
	li 4,16
	li 23,4
	b .L55
	.align 2
.store:
	stdu 1,-256(1)
	mflr 0
	std 19,152(1)
	std 20,160(1)
	std 23,184(1)
	std 25,200(1)
	std 26,208(1)
	std 29,232(1)
	std 30,240(1)
	std 21,168(1)
	std 22,176(1)
	std 24,192(1)
	std 27,216(1)
	std 28,224(1)
	std 31,248(1)
	std 0,272(1)
	lhz 0,152(4)
	mr 23,3
	mr 25,7
	cmplwi 7,0,96
	mr 19,5
	mr 30,6
	mr 3,4
	mr 29,7
	li 20,2
	li 26,4
	bgt 7,.L93
	li 20,3
	li 26,3
.L93:
	li 0,6
	li 10,0
	addi 31,1,112
	mtctr 0
.L94:
	add 9,10,30
	add 11,10,31
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	lwz 0,0(9)
	stw 0,0(11)
	bdnz .L94
	rldicl 28,3,0,32
	mr 4,31
	mr 3,28
	li 27,0
	bl a633204
	nop
	li 0,6
	li 7,0
	mtctr 0
	li 11,0
	b .L96
.L158:
	lwz 9,0(10)
	addi 7,7,1
	lwz 0,0(8)
	addi 11,11,4
	xor 0,9,0
	or 27,27,0
	bdz .L157
.L96:
	cmplw 7,26,7
	add 0,11,31
	add 9,11,30
	rldicl 10,0,0,32
	rldicl 8,9,0,32
	bgt 7,.L158
	lwz 0,0(10)
	addi 7,7,1
	addi 11,11,4
	or 27,27,0
	bdnz .L96
.L157:
	lwsync
	lbz 0,64(25)
	rldicl 3,29,0,32
	cmpwi 7,0,0
	bne 7,.L159
.L144:
	ld 0,272(1)
	ld 19,152(1)
	ld 20,160(1)
	mtlr 0
	ld 21,168(1)
	ld 22,176(1)
	ld 23,184(1)
	ld 24,192(1)
	ld 25,200(1)
	ld 26,208(1)
	ld 27,216(1)
	ld 28,224(1)
	ld 29,232(1)
	ld 30,240(1)
	ld 31,248(1)
	addi 1,1,256
	blr
.L159:
	mr 4,28
	bl .same
	cmpwi 7,3,0
	beq 7,.L144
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
	beq 7,.L160
	rldicl 24,23,48,60
	mr 28,10
	li 31,0
	slwi 21,24,2
	slwi 5,24,9
	rldicl 12,10,0,32
	addi 22,10,384
	cmpwi 6,26,4
.L106:
	add 11,21,31
	mr 4,31
	slwi 9,11,2
	mr 3,5
	addi 9,9,128
	add 6,22,5
	extsw 9,9
	lwzx 0,12,9
	xor 7,23,0
	cmpwi 7,7,0
	bne 7,.L107
	slwi 9,11,7
	lbz 11,64(25)
	addi 9,9,448
	extsw 9,9
	lbzx 0,12,9
	xor 0,0,11
	rlwinm 7,0,0,0xff
	beq 6,.L161
.L109:
	li 0,15
	li 8,1
	mtctr 0
.L111:
	slwi 9,8,2
	addi 8,8,1
	add 11,9,29
	add 9,9,6
	rldicl 11,11,0,32
	rldicl 9,9,0,32
	lwz 10,0(11)
	lwz 0,0(9)
	xor 0,0,10
	or 7,7,0
	bdnz .L111
	cmpwi 7,7,0
	mr 10,7
	beq 7,.L113
.L107:
	addi 31,31,1
	addi 4,4,1
	cmpdi 7,31,4
	addi 5,5,128
	bne 7,.L106
	cmpwi 7,4,4
	add 0,21,4
	mr 10,7
	slwi 3,0,7
	beq 7,.L162
.L113:
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,384
	add 8,9,3
	rldicl 6,8,0,32
	lwz 5,0(6)
	addi 0,5,1
	stw 0,0(6)
	lwsync
	cmpwi 7,10,0
	beq 7,.L126
	li 9,15
	li 10,1
	mtctr 9
.L128:
	slwi 9,10,2
	addi 10,10,1
	add 11,9,29
	add 9,9,8
	rldicl 11,11,0,32
	rldicl 9,9,0,32
	lwz 0,0(11)
	stw 0,0(9)
	bdnz .L128
	cmpwi 7,20,0
	beq 7,.L130
	slwi 9,26,2
	addi 0,26,1
	add 9,9,8
	slwi 0,0,2
	addi 11,9,68
	rldicl 9,20,0,32
	li 10,0
	mtctr 9
.L132:
	rldicl 9,11,0,32
	add 11,11,0
	stw 10,0(9)
	bdnz .L132
.L130:
	cmpwi 7,26,4
	beq 7,.L163
.L133:
	add 9,21,4
	lbz 10,64(25)
	lis 11,WORK@ha
	addi 11,11,WORK@l
	slwi 9,9,2
	rldicl 11,11,0,32
	addi 9,9,128
	li 0,0
	extsw 9,9
	stb 10,64(6)
	stb 0,65(6)
	stb 0,67(6)
	stb 0,66(6)
	stwx 23,11,9
.L126:
	cmpwi 7,19,0
	beq 7,.L135
	addi 0,20,-1
	lbz 7,66(6)
	li 10,0
	cmpw 7,0,7
	beq 7,.L139
	addi 10,7,1
.L139:
	slwi 11,26,2
	addi 9,8,68
	addi 0,11,4
	stb 10,66(6)
	mullw 0,7,0
	add 0,0,11
	add 9,9,0
	rldicl 11,9,0,32
	addi 8,9,4
	stw 19,0(11)
.L140:
	cmpwi 7,26,0
	beq 7,.L141
	rldicl 26,26,0,32
	li 10,0
	mtctr 26
.L143:
	add 9,10,30
	add 11,10,8
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	lwz 0,0(9)
	stw 0,0(11)
	bdnz .L143
.L141:
	srawi 0,27,31
	lbz 9,67(6)
	lis 10,WORK@ha
	addi 10,10,WORK@l
	xor 11,0,27
	subf 11,0,11
	li 0,-2
	addi 11,11,-1
	rlwnm 0,0,7,0xffffffff
	srwi 11,11,31
	and 0,0,9
	slw 11,11,7
	addi 9,10,12
	or 0,0,11
	rldicl 9,9,0,32
	stb 0,67(6)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	lwsync
	addi 0,5,2
	stw 0,0(6)
	lwsync
	rldicl 10,10,0,32
	li 0,0
	stw 0,4(10)
	b .L144
.L160:
	addi 9,10,20
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L144
.L161:
	add 9,28,5
	lwz 11,124(25)
	rldicl 9,9,0,32
	lwz 0,508(9)
	xor 0,0,11
	or 7,7,0
	b .L109
.L135:
	li 0,1
	addi 8,8,68
	li 7,7
	stb 0,65(6)
	b .L140
.L162:
	slwi 11,24,4
	lis 10,WORK@ha
	addi 10,10,WORK@l
	addi 0,11,128
	rldicl 8,10,0,32
	extsw 0,0
	li 4,0
	lwzx 9,8,0
	cmpwi 7,9,0
	beq 7,.L119
	addi 0,11,132
	li 4,1
	extsw 0,0
	lwzx 9,8,0
	cmpwi 7,9,0
	beq 7,.L119
	addi 0,11,136
	li 4,2
	extsw 0,0
	lwzx 9,8,0
	cmpwi 7,9,0
	beq 7,.L119
	addi 0,11,140
	extsw 0,0
	lwzx 9,8,0
	cmpwi 7,9,0
	beq 7,.L164
	lwz 11,28(8)
	addi 9,10,32
	li 10,1
	rlwinm 4,11,0,30,31
	rldicl 9,9,0,32
	add 0,4,21
	addi 11,11,1
	slwi 3,0,7
	stw 11,28(8)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L113
.L163:
	lwz 0,124(25)
	stw 0,124(6)
	b .L133
.L164:
	li 4,3
.L119:
	add 0,21,4
	li 10,1
	slwi 3,0,7
	b .L113
	.align 2
.look:
	mfcr 12
	cmpwi 7,6,0
	stdu 1,-304(1)
	std 27,264(1)
	std 28,272(1)
	std 31,296(1)
	mr 28,4
	std 29,280(1)
	std 30,288(1)
	mr 27,5
	mr 4,3
	mr 31,5
	stw 12,312(1)
	mflr 0
	std 0,320(1)
	bne 7,.L166
	lbz 9,154(3)
	lwz 10,8(3)
	addi 9,9,-1
	cmplwi 7,9,5
	ble 7,.L205
.L166:
	cmpwi 4,28,0
	rldicl 29,4,0,32
	li 30,0
	beq 4,.L196
.L208:
	rldicl 31,31,0,32
	mr 3,29
	rldicl 4,28,0,32
	mr 5,31
	bl .o_geo
	nop
.L198:
	cmpwi 7,30,0
	beq 7,.L200
	rldicl 3,30,0,32
	mr 4,29
	rldicl 5,28,0,32
	mr 6,31
	addi 7,1,116
	bl .store
.L200:
	ld 0,320(1)
	lwz 12,312(1)
	ld 27,264(1)
	mtlr 0
	ld 28,272(1)
	mtcrf 8,12
	ld 29,280(1)
	ld 30,288(1)
	ld 31,296(1)
	addi 1,1,304
	blr
.L196:
	rldicl 31,31,0,32
	mr 3,29
	mr 4,31
	bl .o_hit
	nop
	b .L198
.L205:
	lhz 0,152(3)
	cmplwi 7,0,128
	bgt 7,.L166
	cmplwi 7,0,96
	lwz 8,12(3)
	lwz 0,16(3)
	li 11,0
	lwz 7,20(3)
	ble 7,.L172
	lwz 11,24(3)
.L172:
	add 0,8,0
	addi 9,9,1
	add 0,0,7
	rldicl 9,9,0,32
	add 11,11,0
	mtctr 9
.L173:
	rldicl 9,10,0,32
	rlwinm 11,11,3,0xffffffff
	addi 10,10,4
	lwz 0,0(9)
	add 11,11,0
	bdnz .L173
	lis 0,0x85eb
	rldicl 29,4,0,32
	ori 0,0,51819
	mr 3,29
	addi 5,1,112
	mullw 0,11,0
	ori 30,0,1
	rldicl 4,30,0,32
	bl .find
	cmpwi 7,3,0
	beq 7,.L202
	lhz 0,4(3)
	addi 7,3,68
	li 6,4
	cmplwi 7,0,96
	bgt 7,.L179
	li 6,3
.L179:
	cmpwi 4,28,0
	beq 4,.L180
	xori 0,6,3
	slwi 9,6,2
	neg 0,0
	add 10,7,9
	srwi 8,0,31
	addi 11,9,4
	subfic 8,8,3
	rldicl 0,8,0,32
	mtctr 0
.L185:
	rldicl 9,10,0,32
	lwz 0,0(9)
	cmpw 7,28,0
	beq 7,.L203
	addi 8,8,-1
	add 10,10,11
	cmpwi 7,8,0
	bdnz .L185
	addi 7,10,4
.L188:
	beq 7,.L175
	addi 9,7,4
	addi 11,7,8
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	rldicl 10,7,0,32
	cmpwi 7,6,4
	li 6,0
	lwz 8,0(9)
	lwz 11,0(11)
	lwz 10,0(10)
	beq 7,.L206
.L192:
	lwsync
	lwz 0,0(3)
	lwz 9,112(1)
	cmpw 7,0,9
	beq 7,.L207
.L175:
	addi 3,1,116
	mr 4,29
	bl .key
	lwsync
	beq 4,.L196
	b .L208
.L180:
	lbz 8,65(3)
	cmpwi 7,8,0
	b .L188
.L207:
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,8
	li 0,0
	rldicl 9,9,0,32
	stw 10,0(27)
	stw 0,16(31)
	stw 8,4(31)
	stw 11,8(31)
	stw 6,12(31)
	stw 0,20(31)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L200
.L206:
	addi 9,7,12
	rldicl 9,9,0,32
	lwz 6,0(9)
	b .L192
.L203:
	cmpwi 7,8,0
	addi 7,10,4
	b .L188
.L202:
	cmpwi 4,28,0
	b .L175
	.align 2
.pb_both:
	stdu 1,-176(1)
	mflr 0
	std 30,160(1)
	std 31,168(1)
	std 29,152(1)
	std 0,192(1)
	mr 31,3
	mr 30,4
	bl a68c7cc
	nop
	cmpwi 7,3,0
	beq 7,.L217
	ld 0,192(1)
	ld 29,152(1)
	ld 30,160(1)
	mtlr 0
	ld 31,168(1)
	addi 1,1,176
	blr
.L217:
	addi 29,1,112
	mr 3,31
	li 4,0
	mr 5,29
	li 6,0
	bl .look
	li 0,6
	li 8,0
	mtctr 0
.L212:
	add 10,8,30
	add 11,8,29
	rldicl 10,10,0,32
	rldicl 11,11,0,32
	addi 8,8,4
	lwz 0,0(10)
	lwz 9,0(11)
	or 0,0,9
	stw 0,0(10)
	bdnz .L212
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
	.align 2
.pb_geo:
	stdu 1,-144(1)
	mflr 0
	std 29,120(1)
	mr 29,4
	std 30,128(1)
	cmpwi 7,29,0
	rldicl 30,3,0,32
	std 31,136(1)
	std 0,160(1)
	mr 31,5
	li 4,0
	mr 3,30
	rldicl 5,5,0,32
	beq 7,.L219
	bl a68c7cc
	nop
	ld 0,160(1)
	rldicl 6,3,0,32
	mtlr 0
	rldicl 4,29,0,32
	ld 29,120(1)
	mr 3,30
	ld 30,128(1)
	rldicl 5,31,0,32
	ld 31,136(1)
	addi 1,1,144
	b .look
.L219:
	bl .o_geo
	nop
	ld 0,160(1)
	ld 29,120(1)
	ld 30,128(1)
	mtlr 0
	ld 31,136(1)
	addi 1,1,144
	blr
	.align 2
.pb_hit:
	stdu 1,-144(1)
	mflr 0
	std 28,112(1)
	std 29,120(1)
	mr 28,4
	mr 29,3
	std 0,160(1)
	bl a68c7cc
	nop
	ld 0,160(1)
	rldicl 6,3,0,32
	rldicl 5,28,0,32
	ld 28,112(1)
	mr 3,29
	ld 29,120(1)
	li 4,0
	mtlr 0
	addi 1,1,144
	b .look
