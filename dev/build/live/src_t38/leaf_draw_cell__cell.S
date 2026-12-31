/* ce_out = 3ea1ec(view, entity): takes an entity out of all cells of the map.  Its bit lies 1024 bytes further in every cell, the original waits for one line of memory after the other.
 * Here the lines are asked for 8 cells ahead, and only cells that really hold the entity are written. */
 .text
 .align 5
 .globl ce_out
ce_out:
 lis 6,0x1975014@ha
 extsb 3,3
 lwz 5,0x1975014@l(6)
 lwz 7,0x1975010@l(6)
 cmpw 4,5                              # number that means "no entity"
 lis 8,0x198714c@ha
 beqlr
 lwz 8,0x198714c@l(8)
 rlwinm 7,7,27,5,31                    # words of a cell
 lis 9,0x1971d20@ha
 mullw 7,3,7
 rldicr 3,3,2,61
 addi 9,9,0x1971d20@l
 lwz 5,384(8)
 lwz 10,372(8)
 rldicr 7,7,2,61
 lwzx 9,9,3
 add 7,7,5
 rlwinm 6,4,29,3,29                    # word of the entity
 li 0,0
 add 7,7,6
 rlwinm 10,10,1,0,30                   # number of the cells, twice: entities and brushes
 rlwinm 7,7,0,0,31
 cmpwi 10,0
 stbx 0,9,4                            # not seen
 li 6,8
 beqlr
 mtctr 6
 li 6,1024
 mr 8,7
1: dcbt 0,8
 add 8,8,6
 bdnz 1b
 clrlwi 4,4,27
 lis 5,-32768
 li 8,8192
 srw 5,5,4
 mtctr 10
2: lwz 3,0(7)
 dcbt 8,7
 and 4,3,5
 cmpwi 4,0
 bne- 4f
3: addi 7,7,1024
 bdnz 2b
 blr
4: andc 3,3,5
 stw 3,0(7)
 b 3b
