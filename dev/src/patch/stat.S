# 5ee72c sends the changed bytes of a player's statistics (hits, points, kills ...) from the server to the player: one mark per byte, up to 49152 marks.
# Every hit changes some of them, and then the loop at 5ee854 looked at every single mark, about 1 ms on the server thread. New: while no
# run of changed bytes is open (r23 = 0), empty words of 32 marks are skipped and the next mark is found at once. The result is the same.
#   r27 = number of the mark, r19 = marks, 20(8(r21)) = number of marks; r3, r4, r5, r6 are free here
 .text
 .align 4
 .globl stat_scan
stat_scan: cmpwi 23,0
 bne 3f                       # inside a run: mark by mark as before
 lwz 6,8(21)
 lwz 6,20(6)
1: srawi 3,27,5
 rlwinm 3,3,2,0,29
 lwzx 4,19,3
 clrlwi 5,27,27
 srw. 4,4,5                  # marks from here to the end of this word, lowest first
 bne 2f
 rlwinm 27,27,0,0,26
 addi 27,27,32
 cmpw 27,6
 blt 1b
 mr 27,6
 b a5ee914                    # nothing more: end of the loop as in the original
2: neg 3,4
 and 3,3,4
 cntlzw 3,3
 subfic 3,3,31
 add 27,27,3
 cmpw 27,6
 blt 3f
 mr 27,6
 b a5ee914
3: srawi 3,27,5               # the replaced instruction
 b a5ee858
