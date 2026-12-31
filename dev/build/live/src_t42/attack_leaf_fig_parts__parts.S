# parts.S: b3ed8(client, figure) = body parts of a figure which is put together from several objects.
# The old function calls five functions per part (one of them walks over all parts again) and waits for every cache
# line alone. Here all lines are asked for together, then everything the old functions would look at is checked.
# Normal case: nothing has to change, only the animation node of every part gets its weight (5 fields). In every other
# case nothing has been written yet and the old function does the work from its start.
#
# place: b3ed8 f821ff41 -> b fig_parts        no work memory, only the stack
#
# figure:  +504 weights of the last picture, +676 flags and weights (2 bytes per part), +672 kind, +1028 list of parts
# list:    +1 "new" flag, then 48 bytes per part: +8 object, +16 callback, +44 state wanted/now, +48 animation, +49 "new"
# object:  +428, +592 number, +600 flags, +896 model, +1024 animation data
 .set FR,400                    # stack frame
 .set TAB,112                   # 16 bytes per part: number, handle -> tree -> root node, node
 .set AB,240                    # weights of part 0
.macro VAL last                 # f1, f2 = old and new weight as whole numbers, cr1 = distance to 64 -> f0
 fcfid 1,1
 fcfid 2,2
 fmuls 0,2,11                   # / 255
 bgt- 1,\last\()f
 fmuls 1,1,11
 fmuls 2,0,10
 fmadds 0,1,9,2                 # between the two pictures
\last:
 fsubs 3,0,12
 fneg 4,0
 fsel 0,3,12,0                  # 0..1
 fsel 0,4,13,0
.endm
 .globl fig_parts
fig_parts:
 lwz 5,1028(4)                  # r5 = list of parts
 lwz 6,672(4)
 lis 7,0xf9
 cmpwi 5,0
 slwi 6,6,2
 addi 7,7,-0x541c               # f8abe4 = table of the kinds
 li 10,505
 extsw 6,6
 beq- 9f                        # list not made yet
 lwzx 6,7,6                     # r6 = kind
 li 9,128
 dcbt 0,5
 dcbt 10,4
 li 10,256
 dcbt 9,5
 dcbt 10,5
 lwz 7,4(6)                     # r7 = description of the parts (count at +52, 80 bytes each from +84)
 lwz 8,52(7)                    # r8 = count
 lbz 11,1(5)
 addi 9,8,-1
 cmpwi 11,0
 cmplwi 1,9,7
 bne- 9f
 bgt- 1,9f                      # 1..8 parts
 stdu 1,-FR(1)
 std 31,FR-8(1)
 std 30,FR-16(1)
 std 29,FR-24(1)
 std 28,FR-32(1)
 std 27,FR-40(1)
 std 26,FR-48(1)
 std 25,FR-56(1)
 std 24,FR-64(1)
 std 23,FR-72(1)
 std 22,FR-80(1)
 std 21,FR-88(1)
 std 20,FR-96(1)
 std 19,FR-104(1)
 std 18,FR-112(1)
 std 17,FR-120(1)
 std 16,FR-128(1)
 std 15,FR-136(1)
 std 14,FR-144(1)
# --- ask for number, model and handle of every object
 extsb 9,3
 lis 30,0xf3
 slwi 10,9,2
 addi 30,30,0x73fc
 lbz 11,505(4)                  # weights of part 0 for the float unit, read back much later
 lbz 12,677(4)
 lwzx 30,30,10                  # r30 = objects of this client
 mulli 9,9,3074
 std 11,AB(1)
 lis 29,0x232
 std 12,AB+8(1)
 addi 29,29,-0x1798             # 231e868 = handle number of every object, 1537 per client
 lis 28,0x22d
 add 29,29,9
 addi 28,28,-0x1fa0             # 22ce060 = handles, 160 bytes each
 lis 27,0xef46
 li 26,592
 ori 27,27,0xc0f7               # 1/199: (object - objects) / 8 * this = number
 li 25,896
 li 24,1024
 li 23,428
 addi 9,5,8
 addi 10,1,TAB
 mtctr 8
