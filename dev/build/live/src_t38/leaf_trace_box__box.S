/* tr_box(mins, maxs, list, max, contents) -> number: replaces 5a4afc + 5a4858 (server: all entities whose box touches a box, walk through the tree of sectors).
   Same result, same order, same writes: only list[0..number-1]. The old way: one step after the other through chained lists, for every entry two lines out of memory, up to six compares of floats.
   The new way: 1. walk through the tree, note the heads of the lists (whole numbers instead of floats); 2. four lists side by side, the lines of the next entries are asked for before the
   others are looked at, entries with the right contents are noted; 3. all noted ones in the right order, box test with vectors.
   Nothing is written before step 3, so everything unusual (box upside down or not a number, more than 96 lists, more than 128 rounds) goes to the old function. No work memory, no switch. */
	.text
	.globl _start
_start:
	.set FR,6304
	.set SAVE,48		/* 15 x 8: registers */
	.set QN,176		/* mins as whole numbers that sort like the floats */
	.set QX,192		/* maxs */
	.set HEAD,208		/* 96 x 4: first entry of a list, later the place where its entries begin */
	.set PEND,592		/* 1024 x 2: lower halves of the tree that are still to be done (only step 1) */
	.set FLAT,592		/* 513 x 4: entries in the right order (after step 2) */
	.set CHN,2656		/* 4 x 912: entries of the four chains, 0 behind every list */
	.set mins,3
	.set maxs,4
	.set list,5
	.set max,6
	.set mask,7
	.set SV2,8		/* server entity n - 1, +2: number of the next one */
	.set G,9		/* game entity n - 1, +404: contents */
	.set G24,10		/* the end of the box, sometimes in the next line */
	.set h,11
	.set hend,12
	.set x,31
	.set z,17
	.set act,18
/* only in step 1 */
	.set S,17
	.set qn,18
	.set qx,19
	.set pend,20
	.set pend0,21
	.set cur,22
	.set n,23
	.set f,24
	.set d,25
	.set a,26
	.set s,27
	.set t,28
	.set mx,29
	.set mn,30

	.macro step t,y,w,cr,fin,go,end
	ble	\cr,\fin
\go:	lwzx	0,G,\y			/* contents */
	lhzx	x,SV2,\t			/* next one of the list */
	and	0,0,mask
	stwu	\y,4(\w)
	cntlzw	0,0
	mulli	\y,x,848
	rlwinm	0,0,29,29,29		/* 4 when nothing fits: the place is used again */
	slwi	\t,x,5
	subf	\w,0,\w
	cmpwi	\cr,x,0
	dcbt	G,\y
	dcbt	SV2,\t
\end:
	.endm
	.macro endlist t,y,w,cr,fin,go,end
\fin:	blt	\cr,\end			/* this chain has nothing more to do */
	cmplw	\cr,h,hend
	stwu	z,4(\w)
	bge	\cr,7f
	lwzu	x,4(h)			/* next list */
	mulli	\y,x,848
	slwi	\t,x,5
	stw	\w,0(h)
	b	\go
7:	addi	act,act,-1
	cmpwi	\cr,act,0
	beq	\cr,flat
	cmpwi	\cr,z,1
	b	\end
	.endm

	.balign 128
	.globl tr_box
tr_box:
	stdu	1,-FR(1)
	li	9,128
	std	17,SAVE(1)
	li	10,256
	lis	S,0x212d01c@ha
	std	18,SAVE+8(1)
	addi	S,S,0x212d01c@l
	std	19,SAVE+16(1)
	dcbt	0,S			/* the first sectors: always the same */
	dcbt	S,9
	lis	8,tr_box@ha
	li	11,384
	addi	8,8,tr_box@l
	li	12,512
	dcbt	1,9			/* own stack: stores do not fetch the line, the loads later would wait */
	dcbt	0,1
	dcbt	8,9			/* the own program text, usually not even in the second cache */
	dcbt	8,10
	std	20,SAVE+24(1)
	dcbt	8,11
	std	21,SAVE+32(1)
	dcbt	8,12
	addi	8,8,512
	std	22,SAVE+40(1)
	dcbt	8,9
	std	23,SAVE+48(1)
	dcbt	8,10
	std	24,SAVE+56(1)
	li	0,16
	dcbt	8,11
	std	25,SAVE+64(1)
	lvlx	0,0,mins
	lvrx	1,mins,0
	std	26,SAVE+72(1)
	lvlx	2,0,maxs
	lvrx	3,maxs,0
	std	27,SAVE+80(1)
	vspltisw 13,-1
	vxor	12,12,12
	std	28,SAVE+88(1)
	vor	0,0,1
	vor	2,2,3
	std	29,SAVE+96(1)
	vsldoi	11,12,13,4		/* 0 0 0 -1 */
	vspltisw 10,1
	std	30,SAVE+104(1)
	vcmpgefp 4,2,0
	std	31,SAVE+112(1)
	vsraw	5,0,13			/* floats -> whole numbers with the same order, -0 = 0 */
	vsraw	6,2,13
	addi	qn,1,QN
	vsrw	7,5,10
	vsrw	8,6,10
	addi	qx,1,QX
	vxor	7,0,7
	vxor	8,2,8
	vor	4,4,11
	vsubuwm	7,7,5
	vsubuwm	8,8,6
	vcmpequw. 4,4,13			/* maxs >= mins three times: no NaN */
	stvx	7,0,qn
	stvx	8,0,qx
	vor	0,0,11			/* fourth field NaN: never greater */
	vor	2,2,11
	lis	SV2,0x24933b2@ha
	lis	G,0x17bb12c@ha
	addi	SV2,SV2,0x24933b2@l
	addi	G,G,0x17bb12c@l
	addi	G24,G,24
	addi	pend0,1,PEND-2
	addi	h,1,HEAD-4
	addi	hend,1,HEAD+4*95
	mr	pend,pend0
	li	cur,1
	bf	24,old

