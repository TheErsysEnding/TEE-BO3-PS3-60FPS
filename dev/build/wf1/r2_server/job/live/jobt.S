 .text
 .align 7
 .globl jt_0
# old order, nothing asked for
jt_0: mftb 11
 cmpwi 11,0
 beq- jt_0
 std 11,-8(1)
 lwz 8,4(3)          # bytes of arguments
 lwz 9,0(3)                 # type
 lwz 10,20(3)               # queue of the definition
 rlwinm 0,4,0,20,31
 cmpwi 1,6,0
 cmpwi 5,8,0
 cmplwi 7,0,0xfa0
 cmpwi 0,10,0
 lwz 12,12(9)
 beq- 5,.Lj0_old
 bgt- 7,.Lj0_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,.Lj0_q
 mr 6,10
 bne 0,.Lj0_q
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,.Lj0_q1
 beq 0,.Lj0_q
 addi 6,6,0x6750-0x6810     # both
 b .Lj0_q
.Lj0_q1: addi 6,6,0x67d0-0x6810   # function for the PPE
.Lj0_q:
 lwz 10,8(6)              # {first free node, number}
 li 8,143
.Lj0_pop: ldarx 12,0,10
 srdi 11,12,32
 addi 12,12,1
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- .Lj0_old
 ld 0,0(11)
 rldimi 0,12,0,32           # {the one behind it, number+1}
 stdcx. 0,0,10
 cmpwi 1,7,0
 bne- .Lj0_pop
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,.Lj0_c                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
.Lj0_c:
 bgt 6,.Lj0_big
.Lj0_fill:
 li 0,0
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
 bgt 7,.Lj0_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
.Lj0_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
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
 bne- .Lj0_90
.Lj0_11: beq 1,.Lj0_t
.Lj0_gr: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- .Lj0_gr
.Lj0_t: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lj0_t
.Lj0_a: lwarx 10,0,4
 addi 10,10,1
 stwcx. 10,0,4
 bne- .Lj0_a
.Lj0_qc: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 lwz 12,40(6)
 bne- .Lj0_qc
 addi 9,12,24               # {last node, number}
.Lj0_5: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8                # {behind it, number}
 ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- .Lj0_5
 bne- 1,.Lj0_help
 addi 5,5,1
 rldimi 5,11,32,0
 stdcx. 5,0,8               # now the job is in the queue
 addi 10,7,1
 rldimi 10,11,32,0
 bne- .Lj0_5
.Lj0_6: ldarx 4,0,9              # last node = this one, if nobody else was faster
 cmpd 4,7
 bne- .Lj0_7
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- .Lj0_6
.Lj0_7: lwz 3,52(6)
.Lt0_7: mftb 4
 cmpwi 4,0
 beq- .Lt0_7
 lis 6,0x1000
 ori 6,6,0x7060
 cmplw 13,6                 # main thread only
 bne- .Lt0_8
 ld 5,-8(1)
 lis 7,(WORK+0)@ha
 addi 7,7,(WORK+0)@l
 sub 4,4,5
 cmpldi 4,4000
 bgt- .Lt0_9
 ld 8,0(7)
 ld 9,8(7)
 add 8,8,4
 addi 9,9,1
 std 8,0(7)
 std 9,8(7)
.Lt0_8: andi. 0,3,0x102
 beqlr
 b a19158
.Lt0_9: ld 8,16(7)
 ld 9,24(7)
 add 8,8,4
 addi 9,9,1
 std 8,16(7)
 std 9,24(7)
 b .Lt0_8
.Lj0_90: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lj0_90
 b .Lj0_11
.Lj0_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
.Lj0_h1: ldarx 5,0,9
 cmpd 5,7
 bne- .Lj0_h2
 stdcx. 10,0,9
 bne- .Lj0_h1
.Lj0_h2: b .Lj0_5
.Lj0_long: addi 4,4,16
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
 b .Lj0_args
.Lj0_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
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
 b .Lj0_fill
.Lj0_old: stdu 1,-304(1)
 b a61e3a4
 .align 7
 .globl jt_1
