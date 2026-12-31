/* tr_upd(figure, number, above, -, change, out; time): replaces 636a18 (weights and times of the animations of a figure, a tree of records of 64 bytes, one call of the function per record).
   Same results, same order of the reads and writes, same calls of 636900. New: one loop with a small stack instead of calls to itself (no saving of 9 registers per record), whole numbers instead of
   float compares where the time to the goal is 0 (the usual case), the line of the next record is asked for at the beginning of a record, the data of an animation is only read when the result counts.
   Record: +4 flags / data of the animation, +8 time, +12 old time, +16 time to the goal, +20 goal, +24 weight, +32 round, +34 old round, +36, +40 not 0 = animation, +46, +54 next, +56 first below.
   More than LV levels: the function calls itself. */
	.text
	.globl _start
	.globl tr_upd
_start:
	.set REC,0x27b38f0
	.set LV,20
	.set FR,480
	.set OBJ,48
	.set OUT,52
	.set S9,56
	.set S5,60
	.set S7,64
	.set S11,68
	.set S12,72
	.set S4,76
	.set S8,80
	.set SN,84
	.set SP,88
	.set SA,92
	.set SF,96
	.set ST,112			/* levels: record, above, change, any, next */
	.set info,9
	.set above,5
	.set recs,6
	.set chg,7
	.set act,8
	.set lev,11
	.set any,12
	.set nxt,4
tr_upd:	lis	9,0x63
	lis	recs,REC@ha
	lfs	0,0x6a0c(9)		/* 0.0 */
	clrlwi	chg,chg,24
	addi	recs,recs,REC@l
	fcmpu	7,1,0
	cntlzw	chg,chg
	stdu	1,-FR(1)
	cmpw	6,1,1			/* cr6 equal: this is the record of the caller, no next one */
	srwi	chg,chg,5
	li	any,0
	xori	chg,chg,1
	stw	3,OBJ(1)
	addi	lev,1,ST-16
	stw	8,OUT(1)

node:	rlwinm	info,nxt,6,10,25	/* reads in the order of the old function: next, time to the goal, goal; the goal is read only once (weight and act always belong together) */
	add	info,info,recs
	lhz	nxt,54(info)
	lwz	10,16(info)		/* time to the goal */
	lwz	0,20(info)		/* goal */
	lhz	3,40(info)
	rlwinm	act,nxt,6,10,25
	cmpwi	10,0
	add	act,act,recs
	slwi	10,0,1
	dcbt	0,act
	cntlzw	act,10
	cmpwi	1,3,0
	srwi	act,act,5
	bne	blend
	blt	7,blend			/* time < 0 */
	li	10,0
goal:	stw	0,24(info)
	stw	10,16(info)
	andc	act,chg,act		/* change and goal != 0 */
	stb	10,36(info)
two:	beq	1,inner
	cmpwi	act,0			/* an animation */
	beq	same
	lwz	3,4(info)
	lwz	3,48(3)
	slwi	3,3,1
	cmpwi	3,0
	beq	same
hot:	li	any,1
sync:	lwz	0,8(info)
	lhz	3,32(info)
	stw	0,12(info)
	sth	3,34(info)
next:	beq	6,done
	cmpwi	nxt,0
	bne	node
	mr	act,chg			/* back to the record above */
	lwz	info,0(lev)
	mr	10,any
	lwz	above,4(lev)
	lhz	chg,8(lev)
	lhz	any,10(lev)
	lhz	nxt,12(lev)
	addi	lev,lev,-16
	addi	0,1,ST-16
	cmplw	6,lev,0
up:	cmpwi	act,0
	cmpwi	1,10,0
	beq	quiet
	bne	1,hot
quiet:	lhz	0,4(info)
	andi.	0,0,4
	bne	call
same:	lwz	3,8(info)
	lwz	0,0(above)		/* time and round of the record above */
	lhz	act,32(info)
	lhz	10,24(above)
	cmpw	0,3
	cmpw	1,10,act
	bne	diff
	slwi	3,3,1
	lis	act,0xff00
	cmplw	3,act
	bgt	copy			/* not a number is never equal */
	beq	1,sync
copy:	rldimi	0,0,32,0		/* time and old time with one store, round and old round with one store: nobody can get in between */
	rlwimi	10,10,16,0,15
	li	3,-1
	std	0,8(info)
	stw	10,32(info)
	sth	3,46(info)
	b	next
