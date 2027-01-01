/* tr_anim(figure, count, notes; time): replaces 637fd0 (main thread, about 370 times per picture: lock the figure, move its animations on, unlock). Same calls with the same arguments, same writes.
   The lock is taken here directly (one read of the line less, isync instead of lwsync as the barrier after taking a lock, no two calls), and the line with the animations is asked for before
   the wait for the lock, not after it. A lock that is taken goes the old way (633c38 sleeps and tries again). */
	.text
	.globl _start
	.globl tr_anim
_start:
tr_anim:
	stdu	1,-192(1)
	mflr	0
	lwz	10,0(3)			/* only for the hint */
	li	9,124
	std	29,160(1)
	li	11,1
	std	30,168(1)
	std	31,176(1)
	dcbt	0,10
	stfd	31,184(1)
	fmr	31,1
	std	0,208(1)
	mr	30,3
	mr	31,5
1:	lwarx	10,9,3
	cmpwi	10,0
	bne-	busy
	stwcx.	11,9,3
	bne-	1b
	isync
2:	lwz	29,0(30)
	cmpwi	29,0
	beq	3f
	lhz	4,4(29)
	cmpwi	4,0
	beq	3f
	li	0,0
	addi	5,1,112
	li	7,1
	fmr	1,31
	stw	0,112(1)
	addi	8,1,144
	sth	0,136(1)
	mr	3,30
	bl	a636a18
	lhz	4,4(29)
	mr	3,30
	cmpwi	4,0
	beq	3f
	fmr	1,31
	mr	6,31
	bl	a637c38
3:	lwsync
	li	4,0
	ld	0,208(1)
	mr	3,30
	stw	4,124(30)
	ld	29,160(1)
	mtlr	0
	ld	30,168(1)
	ld	31,176(1)
	lfd	31,184(1)
	addi	1,1,192
	blr
busy:	mr	3,30
	bl	a633c38
	b	2b