# order only
jt_1: mftb 11
 cmpwi 11,0
 beq- jt_1
 std 11,-8(1)
 lwz 8,4(3)          # bytes of arguments
 lwz 9,0(3)                 # type
 lwz 10,20(3)               # queue of the definition
 rlwinm 0,4,0,20,31
 cmpwi 1,6,0
 cmpwi 5,8,0
 cmplwi 7,0,0xfa0
 cmpwi 0,10,0
 lwz 12,12(9)
 beq- 5,.Lj1_old
 bgt- 7,.Lj1_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,.Lj1_q
 mr 6,10
 bne 0,.Lj1_q
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,.Lj1_q1
 beq 0,.Lj1_q
 addi 6,6,0x6750-0x6810     # both
 b .Lj1_q
.Lj1_q1: addi 6,6,0x67d0-0x6810   # function for the PPE
.Lj1_q:
.Lj1_pop: lwz 10,8(6)              # -> {first free node, number}
 ld 12,0(10)
 li 8,143
 srdi 11,12,32
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- .Lj1_old
 ld 0,0(11)                 # the node behind it (often not in the cache)
 addi 8,12,1
 rldimi 0,8,0,32            # {the one behind it, number+1}
 cmpwi 1,7,0
.Lj1_p2: ldarx 8,0,10
 cmpd 8,12
 bne- .Lj1_pop
 stdcx. 0,0,10
 bne- .Lj1_p2
 lis 8,0xe4
 addi 8,8,0x64d8
.Lj1_g: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now
 addi 10,10,1
 stwcx. 10,0,8
 bne- .Lj1_g
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,.Lj1_c                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
.Lj1_c:
 bgt 6,.Lj1_big
.Lj1_fill:
 li 0,0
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
 bgt 7,.Lj1_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
.Lj1_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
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
 bne- .Lj1_90
.Lj1_11: beq 1,.Lj1_t
.Lj1_gr: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- .Lj1_gr
.Lj1_t: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lj1_t
.Lj1_qc: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 lwz 12,40(6)
 bne- .Lj1_qc
 addi 9,12,24               # {last node, number}
.Lj1_5: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8                # {behind it, number}
 ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- .Lj1_5
 bne- 1,.Lj1_help
 addi 5,5,1
 rldimi 5,11,32,0
 stdcx. 5,0,8               # now the job is in the queue
 addi 10,7,1
 rldimi 10,11,32,0
 bne- .Lj1_5
.Lj1_6: ldarx 4,0,9              # last node = this one, if nobody else was faster
 cmpd 4,7
 bne- .Lj1_7
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- .Lj1_6
.Lj1_7: lwz 3,52(6)
.Lt1_7: mftb 4
 cmpwi 4,0
 beq- .Lt1_7
 lis 6,0x1000
 ori 6,6,0x7060
 cmplw 13,6                 # main thread only
 bne- .Lt1_8
 ld 5,-8(1)
 lis 7,(WORK+64)@ha
 addi 7,7,(WORK+64)@l
 sub 4,4,5
 cmpldi 4,4000
 bgt- .Lt1_9
 ld 8,0(7)
 ld 9,8(7)
 add 8,8,4
 addi 9,9,1
 std 8,0(7)
 std 9,8(7)
.Lt1_8: andi. 0,3,0x102
 beqlr
 b a19158
.Lt1_9: ld 8,16(7)
 ld 9,24(7)
 add 8,8,4
 addi 9,9,1
 std 8,16(7)
 std 9,24(7)
 b .Lt1_8
.Lj1_90: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lj1_90
 b .Lj1_11
.Lj1_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
.Lj1_h1: ldarx 5,0,9
 cmpd 5,7
 bne- .Lj1_h2
 stdcx. 10,0,9
 bne- .Lj1_h1
.Lj1_h2: b .Lj1_5
.Lj1_long: addi 4,4,16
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
 b .Lj1_args
.Lj1_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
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
 b .Lj1_fill
