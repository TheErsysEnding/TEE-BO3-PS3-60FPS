# pose2. Made by mk.py from attack_r2_server/pose2/pose2.S and pose2.c, do not edit here. ONLY FOR LIVE TESTS: compiled with SETS=8 (table of 4352 bytes); the build part is pose2.S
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
	.globl .store
	.globl .miss
	.globl .look
	.globl .pb_both
	.globl .pb_geo
	.globl .pb_hit
	.globl .pb_par
	.align 2
.same:
	std 27,-40(1)
	std 28,-32(1)
	std 30,-16(1)
	std 29,-24(1)
	std 31,-8(1)
	lhz 29,152(4)
	mr 30,3
	lhz 11,128(4)
	mr 28,3
	slwi 0,29,16
	lwz 10,132(4)
	lwz 6,4(3)
	mr 12,4
	lbz 31,154(4)
	or 0,0,11
	lbz 9,64(3)
	li 27,0
	lwz 11,12(4)
	xor 0,0,6
	lwz 7,8(3)
	xor 9,31,9
	lwz 8,16(3)
	xor 7,7,10
	lwz 6,16(4)
	xor 8,8,11
	lwz 10,20(3)
	lwz 11,24(3)
	or 9,9,7
	lwz 5,20(4)
	xor 10,10,6
	or 0,0,8
	lwz 4,8(4)
	xor 11,11,5
	or 9,9,10
	or 0,0,11
	or 3,9,0
	cmpwi 7,3,0
	bne 7,.L4
	cmplwi 7,29,96
	bgt 7,.L13
.L5:
	slwi 0,31,2
	rldicl 31,31,0,32
	addi 12,28,52
	mtctr 31
	add 5,4,0
	addi 6,28,28
	li 31,0
.L7:
	rldicl 9,4,0,32
	lhz 10,0(12)
	rldicl 7,5,0,32
	lwz 11,0(6)
	addi 4,4,4
	addi 6,6,4
	addi 12,12,2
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
	srwi 27,9,31
.L4:
	rldicl 3,27,0,63
	ld 28,-32(1)
	ld 27,-40(1)
	ld 29,-24(1)
	ld 30,-16(1)
	ld 31,-8(1)
	blr
.L13:
	lwz 9,24(12)
	lwz 0,124(30)
	xor 3,0,9
	b .L5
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
.L15:
	rldicl 9,11,0,32
	addi 11,11,4
	stw 10,0(9)
	bdnz .L15
	addi 0,30,-1
	stb 10,64(3)
	cmplwi 7,0,5
	bgt 7,.L23
	cmpwi 7,30,0
	li 12,0
	beq 7,.L22
	rldicl 0,30,0,32
	li 5,0
	li 6,0
	mtctr 0
.L21:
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
	bdnz .L21
.L22:
	lwz 0,12(4)
	stw 0,16(3)
	lwz 9,16(4)
	stw 9,20(3)
	lwz 0,20(4)
	stw 0,24(3)
	lwz 9,24(4)
	stw 12,12(3)
	stw 9,124(3)
	stb 30,64(3)
	lhz 0,152(4)
	lhz 9,128(4)
	slwi 0,0,16
	or 0,0,9
	stw 0,4(3)
	lwz 9,132(4)
	stw 9,8(3)
.L23:
	ld 27,-40(1)
	ld 28,-32(1)
	ld 29,-24(1)
	ld 30,-16(1)
	ld 31,-8(1)
	blr
	.align 2
.find:
	stdu 1,-176(1)
	mflr 0
	std 26,128(1)
	mr 26,4
	lis 10,WORK@ha
	addi 10,10,WORK@l
	rldicl 9,26,48,61
	std 24,112(1)
	slwi 11,9,9
	slwi 9,9,4
	addi 11,11,256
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
.L28:
	add 9,29,27
	rldicl 31,30,0,32
	rldicl 9,9,0,32
	lwz 0,0(9)
	cmpw 7,0,26
	bne 7,.L29
	lwz 28,0(31)
	lwsync
	rlwinm 0,28,0,31,31
	mr 3,31
	cmpwi 7,0,0
	rldicl 4,25,0,32
	beq 7,.L37
.L29:
	cmpwi 7,29,12
	addi 30,30,128
	addi 29,29,4
	bne 7,.L28
	li 31,0