diff:	or	3,0,3
	slwi	3,3,1
	cmpwi	3,0
	bne	copy
	beq	1,sync			/* 0 and -0 are equal */
	b	copy

done:	cmpwi	any,0
	lwz	8,OUT(1)
	li	0,1
	beq	1f
	stb	0,0(8)
1:	addi	1,1,FR
	blr

inner:	lhz	0,4(info)
	lhz	3,56(info)		/* first one below */
	cmpwi	3,0
	beq	quiet
	addi	10,1,ST+16*(LV-1)
	andi.	0,0,4
	cmplw	1,lev,10
	bge	1,deep
	stwu	info,16(lev)
	stw	above,4(lev)
	cmpwi	6,1,0
	sth	chg,8(lev)
	mr	chg,act
	sth	any,10(lev)
	li	any,0
	sth	nxt,12(lev)
	mr	nxt,3
	beq	node
	addi	above,info,8
	b	node

blend:	li	10,0
	cmpwi	chg,0
	beq	2f
	lfs	3,16(info)
	fcmpu	0,3,1
	bgt	3f
2:	lwz	0,20(info)		/* there already: the goal, read after the time to the goal */
	slwi	act,0,1
	cntlzw	act,act
	srwi	act,act,5
	b	goal
3:	lfs	4,24(info)		/* on the way to the goal */
	lfs	2,20(info)
	lis	3,0x63
	fsubs	5,2,4
	fmuls	5,5,1
	fdivs	5,5,3
	fadds	4,4,5
	lfs	5,0x6a10(3)
	stfs	4,24(info)
	li	act,1
	fcmpu	0,4,5
	cror	2,1,2
	beq	4f
	lfs	5,0x6a14(3)
	lfs	0,0x6a0c(3)
	fmuls	4,2,5
	fcmpu	0,2,0
	stfs	4,24(info)
	bne	4f
	li	act,0
4:	fsubs	3,3,1
	stfs	3,16(info)
	stb	10,36(info)
	b	two

keep:	mflr	0			/* everything into memory before a call */
	stw	info,S9(1)
	stw	above,S5(1)
	stw	chg,S7(1)
	stw	lev,S11(1)
	stw	any,S12(1)
	stw	nxt,S4(1)
	stfd	1,SF(1)
	mtctr	10
	std	0,FR+16(1)
	bctr
back:	ld	0,FR+16(1)
	lfd	1,SF(1)
	lis	recs,REC@ha
	lis	9,0x63
	mtlr	0
	addi	recs,recs,REC@l
	lfs	0,0x6a0c(9)
	lwz	lev,S11(1)
	addi	0,1,ST-16
	lwz	info,S9(1)
	lwz	above,S5(1)
	fcmpu	7,1,0
	cmplw	6,lev,0
	lwz	chg,S7(1)
	lwz	any,S12(1)
	lwz	nxt,S4(1)
	bctr

call:	lis	10,5f@ha
	addi	10,10,5f@l
	b	keep
5:	lwz	3,OBJ(1)
	subf	4,recs,info
	lis	8,0x63
	srwi	4,4,6
	lwz	3,0(3)
	mr	5,info
	mr	6,info
	lfs	1,0x6a0c(8)
	bl	a636900
	lis	10,sync@ha
	addi	10,10,sync@l
	mtctr	10
	b	back

deep:	stw	act,S8(1)
	stw	3,SN(1)
	li	10,0
	stw	above,SP(1)
	stw	10,SA(1)
	beq	6f
	addi	10,info,8
	stw	10,SP(1)
6:	lis	10,7f@ha
	addi	10,10,7f@l
	b	keep
7:	lwz	4,SN(1)
	lis	recs,REC@ha
	addi	recs,recs,REC@l
	slwi	9,4,6
	add	9,9,recs
	lhz	10,54(9)
	stw	10,SN(1)
	lwz	3,OBJ(1)
	lwz	5,SP(1)
	lwz	7,S8(1)
	addi	8,1,SA
	lfd	1,SF(1)
	bl	a636a18
	lwz	10,SN(1)
	cmpwi	10,0
	bne	7b
	lis	10,8f@ha
	addi	10,10,8f@l
	mtctr	10
	b	back
8:	lbz	10,SA(1)
	lwz	act,S8(1)
	b	up
