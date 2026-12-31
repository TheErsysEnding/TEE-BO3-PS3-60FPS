# anw.S: the animation step of all objects (16b87c) while the main thread waits for the SPE jobs of the physics. Calls between anw.c and the game, and the places
#  1f37c, 20b28 "bl an_go" (was bl 2552c): the two waits          16e7a8 "bl .an_main" (was bl 16b87c / its replacement): the old place of the step
#  9c0c4 "b an_n1" (was stdu r1,-160(r1)), 98e90 "b an_n2" (was stdu r1,-304(r1)): script notify and notes (sounds, effects): written down while the step runs early
#  b8c94 "b an_fr" (was stdu r1,-144(r1)): the object of an entity is taken away
# AN: work memory, zero at the start: +0 r13 of the main thread while a piece of the step runs early, +4 the step has begun early in this picture, +8 r13 of the main thread
 .machine ppc64
 .text
 .globl _start
_start:
 .globl an_go
an_go: b .an_wait
 .globl .o_anim
.o_anim: b a16b87c
 .globl .o_step
.o_step: b ae5d20
 .globl .o_string
.o_string: b a1c9280
 .globl .o_wait
.o_wait: b a2552c
 .globl .o_n1
.o_n1: stdu 1,-160(1)
 b a9c0c8
 .globl .o_n2
.o_n2: stdu 1,-304(1)
 b a98e94
 .globl an_n1
an_n1: lis 12,AN@ha
 lwz 11,AN@l(12)
 cmplw 7,11,13
 bne 7,.o_n1
 li 7,0
 li 8,0
 li 9,0
 b .an_rec
 .globl an_n2
an_n2: lis 12,AN@ha
 lwz 11,AN@l(12)
 cmplw 7,11,13
 bne 7,.o_n2
 li 9,1
 b .an_rec
 .globl an_fr
an_fr: lis 12,AN@ha
 addi 12,12,AN@l
 lwz 11,4(12)
 lwz 10,8(12)
 cmpwi 7,11,0
 beq 7,1f
 cmplw 7,10,13
 bne 7,1f
 mflr 0
 std 0,16(1)
 stdu 1,-144(1)
 std 3,112(1)
 std 4,120(1)
 clrldi 3,4,32
 bl .an_broken
 ld 3,112(1)
 ld 4,120(1)
 addi 1,1,144
 ld 0,16(1)
 mtlr 0
1: stdu 1,-144(1)
 b ab8c98