.L33:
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
.L37:
	bl .same
	cmpwi 7,3,0
	beq 7,.L29
	stw 28,0(24)
	b .L33
	.align 2
.store:
	mfcr 12
	stdu 1,-240(1)
	std 20,144(1)
	std 23,168(1)
	std 24,176(1)
	std 29,216(1)
	std 30,224(1)
	std 21,152(1)
	std 22,160(1)
	std 25,184(1)
	std 26,192(1)
	std 27,200(1)
	std 28,208(1)
	std 31,232(1)
	mr 24,7
	mr 23,3
	mr 20,5
	mr 29,6
	mr 3,4
	mr 30,24
	stw 12,248(1)
	mflr 0
	std 0,256(1)
	lbz 9,154(4)
	lhz 0,152(4)
	addi 7,9,-1
	lwz 10,8(4)
	rlwinm 8,0,0,0xffff
	cmplwi 7,7,5
	bgt 7,.L39
	cmplwi 7,8,128
	ble 7,.L122
.L39:
	li 26,0
	li 27,0
.L45:
	cmplwi 7,8,96
	li 0,1
	li 21,2
	cmpwi 4,0,0
	li 25,4
	ble- 7,.L123
.L49:
	cmpwi 7,26,0
	beq 7,.L101
	cmplwi 7,25,5
	bgt 7,.L52
	subfic 9,25,6
	slwi 0,25,2
	rldicl 9,9,0,32
	add 11,29,0
	li 10,0
	mtctr 9
.L54:
	rldicl 9,11,0,32
	addi 11,11,4
	lwz 0,0(9)
	or 10,10,0
	bdnz .L54
	cmpwi 7,10,0
	bne 7,.L101
.L52:
	li 0,6
	li 10,0
	addi 31,1,112
	mtctr 0
.L56:
	add 9,10,29
	add 11,10,31
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	lwz 0,0(9)
	stw 0,0(11)
	bdnz .L56
	rldicl 3,3,0,32
	mr 4,31
	li 28,0
	bl a633204
	nop
	li 0,6
	li 8,0
	mtctr 0
.L58:
	add 11,8,31
	add 10,8,29
	rldicl 11,11,0,32
	rldicl 10,10,0,32
	addi 8,8,4
	lwz 0,0(11)
	lwz 9,0(10)
	xor 0,0,9
	or 28,28,0
	bdnz .L58
	lwsync
	rldicl 4,23,0,32
	rldicl 3,30,0,32
	bl .same
	cmpwi 7,3,0
	beq 7,.L101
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
	slwi 23,27,2
	slwi 4,27,9
	li 3,0
	rldicl 12,10,0,32
	addi 22,10,256
	beq 7,.L124
.L63:
	add 9,23,3
	mr 5,3
	slwi 9,9,2
	addi 9,9,128
	extsw 9,9
	lwzx 0,12,9
	xor 7,26,0
	cmpwi 7,7,0
	bne 7,.L64
	add 6,22,4
	lbz 9,64(24)
	mr 31,4
	rldicl 11,6,0,32
	lbz 0,64(11)
	xor 0,0,9
	rlwinm 7,0,0,0xff
	bne 4,.L125
.L66:
	li 0,15
	li 8,1
	mtctr 0
.L68:
	slwi 9,8,2
	addi 8,8,1
	add 11,9,30
	add 9,9,6
	rldicl 11,11,0,32
	rldicl 9,9,0,32
	lwz 10,0(11)
	lwz 0,0(9)
	xor 0,0,10
	or 7,7,0
	bdnz .L68
	cmpwi 7,7,0
	mr 10,7
	beq 7,.L70
.L64:
	addi 3,3,1
	addi 5,5,1
	cmpdi 7,3,4
	addi 4,4,128
	bne 7,.L63
	cmpwi 7,5,4
	add 0,23,5
	mr 10,7
	slwi 31,0,7
	beq 7,.L126
.L70:
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,256
	add 8,31,9
	rldicl 6,8,0,32
	lwz 4,0(6)
	addi 0,4,1
	stw 0,0(6)
	lwsync
	cmpwi 7,10,0
	beq 7,.L83
	li 9,15
	li 10,1
	mtctr 9
