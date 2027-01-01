/* tr_time(figure, number, -, notes; time step): replaces 637c38 (moves the times of the animations of a figure on, a tree of records of 64 bytes, one call of the function per record).
   Same results, same calls of 636d38 and 6375d0 with the same arguments in the same order. New: one loop with a small stack; for an animation all three float compares are made first and tested
   afterwards, so the thread waits once instead of five times. Everything unusual (looping animation at its end, animations in step with each other, notes of kind 1, more than LV levels) goes to
   the old function for this record; nothing has been written for it by then.
   Record: +4 flags / data of the animation, +8 time, +12 old time, +20 goal, +24 weight, +28 speed, +32 round, +40 not 0 = animation, +46, +54 next, +56 first below. */
	.text
	.globl _start
	.globl tr_time
_start:
	.set REC,0x27b38f0
	.set LV,16
	.set FR,432
	.set ST,112			/* levels: next record, notes, time step */
	.set SV,368
	.set info,9
	.set obj,31
	.set recs,30
	.set notes,29
	.set nxt,28
	.set lev,27
tr_time:
	rlwinm	info,4,6,10,25
	lis	10,REC@ha
	stdu	1,-FR(1)
	mflr	0
	addi	10,10,REC@l
	std	27,SV(1)
	add	info,info,10
	std	28,SV+8(1)
	std	29,SV+16(1)
	li	nxt,0
	std	30,SV+24(1)
	addi	lev,1,ST-16
	std	31,SV+32(1)
	mr	recs,10
	stfd	31,SV+40(1)
	mr	obj,3
	std	0,FR+16(1)
	mr	notes,6
	fmr	31,1
	b	rec

node:	rlwinm	info,4,6,10,25
	add	info,info,recs
	lhz	nxt,54(info)
	rlwinm	10,nxt,6,10,25
	add	10,10,recs
	dcbt	0,10
rec:	lwz	10,24(info)		/* weight */
	lwz	11,20(info)		/* goal */
	lhz	12,40(info)
	lfs	1,28(info)
	slwi	10,10,1
	slwi	11,11,1
	cmpwi	10,0
	cmpwi	1,11,0
	cmpwi	6,12,0
	mr	6,notes
	lis	8,0x63
	lwz	10,4(info)
	beq	still
	lfs	0,0x7c2c(8)		/* 0.0 */
	bne	1,1f
	li	6,0			/* on the way out: no notes */
1:	beq	6,inner

	lfs	2,48(10)		/* an animation */
	lfs	9,0x7c30(8)		/* 1.0 */
	fmuls	1,1,2
	lfs	3,12(info)
	lhz	5,32(info)		/* round: read and written back like in the old function */
	lfs	4,8(info)
	fmuls	1,1,31
	fadds	5,3,1			/* new time */
	fcmpu	0,1,0
	fcmpu	1,5,9
	fsubs	6,4,5
	fcmpu	6,0,6
	beq	next			/* stands */
	bnl	1,wrap
put:	blt	6,next			/* it is already further */
	andi.	0,6,1
	li	3,-1
	bne	oldone
	andi.	0,6,4
	stfs	5,8(info)
	sth	5,32(info)
	sth	3,46(info)
	beq	next
	mr	3,obj
	mr	4,info
	extsh	5,5
	li	6,0
	li	7,0
	bl	a6375d0
next:	cmpwi	nxt,0
	mr	4,nxt
	bne	node
	addi	0,1,ST-16
	cmplw	lev,0
	beq	done
	lwz	nxt,0(lev)		/* back to the level above */
	lwz	notes,4(lev)
	lfd	31,8(lev)
	addi	lev,lev,-16
	b	next

wrap:	lwz	10,4(10)
	lbz	10,41(10)
	andi.	0,10,1
	bne	oldone			/* begins again */
	lfs	7,0x7c34(8)
	fsubs	8,3,7
	fsel	5,8,9,7
	fsubs	6,4,5
	fcmpu	6,0,6
	b	put

inner:	srwi	10,10,16
	fmuls	1,31,1
	andi.	0,10,3
	lhz	4,56(info)
	fcmpu	1,1,0
	addi	10,1,ST+16*(LV-1)
	bne	oldone			/* in step with each other */
	cmplw	6,lev,10
	cmpwi	4,0
	beq	1,stands
	bge	6,oldone
	beq	next
	stwu	nxt,16(lev)
	stw	notes,4(lev)
	stfd	31,8(lev)
	mr	notes,6
	fmr	31,1
	b	node

still:	li	5,0
	b	2f
stands:	li	5,1
2:	subf	4,recs,info
	lwz	3,0(obj)
	srwi	4,4,6
	lhz	6,148(obj)
	bl	a636d38
	b	next

oldone:	subf	4,recs,info
	mr	3,obj
	srwi	4,4,6
	mr	6,notes
	fmr	1,31
	bl	oldfn
	b	next
oldfn:	stdu	1,-224(1)
	b	a637c3c

done:	ld	0,FR+16(1)
	lfd	31,SV+40(1)
	ld	27,SV(1)
	ld	28,SV+8(1)
	mtlr	0
	ld	29,SV+16(1)
	ld	30,SV+24(1)
	ld	31,SV+32(1)
	addi	1,1,FR
	blr
