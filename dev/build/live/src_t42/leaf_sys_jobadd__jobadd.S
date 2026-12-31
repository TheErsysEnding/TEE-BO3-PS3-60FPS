# jobadd.S: put a job into the queue of the game's job system in one straight function without calls and stack frame.
# Replaces the chain 61e378 / 61e514 -> 61e210 / 61e3a0 -> 947fcc (copy) -> 177e0 -> 17700 -> 192c0, 9653f4 -> 18d18 -> 947fcc (copy), 19158.
#   ja_378(def, args, cond)  ja_210(def, args, queue, cond)  ja_514(def, args, group, cond)  ja_3a0(def, args, group, queue, cond)
# Job (128 bytes) in a node of the free list: +0 0, +4 pointer to the arguments (0 = they are inside), +8 0, +12 type, +16 group, +20 +24 condition,
# +28 definition, +32 how many of this kind there were before, +36 a2552200, +40 e13740, +44 e137c0, +48 arguments (up to 72 bytes), +120 +124 type+12 +16.
# Kept: every atomic counter (definition+8, group, type+24, e464d8, queue+48), all before the job becomes visible, then the link behind the last
# node (compare and swap with number), then the pointer to the last node, then the wake up. Only the free node is taken first instead of
# after the counters: nobody can see that. Old way for: no arguments, no free node, arguments at the end of a page.
# Arguments over 72 bytes: buffer from the old function 17b70, as before.
# JOBOVL: the lwarx of the next counter starts while the stwcx. of the one before is still on its way (its result is tested right behind it).
 .text
 .align 7
 .globl ja_378
 .globl ja_210
 .globl ja_514
 .globl ja_3a0
ja_378: mr 7,5
 li 6,0
 li 5,0
 b ja_3a0
ja_210: mr 7,6
 mr 6,5
 li 5,0
 b ja_3a0
ja_514: mr 7,6
 li 6,0
ja_3a0: lwz 8,4(3)          # bytes of arguments
 lwz 9,0(3)                 # type
 lwz 10,20(3)               # queue of the definition
 rlwinm 0,4,0,20,31
 cmpwi 1,6,0
 cmpwi 5,8,0
 cmplwi 7,0,0xfa0
 cmpwi 0,10,0
 lwz 12,12(9)
 beq- 5,ja_old
 bgt- 7,ja_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,2f
 mr 6,10
 bne 0,2f
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,1f
 beq 0,2f
 addi 6,6,0x6750-0x6810     # both
 b 2f
1: addi 6,6,0x67d0-0x6810   # function for the PPE
2: lwz 10,8(6)              # {first free node, number}
 li 8,143
3: ldarx 12,0,10
 srdi 11,12,32
 addi 12,12,1
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- ja_old
 ld 0,0(11)
 rldimi 0,12,0,32           # {the one behind it, number+1}
 stdcx. 0,0,10
 cmpwi 1,7,0
 bne- 3b
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,4f                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
4: bgt 6,ja_big
ja_fill: li 0,0
 stw 3,44(11)
 addi 3,3,8
 lwarx 10,0,3               # counter of the definition; what follows runs while it is on its way
 stw 0,0(11)                # nothing behind this node (its number stays)
 stw 0,16(11)
 stw 12,20(11)
 stw 0,24(11)
 stw 9,28(11)
 stw 5,32(11)
 stw 8,36(11)
 stw 7,40(11)
 lvsl 0,0,4
 lvx 1,0,4
 bgt 7,ja_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
ja_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
 lwz 7,16(9)
 lis 4,0x255
 cntlzw 0,8
 addi 4,4,0x2200
 srwi 0,0,5
 stw 8,136(11)
 addic 0,0,-1
 stw 4,52(11)
 and 7,7,0
 lis 4,0xe1
 stw 7,140(11)
 addi 4,4,0x3740
 stw 4,56(11)
 addi 4,4,0x80
 stw 4,60(11)
 addi 9,9,24
 cmpwi 1,5,0
 addi 0,10,1
 lis 4,0xe4
 addi 7,6,48
 addi 4,4,0x64d8
 .ifndef JOBOVL
 stwcx. 0,0,3
 stw 10,48(11)
 bne- 90f
11: beq 1,2f
1: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- 1b
2: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- 2b
3: lwarx 10,0,4
 addi 10,10,1
 stwcx. 10,0,4
 bne- 3b