.L85:
	slwi 9,10,2
	addi 10,10,1
	add 11,9,30
	add 9,9,8
	rldicl 11,11,0,32
	rldicl 9,9,0,32
	lwz 0,0(11)
	stw 0,0(9)
	bdnz .L85
	cmpwi 7,21,0
	beq 7,.L87
	slwi 9,25,2
	addi 0,25,1
	add 9,9,8
	slwi 0,0,2
	addi 11,9,68
	rldicl 9,21,0,32
	li 10,0
	mtctr 9
.L89:
	rldicl 9,11,0,32
	add 11,11,0
	stw 10,0(9)
	bdnz .L89
.L87:
	bne 4,.L127
.L90:
	add 9,23,5
	lbz 10,64(24)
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
	stwx 26,11,9
.L83:
	cmpwi 7,20,0
	beq 7,.L92
	addi 0,21,-1
	lbz 7,66(6)
	li 10,0
	cmpw 7,0,7
	beq 7,.L96
	addi 10,7,1
.L96:
	slwi 11,25,2
	addi 9,8,68
	addi 0,11,4
	stb 10,66(6)
	mullw 0,7,0
	add 0,0,11
	add 9,9,0
	rldicl 11,9,0,32
	addi 8,9,4
	stw 20,0(11)
.L97:
	cmpwi 7,25,0
	beq 7,.L98
	rldicl 25,25,0,32
	li 10,0
	mtctr 25
.L100:
	add 9,10,29
	add 11,10,8
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	lwz 0,0(9)
	stw 0,0(11)
	bdnz .L100
.L98:
	srawi 0,28,31
	lbz 9,67(6)
	lis 10,WORK@ha
	addi 10,10,WORK@l
	xor 11,0,28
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
	addi 0,4,2
	stw 0,0(6)
	lwsync
	rldicl 10,10,0,32
	li 0,0
	stw 0,4(10)
.L101:
	ld 0,256(1)
	lwz 12,248(1)
	ld 20,144(1)
	mtlr 0
	ld 21,152(1)
	mtcrf 8,12
	ld 22,160(1)
	ld 23,168(1)
	ld 24,176(1)
	ld 25,184(1)
	ld 26,192(1)
	ld 27,200(1)
	ld 28,208(1)
	ld 29,216(1)
	ld 30,224(1)
	ld 31,232(1)
	addi 1,1,240
	blr
.L122:
	lwz 11,16(4)
	cmplwi 7,8,96
	lwz 9,12(4)
	lwz 0,20(4)
	add 9,9,11
	add 11,9,0
	bgt 7,.L128
.L42:
	addi 0,7,1
	rldicl 0,0,0,32
	mtctr 0
.L115:
	rldicl 9,10,0,32
	rlwinm 11,11,3,0xffffffff
	addi 10,10,4
	lwz 0,0(9)
	add 11,11,0
	bdnz .L115
	lis 0,0x85eb
	ori 0,0,51819
	mullw 0,11,0
	ori 26,0,1
	rldicl 27,26,48,61
	b .L45
.L124:
	addi 9,10,20
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L101
.L125:
	lwz 0,124(11)
	lwz 9,124(24)
	xor 0,0,9
	or 7,7,0
	b .L66
.L128:
	lwz 0,24(4)
	add 11,11,0
	b .L42
.L92:
	li 0,1
	addi 8,8,68
	li 7,7
	stb 0,65(6)
	b .L97
.L127:
	lwz 0,124(24)
	stw 0,124(6)
	b .L90
.L126:
	slwi 11,27,4
	lis 10,WORK@ha
	addi 10,10,WORK@l
	addi 0,11,128
	rldicl 8,10,0,32
	extsw 0,0
	li 5,0
	lwzx 9,8,0
	cmpwi 7,9,0
	beq 7,.L76
	addi 0,11,132
	li 5,1
	extsw 0,0
	lwzx 9,8,0
	cmpwi 7,9,0
	beq 7,.L76
	addi 0,11,136
	li 5,2
	extsw 0,0
	lwzx 9,8,0
	cmpwi 7,9,0
	beq 7,.L76
	addi 0,11,140
	extsw 0,0
	lwzx 9,8,0
	cmpwi 7,9,0
	beq 7,.L129
	lwz 11,28(8)
	addi 9,10,32
	li 10,1
	rlwinm 5,11,0,30,31
	rldicl 9,9,0,32
	add 0,5,23
	addi 11,11,1
	slwi 31,0,7
	stw 11,28(8)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L70
