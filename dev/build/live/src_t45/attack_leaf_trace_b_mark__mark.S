/* tr_mark(number): replaces 641dd8 (a part of a figure is used in this picture: count it and set its bit, both atomic). Same counter and same bits.
   The bit is nearly always set already (197 of 197 calls of a picture in the full horde). An atomic "or" that changes nothing is the same as a plain read at the same moment, so the second pair
   of lwarx/stwcx. is only done when the bit is still 0. The number of the list (1ca9a04) is read once instead of twice. */
	.text
	.globl _start
	.globl tr_mark
_start:
tr_mark:
	lis	5,0x1cb
	lis	4,0x1ca
	lwz	7,-0x65fc(5)		/* number of the list */
	slwi	6,3,2
	addi	8,4,-0x5680
	addi	4,4,0x2d00
	slwi	10,7,7
	mulli	9,7,16800
	add	6,6,8
	slwi	11,10,2
	rlwinm	12,3,29,3,29
	add	10,10,11		/* list * 640 */
	add	4,4,12
	add	6,6,9
	clrlwi	3,3,27
	add	4,4,10
	li	8,1
1:	lwarx	7,0,6
	addi	7,7,1
	stwcx.	7,0,6
	bne-	1b
	lwz	9,0(4)
	slw	3,8,3
	and	9,9,3
	cmpwi	9,0
	bnelr
2:	lwarx	6,0,4
	or	6,6,3
	stwcx.	6,0,4
	bne-	2b
	blr
