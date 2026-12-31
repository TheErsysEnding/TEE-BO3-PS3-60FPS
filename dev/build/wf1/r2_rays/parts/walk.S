# walk. Made by mk.py from r2_rays/walk/walk.S, do not edit here.
# The two walks through the entity tree of the client: 192c40 (moving bodies) and 192278 (rays). Only the loop over the entities of a tree node is new, everything around it stays.
# Old: movement asks 5 small lookup functions about every entity (4 lines of memory) and then looks at its box; nearly all of them fail there. New: first all boxes of the list, two at a time, with the operations of
# 5a1e04; whatever is touched goes to the original functions in the original order (192670, 5a1e04 + 191a78), and they ask everything again with the fraction of that moment. An entity whose box is not touched
# has no effect in the old program either: what it asks before (192670 up to 192928) only reads. The way to the nearest hit can only become shorter, so a box that was not touched stays so.
# No work memory. Made by walk/walk.py out of walk/walk.txt.
 .text
 .globl _start
_start:
 .globl w_move
 .globl w_ray
 .set IDX,112                   # numbers of the entities, 16 bytes for two
 .ifndef MX
 .set MX,16                     # pairs at once
 .endif
 .set OKS,IDX+16*MX             # result for two, 16 bytes
 .set SV,OKS+16*MX              # v20 to v25
 .set FS,SV+96                  # fraction the boxes were asked with
 .set FR,FS+16
 .macro enter                   # own frame inside of the frame of the walk
 stdu 1,-FR(1)
 li 3,SV
 li 4,SV+16
 stvx 20,3,1
 stvx 21,4,1
 li 5,SV+32
 li 6,SV+48
 stvx 22,5,1
 stvx 23,6,1
 li 7,SV+64
 li 8,SV+80
 stvx 24,7,1
 stvx 25,8,1
 .endm
 .macro leave
 li 3,SV
 li 4,SV+16
 lvx 20,3,1
 lvx 21,4,1
 li 5,SV+32
 li 6,SV+48
 lvx 22,5,1
 lvx 23,6,1
 li 7,SV+64
 li 8,SV+80
 lvx 24,7,1
 lvx 25,8,1
 addi 1,1,FR
 .endm
 .macro vset Q,RES,S            # constants of the way: S = place of the begin in the question
 li 3,\S
 li 4,\S+16
 li 5,16
 lvx 19,3,\Q
 vspltisw 9,-1
 lvx 7,4,\Q
 lis 8,cst@ha
 vspltisw 10,1
 lvlx 6,5,\RES                  # fraction
 addi 8,8,cst@l
 lvx 11,0,8                     # y z x
 vsubfp 18,7,19
 vslw 9,9,9
 vspltw 6,6,0
 lwz 0,16(\RES)
 vcfsx 10,10,1
 li 3,16
 vandc 17,18,9
 li 5,24
 vmaddfp 5,18,6,19
 li 4,8
 vperm 16,18,18,11
 li 7,16
 vperm 15,17,17,11
 stw 0,FS(1)
 vminfp 14,5,19
 li 10,IDX
 vmaxfp 13,5,19
 li 11,OKS
 vxor 24,24,24
 .endm
 .macro nexta I,R               # r12 = number of the first, r6 = its record, r0 = next
 addi 12,\I,-1
 slwi 6,12,5
 slwi 0,12,2
 subf 6,0,6
 add 6,\R,6
 lhz 0,2(6)
 .endm
 .align 4
w_move:                         # 192d0c: r24 first entity + 1, r27 client, r28 node, r29 question, r30 end, r31 answer
 lis 9,0xf3
 lis 8,0xe0
 lwz 10,0x73f4(9)               # first client
 rldicr 26,27,2,61
 addi 9,9,0x73fc
 addi 8,8,-4260
 lwzx 25,9,26                   # entities of this client
 addis 10,10,9
 lwzx 26,8,26                   # records of the tree
 lwz 7,-0x1430(10)
 lwz 6,-0x1450(10)              # number of the predicted player: another place in memory
 lwz 5,96(29)                   # entity to be left out
 lbz 4,52(31)
 lwz 3,16(31)
 rlwinm 7,7,0,29,30
 rlwinm 0,29,0,28,31
 cmpw 1,6,5
 cmpwi 0,7,0
 slwi 3,3,1
 or 4,4,0
 cmpwi 7,3,0
 cmpwi 6,4,0                    # answer is final already, or the question does not lie on 16 bytes
 beq 1f
 bne 1,m_old                    # the predicted player is not the one left out
1: bne 6,m_old
 beq 7,m_old
 addi 25,25,64                  # boxes
 mr 9,24
 li 0,2*MX
 li 7,23
 mtctr 0