.Lj1_old: stdu 1,-304(1)
 b a61e3a4
 .align 7
 .globl jt_2
# order + dcbt
jt_2: mftb 11
 cmpwi 11,0
 beq- jt_2
 std 11,-8(1)
 lis 11,0xe4
 addi 11,11,0x6480
 dcbt 0,11                 # line of the free list and of the number of all jobs
 lwz 8,4(3)          # bytes of arguments
 lwz 9,0(3)                 # type
 lwz 10,20(3)               # queue of the definition
 rlwinm 0,4,0,20,31
 cmpwi 1,6,0
 cmpwi 5,8,0
 cmplwi 7,0,0xfa0
 cmpwi 0,10,0
 li 0,24
 dcbt 9,0
 lwz 12,12(9)
 beq- 5,.Lj2_old
 bgt- 7,.Lj2_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,.Lj2_q
 mr 6,10
 bne 0,.Lj2_q
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,.Lj2_q1
 beq 0,.Lj2_q
 addi 6,6,0x6750-0x6810     # both
 b .Lj2_q
.Lj2_q1: addi 6,6,0x67d0-0x6810   # function for the PPE
.Lj2_q:
 li 0,48
 dcbt 6,0
 li 0,32
 dcbt 6,0
.Lj2_pop: lwz 10,8(6)              # -> {first free node, number}
 ld 12,0(10)
 li 8,143
 srdi 11,12,32
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- .Lj2_old
 ld 0,0(11)                 # the node behind it (often not in the cache)
 ld 8,32(6)                 # {last node, number}: its line comes at the same time
 srdi 8,8,32
 dcbt 0,8
 addi 8,12,1
 rldimi 0,8,0,32            # {the one behind it, number+1}
 cmpwi 1,7,0
.Lj2_p2: ldarx 8,0,10
 cmpd 8,12
 bne- .Lj2_pop
 stdcx. 0,0,10
 bne- .Lj2_p2
 lis 8,0xe4
 addi 8,8,0x64d8
.Lj2_g: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now
 addi 10,10,1
 stwcx. 10,0,8
 bne- .Lj2_g
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,.Lj2_c                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
.Lj2_c:
 bgt 6,.Lj2_big
.Lj2_fill:
 li 0,0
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
 bgt 7,.Lj2_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
.Lj2_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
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
 bne- .Lj2_90
.Lj2_11: beq 1,.Lj2_t
.Lj2_gr: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- .Lj2_gr
.Lj2_t: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lj2_t
.Lj2_qc: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 lwz 12,40(6)
 bne- .Lj2_qc
 addi 9,12,24               # {last node, number}
.Lj2_5: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8                # {behind it, number}
 ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- .Lj2_5
 bne- 1,.Lj2_help
 addi 5,5,1
 rldimi 5,11,32,0
 stdcx. 5,0,8               # now the job is in the queue
 addi 10,7,1
 rldimi 10,11,32,0
 bne- .Lj2_5
.Lj2_6: ldarx 4,0,9              # last node = this one, if nobody else was faster
 cmpd 4,7
 bne- .Lj2_7
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- .Lj2_6
.Lj2_7: lwz 3,52(6)
.Lt2_7: mftb 4
 cmpwi 4,0
 beq- .Lt2_7
 lis 6,0x1000
 ori 6,6,0x7060
 cmplw 13,6                 # main thread only
 bne- .Lt2_8
 ld 5,-8(1)
 lis 7,(WORK+128)@ha
 addi 7,7,(WORK+128)@l
 sub 4,4,5
 cmpldi 4,4000
 bgt- .Lt2_9
 ld 8,0(7)
 ld 9,8(7)
 add 8,8,4
 addi 9,9,1
 std 8,0(7)
 std 9,8(7)
.Lt2_8: andi. 0,3,0x102
 beqlr
 b a19158
.Lt2_9: ld 8,16(7)
 ld 9,24(7)
 add 8,8,4
 addi 9,9,1
 std 8,16(7)
 std 9,24(7)
 b .Lt2_8
