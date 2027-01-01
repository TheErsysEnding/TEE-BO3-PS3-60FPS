# link. Made by mk.py from r2_server/link/link.S, do not edit here.
# link: "enter an entity into the list of the world" (5eec80). It is called after everything that could have moved an entity: 80 to 120 times per server frame, about 100 times per
# shot (all targets are put back in time for the shot and then forward again), and about nine of ten calls find the entity exactly where it is entered already. The original needs
# 13 functions for one call and walks the tree of the world (12 levels) in any case. Here everything stands in one piece without calls, and the walk is left out when box, contents and
# place are the ones that stand in the entry already and every node above knows the contents (then the walk of the original changes nothing).
# All results are the same to the last bit: size word +176, rounded angles +444, box +408 / +420, flag +466, the scratch box of the thread (598114 / 598240), entry of the entity.
# To the original, from its beginning: brush models, entities outside of the table, contents with 800000 and without 2008001 (their size word is calculated differently), angles or
# origins beyond +-1048576 or not a number. A box or place that is really new: the tree part of the original (5a452c) with the new box.
# in: r3 entity. Leaf function on the short way (no stack frame, 16 bytes of the area below the stack pointer), uses r0, r4 to r12, f0 to f8, v0 to v19, all condition fields but 2 to 4.
# entity (address & 15 = 8): +0 number, +176 size word, +359 kind, +380 mins, +392 maxs, +404 contents, +408 box from, +420 box to, +432 origin, +444 angles, +464 flags, +466 entered,
#         +467 bit 80 brush model, +476, +484. entry 24933d0 + 32 * number: +0 node, +4 contents, +8 from, +20 to. node 212d000 + 24 * n: +32 contents, +40 distance, +44 axis, +46 parent
 .text
 .globl _start
_start:
 .align 7
.Lk:                             # constants
 .long 0x3f000000, 0x358637be, 0x49800000, 0x42000000    # 0.5, limit of the rounding of angles, 1048576.0, 32.0
 .long 0x02008001, 0x02008001, 0x02008001, 0x02008001
 .align 5
 .globl rl_link
rl_link:
 lwz 4,0(3)                      # r4 = number
 lis 5,a249d3d0@ha
 lwz 9,404(3)                    # r9 = contents
 lis 10,0x200
 lwz 7,a249d3d0@l(5)             # table of the entities
 lwz 8,a249d3d4@l(5)             # and the size of one
 ori 10,10,0x8001
 lbz 6,467(3)
 and 10,9,10
 rlwinm 0,9,0,8,8                # contents 800000
 cntlzw 10,10
 mullw 8,8,4
 srwi 10,10,5                    # 1 = nothing of 2008001
 rlwinm 6,6,0,24,24              # brush model
 slwi 10,10,23
 cmplwi 1,4,1280
 and 0,0,10
 add 7,7,8
 or 6,6,0
 xor 7,7,3
 lwz 11,476(3)
 or 6,6,7
 lwz 12,484(3)
 cmpwi 0,6,0
 bge 1,rl_old
 bne 0,rl_old
 lis 5,a24933d0@ha
 cmpwi 1,11,0
 slwi 6,4,5
 cmpwi 5,12,0
 addi 5,5,a24933d0@l
 crorc 20,6,22                   # cr5.lt = +476 is 0 or +484 is not: box out of the radius
 add 5,5,6                       # r5 = entry of the entity
 bf 20,1f
# radius of the box (613fd4): root of the sum of the squares of the larger ones
 lfs 1,380(3)
 lfs 2,384(3)
 lfs 3,388(3)
 lfs 4,392(3)
 lfs 5,396(3)
 lfs 6,400(3)
 fabs 1,1
 fabs 2,2
 fabs 3,3
 fabs 4,4
 fabs 5,5
 fabs 6,6
 fsub 7,4,1
 fsub 8,5,2
 fsub 0,6,3
 fsel 1,7,4,1
 fsel 2,8,5,2
 fsel 3,0,6,3
 fmuls 2,2,2
 fmadds 1,1,1,2
 fmadds 1,3,3,1
 fsqrts 1,1
 stfs 1,-16(1)
1:
# the object of the entity (5b8b04)
 lis 6,a231f470@ha
 slwi 7,4,1
 addi 6,6,a231f470@l
 lbz 0,359(3)
 lhzx 7,6,7
 cmpwi 7,9,0                     # cr7.eq = no contents
 lis 6,a22ce060@ha
 extsh 7,7
 addi 6,6,a22ce060@l
 cmpwi 1,7,0
 slwi 8,7,7
 slwi 7,7,5
 add 8,8,7
 li 12,0
 add 6,6,8                       # r6 = object
 beq 7,4f                        # no contents: it is only taken out of the list
 bne 1,2f
 li 6,0                          # r6 = 0: none
