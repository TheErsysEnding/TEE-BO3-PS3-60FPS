# find.S: 6356c4(tree, number): node of an animation tree with this animation number, 0 if there is none.
# Nodes: 64 bytes at a27b38f0 + 64*index: +54 next sibling, +56 first child (indices, 0 = none), +60 animation number. Root index: u16 at tree+4.
# Old: depth first with four small tables on the stack (every node was written to the stack and read again at once).
# New: the same walk with everything in registers; the indices of the open nodes above are kept in one register (16 bits each).
# Kept: at every level a node with the same number as the one visited last there is passed over (at the first child: a node with number 0).
# More than four open nodes above: old function from the beginning (it writes nothing but its own stack).
 .text
 .align 7
 .globl fd_find
fd_find: lhz 5,4(3)
 lis 6,a27b38f0@ha
 li 8,0                     # indices of the open nodes above
 addi 6,6,a27b38f0@l
 cmpwi 5,0
 slwi 7,5,6
 beq- fd_none
 add 7,6,7
 li 10,0
 b 4f
fd_look: slwi 7,11,6        # r11 = candidate at this level, r10 = number visited last at this level
 add 7,6,7
 lwz 12,60(7)
 lhz 0,54(7)
 cmpw 12,10
 beq- 5f                    # same number: pass over
 mr 5,11
4: lwz 10,60(7)             # visit node r5 at r7
 lhz 11,56(7)
 cmpw 10,4
 beq fd_found
 cmpwi 11,0
 bne 6f
2: lhz 11,54(7)             # done with the node at r7 (number r10): its sibling is next
3: cmpwi 11,0
 bne fd_look
 clrlwi 5,8,16              # no more at this level: back to the node above
 srdi 8,8,16
 slwi 7,5,6
 cmpwi 5,0
 add 7,6,7
 beq- fd_none               # the root is done
 lwz 10,60(7)
 b 2b
5: mr 11,0
 b 3b
6: srdi 0,8,48              # node r5 has children: go down
 sldi 8,8,16
 cmpwi 0,0
 or 8,8,5
 li 10,0
 beq+ fd_look
 stdu 1,-256(1)
 b a6356c8
fd_none: li 3,0
 blr
fd_found: mr 3,5
 blr