4: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 lwz 12,40(6)
 bne- 4b
 addi 9,12,24               # {last node, number}
5: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8                # {behind it, number}
 ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- 5b
 bne- 1,ja_help
 addi 5,5,1
 rldimi 5,11,32,0
 stdcx. 5,0,8               # now the job is in the queue
 addi 10,7,1
 rldimi 10,11,32,0
 bne- 5b
6: ldarx 4,0,9              # last node = this one, if nobody else was faster
 cmpd 4,7
 bne- 7f
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- 6b
7: lwz 3,52(6)
 andi. 0,3,0x102
 beqlr                      # queue for the SPEs only
 b a19158
90: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- 90b
 b 11b
 .else
 stwcx. 0,0,3
 stw 10,48(11)
 bne 1,ja_group
12: lwarx 10,0,9            # type
 bne- 91f
 addi 10,10,1
 stwcx. 10,0,9
13: lwarx 10,0,4            # all jobs
 bne- 92f
 addi 10,10,1
 stwcx. 10,0,4
14: lwarx 10,0,7            # queue
 lwz 12,40(6)
 bne- 93f
 addi 10,10,1
 stwcx. 10,0,7
 addi 9,12,24
 ld 7,0(9)
15: srdi 8,7,32
 ldarx 5,0,8
 bne- 94f
5: ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- 16f
 bne- 1,ja_help
 addi 5,5,1
 rldimi 5,11,32,0
 addi 10,7,1
 stdcx. 5,0,8               # now the job is in the queue
 rldimi 10,11,32,0
 ldarx 4,0,9
 bne- 16f
6: cmpd 4,7
 bne- 7f
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- 95f
7: lwz 3,52(6)
 andi. 0,3,0x102
 beqlr
 b a19158
16: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8
 b 5b
95: ldarx 4,0,9
 b 6b
91: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- 91b
 cmpw 0,0
 b 12b
92: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- 92b
 cmpw 0,0
 b 13b
93: lwarx 10,0,4
 addi 10,10,1
 stwcx. 10,0,4
 bne- 93b
 cmpw 0,0
 b 14b
94: addi 7,6,48
1: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 bne- 1b
 ld 7,0(9)
 cmpw 0,0
 b 15b
ja_group: bne- 97f
96: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- 96b
 cmpw 0,0
 b 12b
97: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- 97b
 b 96b
 .endif
ja_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
1: ldarx 5,0,9
 cmpd 5,7
 bne- 2f
 stdcx. 10,0,9
 bne- 1b
 .ifndef JOBOVL
2: b 5b
 .else
2: b 16b
 .endif
ja_long: addi 4,4,16
 lvx 2,0,4
 addi 4,4,16
 lvx 3,0,4
 addi 4,4,16
 vperm 1,1,2,0
 lvx 4,0,4
 addi 4,4,16
 vperm 2,2,3,0
 lvx 5,0,4
 addi 4,4,15
 vperm 3,3,4,0
 lvx 6,0,4
 addi 4,11,64
 vperm 4,4,5,0
 stvx 1,0,4
 addi 4,4,16
 vperm 5,5,6,0
 stvx 2,0,4
 addi 4,4,16
 stvx 3,0,4
 addi 4,4,16
 stvx 4,0,4
 addi 4,4,16
 stvx 5,0,4
 b ja_args
ja_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
 std 0,16(1)
 stdu 1,-192(1)
 std 3,112(1)
 std 4,120(1)
 std 5,128(1)
 std 6,136(1)
 std 7,144(1)
 std 8,152(1)
 std 9,160(1)
 std 11,168(1)
 lwz 3,4(3)
 bl a17b70
 ld 4,120(1)
 ld 5,112(1)
 std 3,176(1)
 lwz 5,4(5)
 bl a947fcc
 ld 12,176(1)
 ld 3,112(1)
 ld 4,120(1)
 ld 5,128(1)
 ld 6,136(1)
 ld 7,144(1)
 ld 8,152(1)
 ld 9,160(1)
 ld 11,168(1)
 addi 1,1,192
 ld 0,16(1)
 cmplw 7,3,3                # nothing to copy into the job (what stands there is not read)
 mtlr 0
 b ja_fill
ja_old: stdu 1,-304(1)
 b a61e3a4