.Lj2_90: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lj2_90
 b .Lj2_11
.Lj2_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
.Lj2_h1: ldarx 5,0,9
 cmpd 5,7
 bne- .Lj2_h2
 stdcx. 10,0,9
 bne- .Lj2_h1
.Lj2_h2: b .Lj2_5
.Lj2_long: addi 4,4,16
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
 b .Lj2_args
.Lj2_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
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
 b .Lj2_fill
.Lj2_old: stdu 1,-304(1)
 b a61e3a4
 .align 7
 .globl jt_3
# order + store into the lines
jt_3: mftb 11
 cmpwi 11,0
 beq- jt_3
 std 11,-8(1)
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
 beq- 5,.Lj3_old
 bgt- 7,.Lj3_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,.Lj3_q
 mr 6,10
 bne 0,.Lj3_q
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,.Lj3_q1
 beq 0,.Lj3_q
 addi 6,6,0x6750-0x6810     # both
 b .Lj3_q
.Lj3_q1: addi 6,6,0x67d0-0x6810   # function for the PPE
.Lj3_q:
 li 0,0
 li 8,32
 stw 0,56(6)                # not used: line of the number of jobs in the queue
 dcbt 6,8
.Lj3_pop: lwz 10,8(6)              # -> {first free node, number}
 ld 12,0(10)
 li 8,143
 srdi 11,12,32
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- .Lj3_old
 ld 0,0(11)                 # the node behind it (often not in the cache)
 ld 8,32(6)                 # {last node, number}: its line comes at the same time
 srdi 8,8,32
 dcbt 0,8
 addi 8,12,1
 rldimi 0,8,0,32            # {the one behind it, number+1}
 cmpwi 1,7,0
.Lj3_p2: ldarx 8,0,10
 cmpd 8,12
 bne- .Lj3_pop
 stdcx. 0,0,10
 bne- .Lj3_p2
 lis 8,0xe4
 addi 8,8,0x64d8
.Lj3_g: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now
 addi 10,10,1
 stwcx. 10,0,8
 bne- .Lj3_g
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,.Lj3_c                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
.Lj3_c:
 bgt 6,.Lj3_big
.Lj3_fill:
 li 0,0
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
 bgt 7,.Lj3_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
.Lj3_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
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
 bne- .Lj3_90
.Lj3_11: beq 1,.Lj3_t
.Lj3_gr: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- .Lj3_gr
.Lj3_t: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lj3_t
.Lj3_qc: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 lwz 12,40(6)
 bne- .Lj3_qc
 addi 9,12,24               # {last node, number}
.Lj3_5: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8                # {behind it, number}
 ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- .Lj3_5
 bne- 1,.Lj3_help
 addi 5,5,1
 rldimi 5,11,32,0
 stdcx. 5,0,8               # now the job is in the queue
 addi 10,7,1
 rldimi 10,11,32,0
 bne- .Lj3_5
.Lj3_6: ldarx 4,0,9              # last node = this one, if nobody else was faster
 cmpd 4,7
 bne- .Lj3_7
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- .Lj3_6
.Lj3_7: lwz 3,52(6)
.Lt3_7: mftb 4
 cmpwi 4,0
 beq- .Lt3_7
 lis 6,0x1000
 ori 6,6,0x7060
 cmplw 13,6                 # main thread only
 bne- .Lt3_8
 ld 5,-8(1)
 lis 7,(WORK+192)@ha
 addi 7,7,(WORK+192)@l
 sub 4,4,5
 cmpldi 4,4000
 bgt- .Lt3_9
 ld 8,0(7)
 ld 9,8(7)
 add 8,8,4
 addi 9,9,1
 std 8,0(7)
 std 9,8(7)
.Lt3_8: andi. 0,3,0x102
 beqlr
 b a19158
.Lt3_9: ld 8,16(7)
 ld 9,24(7)
 add 8,8,4
 addi 9,9,1
 std 8,16(7)
 std 9,24(7)
 b .Lt3_8
.Lj3_90: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lj3_90
 b .Lj3_11
