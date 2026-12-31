# memset (953bf4, about 1200 places call it) writes 8 bytes at a time. Large areas are always filled with 0 (tables, buffers of the SPE jobs), and most of their
# lines are not in the cache: every line is read from the memory first, only to be overwritten. dcbz makes a line of 128 bytes with zeros in the cache without reading it.
# 953c50 "b ms_zero" (was bgt cr7,953c94): the start of the area is done up to an address that can be divided by 8.  r6 = next address, r12 = end of the
# whole double words, r7 = r12 - 64, r9 = 8 bytes to write, cr7 = r6 <> r7; r0, r8, r10, r11 are free. Only cr7 is changed as in the old code.
# dcbz is only allowed in normal memory, so the area must begin below 40000000 (the memory of the graphics chip is at c0000000, the stack at d0000000 uses the old way).
# FILLMIN = smallest rest for the new way. Only for tests: MSETSW = address of a word: 0 = old way, otherwise the smallest rest (at least 256).
 .ifndef FILLMIN
 .set FILLMIN,384
 .endif
 .text
 .align 4
 .globl ms_zero
ms_zero: bgt 7,8f                  # less than 64 bytes left
 subf 0,6,12
 cmpldi 7,0,FILLMIN
 or 8,6,12
 blt 7,9f
 cmpdi 7,9,0
 srdi 8,8,30
 bne 7,9f
 cmpdi 7,8,0
 bne 7,9f
 .ifdef MSETSW
 lis 8,MSETSW@ha
 lwz 8,MSETSW@l(8)
 cmpwi 7,8,0
 beq 7,9f
 cmpld 7,0,8
 blt 7,9f
 .endif
 addi 8,6,127
 clrrdi 7,12,7                  # end of the whole lines
 clrrdi 8,8,7                   # first whole line
 b 2f
1: std 9,0(6)
 addi 6,6,8
2: cmpld 7,6,8
 blt 7,1b
3: dcbz 0,6
 addi 6,6,128
 cmpld 7,6,7
 blt 7,3b
8: b a953c94                    # the rest as before
9: b a953c54