node:	mulli	n,cur,24
	add	n,S,n
	lwz	0,4(n)			/* contents of everything below */
	lhz	f,8(n)			/* first entity */
	lwz	d,12(n)
	lhz	a,16(n)
	and	0,0,mask
	srawi	s,d,31
	cmpwi	0,0
	cmpwi	1,f,0
	clrlwi	t,s,1
	beq	pop
	slwi	a,a,2
	xor	d,d,t
	lwzx	mx,qx,a
	subf	d,s,d
	lwzx	mn,qn,a
	beq	1,1f
	mulli	t,f,848
	slwi	0,f,5
	cmplw	h,hend
	dcbt	G,t
	dcbt	SV2,0
	stwu	f,4(h)
	dcbt	G24,t
	bge	old
1:	cmpw	mx,d
	cmpw	1,mn,d
	lhz	cur,20(n)
	ble	2f
	bge	1,node
	lhz	t,22(n)			/* both halves */
	addi	0,1,PEND+2046
	cmplw	pend,0
	mulli	0,t,24
	sthu	t,2(pend)
	dcbt	S,0
	blt	node
	b	old
2:	lhz	cur,22(n)
	blt	1,node
pop:	cmplw	pend,pend0
	lhz	cur,0(pend)
	addi	pend,pend,-2
	bgt	node

	mr	hend,h
	lis	30,tr_box+0x400@ha
	addi	h,1,HEAD-4
	addi	30,30,tr_box+0x400@l
	li	29,128
	dcbt	0,30
	dcbt	30,29
	li	z,0
	cmplw	h,hend
	li	act,4
	li	0,128
	addi	22,1,CHN-4
	cmpwi	1,z,0
	addi	21,1,CHN+912-4
	dcbt	0,22
	addi	20,1,CHN+1824-4
	cmpwi	6,z,0
	dcbt	0,21
	addi	19,1,CHN+2736-4
	cmpwi	7,z,0
	dcbt	0,20
	dcbt	0,19
	mtctr	0
	beq	none
	cmpwi	z,0
round:	step	30,26,22,1,fin1,go1,end1
	step	29,25,21,0,fin2,go2,end2
	step	28,24,20,6,fin3,go3,end3
	step	27,23,19,7,fin4,go4,end4
	bdnz	round
	b	old			/* too long */
	endlist	30,26,22,1,fin1,go1,end1
	endlist	29,25,21,0,fin2,go2,end2
	endlist	28,24,20,6,fin3,go3,end3
	endlist	27,23,19,7,fin4,go4,end4

flat:	addi	30,1,FLAT-4
	addi	h,1,HEAD-4
	addi	27,G,4
	dcbt	0,30
	addi	26,G,20
1:	lwzu	29,4(h)
	lwzu	x,4(29)
	cmpwi	x,0
	beq	3f
2:	stwu	x,4(30)
	dcbt	26,x			/* sometimes in the next line */
	dcbt	27,x			/* the box may be gone again from the first cache */
	lwzu	x,4(29)
	cmpwi	x,0
	bne	2b
3:	cmplw	h,hend
	blt	1b
	addi	29,1,FLAT-4
	subf	28,29,30
	srwi	28,28,2
	stw	z,4(30)
	cmpwi	28,0
	mtctr	28
	li	3,0
	beq	done
	addi	list,list,-4
	lwzu	x,4(29)
	lvx	5,27,x			/* mins, first of maxs */
	lvx	6,26,x
	vsldoi	6,5,6,12
	vcmpgtfp 5,5,2
	vcmpgtfp 6,0,6
	vor	5,5,6
1:	lwzu	x,4(29)			/* the next one */
	vcmpequw. 7,5,12
	lvx	5,27,x
	lvx	6,26,x
	vsldoi	6,5,6,12
	vcmpgtfp 5,5,2
	vcmpgtfp 6,0,6
	vor	5,5,6
	bt	24,3f			/* the last one touches */
2:	bdnz	1b
done:	ld	17,SAVE(1)
	ld	18,SAVE+8(1)
	ld	19,SAVE+16(1)
	ld	20,SAVE+24(1)
	ld	21,SAVE+32(1)
	ld	22,SAVE+40(1)
	ld	23,SAVE+48(1)
	ld	24,SAVE+56(1)
	ld	25,SAVE+64(1)
	ld	26,SAVE+72(1)
	ld	27,SAVE+80(1)
	ld	28,SAVE+88(1)
	ld	29,SAVE+96(1)
	ld	30,SAVE+104(1)
	ld	31,SAVE+112(1)
	addi	1,1,FR
	blr
3:	lwz	25,-4(29)
	cmpw	3,max
	srwi	25,25,4			/* entity * 848 / 16 = entity * 53 */
	mulli	25,25,1237
	beq	done
	srwi	25,25,16
	addi	3,3,1
	addi	25,25,-1
	stwu	25,4(list)
	b	2b

none:	li	3,0
	b	done

old:	ld	17,SAVE(1)
	ld	18,SAVE+8(1)
	ld	19,SAVE+16(1)
	ld	20,SAVE+24(1)
	ld	21,SAVE+32(1)
	ld	22,SAVE+40(1)
	ld	23,SAVE+48(1)
	ld	24,SAVE+56(1)
	ld	25,SAVE+64(1)
	ld	26,SAVE+72(1)
	ld	27,SAVE+80(1)
	ld	28,SAVE+88(1)
	ld	29,SAVE+96(1)
	ld	30,SAVE+104(1)
	ld	31,SAVE+112(1)
	addi	1,1,FR
	stdu	1,-144(1)
	b	a5a4b00
