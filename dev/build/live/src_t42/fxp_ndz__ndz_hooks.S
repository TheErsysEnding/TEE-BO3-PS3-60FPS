# ndz_hooks.S: the places in the game's code for ndz.c
 .machine ppc64
 .text
 .globl .ndz_end
 .globl .ndz_copy
 .globl .ndz_views
 .globl .ndz_call
 .globl .ndz_test
# 24a86c: end of a batch of files
.ndz_end:
 mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 lis 3,ndz_items@h
 ori 3,3,ndz_items@l
 bl .ndz_load
9: addi 1,1,112
 ld 0,16(1)
 mtlr 0
 blr
# mcall with r3 = mode (test in the running game)
.ndz_test:
 mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 lis 4,ndz_items@h
 ori 4,4,ndz_items@l
 bl .ndz_mode
 b 9b
# 3cdc78, before: rlwinm r3,r30,0,30,30 (r29 view, r30 parts of the copy function)
.ndz_copy:
 mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 clrldi 3,29,32
 clrldi 4,30,32
 bl .ndz_want
 lis 4,NDZW@ha               # only for a test (mode 20): the copy is left out: wait until everything before is drawn
 lwz 4,NDZW@l(4)
 andi. 4,4,32
 beq 9b
 cmpwi 3,0
 bne 9b
 lis 5,0xa8
 lwz 5,-0x642c(5)            # a79bd4: command state, +160 context: 4 end, 8 writing position
 lwz 5,160(5)
 lwz 6,8(5)
 lwz 7,4(5)
 addi 8,6,8
 cmplw 8,7
 bgt 9b
 lis 4,4
 ori 4,4,0x110
 stw 4,0(6)
 li 4,0
 stw 4,4(6)
 stw 8,8(5)
 b 9b
# 41f0d8, before: nop (behind the last call of the front end for one view, r20 = view, the end of the function follows)
.ndz_views:
 mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 clrldi 3,20,32
 bl .ndz_view
 b 9b
.ndz_call:
 mtctr 5
 bctr