.L129:
	li 5,3
.L76:
	add 0,23,5
	li 10,1
	slwi 31,0,7
	b .L70
.L123:
	li 0,0
	li 21,3
	cmpwi 4,0,0
	li 25,3
	b .L49
	.align 2
.miss:
	stdu 1,-448(1)
	mflr 0
	std 28,416(1)
	addi 28,1,240
	std 0,464(1)
	li 0,40
	std 26,400(1)
	std 29,424(1)
	mtctr 0
	std 30,432(1)
	mr 29,4
	mr 30,5
	mr 7,3
	mr 26,3
	mr 8,28
	li 10,0
	std 27,408(1)
	std 31,440(1)
.L131:
	add 9,10,7
	add 11,10,8
	rldicl 9,9,0,32
	rldicl 11,11,0,32
	addi 10,10,4
	lwz 0,0(9)
	stw 0,0(11)
	bdnz .L131
	lhz 0,396(1)
	addi 27,1,112
	rldicl 31,28,0,32
	ori 0,0,128
	mr 3,27
	mr 4,31
	sth 0,396(1)
	bl .key
	lwsync
	cmpwi 7,29,0
	beq 7,.L133
	rldicl 30,30,0,32
	mr 3,31
	rldicl 4,29,0,32
	mr 5,30
	bl .o_geo
	nop
.L135:
	lbz 0,176(1)
	cmpwi 7,0,0
	beq 7,.L138
	rldicl 3,26,0,32
	mr 4,28
	rldicl 5,29,0,32
	mr 6,30
	mr 7,27
	bl .store
.L138:
	ld 0,464(1)
	ld 26,400(1)
	ld 27,408(1)
	mtlr 0
	ld 28,416(1)
	ld 29,424(1)
	ld 30,432(1)
	ld 31,440(1)
	addi 1,1,448
	blr
.L133:
	rldicl 30,30,0,32
	mr 3,31
	mr 4,30
	bl .o_hit
	nop
	b .L135
	.align 2
.look:
	stdu 1,-176(1)
	mflr 0
	std 27,136(1)
	std 28,144(1)
	std 30,160(1)
	std 29,152(1)
	std 31,168(1)
	std 0,192(1)
	lbz 9,154(3)
	mr 27,5
	mr 30,4
	lhz 0,152(3)
	addi 8,9,-1
	lwz 10,8(3)
	mr 7,3
	cmplwi 7,8,5
	mr 28,5
	bgt 7,.L142
	rlwinm 0,0,0,0xffff
	cmplwi 7,0,128
	ble 7,.L180
.L142:
	rldicl 29,7,0,32
.L150:
	cmpwi 7,30,0
	beq 7,.L151
	mr 3,29
	rldicl 4,30,0,32
	rldicl 5,28,0,32
	bl .o_geo
	nop
.L173:
	ld 0,192(1)
	ld 27,136(1)
	ld 28,144(1)
	mtlr 0
	ld 29,152(1)
	ld 30,160(1)
	ld 31,168(1)
	addi 1,1,176
	blr
.L151:
	mr 3,29
	rldicl 4,28,0,32
	bl .o_hit
	nop
	ld 0,192(1)
	ld 27,136(1)
	ld 28,144(1)
	mtlr 0
	ld 29,152(1)
	ld 30,160(1)
	ld 31,168(1)
	addi 1,1,176
	blr
.L180:
	lwz 9,12(3)
	cmplwi 7,0,96
	lwz 11,16(3)
	lwz 0,20(3)
	add 9,9,11
	add 31,9,0
	bgt 7,.L181
.L145:
	addi 0,8,1
	rldicl 0,0,0,32
	mtctr 0
.L178:
	rldicl 9,10,0,32
	rlwinm 11,31,3,0xffffffff
	addi 10,10,4
	lwz 0,0(9)
	add 31,11,0
	bdnz .L178
	cmpwi 7,6,0
	rldicl 29,7,0,32
	beq 7,.L182
