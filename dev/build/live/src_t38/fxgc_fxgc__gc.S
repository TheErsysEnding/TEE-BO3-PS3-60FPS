# garbage collection of the effects on the PPE only (281d50), the SPE programs fx_update, fx_update_remaining, fx_update_portalled, fx_spawn no longer do it.
 .machine ppc64
 .text
 .globl _start
_start:
 .globl gc_sort
gc_sort:                       # 28ee30 instead of bl 2816b0 (r3 effect system, r4 client): fx_post_update collects BEFORE the effects are sorted, as if the last SPE job had done it
 mflr 0
 std 0,16(1)
 stdu 1,-128(1)
 std 3,112(1)
 std 4,120(1)
 bl a281d50                    # does nothing when nothing has ended or somebody still works with the effects
 ld 3,112(1)
 ld 4,120(1)
 addi 1,1,128
 ld 0,16(1)
 mtlr 0
 b a2816b0
 .globl gc_pf
gc_pf:                         # 281e08 instead of addic r30,r30,-1: the same, and the state of the effect ten places further on is fetched (one cache miss for every effect).  r4 ring, r27 effect system, r30 place, r11 r12 free
 addi 30,30,-1
 addi 11,30,-10
 rlwinm 11,11,1,21,30
 add 11,11,4
 lwz 12,0x8e8(27)
 lhz 11,0x30(11)
 rldicr 11,11,5,58
 add 11,11,12
 addi 11,11,0x180
 dcbt 0,11
 b a281e0c