.Lj3_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
.Lj3_h1: ldarx 5,0,9
 cmpd 5,7
 bne- .Lj3_h2
 stdcx. 10,0,9
 bne- .Lj3_h1
.Lj3_h2: b .Lj3_5
.Lj3_long: addi 4,4,16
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
 b .Lj3_args
.Lj3_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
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
 b .Lj3_fill
.Lj3_old: stdu 1,-304(1)
 b a61e3a4
 .align 7
 .globl jt_4
# order + store + next lwarx in front
jt_4: mftb 11
 cmpwi 11,0
 beq- jt_4
 std 11,-8(1)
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
 beq- 5,.Lj4_old
 bgt- 7,.Lj4_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,.Lj4_q
 mr 6,10
 bne 0,.Lj4_q
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,.Lj4_q1
 beq 0,.Lj4_q
 addi 6,6,0x6750-0x6810     # both
 b .Lj4_q
.Lj4_q1: addi 6,6,0x67d0-0x6810   # function for the PPE
.Lj4_q:
 li 0,0
 li 8,32
 stw 0,56(6)                # not used: line of the number of jobs in the queue
 dcbt 6,8
.Lj4_pop: lwz 10,8(6)              # -> {first free node, number}
 ld 12,0(10)
 li 8,143
 srdi 11,12,32
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- .Lj4_old
 ld 0,0(11)                 # the node behind it (often not in the cache)
 ld 8,32(6)                 # {last node, number}: its line comes at the same time
 srdi 8,8,32
 dcbt 0,8
 addi 8,12,1
 rldimi 0,8,0,32            # {the one behind it, number+1}
 cmpwi 1,7,0
.Lj4_p2: ldarx 8,0,10
 cmpd 8,12
 bne- .Lj4_pop
 stdcx. 0,0,10
 lis 8,0xe4
 addi 8,8,0x64d8
.Lj4_g: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now
 bne- .Lj4_popf
 addi 10,10,1
 stwcx. 10,0,8
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,.Lj4_c                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
.Lj4_c:
 bgt 6,.Lj4_bigc
.Lj4_fill:
 li 0,0
 stw 3,44(11)
 addi 3,3,8
.Lj4_df: lwarx 10,0,3               # counter of the definition; what follows runs while it is on its way
 bne- 0,.Lj4_allf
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
 bgt 7,.Lj4_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
.Lj4_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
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
 bne 1,.Lj4_group
.Lj4_ty: lwarx 10,0,9            # type
 bne- .Lj4_91
 addi 10,10,1
 stwcx. 10,0,9
.Lj4_qu: lwarx 10,0,7            # queue
 lwz 12,40(6)
 bne- .Lj4_92
 addi 10,10,1
 stwcx. 10,0,7
 addi 9,12,24
 ld 7,0(9)
.Lj4_15: srdi 8,7,32
 ldarx 5,0,8
 bne- .Lj4_94
.Lj4_5: ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- .Lj4_16
 bne- 1,.Lj4_help
 addi 5,5,1
 rldimi 5,11,32,0
 addi 10,7,1
 stdcx. 5,0,8               # now the job is in the queue
 rldimi 10,11,32,0
 ldarx 4,0,9
 bne- .Lj4_16
.Lj4_6: cmpd 4,7
 bne- .Lj4_7
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- .Lj4_95
.Lj4_7: lwz 3,52(6)
.Lt4_7: mftb 4
 cmpwi 4,0
 beq- .Lt4_7
 lis 6,0x1000
 ori 6,6,0x7060
 cmplw 13,6                 # main thread only
 bne- .Lt4_8
 ld 5,-8(1)
 lis 7,(WORK+256)@ha
 addi 7,7,(WORK+256)@l
 sub 4,4,5
 cmpldi 4,4000
 bgt- .Lt4_9
 ld 8,0(7)
 ld 9,8(7)
 add 8,8,4
 addi 9,9,1
 std 8,0(7)
 std 9,8(7)