.L148:
	lis 4,0x85eb
	mr 3,29
	ori 4,4,51819
	addi 5,1,112
	mullw 4,31,4
	ori 4,4,1
	rldicl 4,4,0,32
	bl .find
	cmpwi 7,3,0
	beq 7,.L154
	lhz 0,4(3)
	addi 7,3,68
	li 6,4
	cmplwi 7,0,96
	bgt 7,.L158
	li 6,3
.L158:
	cmpwi 7,30,0
	beq 7,.L159
	xori 0,6,3
	slwi 9,6,2
	neg 0,0
	add 10,7,9
	srwi 8,0,31
	addi 11,9,4
	subfic 8,8,3
	rldicl 0,8,0,32
	mtctr 0
.L164:
	rldicl 9,10,0,32
	lwz 0,0(9)
	cmpw 7,30,0
	beq 7,.L176
	addi 8,8,-1
	add 10,10,11
	cmpwi 7,8,0
	bdnz .L164
	addi 7,10,4
.L167:
	beq 7,.L154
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
	beq 7,.L183
.L171:
	lwsync
	lwz 0,0(3)
	lwz 9,112(1)
	cmpw 7,0,9
	beq 7,.L184
.L154:
	mr 3,29
	rldicl 4,30,0,32
	rldicl 5,28,0,32
	bl .miss
	ld 0,192(1)
	ld 27,136(1)
	ld 28,144(1)
	mtlr 0
	ld 29,152(1)
	ld 30,160(1)
	ld 31,168(1)
	addi 1,1,176
	blr
.L181:
	lwz 0,24(3)
	add 31,31,0
	b .L145
.L182:
	rldicl 29,7,0,32
	mr 3,29
	bl a68c7cc
	nop
	cmpwi 7,3,0
	beq 7,.L148
	b .L150
.L159:
	lbz 8,65(3)
	cmpwi 7,8,0
	b .L167
.L176:
	cmpwi 7,8,0
	addi 7,10,4
	b .L167
.L184:
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,8
	li 0,0
	rldicl 9,9,0,32
	stw 10,0(27)
	stw 0,16(28)
	stw 8,4(28)
	stw 11,8(28)
	stw 6,12(28)
	stw 0,20(28)
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L173
.L183:
	addi 9,7,12
	rldicl 9,9,0,32
	lwz 6,0(9)
	b .L171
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
	beq 7,.L193
	ld 0,192(1)
	ld 29,152(1)
	ld 30,160(1)
	mtlr 0
	ld 31,168(1)
	addi 1,1,176
	blr
.L193:
	addi 29,1,112
	mr 3,31
	li 4,0
	mr 5,29
	li 6,1
	bl .look
	li 0,6
	li 8,0
	mtctr 0
.L188:
	add 10,8,30
	add 11,8,29
	rldicl 10,10,0,32
	rldicl 11,11,0,32
	addi 8,8,4
	lwz 0,0(10)
	lwz 9,0(11)
	or 0,0,9
	stw 0,0(10)
	bdnz .L188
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
	stdu 1,-112(1)
	mflr 0
	mr 9,5
	std 0,128(1)
	mr 0,4
	li 6,0
	cmpwi 7,0,0
	rldicl 4,4,0,32
	mr 0,3
	rldicl 5,5,0,32
	rldicl 3,3,0,32
	beq 7,.L195
	ld 0,128(1)
	addi 1,1,112
	mtlr 0
	b .look
.L195:
	rldicl 3,0,0,32
	rldicl 5,9,0,32
	li 4,0
	bl .o_geo
	nop
	ld 0,128(1)
	addi 1,1,112
	mtlr 0
	blr
	.align 2
.pb_hit:
	mr 5,4
	li 6,0
	li 4,0
	b .look
	.align 2
.pb_par:
	stdu 1,-224(1)
	mflr 0
	std 30,208(1)
	std 21,136(1)
	std 22,144(1)
	std 23,152(1)
	std 24,160(1)
	std 25,168(1)
	std 26,176(1)
	std 27,184(1)
	std 28,192(1)
	std 29,200(1)
	std 31,216(1)
	std 0,240(1)
	lwz 0,16(4)
	mr 30,4
	lwz 9,20(4)
	mr 8,3
	or 0,0,9
	cmpwi 7,0,0
	bne 7,.L240
	lbz 9,154(3)
	rldicl 29,3,0,32
	lhz 0,152(3)
	addi 7,9,-1
	lwz 10,8(3)
	cmplwi 7,7,5
	ble 7,.L250
