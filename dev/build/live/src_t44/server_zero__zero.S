# zero.S - quicker clearing of the results of a figure.  ZEROW = address of a switch word in memory (0 there = like the original; it may be the same word as ANIMW), --defsym ZEROW=0 = always on
# 63bdf0(object, result, info): "stdu 1,-64(1)" becomes "b an_zero": clears the results of all bones that are still to be calculated (bit 0 in the words at info + 9018)
 .text
 .globl an_zero
an_zero:
 .if ZEROW
 lis 11,ZEROW@ha; lwz 11,ZEROW@l(11); cmpwi 1,11,0; beq- 1,7f
 .endif
 lhz 12,152(3); clrldi 0,4,60; extsh 12,12; cmpwi 0,0; bne- 7f
 li 3,0; cmpwi 12,0; addis 5,5,1; vspltisw 0,0; addi 10,4,16; blelr-
1: lwz 8,-0x6fe8(5); cmpwi 1,12,32; addi 5,5,4; nor 8,8,8; clrldi 8,8,32; bge- 1,2f        # 1 = clear, highest bit first
 li 9,-1; subfic 11,12,32; slw 9,9,11; and 8,8,9                                           # the last word has less than 32 bones
2: cmpldi 8,0; beq- 4f
3: neg 9,8; addi 11,8,-1; and 9,9,8; and 8,8,11; cntlzw 9,9; cmpldi 8,0; sldi 9,9,5; dcbt 9,4; stvx 0,9,4; stvx 0,9,10; bne+ 3b
4: addi 12,12,-32; addi 4,4,1024; cmpwi 12,0; addi 10,10,1024; bgt+ 1b
 blr
7: stdu 1,-64(1); b a63bdf4
