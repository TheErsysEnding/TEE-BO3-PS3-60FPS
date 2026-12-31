# made from sort.c by mk.py, do not edit
 .text
 .align 4
 .align 3
 .globl an_so
an_so:
 cmpdi 0,4,0
 ble 0,L_sort_25
 std 29,-24(1)
 lis 29,0x1
 std 31,-8(1)
 mtctr 4
 std 28,-32(1)
 li 5,0
 std 30,-16(1)
 li 12,0
 li 4,0
 li 0,0
 li 8,0
 sldi 29,29,16
 stdu 1,-432(1)
 addi 11,1,48
 addi 31,1,240
 b L_sort_5
L_sort_4:
 beq 7,L_sort_32
L_sort_3:
 sldi 10,9,33
 stwx 30,31,5
 srwi 9,9,30
 or 10,10,12
 or 9,9,7
 or 10,10,6
 sldi 7,12,3
 subf 8,8,10
 rldicl 9,9,0,32
 stdx 10,11,7
 srdi 8,8,63
 addi 5,5,4
 or 0,0,8
 or 4,4,9
 mr 8,10
 addi 12,12,1
 bdz L_sort_33
L_sort_5:
 lwzx 30,3,5
 mr 6,29
 addi 10,30,36
 addi 9,30,44
 rldicl 10,10,0,32
 rldicl 9,9,0,32
 lwz 7,0(10)
 lwz 9,0(9)
 cmpdi 7,7,0
 addi 28,7,64
 addi 10,7,68
 rldicl 28,28,0,32
 rldicl 10,10,0,32
 beq 7,L_sort_3
 lwz 28,0(28)
 li 7,0
 lwz 10,0(10)
 cmpdi 6,28,0
 cmplwi 7,28,1
 bne 6,L_sort_4
 lwz 10,0(10)
 addis 10,10,0x100
 rldicl 7,10,39,57
 rldic 6,10,8,24
 b L_sort_3
L_sort_33:
 cmpdi 7,4,0
 li 9,1
 beq 7,L_sort_34
 addi 1,1,432
 mr 3,9
 ld 28,-32(1)
 ld 29,-24(1)
 ld 30,-16(1)
 ld 31,-8(1)
 blr
L_sort_34:
 cmpdi 7,0,0
 beq 7,L_sort_2
 cmpdi 7,12,3
 std 23,360(1)
 std 24,368(1)
 ble 7,L_sort_15
 addi 23,12,-4
 std 22,352(1)
 sldi 24,12,3
 std 25,376(1)
 srdi 23,23,2
 std 26,384(1)
 addi 9,1,80
 std 20,336(1)
 sldi 22,23,5
 std 21,344(1)
 add 25,11,24
 std 27,392(1)
 add 22,9,22
 mr 26,31
 mr 29,11
L_sort_9:
 ld 20,0(29)
 mr 10,11
 ld 21,8(29)
 li 5,0
 ld 27,16(29)
 li 4,0
 ld 28,24(29)
 li 0,0
 li 30,0
L_sort_8:
 ld 9,0(10)
 addi 10,10,8
 subf 6,20,9
 cmpld 7,25,10
 subf 7,21,9
 subf 8,27,9
 subf 9,28,9
 srdi 6,6,63
 srdi 7,7,63
 srdi 8,8,63
 srdi 9,9,63
 add 30,30,6
 add 0,0,7
 add 4,4,8
 add 5,5,9
 bne 7,L_sort_8
 addi 29,29,32
 lwz 7,0(26)
 lwz 8,4(26)
 sldi 30,30,2
 lwz 10,8(26)
 sldi 0,0,2
 lwz 9,12(26)
 sldi 4,4,2
 sldi 5,5,2
 stwx 7,3,30
 addi 26,26,16
 stwx 8,3,0
 cmpld 7,22,29
 stwx 10,3,4
 stwx 9,3,5
 bne 7,L_sort_9
 addi 23,23,1
 ld 20,336(1)
 ld 21,344(1)
 sldi 23,23,2
 ld 22,352(1)
 cmpd 7,12,23
 ble 7,L_sort_35
 ld 25,376(1)
 ld 26,384(1)
 ld 27,392(1)
L_sort_7:
 sldi 6,23,3
 sldi 23,23,2
 add 24,11,24
 add 6,11,6
 add 31,31,23
L_sort_11:
 ld 7,0(6)
 mr 10,11
 li 8,0
L_sort_10:
 ld 9,0(10)
 addi 10,10,8
 subf 9,7,9
 cmpld 7,24,10
 srdi 9,9,63
 add 8,8,9
 bne 7,L_sort_10
 addi 6,6,8
 lwz 9,0(31)
 sldi 8,8,2
 addi 31,31,4
 stwx 9,3,8
 cmpld 7,6,24
 bne 7,L_sort_11
 ld 23,360(1)
 ld 24,368(1)
L_sort_2:
 li 9,0
L_sort_36:
 addi 1,1,432
 mr 3,9
 ld 28,-32(1)
 ld 29,-24(1)
 ld 30,-16(1)
 ld 31,-8(1)
 blr
L_sort_32:
 addi 10,10,592
 rldicl 10,10,0,32
 lwz 10,0(10)
 addis 10,10,0x100
 rldicl 7,10,39,57
 rldic 6,10,8,24
 b L_sort_3
L_sort_35:
 ld 23,360(1)
 li 9,0
 ld 24,368(1)
 ld 25,376(1)
 ld 26,384(1)
 ld 27,392(1)
 b L_sort_36
L_sort_25:
 li 9,0
 mr 3,9
 blr
L_sort_15:
 sldi 24,12,3
 li 23,0
 b L_sort_7
