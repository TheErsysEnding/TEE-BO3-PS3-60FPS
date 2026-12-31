 .machine ppc64
 .text
# 1f34c0 "bl vp_hook2" (was "bl hook_vp" of version 19): a vertex program has been loaded, r3 = its record + 4, r4 = its record.
# First the old hook (the game's own function 4094f0 and the bone part of version 19), then the shorter programs. A program that was already changed (two files share it) only gets the game's own function.
 .globl vp_hook2
vp_hook2: mflr 0
 std 0,16(1)
 stdu 1,-0x80(1)
 std 3,0x78(1)
 std 4,0x70(1)
 mr 3,4
 bl .vp_again
 cmpwi 3,0
 ld 3,0x78(1)
 ld 4,0x70(1)
 bne 1f
 bl adc3700
 ld 3,0x70(1)
 lis 4,vp_table@h; ori 4,4,vp_table@l
 lis 5,VPST@h; ori 5,5,VPST@l
 lis 6,0x2c9; ori 6,6,0x0e40
 lis 7,0x14f; ori 7,7,0x2840
 bl .vp_better
 b 2f
1: bl a4094f0
2: addi 1,1,0x80
 ld 0,16(1)
 mtlr 0
 blr
