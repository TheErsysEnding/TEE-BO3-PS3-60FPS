/* tr_st1 / tr_st2: a ray starts its way through the tree of planes of the map deep down instead of at the root.
   59a8a8 (trace) and 59c3c0 (line of sight) begin every ray at node 0 and go through about 60 nodes before the first plane that really cuts the ray, always the same ones for all rays of a place.
   Here every thread remembers up to 7 boxes (half size 200, 200, 128) and the node where the common way of ALL rays inside the box ends. A ray inside such a box begins at that node.
   Exact: on the common way every plane keeps a distance of 1.125 + size of the box from the middle of the box, the old code compares with 0.125 + size of the moved body; the size of the body is taken
   from the room inside the box, so every comparison of the old code would have come out the same way (rounding errors are below 0.1, the reserve is 1.0). Nothing is written on that way.
   The old functions stay as they are, only the five calls from outside (node 0) come here; calls of the functions to themselves do not.
   W: 512 bytes, zero at the start: 4 x {owner (r13 of the thread), table of nodes, table of leaves, number of misses (16 bit) and next place (16 bit)}, then 4 x 7 x {middle x y z, node}.
   Every thread writes only to its own part. Another map (other tables) empties the boxes. */
	.text
	.globl _start
	.globl tr_st1
	.globl tr_st2
_start:
	.set FR,160
	.set O,48		/* middle of the ray */
	.set C,64		/* middle of the box */
	.set RO,80		/* room of the ray inside the box */
	.set BC,96		/* best box so far and its node */
	.set SV,112

tr_st2:	li	12,1
	b	1f
tr_st1:	li	12,0
1:	lis	9,0xe1
	lis	10,W@ha
	lwz	9,0x38d0(9)		/* map */
	addi	10,10,W@l
	or	0,3,5
	cmpwi	7,12,0
	or	0,0,6
	andi.	0,0,15
	lvx	0,0,5			/* begin */
	lvx	1,0,6			/* end */
	bne	out
	lwz	12,0(10)		/* the part of this thread */
	lwz	0,16(10)
	cmplw	0,12,13
	cmplw	1,0,13
	addi	11,10,64
	lwz	12,32(10)
	lwz	0,48(10)
	beq	own
	addi	10,10,16
	addi	11,11,112
	beq	1,own
	cmplw	0,12,13
	cmplw	1,0,13
	addi	10,10,16
	addi	11,11,112
	beq	own
	addi	10,10,16
	addi	11,11,112
	beq	1,own
	b	claim
own:	lwz	12,96(9)
	lwz	0,4(10)
	cmplw	1,12,0
	lwz	12,104(9)
	lwz	0,8(10)
	cmplw	12,0
	bne	1,new
	bne	new
vec:	lis	12,cst@ha
	li	0,16
	addi	12,12,cst@l
	lvx	3,0,12			/* half size of the boxes */
	lvx	2,12,0			/* takes the sign and the 4th number away */
	li	0,64
	vspltisw 5,1
	lvx	4,3,0			/* size of the body */
	vaddfp	6,0,1
	vcfsx	5,5,1			/* 0.5 */
	vsubfp	7,1,0
	vxor	8,8,8
	lbz	0,188(3)
	vand	4,4,2
	vmaddfp	6,6,5,8			/* middle of the ray */
	vand	7,7,2
	cmpwi	0,0
	vmaddfp	7,7,5,8			/* half length */
	bne	2f
	li	0,192			/* no point: planes that are not along an axis use +200 */
	lvx	9,3,0
	vspltw	9,9,2
	vand	9,9,2
	vmaxfp	4,4,9
2:	vaddfp	7,7,4
	li	0,7
	mr	12,11
	vsubfp	7,3,7			/* room of the ray inside a box */
	mtctr	0
3:	lvx	9,0,12
	vsubfp	10,9,6
	vand	10,10,2
	vcmpgefp. 10,7,10
	blt	6,hit			/* all four true */
	addi	12,12,16
	bdnz	3b
	vcmpgefp. 10,7,8		/* no box: does the ray fit into one? */
	bge	6,out
	lhz	12,12(10)		/* only every 8th time a new box */
	addi	12,12,1
	sth	12,12(10)
	andi.	0,12,7
	beq	fill
out:	bne	7,4f
	b	a59a8a8
4:	b	a59c3c0

hit:	lwz	4,12(12)
	cmplw	12,11
	extsw	4,4
	beq	5f
	addi	12,12,-16		/* boxes that are used often move to the front */
	li	0,16
	lvx	10,0,12
	stvx	9,0,12
	stvx	10,12,0
5:	cmpwi	4,0
	lwz	12,96(9)
	blt	out
	slwi	0,4,1
	add	0,0,4
	slwi	0,0,2
	dcbt	12,0
	b	out

claim:	addi	10,10,-48		/* first time in this thread */
	addi	11,11,-336
	li	12,4
	mtctr	12
6:	lwz	0,0(10)
	cmpwi	0,0
	bne	7f
	lwarx	0,0,10
	cmpwi	0,0
	bne	7f
	stwcx.	13,0,10
	bne	6b
	b	own
