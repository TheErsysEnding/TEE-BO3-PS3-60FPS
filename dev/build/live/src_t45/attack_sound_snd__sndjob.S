# Corrected version of build/wf1/sound/sndjob.S (agent attack_sound). The final build of the original gives the same results as the old code. The changes
# make it safe to put the old words back and the new ones in again while the game runs, wherever the thread stands (the original could crash or lose loop sounds then):
#  - lazy: no mark "1" in r20, which the old instruction at 6dc7e8 used as an address. One place, no state: a sound without any condition does not
#    ask for its room, all others ask at the old place in the old way (real command lists: 642 of 653 choices have no condition).
#  - duck/rooms: the mark in 294e0b4 is (number of banks + 5a00) << 16. The original used the plain number of banks, which the count of the old code
#    passes after every change of the banks: switched on at that moment, the table gave addresses in a bank that was gone.
#  - loops: no limit in r23 (holds 4608 when the old loop was entered) and no places in the two functions that add loop sounds. The first free place behind the
#    used ones carries a mark instead. New sounds always go to the first free place, so as long as the mark is there nothing can lie behind it, whoever added.
#
# The job "updatesound_worker" (5f9834, runs on the helper thread) works off the sound commands of the main thread and then moves the voices.
# Most of its time goes into looking up the same things again and again. The answers stay the same here, they are only asked less often:
#  lazy   6dc49c chooses one variant of a sound. First of all it asked in which room the sound is (5f4288, walks through the planes of all rooms) and for
#         the record of this room (6e3368, compares the names in all banks). Both are used only when a variant has a condition which the room can
#         fulfil (indoors, outdoors ...), which is rare. Now they are asked only for sounds that have a variant with a condition.
#  duck   6e25a4 looks for a volume group by the hash of its name in all sound banks, one line of memory per comparison, for every
#         command "volume group" (several per picture). Now the answers are kept in a small table. The game itself keeps a table of the sounds
#         found by name and clears it whenever a bank comes or goes; a word in the cleared part (294e0b4, a count nobody reads) tells us of it.
#  rooms  6e3480 and 6e357c collect the standard room and the maps of all banks for every picture. Now only after a bank came or went.
#  loops  6eac50 walks through 128 + 768 places for loop sounds of the map, most of them empty. Now only up to the last one in use.
#  ahead  the commands lie one behind the other: ask for the next lines while the present one is worked on
# SJOB: work memory, 1088 bytes, zero at the start, begins with a line of 128 bytes
#  +0 switches for tests (only with SJSW: bit 0 lazy, 1 duck, 2 rooms, 3 loops, 4 ahead)   +4 first free place behind the used ones of 128, +8 of 768 (only a hint, the mark decides)
#  +12 the standard room and the maps are up to date   +16 how often the room was asked, +20 all choices, +24 found, +28 not found (only with SJCOUNT)
#  +64 table: 64 rows of two pairs (hash, address of the volume group), the newer one first
.set DTAB,SJOB+64
.set BANKS,-0x1f7c              # 294e084 number of banks, from 2950000
.set MARK,-0x1f4c               # 294e0b4: (number of banks + MARKHI) << 16 when the table was started; the game clears it together with its own table
.set MARKHI,0x5a00              # the old code counts here from 0 upwards, also on other threads: it never reaches this value, and it changes the lower half of our mark
.set ROOM0,-0x2074              # 294df8c standard room
.set LOOPS1,0x293e704           # 128 places of 36 bytes: sound, two positions, record, distance
.set LOOPS2,0x293f904           # 768 places of 24 bytes: sound, position, record, distance
.set LMARK,0x5a5b               # stands in the x of a free place (as a number 3e-41, counts like the 0 that is there otherwise); adding a sound writes its x there
.macro SWITCH r,bit,off         # to "off" when this part is switched off
 .ifdef SJSW
 lis \r,SJOB@ha
 lwz \r,SJOB@l(\r)
 andi. \r,\r,\bit
 beq \off
 .endif
