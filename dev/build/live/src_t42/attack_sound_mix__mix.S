# The sound mixer thread (6e53b0, the highest priority of all game threads) makes 8 ms of sound per round, 3 to 4 rounds per picture. About half of its time
# it only walks through its tables, 72 voices of 512 bytes, 80 streams of 7040 bytes and 144 file pieces of 40 bytes, and waits for the memory at nearly every
# entry, because the SPE programs write into the voices and the other thread of the processor pushes the rest out of the cache.
# Here the lines are asked for all together before each walk (dcbt changes nothing but the caches), and three walks are written shorter:
#  str   5f27a8: streams which are not playing are passed over without calling 5f23c4 (it saves 10 registers before it looks at the state)
#  cnt   5f2a38: the same for the walk that gives finished buffers to the decoder; only special streams go through the old code
#  age   5f3fd4: file pieces get older by 1 per round; a piece changes its list only when the age is a power of 2 from 64 on, only then the old code runs
#  vox1  before 6e7f48 and 6e821c   vox2  before 6e82a4   res   before the last loop of 5f2fd4: only dcbt
# No work memory. Only for tests: MIXW = 128 bytes, zero at the start: +0 switches (1 str, 2 cnt, 4 age, 8 vox1, 16 vox2, 32 res; 0 = old way),
#  +4 mask: when it is not 0, the switches change between 0 and this value every 128 rounds, +8 rounds,
#  +16 old way: rounds, +24..+56 time (80 MHz ticks, 64 bit) in 6e5a78, 6e821c, 5f324c (contains waiting for an SPE), 6e5afc, 6e82a4; +64 the same for the new way
.set STREAMS,0x2aaca80          # 80 x 7040: +0 state (2 = playing, 3 = to be released), +4 buffers (56 bytes each at 2b36280), +68 finished, +6788 fill level
.set BUFST,0x2b37400            # 80 words, state of the buffers: 1 = full, 2 = decoded
.set NACTIVE,0x2b3754c
.set VOICES,0x2b42080           # 72 x 512: +0 state (2 = in use), +52, +96, +148 ... +160
.set VTAB,0x2b4b080             # tables with 72 words each: +0 released, +180 next sound, +300 present sound (hex)
.set FILES,0x2b379b0            # 96 + 48 pieces of 40 bytes: +8 users, +12 age
.macro SWITCH r,bit,off
 .ifdef MIXW
 lis \r,MIXW@ha
 lwz \r,MIXW@l(\r)
 andi. \r,\r,\bit
 beq \off
 .endif
.endm
.macro LA r,a
 lis \r,(\a)@ha
 addi \r,\r,(\a)@l
.endm
.macro TOUCH r,n,step           # n lines, the first one at r; r is moved
 li 0,\n
 mtctr 0
77: dcbt 0,\r
 addi \r,\r,\step
 bdnz 77b
.endm
 .text
 .align 4
# 5f27c8 "b mx_str" (was clrldi r3,r31,32, first instruction of the loop): r31 = first stream, r30 = 0, the return address is saved
 .globl mx_str
mx_str: SWITCH 3,1,9f
 LA 5,BUFST
 TOUCH 5,3,128
 mr 5,31
 TOUCH 5,80,7040
 mr 5,31
 li 0,80
 mtctr 0
 li 6,48
2: lwz 3,0(5)
 lwz 4,4(5)
 cmpwi 3,2
 bne 3f
 addi 7,5,6784
 dcbt 0,4
 dcbt 4,6
 dcbt 0,7
3: addi 5,5,7040
 bdnz 2b
4: lwz 3,0(31)                  # the state can change at any time, so it is read again
 cmpwi 3,2
 bne 5f
 lwz 4,68(31)
 mr 3,31
 cmpwi 4,0
 bne 5f
 bl a5f23c4
5: addi 30,30,1
 addi 31,31,7040
 cmpwi 30,80
 blt 4b
 b a5f27e0
9: clrldi 3,31,32
 b a5f27cc
# 5f2ac8 "b mx_cnt" (was lis r22,662, first instruction of the loop, so also after every stream that went through the old code):
# r30 = number of the stream, r17 = 7040 * r30, r18 = 4 * r30, r24 = 0; the other registers are set again by the loop, only r22 is used after it
 .globl mx_cnt
mx_cnt: SWITCH 3,2,9f
 LA 5,STREAMS
 LA 6,BUFST
 lis 7,NACTIVE@ha
 add 5,5,17
 add 6,6,18
 lwz 8,NACTIVE@l(7)
 li 9,3
1: lwz 3,0(6)
 cmpwi 3,1
 beq 9f                         # full: to the decoder
 cmpwi 3,2
 bne 2f
 stw 9,0(6)
2: lwz 4,0(5)
 cmpwi 4,3
 beq 9f                         # to be released (a state 3 of the buffer stays the same in the old code)
 cmpwi 4,0
 beq 3f
 addi 8,8,1
 stw 8,NACTIVE@l(7)