1: lwz 11,0(9)
 addi 9,9,48
 subf 12,30,11
 dcbt 26,11
 srwi 12,12,3
 mullw 12,12,27
 dcbt 25,11
 clrlwi 12,12,21
 slwi 0,12,1
 stw 12,0(10)
 lhzx 0,29,0
 extsh 0,0                      # (lhax is microcode)
 slwi 22,0,7
 cmpwi 0,0
 slwi 0,0,5
 add 22,22,28
 beq- 8f                        # object without handle
 add 22,22,0
 dcbt 0,22
 stw 22,4(10)
 addi 10,10,16
 bdnz 1b
# --- handle -> animation tree
 lis 31,0x27b
 addi 9,5,8
 addi 10,1,TAB
 mtctr 8
 ori 31,31,0x38f0               # 27b38f0 = nodes, 64 bytes each
2: lwz 12,4(10)
 lwz 11,0(9)
 addi 9,9,48
 lwz 12,0(12)
 dcbt 24,11
 cmpwi 12,0
 beq- 8f                        # no tree yet
 dcbt 0,12
 stw 12,4(10)
 addi 10,10,16
 bdnz 2b
# --- tree -> root node
 li 22,56
 addi 9,5,8
 addi 10,1,TAB
 mtctr 8
3: lwz 12,4(10)
 lwz 11,0(9)
 addi 9,9,48
 lhz 12,4(12)
 dcbt 23,11
 slwi 12,12,6
 add 12,12,31
 dcbt 22,12
 stw 12,4(10)
 addi 10,10,16
 bdnz 3b
# --- root node -> its first child
 li 21,8
 addi 10,1,TAB
 mtctr 8
4: lwz 12,4(10)
 lhz 11,56(12)
 slwi 11,11,6
 add 11,11,31
 dcbt 21,11
 dcbt 22,11
 stw 11,8(10)
 addi 10,10,16
 bdnz 4b
# --- check everything
 li 30,0                        # r30 = 0 as long as nothing has to be changed
 addi 9,5,4                     # part
 addi 10,1,TAB
 mr 14,4                        # figure + 2 * i
 mr 15,6                        # kind + 4 * i
 mr 16,7                        # description + 80 * i
 mtctr 8
5: lwz 11,4(9)
 lbz 12,676(14)                 # flags
 lbz 17,677(14)                 # weight
 lwz 29,40(9)                   # state wanted, state now
 lwz 28,44(9)                   # animation, "new"
 lwz 27,12(9)                   # callback
 lwz 18,0(10)
 lwz 19,592(11)
 lwz 20,600(11)
 lwz 21,428(11)
 lhz 22,896(11)
 lwz 0,1024(11)
 lwz 26,56(15)                  # model
 andi. 23,12,3
 bne- 6f
51: rlwinm 23,12,31,30,30
 addi 24,17,1
 or 30,30,27
 srwi 24,24,8                   # weight 255
 addi 23,23,1
 srwi 29,29,16
 add 23,23,24
 rlwinm 25,28,0,8,15
 clrlwi 23,23,30                # state wanted: 1 / 2 (full), with flag 4: 3 / 0 (full)
 or 30,30,25
 rlwimi 23,23,8,16,23
 srwi 28,28,24                  # r28 = animation
 xor 29,29,23
 cntlzw 24,28
 or 30,30,29
 cntlzw 0,0
 srwi 24,24,5
 srwi 0,0,5
 or 30,30,24
 xor 18,18,19                   # number as calculated?
 or 30,30,0
 xor 22,22,26                   # model
 or 30,30,18
 rlwinm 12,12,29,31,31          # flag 8 = hidden
 or 30,30,22
 neg 12,12
 lwz 18,4(10)                   # root node
 xor 20,20,12
 xor 21,21,12
 lwz 19,8(10)                   # child
 rlwinm 24,20,0,31,31
 rlwinm 20,20,0,26,26
 clrlwi 21,21,31
 or 30,30,24
 lwz 22,60(18)
 or 30,30,20
 lwz 23,60(19)
 or 30,30,21
 subf 18,31,18
 lhz 24,40(19)
 subf 25,31,19
 xor 22,22,28                   # the root must not be the animation itself
 cntlzw 18,18                   # node 0 = none
 cntlzw 25,25
 xor 23,23,28                   # the child must be it
 cntlzw 22,22
 cntlzw 24,24
 or 18,18,25
 or 22,22,24
 or 30,30,23
 or 18,18,22
 rlwinm 18,18,0,26,26           # one of the four is 0
 or 30,30,18
 cmpwi 30,0
 addi 9,9,48
 bne- 8f
 lwz 20,4(19)
 addi 10,10,16
 addi 14,14,2
 lwz 20,4(20)
 addi 15,15,4
 addi 16,16,80
 lbz 20,41(20)                  # animations with parts of their own get the weight as well
 rlwinm 30,20,0,30,30
 bdnz 5b
 cmpwi 30,0
 bne- 8f