.endm
.macro COUNT r,s,at
 .ifdef SJCOUNT
 lis \r,(SJOB+\at)@ha
 lwz \s,(SJOB+\at)@l(\r)
 addi \s,\s,1
 stw \s,(SJOB+\at)@l(\r)
 .endif
.endm
 .text
 .align 4
# 6dc5a0 "bl sj_lazy" (was bl 5f4288): r3 = x,y  r4 = z,-  r5 = number of maps  r6 = maps  1472(r1) = the sound  1456(r1) = number of variants, 1 ... 64
 .globl sj_lazy
sj_lazy: SWITCH 7,1,9f
 COUNT 7,8,20
 ld 7,1472(1)
 ld 31,1456(1)               # skipped instruction (6dc5ac)
 li 9,0
 lwz 8,8(7)                  # the variants, 156 bytes each; the kinds of their four conditions are at +56, +64, +72, +80, 0 = none
 mtctr 31
1: lwz 10,56(8)
 lwz 11,64(8)
 lwz 12,72(8)
 lwz 0,80(8)
 or 9,9,10
 or 11,11,12
 or 9,9,0
 addi 8,8,156
 or 9,9,11
 bdnz 1b
 cmplwi 9,0
 bne 8f
 lis 20,0x295                # no condition: nothing looks at the room. r20 = the standard room, always a good address or 0
 lwz 20,ROOM0(20)
 b a6dc5dc
8: COUNT 7,8,16
9: b a5f4288                 # returns to 6dc5a4
# 6e25a4 "b sj_duck" (was stdu r1,-144(r1)): r3 = hash -> r3 = volume group or 0
 .globl sj_duck
sj_duck: SWITCH 4,2,8f
 lis 4,0x295
 lwz 5,BANKS(4)
 lwz 6,MARK(4)
 cmpwi 5,0
 beq 8f
 addi 5,5,MARKHI
 slwi 5,5,16
 cmpw 5,6
 bne 5f
1: lis 7,DTAB@ha
 rlwinm 8,3,4,22,27
 addi 7,7,DTAB@l
 lwzux 0,7,8
 cmplw 0,3
 lwz 9,8(7)
 beq 2f
 cmplw 9,3
 bne 3f
 COUNT 5,6,24
 lwz 3,12(7)
 blr
2: COUNT 5,6,24
 lwz 3,4(7)
 blr
3: mflr 0                    # not in the table: the original search, then the older pair makes room
 std 0,16(1)
 stdu 1,-128(1)
 std 3,112(1)
 std 7,120(1)
 COUNT 5,6,28
 bl 8f
 ld 7,120(1)
 ld 4,112(1)
 lwz 5,0(7)
 lwz 6,4(7)
 stw 5,8(7)
 stw 6,12(7)
 stw 4,0(7)
 stw 3,4(7)
 addi 1,1,128
 ld 0,16(1)
 mtlr 0
 blr
5: mflr 10                   # a bank came or went (or first call)
 bl clear
 mtlr 10
 b 1b
8: stdu 1,-144(1)            # replaced instruction
 b a6e25a8
# starts the table again: r4 = 2950000, r5 = number of banks + mark; every row gets two values that belong into another row
clear: stw 5,MARK(4)
 lis 7,SJOB@ha
 li 0,0
 addi 7,7,SJOB@l
 stw 0,12(7)
 addi 8,7,64
 li 9,64
 li 0,0
6: addic 0,0,1
 addic. 9,9,-1
 stw 0,0(8)
 stw 0,8(8)
 addi 8,8,16
 bne 6b
 blr
# 5f4ab0 "bl sj_room0" (was bl 6e3480) -> r3 = standard room
 .globl sj_room0