.Lt4_8: andi. 0,3,0x102
 beqlr
 b a19158
.Lt4_9: ld 8,16(7)
 ld 9,24(7)
 add 8,8,4
 addi 9,9,1
 std 8,16(7)
 std 9,24(7)
 b .Lt4_8
.Lj4_16: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8
 b .Lj4_5
.Lj4_95: ldarx 4,0,9
 b .Lj4_6
.Lj4_91: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lj4_91
 cmpw 0,0
 b .Lj4_ty
.Lj4_92: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lj4_92
 cmpw 0,0
 b .Lj4_qu
.Lj4_94: addi 7,6,48
.Lj4_94b: lwarx 10,0,7
 addi 10,10,1
 stwcx. 10,0,7
 bne- .Lj4_94b
 ld 7,0(9)
 cmpw 0,0
 b .Lj4_15
.Lj4_group: bne- .Lj4_97
.Lj4_96: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- .Lj4_96
 cmpw 0,0
 b .Lj4_ty
.Lj4_97: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lj4_97
 b .Lj4_96
.Lj4_popf: b .Lj4_pop
.Lj4_allf: lis 0,0xe4             # the number of all jobs was not raised: do it now, then the counter of the definition again
 ori 0,0,0x64d8
.Lj4_af2: lwarx 10,0,0
 addi 10,10,1
 stwcx. 10,0,0
 bne- .Lj4_af2
 li 0,0
 cmpw 0,0
 b .Lj4_df
.Lj4_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
.Lj4_h1: ldarx 5,0,9
 cmpd 5,7
 bne- .Lj4_h2
 stdcx. 10,0,9
 bne- .Lj4_h1
.Lj4_h2: b .Lj4_16
.Lj4_long: addi 4,4,16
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
 b .Lj4_args
.Lj4_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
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
 b .Lj4_fill
.Lj4_bigc: beq+ 0,.Lj4_big
 lis 9,0xe4
 addi 9,9,0x64d8
.Lj4_bg2: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lj4_bg2
 lwz 9,0(3)
 b .Lj4_big
.Lj4_old: stdu 1,-304(1)
 b a61e3a4
 .align 7
 .globl jt_5
# order, number of the queue last
jt_5: mftb 11
 cmpwi 11,0
 beq- jt_5
 std 11,-8(1)
 lwz 8,4(3)          # bytes of arguments
 lwz 9,0(3)                 # type
 lwz 10,20(3)               # queue of the definition
 rlwinm 0,4,0,20,31
 cmpwi 1,6,0
 cmpwi 5,8,0
 cmplwi 7,0,0xfa0
 cmpwi 0,10,0
 lwz 12,12(9)
 beq- 5,.Lj5_old
 bgt- 7,.Lj5_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,.Lj5_q
 mr 6,10
 bne 0,.Lj5_q
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,.Lj5_q1
 beq 0,.Lj5_q
 addi 6,6,0x6750-0x6810     # both
 b .Lj5_q
.Lj5_q1: addi 6,6,0x67d0-0x6810   # function for the PPE
.Lj5_q:
.Lj5_pop: lwz 10,8(6)              # -> {first free node, number}
 ld 12,0(10)
 li 8,143
 srdi 11,12,32
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- .Lj5_old
 ld 0,0(11)                 # the node behind it (often not in the cache)
 addi 8,12,1
 rldimi 0,8,0,32            # {the one behind it, number+1}
 cmpwi 1,7,0
.Lj5_p2: ldarx 8,0,10
 cmpd 8,12
 bne- .Lj5_pop
 stdcx. 0,0,10
 bne- .Lj5_p2
 lis 8,0xe4
 addi 8,8,0x64d8
.Lj5_g: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now
 addi 10,10,1
 stwcx. 10,0,8
 bne- .Lj5_g
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,.Lj5_c                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
.Lj5_c:
 bgt 6,.Lj5_big
.Lj5_fill:
 li 0,0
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
 bgt 7,.Lj5_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
.Lj5_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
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
 bne- .Lj5_90