2:
 cmpwi 0,0,23
 mr 12,9                         # r12 = contents for the entry: kind 23 its own
 beq 0,4f
# scratch box or scratch shape of the thread (5eea30, 598114 / 598240)
 lwz 10,-28556(13)
 lwz 10,8(10)                    # r10 = scratch memory for shapes
 lwz 8,16(10)                    # r8 = box model
 beq 1,3f
 lbz 0,154(6)                    # number of models of the object
 lwz 7,8(6)
 cmpwi 0,0,0
 beq 0,3f
 lwz 7,0(7)                      # its first model
 cmpwi 0,7,0
 beq 0,3f
 lbz 0,192(7)                    # has it shapes?
 lwz 11,132(7)
 cmpwi 0,0,0
 beq 0,3f
 lwz 11,0(11)
 lwz 7,20(10)
 lwz 0,40(8)
 stw 11,0(7)
 lwz 12,44(8)
 or 12,0,12                      # r12 = contents for the entry
 b 4f
3:
 lwz 7,12(10)                    # r7 = box brush
 lwz 0,380(3)
 lwz 10,384(3)
 lwz 11,388(3)
 stw 0,0(8)
 stw 10,4(8)
 stw 11,8(8)
 stw 0,0(7)
 stw 10,4(7)
 stw 11,8(7)
 lwz 0,392(3)
 lwz 10,396(3)
 lwz 11,400(3)
 stw 0,12(8)
 stw 10,16(8)
 stw 11,20(8)
 stw 9,12(7)
 stw 0,16(7)
 stw 10,20(7)
 stw 11,24(7)
 lwz 0,40(8)
 lwz 12,44(8)
 or 12,0,12
4:
# angles that are nearly whole numbers are made whole (5eeb40); size word (what the clients take for the size of the entity)
 li 7,440
 li 8,424
 lvx 3,3,7                       # origin 2, angles
 lvx 2,3,8                       # -, -, origin 0, 1
 lis 11,.Lk@ha
 addi 11,11,.Lk@l
 lvx 4,0,11
 li 0,16
 lvx 18,11,0
 li 7,376
 li 8,392
 vspltisw 19,0
 vspltw 5,4,0                    # 0.5
 vspltw 6,4,1                    # limit
 vspltw 7,4,2                    # 1048576
 vsldoi 9,2,3,8                  # v9 = origin, -
 vspltisw 17,-1
 lvx 0,3,7                       # -, mins
 vaddfp 10,3,5
 lvx 1,3,8                       # maxs, contents
 vspltw 8,4,3                    # 32.0
 vcmpbfp 13,3,7
 vspltisw 16,1
 vcmpbfp 14,9,7
 vsldoi 0,0,0,4                  # v0 = mins, -
 vsldoi 12,19,17,12              # 0, -1, -1, -1
 vrfim 10,10
 vcfsx 4,16,0                    # v4 = 1.0
 vaddfp 15,1,8                   # maxs 2 + 32
 vor 13,13,14
 vsubfp 14,4,0                   # 1 - mins 2
 vctsxs 8,1,0
 vsubfp 11,10,3
 vcmpequw. 13,13,19              # all within the limits?
 vspltisw 5,-8
 vctsxs 15,15,0
 vsrw 5,17,5                     # 255
 vctsxs 14,14,0
 vmaddfp 11,11,11,19
 vspltisw 7,-16
 vminsw 8,8,5
 vminsw 15,15,5
 vminsw 14,14,5
 vmaxsw 8,8,16
 vcmpgtfp 11,6,11
 vmaxsw 15,15,16
 vspltisw 6,8
 vmaxsw 14,14,16
 vand 11,11,12
 vslw 15,15,7
 vslw 14,14,6
 vsel 10,3,10,11                 # origin 2, new angles
 bge 6,rl_old
 vor 15,15,14
 vspltw 8,8,0
 vspltw 15,15,2
 vsrw 5,17,6                     # ffffff
 vor 15,15,8                     # height, depth, width
 vspltw 13,1,3
 vcmpequw 14,15,5
 vand 13,13,18
 vsel 15,15,16,14                # ffffff would mean "brush model": 1
 vcmpequw 13,13,19
 li 7,176
 vandc 15,15,13                  # only with contents 2008001, otherwise 0
 vcmpequw. 14,10,3
 stvewx 15,3,7
