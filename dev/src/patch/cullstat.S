 .machine ppc64
 .text
 .globl _start
_start: nop
 .globl h_sphere
h_sphere: b .c_sphere
 .globl h_box
h_box: b .c_box
