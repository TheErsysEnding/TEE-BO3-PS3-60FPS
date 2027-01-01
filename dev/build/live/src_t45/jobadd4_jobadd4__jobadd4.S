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
ja_3a0:
 lis 11,0xe4
 li 0,0
 addi 11,11,0x6480
 stw 0,96(11)               # e464e0: not used by anybody; asks for the line of the free list
 lwz 8,4(3)          # bytes of arguments
 lwz 9,0(3)                 # type
 lwz 10,20(3)               # queue of the definition
 rlwinm 0,4,0,20,31
 cmpwi 1,6,0
 cmpwi 5,8,0
 cmplwi 7,0,0xfa0
 cmpwi 0,10,0
 li 0,0
 stw 0,36(9)                # not used, 0 in all 56 types: line of the counters of the type
 lwz 12,12(9)
 beq- 5,.Lja_old
 bgt- 7,.Lja_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,.Lja_q
 mr 6,10
 bne 0,.Lja_q
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,.Lja_q1
 beq 0,.Lja_q
 addi 6,6,0x6750-0x6810     # both
 b .Lja_q
.Lja_q1: addi 6,6,0x67d0-0x6810   # function for the PPE
.Lja_q:
 li 0,0
 li 8,32
 stw 0,56(6)                # not used: line of the number of jobs in the queue
 dcbt 6,8
.Lja_pop: lwz 10,8(6)              # -> {first free node, number}
 ld 12,0(10)
 li 8,143
 srdi 11,12,32
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- .Lja_old
 ld 0,0(11)                 # the node behind it (often not in the cache)
 ld 8,32(6)                 # {last node, number}: its line comes at the same time
 srdi 8,8,32
 dcbt 0,8
 addi 8,12,1
 rldimi 0,8,0,32            # {the one behind it, number+1}
 cmpwi 1,7,0
.Lja_p2: ldarx 8,0,10
 cmpd 8,12
 bne- .Lja_pop
 stdcx. 0,0,10
 lis 8,0xe4
 addi 8,8,0x64d8
.Lja_g: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now
 bne- .Lja_popf
 addi 10,10,1
 stwcx. 10,0,8
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,.Lja_c                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
.Lja_c:
 bgt 6,.Lja_bigc
.Lja_fill:
 li 0,0
 stw 3,44(11)
 addi 3,3,8
.Lja_df: lwarx 10,0,3               # counter of the definition; what follows runs while it is on its way
 bne- 0,.Lja_allf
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
 bgt 7,.Lja_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
.Lja_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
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
 stwcx. 0,0,3
 stw 10,48(11)
 bne 1,.Lja_group
.Lja_ty: lwarx 10,0,9            # type
 bne- .Lja_91
 addi 10,10,1
 stwcx. 10,0,9
.Lja_qu: lwarx 10,0,7            # queue
 lwz 12,40(6)
 bne- .Lja_92
 addi 10,10,1
 stwcx. 10,0,7
 addi 9,12,24
 ld 7,0(9)
.Lja_15: srdi 8,7,32
 ldarx 5,0,8
 bne- .Lja_94
.Lja_5: ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- .Lja_16
 bne- 1,.Lja_help
 addi 5,5,1
 rldimi 5,11,32,0
 addi 10,7,1
 stdcx. 5,0,8               # now the job is in the queue
 rldimi 10,11,32,0
 ldarx 4,0,9
 bne- .Lja_16
.Lja_6: cmpd 4,7
 bne- .Lja_7
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- .Lja_95
.Lja_7: lwz 3,52(6)
 andi. 0,3,0x102
 beqlr                      # queue for the SPEs only
 b a19158
.Lja_16: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8
 b .Lja_5
.Lja_95: ldarx 4,0,9
 b .Lja_6
.Lja_91: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lja_91
 cmpw 0,0
 b .Lja_ty
.Lja_92: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lja_92
 cmpw 0,0
 b .Lja_qu
.Lja_94: addi 7,6,48
.Lja_94b: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 bne- .Lja_94b
 ld 7,0(9)
 cmpw 0,0
 b .Lja_15
.Lja_group: bne- .Lja_97
.Lja_96: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- .Lja_96
 cmpw 0,0
 b .Lja_ty
.Lja_97: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lja_97
 b .Lja_96
.Lja_popf: b .Lja_pop
.Lja_allf: lis 0,0xe4             # the number of all jobs was not raised: do it now, then the counter of the definition again
 ori 0,0,0x64d8
.Lja_af2: lwarx 10,0,0
 addi 10,10,1
 stwcx. 10,0,0
 bne- .Lja_af2
 li 0,0
 cmpw 0,0
 b .Lja_df
.Lja_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
.Lja_h1: ldarx 5,0,9
 cmpd 5,7
 bne- .Lja_h2
 stdcx. 10,0,9
 bne- .Lja_h1
.Lja_h2: b .Lja_16
.Lja_long: addi 4,4,16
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
 b .Lja_args
.Lja_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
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
 cmpw 0,0                   # the raising of the number of all jobs was checked before
 b .Lja_fill
.Lja_bigc: beq+ 0,.Lja_big
 lis 9,0xe4
 addi 9,9,0x64d8
.Lja_bg2: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lja_bg2
 lwz 9,0(3)
 b .Lja_big
.Lja_old: stdu 1,-304(1)
 b a61e3a4
