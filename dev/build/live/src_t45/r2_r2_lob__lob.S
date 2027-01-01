 .text
 .align 4
# ---- 5102a4 "bl lob" (was bl 50feb4): the state of the online lobby as text (names, addresses, ids) for a display of the developers, twice in every picture.
#      The text is only read by 5116a0 and 511960, both draw nothing while the switch 1f2c674 ("ui_lobbyDebugVis") is 0. So nothing is written then either
 .globl lob
lob: lis 12,0x1f3
 lwz 12,-0x398c(12)
 cmpwi 12,0
 beq 1f
 lbz 0,6(12)
 lwz 11,8(12)
 cmpwi 0,6
 cmpwi 1,11,0
 bne 1f
 beqlr 1
1: b a50feb4