7:	addi	10,10,16
	addi	11,11,112
	bdnz	6b
	b	out

new:	lwz	12,96(9)		/* another map: forget everything */
	lwz	0,104(9)
	stw	12,4(10)
	stw	0,8(10)
	li	0,0
	stw	0,12(10)
	vxor	9,9,9
	li	0,7
	mr	12,11
	mtctr	0
8:	stvx	9,0,12
	addi	12,12,16
	bdnz	8b
	b	vec

/* a new box: middle = middle of the ray, way through the tree with the whole box; where a plane cuts the box, the box moves away from the plane as long as the ray stays well inside, at most 6 times */
fill:	lis	12,cst@ha
	li	0,32
	addi	12,12,cst@l
	vand	10,6,2
	lvx	11,12,0
	vcmpgefp. 10,11,10		/* only |x| <= 65536 */
	bge	6,out
	stdu	1,-FR(1)
	std	26,SV(1)
	std	27,SV+8(1)
	std	28,SV+16(1)
	std	29,SV+24(1)
	std	30,SV+32(1)
	std	31,SV+40(1)
	mr	31,12
	li	0,O
	stvx	6,1,0
	addi	26,1,C
	stvx	6,0,26
	li	0,RO
	stvx	7,1,0
	lwz	9,96(9)
	li	29,-1			/* depth of the best box */
	li	30,6
	lfs	1,O(1)
	lfs	2,O+4(1)
	lfs	3,O+8(1)
	lfs	7,48(31)		/* 1.125 */
round:	lfs	4,0(31)
	lfs	5,4(31)
	lfs	6,8(31)
	li	4,0
	li	28,0
nod:	slwi	0,4,1
	add	0,0,4
	slwi	0,0,2
	add	12,9,0
	lwz	27,0(12)		/* plane */
	lbz	0,16(27)
	lfs	11,12(27)
	cmpwi	0,3
	bge	obl
	slwi	0,0,2			/* along an axis */
	lfsx	0,26,0
	lfsx	12,31,0
	fsubs	0,0,11
	fadds	12,12,7
	b	tst
obl:	lfs	8,0(27)
	lfs	9,4(27)
	lfs	10,8(27)
	fmuls	0,8,1
	fabs	13,8
	fmadds	0,9,2,0
	fmuls	12,13,4
	fabs	13,9
	fmadds	0,10,3,0
	fmadds	12,13,5,12
	fabs	13,10
	fmadds	12,13,6,12
	fsubs	0,0,11
	fadds	12,12,7
tst:	fcmpu	0,0,12			/* distance of the middle against size of the box + 1.125 */
	fneg	13,12
	fcmpu	1,0,13
	bgt	sida
	bnl	1,endw
	lwz	4,8(12)
	b	9f
sida:	lwz	4,4(12)
9:	cmpwi	4,0
	addi	28,28,1
	bge	nod
endw:	cmpw	28,29
	ble	10f
	mr	29,28			/* deeper than before */
	stfs	1,BC(1)
	stfs	2,BC+4(1)
	stfs	3,BC+8(1)
	stw	4,BC+12(1)
10:	cmpwi	4,0
	addi	30,30,-1
	blt	store
	cmpwi	30,0
	beq	store
	lfs	8,0(27)			/* move the box along the normal of the plane that cuts it */
	fsubs	13,12,0
	lfs	9,4(27)
	fadds	11,12,0
	lfs	10,8(27)
	fneg	11,11
	fsel	13,0,13,11
	lfs	11,52(31)
	fmuls	13,13,11
	fmadds	1,13,8,1
	fmadds	2,13,9,2
	fmadds	3,13,10,3
	stfs	1,C(1)
	stfs	2,C+4(1)
	stfs	3,C+8(1)
	lfs	4,O(1)
	lfs	5,O+4(1)
	lfs	6,O+8(1)
	lfs	8,RO(1)
	lfs	9,RO+4(1)
	lfs	10,RO+8(1)
	lfs	11,56(31)		/* 0.75 of the room */
	fsubs	4,1,4
	fsubs	5,2,5
	fsubs	6,3,6
	fmuls	8,8,11
	fmuls	9,9,11
	fmuls	10,10,11
	fabs	4,4
	fabs	5,5
	fabs	6,6
	fcmpu	0,4,8
	fcmpu	1,5,9
	bgt	store
	fcmpu	0,6,10
	bgt	1,store
	bgt	store
	b	round
store:	lwz	4,BC+12(1)
	li	0,BC
	lhz	12,14(10)
	lvx	9,1,0
	addi	0,12,16
	extsw	4,4
	stvx	9,11,12
	cmpwi	0,112
	blt	11f
	li	0,0
11:	sth	0,14(10)
	ld	26,SV(1)
	ld	27,SV+8(1)
	ld	28,SV+16(1)
	ld	29,SV+24(1)
	ld	30,SV+32(1)
	ld	31,SV+40(1)
	addi	1,1,FR
	b	out

	.balign	16
cst:	.float	200.0,200.0,128.0,1.0e9
	.long	0x7fffffff,0x7fffffff,0x7fffffff,0
	.float	65536.0,65536.0,65536.0,65536.0
	.float	1.125,1.001,0.75,0.0
