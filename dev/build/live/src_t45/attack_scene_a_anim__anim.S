# place: 16b87c "stdu r1,-192(r1)" -> "b .anim_all" (anim.c)
 .machine ppc64
 .text
 .globl .o_anim
.o_anim: stdu 1,-192(1)
 b a16b880
 .globl .o_step
.o_step: b ae5d20
 .globl .o_string
.o_string: b a1c9280