3: addi 30,30,1
 addi 5,5,7040
 addi 17,17,7040
 addi 6,6,4
 addi 18,18,4
 cmpwi 30,80
 blt 1b
 LA 22,0x2959600
 b a5f2c78
9: lis 22,662
 b a5f2acc
# 5f4014 "b mx_age" (was lis r3,29, first instruction of the loop, so also after every piece that went through the old code):
# r8 = number of the piece, r5 = 2959600 + 40 * r8, r9 = pieces in use so far, r4 = 0
 .globl mx_age
mx_age: SWITCH 3,4,9f
 cmpwi 8,0
 addis 10,5,0x1e                # FILES - 2959600 = 1de3b0
 bne 1f
 LA 3,FILES
 TOUCH 3,46,128
1: lwz 11,-0x1c48(10)
 lwz 12,-0x1c44(10)
 cmpwi 11,0
 bgt 3f
 cmpwi 12,0
 addi 11,12,-1
 beq 4f
 cmpwi 12,64
 and 3,11,12
 blt 2f
 cmpwi 3,0
 beq 9f                         # 64, 128 ...: the list may change
2: stw 11,-0x1c44(10)
 b 4f
3: addi 9,9,1
4: addi 8,8,1
 addi 10,10,40
 addi 5,5,40
 cmpwi 8,96
 blt 1b
 mr 3,9
 b a5f41a8
9: lis 3,29
 b a5f4018
# 6e7f8c "b mx_vox1" (was li r3,0, after a call): the lines of all voices, then the second line and the sound of those in use
 .globl mx_vox1
mx_vox1: SWITCH 3,8,9f
 LA 5,VTAB
 TOUCH 5,9,128
 LA 5,VOICES
 mr 4,5
 TOUCH 4,72,512
 LA 6,(VTAB+0x300)
 li 0,72
 mtctr 0
1: lwz 3,0(5)
 lwz 7,0(6)
 cmpwi 3,2
 addi 8,5,128
 bne 2f
 dcbt 0,8
 cmpwi 7,0
 addi 7,7,92
 beq 2f
 dcbt 0,7
2: addi 5,5,512
 addi 6,6,4
 bdnz 1b
9: li 3,0
 b a6e7f90
# 6e82d4 "b mx_vox2" (was addic r30,r30,-20352, before the loop): r28 = r29 = 0, r31 are kept
 .globl mx_vox2
mx_vox2: SWITCH 3,16,9f
 LA 5,VTAB
 TOUCH 5,3,128
 LA 5,VOICES
 mr 4,5
 TOUCH 4,72,512
 li 0,72
 mtctr 0
1: lwz 3,0(5)
 addi 8,5,128
 cmpwi 3,2
 addi 5,5,512
 bne 2f
 dcbt 0,8
2: bdnz 1b
9: addic 30,30,-20352
 b a6e82d8
# 5f316c "b mx_res" (was lwz r3,120(r1), after a call): r30 = list of the voices, 24 bytes each, 120(r1) = their number
 .globl mx_res
mx_res: lwz 3,120(1)
 SWITCH 4,32,2f
 cmpwi 3,0
 beq 2f
 mtctr 3
 mr 4,30
1: lwz 5,0(4)
 addi 4,4,24
 addi 5,5,128
 dcbt 0,5
 bdnz 1b
2: b a5f3170
 .ifdef MIXW
# time measurement around the five calls in 6e52c8 (only for tests)
.macro TCALL name,k,target
 .globl \name
\name: mflr 0
 std 0,16(1)
 stdu 1,-144(1)
 std 31,136(1)
 std 30,128(1)
 lis 30,MIXW@ha
 addi 30,30,MIXW@l
 .if \k == 0
 lwz 3,8(30)                    # rounds; every 128 rounds the other way
 lwz 4,4(30)
 addi 3,3,1
 stw 3,8(30)
 cmpwi 4,0
 beq 1f
 rlwinm 3,3,25,31,31
 neg 3,3
 and 4,4,3
 stw 4,0(30)
1:
 .endif
2: mftb 31
 cmpwi 31,0
 beq 2b
 bl \target
3: mftb 4
 cmpwi 4,0
 beq 3b
 lwz 5,0(30)
 subf 4,31,4
 cmpwi 5,0
 beq 4f
 addi 30,30,48
4: ld 5,24+8*\k(30)
 add 5,5,4
 std 5,24+8*\k(30)
 .if \k == 0
 ld 5,16(30)
 addi 5,5,1
 std 5,16(30)
 .endif
 ld 30,128(1)
 ld 31,136(1)
 addi 1,1,144
 ld 0,16(1)
 mtlr 0
 blr
.endm
 TCALL mx_t0,0,a6e5a78
 TCALL mx_t1,1,a6e821c
 TCALL mx_t2,2,a5f324c
 TCALL mx_t3,3,a6e5afc
 TCALL mx_t4,4,a6e82a4
 .endif