sj_room0: SWITCH 4,4,1f
 lis 4,0x295
 lis 5,(SJOB+12)@ha
 lwz 6,BANKS(4)
 lwz 7,MARK(4)
 lwz 8,(SJOB+12)@l(5)
 cmpwi 6,0
 beq 1f
 addi 6,6,MARKHI
 slwi 6,6,16
 lwz 3,ROOM0(4)
 cmpw 6,7
 bne 1f
 cmpwi 8,0
 beq 1f
 cmpwi 3,0                   # cleared by "stop everything" (5f46c8) without a change of the banks
 bnelr
1: b a6e3480
# 5f4b10 "bl sj_maps" (was bl 6e357c): r3 = 294df90, r4 = 294dfb0 (r5 = 8)
 .globl sj_maps
sj_maps: SWITCH 6,4,1f
 lis 6,0x295
 lis 7,(SJOB+12)@ha
 lwz 8,BANKS(6)
 lwz 9,MARK(6)
 lwz 10,(SJOB+12)@l(7)
 cmpwi 8,0
 beq 1f
 addi 8,8,MARKHI
 slwi 8,8,16
 cmpw 8,9
 bne 2f
 cmpwi 10,0
 bnelr
2: mflr 0
 std 0,16(1)
 stdu 1,-112(1)
 bl a6e357c
 lis 4,0x295
 lwz 5,BANKS(4)
 lwz 6,MARK(4)
 addi 5,5,MARKHI
 slwi 5,5,16
 cmpw 5,6
 beq 3f
 bl clear
3: lis 7,(SJOB+12)@ha
 li 0,1
 stw 0,(SJOB+12)@l(7)
 addi 1,1,112
 ld 0,16(1)
 mtlr 0
 blr
1: b a6e357c
# End of the two loops over the places for loop sounds: r31 = next place. Free places do nothing, so the loop may end when only free ones are left.
.macro PLACES at,tab,size,num,more,done
 SWITCH 3,8,9f
 lis 3,(SJOB+\at)@ha
 lwz 4,(SJOB+\at)@l(3)
 cmplwi 31,\num
 bge 3f                      # end of the table, as before
 cmplw 31,4
 blt 5f
 mulli 5,4,\size
 addis 5,5,\tab@ha
 lwzu 6,\tab@l(5)            # r5 = place r4
 lwz 7,4(5)
 cmpwi 6,0
 cmplwi 1,7,LMARK
 bne 3f                      # a sound was added there: search again
 bne 1,3f
 cmpwi 4,0                   # all free from r4 on
 lwz 6,-\size(5)
 beq 8f
 cmpwi 6,0
 bne 8f
 b 2f                        # the last ones have gone: fewer places from now on
3: lis 5,(\tab+\size*\num)@ha
 li 4,\num
 addi 5,5,(\tab+\size*\num)@l
2: li 8,-512
1: lwz 6,-\size(5)
 cmpwi 6,0
 addi 7,4,-1
 dcbt 5,8
 bne 4f
 cmpwi 7,0
 mr 4,7
 addi 5,5,-\size
 bne 1b
4: cmplwi 4,\num
 li 6,LMARK
 stw 4,(SJOB+\at)@l(3)
 bge 6f
 stw 6,4(5)
6: cmplw 31,4
 bge 8f
5: b \more
9: cmplwi 31,\num
 blt 5b
8: b \done
.endm
# 6eaf10 "b sj_loop1" (was cmplwi r31,128; blt 6eacc8)
 .globl sj_loop1
sj_loop1: PLACES 4,LOOPS1,36,128,a6eacc8,a6eaf18
# 6eb0ac "b sj_loop2" (was cmplwi r31,768; blt 6eaf24)
 .globl sj_loop2
sj_loop2: PLACES 8,LOOPS2,24,768,a6eaf24,a6eb0b4
# 5f60ac "bl sj_ahead" (was bl 5f9714 -> r3 = byte 294cd20): r29 = this command
 .globl sj_ahead
sj_ahead: SWITCH 3,16,1f
 li 3,256
 dcbt 29,3
 li 4,384
 dcbt 29,4
1: lis 3,0x295
 lbz 3,-0x32e0(3)
 blr
