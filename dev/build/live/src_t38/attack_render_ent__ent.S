 .machine ppc64
 .text
 .globl _start
_start: nop
 .globl .o_job
.o_job: b a3f1988               # original: all cells of one job
 .globl .o_cell
.o_cell: b a3f15a0              # original: one cell
 .globl .o_hit
.o_hit: b a3f1338               # figure stands in front of the planes: exact box, skeleton, skin
 .globl .o_off
.o_off: lwz 0,0x24(3)           # figure is not visible: note it at the entity (0 -> 1); usually it is noted already
 cmpwi 0,0
 bnelr
 b a9c52c
 .globl .o_box
.o_box: b a985580               # box against planes