# --- the weights
 lis 9,0xb
 lis 10,0xf3
 addi 9,9,0x3830                # b3830: 64, 1/255, 1, 0
 lwz 10,0x73f4(10)
 lbz 17,505(4)
 lbz 18,677(4)
 lfd 1,AB(1)
 lis 11,8
 lfs 11,4(9)
 ori 11,11,0xeb84
 subf 0,17,18
 lfs 12,8(9)
 srawi 12,0,31
 lfsx 10,10,11                  # time between the two pictures
 xor 0,0,12
 lfd 2,AB+8(1)
 subf 0,12,0
 lfs 13,12(9)
 cmpwi 1,0,64
 slwi 17,17,8
 fsubs 9,12,10
 or 17,17,18                    # r17 = weights for which f0 is valid
 VAL 60
 addi 10,1,TAB
 li 0,0
 li 12,-1
 mr 14,4
 mtctr 8
7: lbz 18,505(14)
 lbz 19,677(14)
 lwz 11,8(10)
 slwi 20,18,8
 addi 14,14,2
 or 20,20,19
 addi 10,10,16
 cmpw 20,17
 bne- 71f
70: stfs 0,8(11)
 stw 0,32(11)
 stfs 0,12(11)
 sth 12,46(11)
 bdnz 7b
# --- end
 ld 31,FR-8(1)
 ld 30,FR-16(1)
 ld 29,FR-24(1)
 ld 28,FR-32(1)
 ld 27,FR-40(1)
 ld 26,FR-48(1)
 ld 25,FR-56(1)
 ld 24,FR-64(1)
 ld 23,FR-72(1)
 ld 22,FR-80(1)
 ld 21,FR-88(1)
 ld 20,FR-96(1)
 ld 19,FR-104(1)
 ld 18,FR-112(1)
 ld 17,FR-120(1)
 ld 16,FR-128(1)
 ld 15,FR-136(1)
 ld 14,FR-144(1)
 addi 1,1,FR
 blr
# --- part with other weights than the part before
71: subf 21,18,19
 std 18,AB(1)
 srawi 22,21,31
 std 19,AB+8(1)
 xor 21,21,22
 mr 17,20
 subf 21,22,21
 lfd 1,AB(1)
 cmpwi 1,21,64
 lfd 2,AB+8(1)
 VAL 72
 b 70b
# --- other models for flags 2 and 1
6: andi. 23,12,2
 beq 61f
 lwz 23,92(16)
 cmpwi 23,0
 beq 61f
 lwz 26,80(15)
 b 51b
61: andi. 23,12,1
 beq 51b
 lwz 23,88(16)
 cmpwi 23,0
 beq 51b
 lwz 26,104(15)
 b 51b
# --- something is not as usual: nothing has been written so far, the old function does it all
8: ld 31,FR-8(1)
 ld 30,FR-16(1)
 ld 29,FR-24(1)
 ld 28,FR-32(1)
 ld 27,FR-40(1)
 ld 26,FR-48(1)
 ld 25,FR-56(1)
 ld 24,FR-64(1)
 ld 23,FR-72(1)
 ld 22,FR-80(1)
 ld 21,FR-88(1)
 ld 20,FR-96(1)
 ld 19,FR-104(1)
 ld 18,FR-112(1)
 ld 17,FR-120(1)
 ld 16,FR-128(1)
 ld 15,FR-136(1)
 ld 14,FR-144(1)
 addi 1,1,FR
9: stdu 1,-192(1)
 b ab3edc
