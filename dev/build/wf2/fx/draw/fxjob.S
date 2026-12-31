/* fxjob.S: changed instructions of the SPE job fx_draw (own code): every effect surface tells the main processor what its elements need.
   Sprite loop: $116 = effect element in the local store (+bc: flags of the flipbook, +1f0: fade distance of the soft edge), $81 = its flag that begins a new surface when it changes (bit 0).
   New bits of $81: 1..4 = bits 4..7 of the flags (10 = two pictures are blended, 20 = played backwards, 80 = has a flipbook), 5 = fade distance 0.
   A surface therefore holds only elements that need the same.  Registers $57, $59 and $60 are free there (spulive.py), the stores left out were never read. */
	.text
/* @7070 */
	ai	$60,$116,188
	lqd	$57,496($116)
	lqd	$59,0($60)
	rotqby	$57,$57,$116
	rotqby	$59,$59,$60
	ceqi	$57,$57,0
	rotmi	$59,$59,-27
	andi	$57,$57,32
/* @70a4 */
	andi	$59,$59,30
	or	$59,$59,$57
	brnz	$81,.+0x34
/* @70e4 */
	or	$81,$81,$59
/* function 8848 (enter the surface): the last word of its 16 bytes was never written; it gets the byte with the bits; the old uses of the flag look at bit 0 only */
/* @8924 */
	rotqmbyi	$25,$84,-12
/* @89cc */
	andi	$6,$84,1
/* @89d8 */
	brhnz	$4,.+0x10
/* @8a10 */
	andi	$69,$84,1
/* function 8ab0 (enter a surface of the other kinds): the four words were taken from the buffer, so the last one could still hold the bits of an earlier surface: now 0 */
/* @8b84 */
	il	$34,0