.Lj5_11: beq 1,.Lj5_t
.Lj5_gr: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- .Lj5_gr
.Lj5_t: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lj5_t
 lwz 12,40(6)
 addi 9,12,24               # {last node, number}
.Lj5_5: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8                # {behind it, number}
 ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- .Lj5_5
 bne- 1,.Lj5_help
 addi 5,5,1
 rldimi 5,11,32,0
 stdcx. 5,0,8               # now the job is in the queue
 addi 10,7,1
 rldimi 10,11,32,0
 bne- .Lj5_5
.Lj5_6: ldarx 4,0,9              # last node = this one, if nobody else was faster
 cmpd 4,7
 bne- .Lj5_7
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- .Lj5_6
.Lj5_7: lwz 3,52(6)
 addi 8,6,48
.Lj5_qc: lwarx 10,0,8            # now the number of jobs: the line is ours
 addi 10,10,1
 stwcx. 10,0,8
 bne- .Lj5_qc
.Lt5_7: mftb 4
 cmpwi 4,0
 beq- .Lt5_7
 lis 6,0x1000
 ori 6,6,0x7060
 cmplw 13,6                 # main thread only
 bne- .Lt5_8
 ld 5,-8(1)
 lis 7,(WORK+320)@ha
 addi 7,7,(WORK+320)@l
 sub 4,4,5
 cmpldi 4,4000
 bgt- .Lt5_9
 ld 8,0(7)
 ld 9,8(7)
 add 8,8,4
 addi 9,9,1
 std 8,0(7)
 std 9,8(7)
.Lt5_8: andi. 0,3,0x102
 beqlr
 b a19158
.Lt5_9: ld 8,16(7)
 ld 9,24(7)
 add 8,8,4
 addi 9,9,1
 std 8,16(7)
 std 9,24(7)
 b .Lt5_8
.Lj5_90: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lj5_90
 b .Lj5_11
.Lj5_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
.Lj5_h1: ldarx 5,0,9
 cmpd 5,7
 bne- .Lj5_h2
 stdcx. 10,0,9
 bne- .Lj5_h1
.Lj5_h2: b .Lj5_5
.Lj5_long: addi 4,4,16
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
 b .Lj5_args
.Lj5_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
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
 b .Lj5_fill
.Lj5_old: stdu 1,-304(1)
 b a61e3a4
 .align 7
 .globl jt_6
# as 5 + store into the lines of the free list and of the type
jt_6: mftb 11
 cmpwi 11,0
 beq- jt_6
 std 11,-8(1)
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
 beq- 5,.Lj6_old
 bgt- 7,.Lj6_old
 cmplwi 6,8,72
 cmplwi 7,8,16
 bne- 1,.Lj6_q
 mr 6,10
 bne 0,.Lj6_q
 lwz 0,8(9)                 # no queue given: 177e0 chooses by type
 cmpwi 1,12,0
 lis 6,0xe4
 cmpwi 0,0,0
 addi 6,6,0x6810            # program for an SPE
 beq 1,.Lj6_q1
 beq 0,.Lj6_q
 addi 6,6,0x6750-0x6810     # both
 b .Lj6_q
.Lj6_q1: addi 6,6,0x67d0-0x6810   # function for the PPE
.Lj6_q:
 li 0,32
 dcbt 6,0
.Lj6_pop: lwz 10,8(6)              # -> {first free node, number}
 ld 12,0(10)
 li 8,143
 srdi 11,12,32
 cmpwi 11,0
 dcbt 11,8                  # second line of the node
 beq- .Lj6_old
 ld 0,0(11)                 # the node behind it (often not in the cache)
 ld 8,32(6)                 # {last node, number}: its line comes at the same time
 srdi 8,8,32
 dcbt 0,8
 addi 8,12,1
 rldimi 0,8,0,32            # {the one behind it, number+1}
 cmpwi 1,7,0
.Lj6_p2: ldarx 8,0,10
 cmpd 8,12
 bne- .Lj6_pop
 stdcx. 0,0,10
 bne- .Lj6_p2
 lis 8,0xe4
 addi 8,8,0x64d8
