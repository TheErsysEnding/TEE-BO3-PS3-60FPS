# dvar.S: value of a setting as integer (621bd0) and as float (621dd8), without a stack frame for the types that are really asked for.
# Setting: +6 type (1 yes/no, 2 float, 6 and 7 integer, others text), +8 value. No setting (0): integer 0; float: old way (constant).
 .text
 .align 7
 .globl dv_int
 .globl dv_flt
dv_int: cmpwi 3,0
 beq- 1f
 lbz 4,6(3)
 lwz 0,8(3)
 rlwinm 4,4,0,0,30          # 6 and 7 -> 6
 cmpwi 4,6
 bne- 2f
 extsw 3,0
 blr
1: li 3,0
 blr
2: stdu 1,-128(1)
 b a621bd4
dv_flt: cmpwi 3,0
 beq- 3f
 lbz 4,6(3)
 lfs 1,8(3)
 cmpwi 4,2
 beqlr+
3: stdu 1,-128(1)
 b a621ddc
