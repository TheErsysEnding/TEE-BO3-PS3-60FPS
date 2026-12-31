# The main thread looks through all textures in every picture and decides what to load next (437ca0, 0.6 to 0.7 ms). The original did that about
# 30 times per second in crowded scenes. With more pictures it became more often without any use. Here it stays at most one round every 26 ms;
# in between the function takes the way which the game itself uses while a round is still running. The number of the list for the marks "used"
# stays the same then, so that several pictures count as one (otherwise one of the two lists would never be cleared).
# call at 437d68 (was lwz r5,-26112(r3)): r3 = r4 = 0x1cb0000 -> r5 = number of the list, r4 = base for the word "round runs" (-15328)
 .text
 .align 4
 .globl tex_pace
tex_pace: lwz 5,-26112(3)
 mftb 6
 lis 7,PACE@ha
 lwz 8,PACE@l(7)
 clrldi 6,6,32
 lis 9,31
 subf 8,8,6
 ori 9,9,43168                 # 26 ms = 2074800 steps of the clock
 clrldi 8,8,32
 cmpld 8,9
 blt 1f
 stw 6,PACE@l(7)
 blr
1: xori 5,5,1                  # not now: the game turns it back
 lis 4,(tex_pace+15328)@ha     # any word that is not 0
 addi 4,4,(tex_pace+15328)@l
 blr