.Lj6_g: lwarx 10,0,8            # number of all waiting jobs: same line, it is ours now
 addi 10,10,1
 stwcx. 10,0,8
 bne- .Lj6_g
# node r11 is ours
 li 12,0                    # pointer to the arguments
 li 8,0
 beq 1,.Lj6_c                   # no condition: both words 0
 lwz 8,0(7)
 lwz 7,4(7)
.Lj6_c:
 bgt 6,.Lj6_big
.Lj6_fill:
 li 0,0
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
 bgt 7,.Lj6_long
 addi 4,4,15
 lvx 2,0,4
 vperm 1,1,2,0
 addi 4,11,64
 stvx 1,0,4
.Lj6_args: lwz 8,12(9)        # +120 +124: type+12, +16, both 0 if the first is 0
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
 bne- .Lj6_90
.Lj6_11: beq 1,.Lj6_t
.Lj6_gr: lwarx 10,0,5
 addi 10,10,1
 stwcx. 10,0,5
 bne- .Lj6_gr
.Lj6_t: lwarx 10,0,9
 addi 10,10,1
 stwcx. 10,0,9
 bne- .Lj6_t
 lwz 12,40(6)
 addi 9,12,24               # {last node, number}
.Lj6_5: ld 7,0(9)
 srdi 8,7,32
 ldarx 5,0,8                # {behind it, number}
 ld 10,0(9)
 srdi 4,5,32
 cmpld 10,7
 cmpwi 1,4,0
 bne- .Lj6_5
 bne- 1,.Lj6_help
 addi 5,5,1
 rldimi 5,11,32,0
 stdcx. 5,0,8               # now the job is in the queue
 addi 10,7,1
 rldimi 10,11,32,0
 bne- .Lj6_5
.Lj6_6: ldarx 4,0,9              # last node = this one, if nobody else was faster
 cmpd 4,7
 bne- .Lj6_7
 stdcx. 10,0,9
 lwz 3,52(6)
 bne- .Lj6_6
.Lj6_7: lwz 3,52(6)
 addi 8,6,48
.Lj6_qc: lwarx 10,0,8            # now the number of jobs: the line is ours
 addi 10,10,1
 stwcx. 10,0,8
 bne- .Lj6_qc
.Lt6_7: mftb 4
 cmpwi 4,0
 beq- .Lt6_7
 lis 6,0x1000
 ori 6,6,0x7060
 cmplw 13,6                 # main thread only
 bne- .Lt6_8
 ld 5,-8(1)
 lis 7,(WORK+384)@ha
 addi 7,7,(WORK+384)@l
 sub 4,4,5
 cmpldi 4,4000
 bgt- .Lt6_9
 ld 8,0(7)
 ld 9,8(7)
 add 8,8,4
 addi 9,9,1
 std 8,0(7)
 std 9,8(7)
.Lt6_8: andi. 0,3,0x102
 beqlr
 b a19158
.Lt6_9: ld 8,16(7)
 ld 9,24(7)
 add 8,8,4
 addi 9,9,1
 std 8,16(7)
 std 9,24(7)
 b .Lt6_8
.Lj6_90: lwarx 10,0,3
 addi 0,10,1
 stwcx. 0,0,3
 stw 10,48(11)
 bne- .Lj6_90
 b .Lj6_11
.Lj6_help: addi 10,7,1        # somebody has linked a node, but not moved the pointer to the last one yet: do it for him
 rldimi 10,4,32,0
.Lj6_h1: ldarx 5,0,9
 cmpd 5,7
 bne- .Lj6_h2
 stdcx. 10,0,9
 bne- .Lj6_h1
.Lj6_h2: b .Lj6_5
.Lj6_long: addi 4,4,16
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
 b .Lj6_args
.Lj6_big: mflr 0              # more than 72 bytes: own buffer, the job only gets the pointer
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
 b .Lj6_fill
.Lj6_old: stdu 1,-304(1)
 b a61e3a4