# the box: origin + mins and maxs or origin -+ radius, one unit more on every side
 bf 20,5f
 li 7,-16
 lvx 0,1,7
 vspltw 1,0,0
 vspltisw 7,-1
 vslw 7,7,7
 vxor 0,1,7                      # - radius
5:
 vaddfp 0,9,0
 vaddfp 1,9,1
 li 7,408
 vsubfp 0,0,4                    # v0 = box from
 li 8,424
 vaddfp 1,1,4                    # v1 = box to
 li 11,428
 blt 6,6f
 li 0,444                        # new angles (rare)
 stvewx 10,3,0
 li 0,448
 stvewx 10,3,0
 li 0,452
 stvewx 10,3,0
6:
 vsldoi 2,0,0,12
 li 0,1
 vspltw 3,1,0
 vsldoi 5,1,1,4
 stb 0,466(3)
 vsldoi 2,2,3,4                  # from 0, 1, 2, to 0
 lhz 10,0(5)                     # r10 = node of the entry
 stvx 2,3,7
 stvewx 5,3,8                    # to 1
 stvewx 5,3,11                   # to 2
 beq 7,.Lout
# with an object the box in the list is a different one: flag 2 a fixed one (figures), flag 4 the radius of the object
 cmpwi 0,6,0
 lhz 7,464(3)
 beq 0,8f
 andi. 0,7,6
 beq 0,8f
 andi. 0,7,2
 beq 0,7f
 lis 7,ae36580@ha
 addi 7,7,ae36580@l
 lvx 2,0,7
 li 8,16
 lvx 3,7,8
 li 11,32
 lvx 5,7,11
 vsldoi 2,2,3,12                 # e3658c
 vsldoi 3,3,5,8                  # e36598
 vaddfp 0,9,2
 vaddfp 1,9,3
 b 8f
7:
 li 8,128
 lvx 2,6,8
 vspltisw 7,-1
 vspltw 2,2,2                    # radius of the object (+136)
 vslw 7,7,7
 vxor 3,2,7
 vaddfp 0,9,3
 vaddfp 1,9,2
8:
# is that what the entry says already?
 li 8,16
 lvx 2,0,5
 lvx 3,5,8
 lwz 11,4(5)
 vspltw 5,0,2
 vsldoi 6,2,2,8
 vsldoi 5,5,1,12                 # from 2, to 0, 1, 2
 vsldoi 6,6,0,8                  # (node, contents,) from 0, 1
 vxor 5,5,3
 vxor 6,6,2
 xor 11,11,12
 cmpwi 1,10,0                    # not entered anywhere
 vor 5,5,6
 cmpwi 0,11,0
 vcmpequw. 5,5,19
 slwi 7,10,1
 lis 6,a212d000@ha
 add 7,7,10
 addi 6,6,a212d000@l
 beq 1,.Lnew
 slwi 7,7,3
 bne 0,.Lnew
 add 7,7,6                       # r7 = the node
 bge 6,.Lnew
# it must cut the plane of its node, otherwise it belongs into a child or the node may be divided
 lhz 8,44(7)
 lfs 1,40(7)
 slwi 8,8,2
 add 8,8,5
 lfs 2,8(8)
 lfs 3,20(8)
 lwz 11,404(3)
 fcmpu 0,2,1
 fcmpu 1,3,1
 or 11,11,12
 cror 2,0,2                      # from <= distance
 cror 6,5,6                      # to >= distance
 crand 2,2,6
 bf 2,.Lnew
# every node from here to the root must know the contents
 li 0,0
9:
 lhz 8,46(7)
 lwz 10,32(7)
 slwi 9,8,1
 andc 10,11,10
 add 9,9,8
 cmpwi 0,8,0
 slwi 9,9,3
 or 0,0,10
 add 7,9,6
 bne 0,9b
 cmpwi 0,0,0
 beqlr 0
.Lnew:                           # a new box, new contents or a new place: the tree
 mflr 0
 std 0,16(1)
 stdu 1,-160(1)
 li 7,112
 li 8,128
 stvx 0,1,7
 mr 3,5
 stvx 1,1,8
 addi 4,1,112
 addi 5,1,128
 mr 6,12
 bl a5a452c
 ld 0,176(1)
 addi 1,1,160
 mtlr 0
 blr
.Lout:                           # no contents: out of the list, if it is in one
 cmpwi 0,10,0
 beqlr 0
 mr 3,5
 b a5a4320
rl_old:
 stdu 1,-416(1)
 b a5eec84