2: addi 9,9,-1                  # ask for the boxes of the whole list
 slwi 11,9,5
 slwi 12,9,2
 mulli 8,9,1592
 subf 11,12,11
 add 11,26,11
 add 8,25,8
 lhz 9,2(11)
 dcbt 0,8
 cmpwi 9,0
 dcbt 7,8
 beq 3f
 bdnz 2b
3: enter
 vset 29,31,48
 li 9,16
 lvx 12,0,29                    # small side of the body, first number of the large side
 lvx 8,9,29
 vsldoi 8,12,8,12
m_lp: nexta 24,26
 mulli 9,12,1592
 stwx 12,10,1
 addic 12,0,-1                  # (addi would take register 0 as zero)
 add 9,25,9                     # box of the first
 srawi 0,12,31                  # all ones: no second one
 slwi 24,12,5
 slwi 23,12,2
 subf 24,23,24
 mulli 23,12,1592
 add 24,26,24
 and 6,6,0
 andc 24,24,0
 or 24,24,6
 add 23,25,23
 mr 6,9
 lhz 24,2(24)                   # the one after both
 and 9,9,0
 andc 23,23,0
 or 9,9,23
 addi 23,10,4
 stwx 12,23,1
 cmpwi 0,24,0
 cmpwi 1,10,IDX+16*MX-16
 lvlx 0,4,6
 lvrx 1,5,6
 lvlx 2,4,9
 lvrx 3,5,9
 lvlx 4,0,6
 lvrx 5,3,6
 vor 6,0,1
 lvlx 7,0,9
 lvrx 20,3,9
 vor 21,2,3
 lvx 22,7,8
 vor 23,4,5
 vsldoi 0,6,6,4
 vspltisw 1,-1
 vor 2,7,20
 vsldoi 3,21,21,4
 vaddfp 4,23,12
 vaddfp 5,0,8
 vaddfp 6,2,12
 vaddfp 7,3,8
 vsubfp 20,4,13
 vaddfp 21,5,4
 vsubfp 23,5,4
 vaddfp 0,7,6
 vsubfp 2,7,6
 vsubfp 3,14,5
 vsubfp 4,14,7
 vsubfp 5,6,13
 vmaddfp 7,21,10,9
 vmaddfp 6,23,10,9
 vmaddfp 21,0,10,9
 vmaddfp 23,2,10,9
 vmaxfp 0,3,20
 vmaxfp 2,4,5
 vcmpgtfp 3,9,0
 vsubfp 20,19,7
 vperm 4,6,6,11
 vmaddfp 5,6,15,9
 vsubfp 0,19,21
 vperm 7,23,23,11
 vmaddfp 6,23,15,9
 vcmpgtfp 21,9,2
 vmaddfp 23,4,17,9
 vmaddfp 2,7,17,9
 vperm 4,20,20,11
 vmaddfp 7,20,16,9
 vperm 20,0,0,11
 vmaddfp 0,0,16,9
 vmaddfp 4,4,18,9
 vaddfp 5,5,23
 vmaddfp 23,20,18,9
 vaddfp 20,6,2
 vsubfp 6,7,4
 vsubfp 2,0,23
 vandc 7,6,9
 vandc 4,2,9
 vsubfp 0,5,7
 vsubfp 23,20,4
 vcmpgefp 6,0,9
 vcmpgefp 2,23,9
 vand 5,3,6
 vand 7,21,2
 vperm 20,5,7,22
 vcmpequw 25,20,1
 vor 24,24,25
 stvx 25,11,1
 addi 10,10,16
 addi 11,11,16
 beq m_ch
 blt 1,m_lp
m_ch: vxor 0,0,0
 vcmpequw. 0,24,0
 add 25,10,1
 addi 23,1,IDX
 bge 6,m_hit                    # one of them is touched
m_nx: leave
 cmpwi 24,0
 bne w_move                     # a long list goes on
 b a192d78
 .macro m_one O
 lwz 0,OKS-IDX+\O(23)
 lwz 4,\O(23)
 cmpwi 0,0
 lwz 5,96(29)
 beq 9f
 cmpwi 1,4,0
 cmpw 7,4,5
 blt 1,9f
 beq 7,9f
 mr 3,29
 mr 5,31
 bl a192670
 lbz 0,52(31)
 lwz 3,16(31)
 cmpwi 0,0
 slwi 3,3,1
 cmpwi 1,3,0
 bne m_ret
 beq 1,m_ret
9:
 .endm
m_hit: m_one 0
 m_one 4
 addi 23,23,16
 cmplw 23,25
 blt m_hit
 b m_nx
m_ret: leave
 b a192f64
m_old: lis 25,224               # as before: 192d0c
 b a192d10
 .align 4
