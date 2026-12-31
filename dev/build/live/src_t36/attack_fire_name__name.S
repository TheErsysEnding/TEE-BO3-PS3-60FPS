# name (bone by its name). Made by mkfire.py from name/name.S, do not edit here.
/* bone by its 16 bit name (642310): four names at once. Nothing remembered, no work memory, no switch (only the changed word) */
	.text
	.globl _start
_start:
/* 642310(model, name, base, out): looks for a 16 bit name in the list of bones; found: number + base to out, 1; otherwise 0. The first one counts.
   Four names at once. Only whole aligned groups of 8 bytes are read, so never anything of another page. */
	.globl nm_find
nm_find:
	lbz 10,188(3)			/* number of names */
	lwz 11,4(3)
	cmpwi 10,0
	li 7,1
	beq 8f
	rlwimi 4,4,16,0,15		/* the name four times */
	rlwimi 7,7,16,0,15		/* 0001 0001 0001 0001 */
	rldicr 9,11,0,60		/* group with the first name */
	rldimi 4,4,32,0
	rldimi 7,7,32,0
	subf 12,9,11			/* bytes in front of it: 0, 2, 4, 6 */
	add 10,10,10
	ld 0,0(9)
	add 3,12,10
	addi 3,3,7
	srdi 3,3,3
	mtctr 3
	sldi 8,7,15			/* 8000 8000 8000 8000 */
	xor 0,0,4
	subf 3,7,0
	andc 3,3,0
	and 3,3,8			/* not 0: one of the four is 0 */
	cmpdi 3,0
	bne 4f
3:	bdz 8f
	.balign 16
1:	ldu 0,8(9)
	xor 0,0,4
	subf 3,7,0
	andc 3,3,0
	and 3,3,8
	cmpdi 3,0
	bne 2f
	bdnz 1b
8:	li 3,0
	blr
2:	nor 12,8,8			/* exact this time: 8000 where the halfword is 0 */
	and 3,0,12
	add 3,3,12
	or 3,3,0
	nor 3,3,12
	cntlzd 3,3
	srdi 3,3,3			/* bytes in front of the first one */
	add 3,3,9
	subf 3,11,3
	clrldi 3,3,32
	cmpw 3,10			/* behind the end of the list */
	bge 8b
	srdi 3,3,1
	add 3,3,5
	sth 3,0(6)
	li 3,1
	blr
4:	cmpwi 12,0			/* first group: names in front of the list do not count */
	li 3,-1
	sldi 12,12,3
	beq 2b
	srd 3,3,12
	orc 0,0,3
	subf 3,7,0
	andc 3,3,0
	and 3,3,8
	cmpdi 3,0
	beq 3b
	b 2b
