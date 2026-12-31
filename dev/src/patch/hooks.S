# Places where the patch takes part (faster figures). Linked behind the code of the game.
 .machine ppc64
 .text
 .globl _start
_start:
# 1f34c0 "bl hook_vp" (was bl 4094f0): a vertex program has been loaded, r4 = its record
 .globl hook_vp
hook_vp: mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 std 4,0x70(1)
 bl g_vpfix
 ld 3,0x70(1)
 lis 4,vptpl@h; ori 4,4,vptpl@l
 lis 5,vpknown@h; ori 5,5,vpknown@l
 lis 6,STAT@h; ori 6,6,STAT@l
 lis 7,0x1b7; ori 7,7,0xe508
 lis 8,0x255; ori 8,8,0x2460
 bl .vp_loaded
 addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
# 40fea8 "bl hook_mem" (was bl 5895f0): command memory of one picture; its end is now the place for the bone commands, filled with "return"
 .globl hook_mem
hook_mem: mflr 0
 std 0,16(1)
 stdu 1,-0x70(1)
 bl g_alloc
 clrldi. 4,3,32
 beq 2f
 addis 4,4,ROOM@ha
 addi 4,4,ROOM@l-4
 lis 0,(FULL-ROOM)/4@h; ori 0,0,(FULL-ROOM)/4@l
 mtctr 0
 lis 0,2
1: stwu 0,4(4)
 bdnz 1b
2: addi 1,1,0x70
 ld 0,16(1)
 mtlr 0
 blr