w_ray:                          # 192354: r21 first entity + 1, r25 client, r26 entity to be left out, r27 node, r28 question, r29 end, r30 answer, r31 context
 lwz 0,44(31)                   # a function that decides about every entity
 rlwinm 9,28,0,28,31
 lis 8,0xe0
 rldicr 24,25,2,61
 addi 8,8,-4260
 cmpwi 0,0
 cmpwi 1,9,0
 bne r_old
 bne 1,r_old
 lwzx 24,8,24                   # records of the tree
 enter
 vset 28,30,0
r_lp: nexta 21,24
 stwx 12,10,1
 addic 12,0,-1                  # (addi would take register 0 as zero)
 srawi 0,12,31
 slwi 21,12,5
 slwi 9,12,2
 subf 21,9,21
 add 21,24,21
 and 9,6,0
 andc 21,21,0
 or 9,21,9
 addi 22,10,4
 lhz 21,2(9)
 addi 6,6,4
 stwx 12,22,1
 addi 9,9,4
 cmpwi 0,21,0
 cmpwi 1,10,IDX+16*MX-16
 lvlx 0,4,6
 lvrx 1,5,6
 lvlx 2,4,9
 lvrx 3,5,9
 lvlx 4,0,6
 lvrx 5,3,6
 vor 6,0,1
 lvlx 7,0,9
 lvrx 20,3,9
 vor 21,2,3
 lvx 22,7,8
 vor 23,4,5
 vsldoi 0,6,6,4
 vspltisw 1,-1
 vor 2,7,20
 vsldoi 3,21,21,4
 vaddfp 4,0,23
 vsubfp 5,0,23
 vaddfp 6,3,2
 vsubfp 7,3,2
 vsubfp 20,14,0
 vsubfp 21,23,13
 vsubfp 0,14,3
 vsubfp 23,2,13
 vmaddfp 3,4,10,9
 vmaddfp 2,5,10,9
 vmaddfp 4,6,10,9
 vmaddfp 5,7,10,9
 vmaxfp 6,20,21
 vmaxfp 7,0,23
 vcmpgtfp 20,9,6
 vsubfp 21,19,3
 vperm 0,2,2,11
 vmaddfp 23,2,15,9
 vsubfp 6,19,4
 vperm 3,5,5,11
 vmaddfp 2,5,15,9
 vcmpgtfp 4,9,7
 vmaddfp 5,0,17,9
 vmaddfp 7,3,17,9
 vperm 0,21,21,11
 vmaddfp 3,21,16,9
 vperm 21,6,6,11
 vmaddfp 6,6,16,9
 vmaddfp 0,0,18,9
 vaddfp 23,23,5
 vmaddfp 5,21,18,9
 vaddfp 21,2,7
 vsubfp 2,3,0
 vsubfp 7,6,5
 vandc 3,2,9
 vandc 0,7,9
 vsubfp 6,23,3
 vsubfp 5,21,0
 vcmpgefp 2,6,9
 vcmpgefp 7,5,9
 vand 23,20,2
 vand 3,4,7
 vperm 21,23,3,22
 vcmpequw 25,21,1
 vor 24,24,25
 stvx 25,11,1
 addi 10,10,16
 addi 11,11,16
 beq r_ch
 blt 1,r_lp
r_ch: vxor 0,0,0
 vcmpequw. 0,24,0
 add 23,10,1
 addi 22,1,IDX
 bge 6,r_hit
r_nx: leave
 cmpwi 21,0
 bne w_ray
 b a192408
 .macro r_one O
 lwz 0,OKS-IDX+\O(22)
 lwz 4,\O(22)
 cmpwi 0,0
 lwz 6,16(30)
 beq 9f
 cmpwi 1,4,0
 cmpw 7,4,26
 blt 1,9f
 lwz 7,FS(1)
 beq 7,9f
 cmpw 6,7
 beq 8f                         # still the same fraction: touched
 slwi 5,4,5
 slwi 6,4,2
 lfs 1,16(30)
 subf 5,6,5
 mr 3,28
 add 5,24,5
 addi 4,5,4
 addi 5,5,16
 bl a5a1e04
 cmpwi 3,0
 beq 9f
 lwz 4,\O(22)
8: mr 3,28
 mr 5,30
 bl a191a78
 lwz 0,16(30)
 slwi 0,0,1
 cmpwi 0,0
 beq r_ret
9:
 .endm
r_hit: r_one 0
 r_one 4
 addi 22,22,16
 cmplw 22,23
 blt r_hit
 b r_nx
r_ret: leave
 b a19258c
r_old: lis 23,224               # as before: 192354
 b a192358
 .balign 16
cst: .long 0x04050607,0x08090a0b,0x00010203,0x0c0d0e0f      # y z x
 .long 0x00040808,0x10141818,0x00040808,0x10141818          # two entities, one word each
