# weap.S: 60684(player state, out[3]): the first three weapons of the 15 places at +736 (40 bytes each) whose definition has a name behind +88.
# Inlined: 621b54 (setting ed7070, frequent type), 78cc1c and 77ed48 (table a2c6ab44). No stack frame, no store that is loaded again at once.
 .text
 .align 7
 .globl wp_list
wp_list: lis 5,aed7070@ha
 li 0,0
 lwz 5,aed7070@l(5)
 stw 0,0(4)
 stw 0,4(4)
 cmpwi 5,0
 stw 0,8(4)
 beq- 9f                    # no such setting: nothing
 lbz 6,6(5)
 lbz 7,8(5)
 cmpwi 6,1
 cmpwi 1,7,0
 bne- wp_old                # setting is not of the type yes/no
 beq- 1,9f
 li 8,15
 lis 9,a2c6ab44@ha
 mtctr 8
 addi 9,9,a2c6ab44@l
 addi 10,4,12               # behind the third place
 addi 3,3,736-40
1: lwzu 5,40(3)
 clrlwi 6,5,24
 cmpwi 6,0
 slwi 6,6,2
 beq 2f                     # no weapon here
 lwzx 7,9,6
 lwz 7,16(7)
 lwz 7,88(7)
 lwz 7,4(7)
 cmpwi 7,0
 beq 2f
 stw 5,0(4)
 addi 4,4,4
 cmpw 4,10
 beq- 9f
2: bdnz 1b
9: blr
wp_old: stdu 1,-160(1)
 b a60688
