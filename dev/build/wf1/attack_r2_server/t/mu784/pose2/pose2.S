 .text
 .globl _start
_start:
 .align 4
 .globl .o_hit
.o_hit:                        # the originals: first instruction, then the rest
 stdu 1,-192(1)
 b a630104
 .globl .o_geo
.o_geo:
 stdu 1,-176(1)
 b a630d78
 .globl h_svpose
h_svpose:                      # 5efcb4 instead of bl 38bec4: r3 entity, r4 bits, r30 object, r24 flags of the entity (2 = the hit locations are asked for next)
 lbz 5,506(3); andi. 6,24,2; cmpwi 1,5,2; beq 1f; bne 1,1f
 mflr 0; std 0,16(1); stdu 1,-128(1); std 3,112(1); std 4,120(1)
 mr 3,30
 bl .pb_both
 ld 3,112(1); ld 4,120(1); addi 1,1,128; ld 0,16(1); mtlr 0
1: b a38bec4
 .globl h_clpose
h_clpose:                      # 191ec8 instead of bl 116a20: r3 entity, r4 object, r5 bits, r31 not 0 = the hit locations are asked for next
 cmpwi 31,0; lbz 6,2(3); lbz 7,5(3); beq 1f           # only for a normal zombie: type 18, no ragdoll (+5), no modified body (+28), nothing hanging on its bones (+996).
 lbz 8,28(3); lwz 9,996(3); xori 6,6,18; or 7,7,8; or 6,6,7; or 6,6,9; cmpwi 6,0; bne 1f        # Then the steps in front of the calculation work once per bone only
 mflr 0; std 0,16(1); stdu 1,-144(1); std 3,112(1); std 4,120(1); std 5,128(1)
 mr 3,4; mr 4,5
 bl .pb_both
 ld 3,112(1); ld 4,120(1); ld 5,128(1); addi 1,1,144; ld 0,16(1); mtlr 0
1: b a116a20
