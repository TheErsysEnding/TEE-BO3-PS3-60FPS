# 97410c(ring struct, limit): gives back the entries of old snapshots, oldest first.  An entry is 376 bytes and has its use count at +374, so every step waits
# for the memory (84 of 107 us per picture).  Here the entry ten steps ahead is fetched early, and ring, pool and place stay in registers.
# r3: +0 entries in use, +4 entries ever made, +8 size, +16 ring (numbers of 2 bytes, the first 728 are fixed), +20 pool, +24 list of free entries, +28 number
 .text
 .align 6
 .globl sr_new
sr_new:
 lwz 12,0(3)
 lwz 9,4(3)
 lwz 8,8(3)
 subf 5,12,9
 lwz 6,16(3)
 extsw 5,5                      # number of the oldest entry
 lwz 7,20(3)
 cmpw 0,5,4
 cmpwi 7,5,0
 bgelr 0                        # nothing to do (the old function writes the same number of entries back)
 blt- 7,sr_old
 subf 4,5,4                     # number of steps
 addi 9,8,-728
 clrldi 4,4,32                  # the loop counter has 64 bits
 mtctr 4
 divw 0,5,9
 subf 12,4,12
 mullw 0,0,9
 add 8,8,8
 subf 5,0,5
 add 8,6,8                      # end of the ring
 add 5,5,5
 cmpwi 0,4,10
 add 5,6,5
 addi 5,5,1456                  # place of the oldest entry
 addi 6,7,374
 blt- 0,2f                      # few: not worth it
 addi 9,5,20
 mr 4,5
1: lhz 10,0(4)                  # the first ten
 lhz 11,2(4)
 addi 4,4,4
 extsh 10,10
 extsh 11,11
 cmplw 0,4,9
 mulli 10,10,376
 mulli 11,11,376
 dcbt 6,10
 dcbt 6,11
 blt 0,1b
2: lhz 10,0(5)
 lhz 9,20(5)                    # ten steps ahead (behind the end of the ring some other number: only a useless fetch)
 addi 5,5,2
 extsh 10,10
 extsh 9,9
 mulli 10,10,376
 mulli 9,9,376
 cmplw 7,5,8
 add 10,7,10
 dcbt 6,9
 lhz 11,374(10)
 addi 11,11,-1
 andi. 0,11,0xffff
 sth 11,374(10)
 beq- 0,4f
3: beq- 7,5f
 bdnz 2b
 stw 12,0(3)
 blr
4: lwz 9,28(3)                  # nobody uses it: into the list of free entries
 lwz 0,24(3)
 addi 9,9,-1
 stw 0,0(10)
 stw 10,24(3)
 stw 9,28(3)
 b 3b
5: lwz 5,16(3)                  # behind the last place comes place 728
 addi 5,5,1456
 bdnz 2b
 stw 12,0(3)
 blr
sr_old: stdu 1,-160(1)
 b a974110