.L202:
	mr 3,29
	rldicl 4,30,0,32
	bl a633204
	nop
.L239:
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
.L250:
	rlwinm 0,0,0,0xffff
	cmplwi 7,0,128
	bgt 7,.L202
	lwz 9,12(3)
	cmplwi 7,0,96
	lwz 11,16(3)
	lwz 0,20(3)
	add 9,9,11
	add 31,9,0
	ble 7,.L206
	lwz 0,24(3)
	add 31,31,0
.L206:
	addi 0,7,1
	rldicl 0,0,0,32
	mtctr 0
.L247:
	rldicl 9,10,0,32
	rlwinm 11,31,3,0xffffffff
	addi 10,10,4
	lwz 0,0(9)
	add 31,11,0
	bdnz .L247
	rldicl 29,8,0,32
	mr 3,29
	bl a68c7cc
	nop
	cmpwi 7,3,0
	bne 7,.L202
	lis 4,0x85eb
	addi 5,1,112
	ori 4,4,51819
	mr 3,29
	mullw 4,31,4
	ori 4,4,1
	rldicl 4,4,0,32
	bl .find
	cmpwi 7,3,0
	mr 22,3
	mr 5,3
	beq 7,.L202
	lhz 0,4(3)
	cmplwi 7,0,96
	bgt 7,.L211
	lbz 28,67(3)
	addi 27,3,84
	lwz 21,12(30)
	li 25,3
	srwi 0,28,7
	li 4,12
	li 23,3
.L213:
	cmpwi 6,0,0
	bne 6,.L214
	li 24,0
.L216:
	cmpwi 7,25,0
	beq 7,.L221
	rldicl 12,5,0,32
	addi 26,4,4
	li 3,0
	cmpwi 1,23,0
.L223:
	rlwinm 0,28,0,31,31
	cmpwi 7,0,0
	beq 7,.L224
	beq 1,.L226
	rldicl 0,23,0,32
	mr 8,27
	mr 10,30
	mtctr 0
	li 4,0
	li 31,0
	li 5,64
.L228:
	rldicl 11,8,0,32
	lwz 0,0(10)
	extsw 9,5
	li 6,0
	add 7,12,9
	lwz 9,0(11)
	xor 0,9,0
	or 4,4,0
	beq 6,.L231
	lwz 6,4(7)
.L231:
	rldicl 11,10,0,32
	or 9,6,9
	addi 5,5,4
	addi 8,8,4
	addi 10,10,4
	lwz 0,0(11)
	xor 9,9,0
	or 31,31,9
	bdnz .L228
	cmpwi 7,4,0
	beq 7,.L226
	cmpwi 7,31,0
	beq 7,.L226
.L224:
	addi 3,3,1
	cmpw 7,25,3
	beq 7,.L221
	add 27,27,26
	srwi 28,28,1
	b .L223
.L240:
	rldicl 29,3,0,32
	b .L202
.L226:
	li 24,1
	b .L224
.L221:
	lwsync
	cmpwi 7,24,0
	beq 7,.L202
	cmpwi 7,21,0
	bne 7,.L202
	lwz 0,0(22)
	lwz 9,112(1)
	cmpw 7,0,9
	bne 7,.L202
	lis 9,WORK@ha
	addi 9,9,WORK@l
	addi 9,9,24
	rldicl 9,9,0,32
	.ifdef STAT
	lwz 11,0(9)
	addi 11,11,1
	stw 11,0(9)
	.endif
	b .L239
.L214:
	cmpwi 7,23,0
	li 24,1
	beq 7,.L216
	rldicl 0,23,0,32
	mr 10,30
	li 7,0
	mtctr 0
	rldicl 6,5,0,32
	li 8,64
.L219:
	extsw 9,8
	lwz 11,0(10)
	addi 8,8,4
	add 9,6,9
	addi 10,10,4
	lwz 0,4(9)
	xor 0,0,11
	or 7,7,0
	bdnz .L219
	srawi 0,7,31
	xor 9,0,7
	subf 9,0,9
	addi 9,9,-1
	srwi 24,9,31
	b .L216
.L211:
	lbz 28,67(3)
	addi 27,3,88
	li 21,0
	srwi 0,28,7
	li 25,2
	li 4,16
	li 23,4
	b .L213
