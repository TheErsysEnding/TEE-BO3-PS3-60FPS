 .text
 .globl _start
_start:
 .align 4
 .globl h_fsv
h_fsv:                         # 5efca4 instead of bl 630d74 (r3 object, r4 contents, r5 bones): r21 result, r23 question, r24 flags of the entity (2 = hit locations), r29 = r5, r30 object, r31 entity
 lbz 6,506(31); rlwinm 10,24,0,30,30; ori 10,10,1; cmpwi 6,2; cmpwi 1,10,3; bne 3f; bne 1,3f
 ori 10,10,4                   # only actors with the control function 6aee50 that turns the root only: for them the part pose already asks for both kinds of bones at once
3: mr 4,23; mr 5,31; addi 6,1,152; addi 7,1,164; addi 8,1,280; addi 9,1,248
 bl .fg_test
 cmpwi 3,1; blt 2f; beq 1f
 b a5efd34                     # both results are there: which one is nearer
2: b a5f00e8                   # nothing: end of 5ef8c0
1: mr 3,30; lwz 4,52(23); mr 5,29
 bl a630d74
 b a5efca8
 .align 4
 .globl h_fcl
h_fcl:                         # 191eb4 instead of bl 630d74 (r3 object, r4 contents, r5 bones): r26 = r5, r27 object, r28 question, r29 figure, r30 result, r31 not 0 = hit locations
 cmpwi 31,0; lbz 6,2(29); lbz 7,5(29); li 10,0; beq 3f
 lbz 8,28(29); lwz 9,996(29); li 10,2; xori 6,6,18; or 7,7,8; or 6,6,7; or 6,6,9; cmpwi 6,0; bne 3f
 li 10,6                       # only a normal zombie (as in the part pose): type 18, no ragdoll, no modified body, nothing hanging on its bones
3: mr 4,28; mr 5,29; addi 6,1,176; addi 7,1,188; addi 8,1,268; addi 9,1,236
 bl .fg_test
 cmpwi 3,1; blt 2f; beq 1f
 b a191f44
2: b a192210
1: mr 3,27; lwz 4,52(28); mr 5,26
 bl a630d74
 b a191eb8
 .align 4
 .globl .hit_m
.hit_m:                        # 630288 behind its first instruction (the part hit has its hook there) with a finished list of bones: r3 to r7 as 630288, r8 = list of balls (rounds of 20 bytes: 8 * u16 32 * bone, address), r9 = results (0 = touched), r10 = number | generation of the lists << 8
 mflr 0; std 0,16(1); stdu 1,-416(1); vspltisw 0,0; li 11,112; li 0,12; mtctr 0
4: stvx 0,11,1; addi 11,11,16; bdnz 4b
 clrlwi 0,10,24; stw 10,320(1); mtctr 0; li 12,0; li 11,1
5: lwz 0,0(9); lhz 10,0(8); addi 9,9,4; addi 12,12,1; cmpwi 0,0; srwi 10,10,5; addi 8,8,2; add 10,10,1; bne 7f
 stb 11,112(10)
7: andi. 0,12,7; bne 6f
 addi 8,8,4
6: bdnz 5b
 lwsync                        # was the list still the same while we read the numbers of the bones? (630ba8 has worked for a long time in front of this)
 lwz 0,320(1); lis 9,WORK@ha; lwz 9,WORK@l+4(9); srwi 0,0,8; clrlwi 9,9,8; cmpw 0,9; bne 8f
9: bl 3f; addi 1,1,416; ld 0,16(1); mtlr 0; blr
8: vspltisb 0,1; li 11,112; li 0,12; mtctr 0          # no: every bone, as the original
2: stvx 0,11,1; addi 11,11,16; bdnz 2b
 b 9b
3: stdu 1,-1072(1)
 b a63028c
