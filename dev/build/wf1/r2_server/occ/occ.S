	.text
	.globl _start
_start:
# place 3ee718 (was lis r3,225): r14 = 1967940, r15 = the eye, r22 = planes of the view, r1+112 = a point in front of the eye, r21 = number of the near plane in the view
# everything behind the loop (3eefc0) reads its registers out of the frame of 3ee3a8
	.globl oc_loop
oc_loop:
	ori 3,14,0
	ori 4,15,0
	ori 5,22,0
	addi 6,1,112
	ori 7,21,0
	addis 8,14,1
	addi 8,8,-23312            # 1967940 + a4f0 = 1971e30, the planes of the shapes
	lis 9,ae0b890@ha
	addi 9,9,ae0b890@l
	lis 10,a1973280@ha
	addi 10,10,a1973280@l
	bl .occ_all
	b a3eefc0
