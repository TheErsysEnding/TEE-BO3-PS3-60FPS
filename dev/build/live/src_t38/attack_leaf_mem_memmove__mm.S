# memmove (948590).  Hot in the helper thread: the list of the texture streaming (entries of 12 bytes in order of importance) is moved by one entry when
# something comes in or goes out.  The old loop moves 4 words per step with calculated addresses.  Here: 64 bytes per step, both directions, next lines fetched early.
# Conditions: more than 32 bytes, everything can be divided by 4, source and destination do not lie equally to borders of 16, no memory of the graphics chip.
# The first and the last 16 bytes are loaded before anything is written and stored at the end.  8 to 32 bytes: straight code.  Otherwise the old function.
 .text
 .align 6
 .globl mm_new
mm_new:
 cmplwi 7,5,32
 clrldi 3,3,32                  # like the old function: only the lower halves of the three arguments count
 clrldi 4,4,32
 clrldi 5,5,32
 subf 9,4,3
 or 10,3,4
 ble- 7,mm_small
 andi. 0,9,15
 or 10,10,5
 rlwinm 11,3,4,28,31
 clrlwi 10,10,30
 rlwinm 12,4,4,28,31
 cmpwi 6,10,0
 cmpwi 1,11,12
 cmpwi 5,12,12
 beq- 0,mm_old
 bne- 6,mm_old
 beq- 1,mm_old
 beq- 5,mm_old
 add 11,4,5
 li 10,15
 addi 11,11,-16                 # last 16 bytes of the source
 lvsl 2,0,4
 lvx 3,0,4
 lvx 4,10,4
 lvsl 5,0,11
 lvx 6,0,11
 lvx 7,10,11
 vperm 3,3,4,2                  # first 16 bytes
 add 12,3,5
 vperm 4,6,7,5                  # last 16 bytes
 addi 0,3,15
 rldicr 11,12,0,59              # last border of 16 in the destination
 rldicr 0,0,0,59                # first one
 clrlwi 9,9,0                   # distance, 32 bits
 subf 10,3,0
 cmplw 7,9,5
 add 4,4,10                     # source for it
 subf 10,0,11                   # bytes between them
 mr 5,0
 lvsl 2,0,4
 li 6,16
 srdi 9,10,6
 andi. 10,10,48
 li 7,32
 mtctr 9
 li 8,48
 blt 7,mm_back                  # the destination begins inside the source: from the end
 li 9,512
 lvx 0,0,4
 beq 0,2f
1: lvx 1,6,4                    # up to 3 single pieces of 16 bytes
 addi 10,10,-16
 addi 4,4,16
 cmpwi 0,10,0
 vperm 0,0,1,2
 stvx 0,0,5
 vor 0,1,1
 addi 5,5,16
 bne 0,1b
2: mfctr 0
 cmpdi 0,0
 addi 4,4,16
 beq- 0,mm_end
3: lvx 8,0,4
 lvx 9,6,4
 dcbt 9,4
 lvx 10,7,4
 vperm 5,0,8,2
 lvx 0,8,4
 vperm 6,8,9,2
 stvx 5,0,5
 vperm 7,9,10,2
 stvx 6,6,5
 vperm 11,10,0,2
 stvx 7,7,5
 addi 4,4,64
 stvx 11,8,5
 addi 5,5,64
 bdnz 3b
mm_end:
 lvsr 5,0,3
 addi 12,12,-16
 li 6,4
 li 7,8
 vperm 3,3,3,5
 li 8,12
 lvsr 6,0,12
 stvewx 3,0,3
 stvewx 3,6,3
 vperm 4,4,4,6
 stvewx 3,7,3
 stvewx 3,8,3
 stvewx 4,0,12
 stvewx 4,6,12
 stvewx 4,7,12
 stvewx 4,8,12
 blr
mm_back:                        # r11 = behind the last piece of the destination
 subf 0,5,11
 add 4,4,0                      # the same place in the source
 li 9,-512
 lvx 0,0,4
 beq 0,2f
1: addi 4,4,-16
 addi 10,10,-16
 lvx 1,0,4
 addi 11,11,-16
 cmpwi 0,10,0
 vperm 0,1,0,2
 stvx 0,0,11
 vor 0,1,1
 bne 0,1b
2: mfctr 0
 cmpdi 0,0
 beq- 0,mm_end
3: addi 4,4,-64
 addi 11,11,-64
 lvx 8,8,4
 lvx 9,7,4
 dcbt 9,4
 lvx 10,6,4
 vperm 5,8,0,2
 lvx 0,0,4
 vperm 6,9,8,2
 stvx 5,8,11
 vperm 7,10,9,2
 stvx 6,7,11
 vperm 12,0,10,2
 stvx 7,6,11
 stvx 12,0,11
 bdnz 3b
 b mm_end
mm_small:                       # 8 to 32 bytes, everything can be divided by 4: straight, all loads before the first store
 or 10,10,5
 cmpldi 1,5,8
 andi. 0,10,3
 cmpldi 7,5,16
 bne- 0,mm_old
 blt 1,mm_old
 add 11,4,5
 lwz 6,0(4)
 lwz 7,4(4)
 add 12,3,5
 lwz 0,-8(11)
 lwz 5,-4(11)
 ble 7,1f
 lwz 8,8(4)
 lwz 9,12(4)
 lwz 10,-16(11)
 lwz 11,-12(11)
 stw 8,8(3)
 stw 9,12(3)
 stw 10,-16(12)
 stw 11,-12(12)
1: stw 6,0(3)
 stw 7,4(3)
 stw 0,-8(12)
 stw 5,-4(12)
 blr
mm_old: cmpw 7,3,4
 b a948594
