.globl fpx
fpx: lis 4,310; ori 4,4,18128; rldicl 4,4,0,32
 lwz 5,0(4); lwz 6,4(4); cmplw 3,6; bgelr; mtctr 5; addi 7,6,1; slwi 7,7,2; addi 4,4,8; slwi 3,3,2; addi 3,3,4
1: lwz 8,0(4); lwzx 9,4,3; stw 9,0(8); add 4,4,7; bdnz 1b
 sync; mr 3,5; blr
