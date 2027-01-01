# 411a9c puts quads of the display (nearly always one) into the command buffer.  The old way calls ten functions for it: four times memcpy for 136 bytes, 410900 for the place in the
# buffer, four small ones for 3D windows and images out of the table, and it looks for the box of the texture places in floating point.
# Here everything is in one piece without a stack frame.  Rare cases go the old way from the start, nothing has been changed until then: the buffer is locked or full, no quads or
# more than 512, texture places that are negative or no numbers, images that have to be loaded, a 3D window without its place in the big texture.
# Never used bytes of the command (6 bits at +19, the last 8 bytes), where the old way leaves rubbish, become zero.
#  r3 = material, r4 = image, r5 = number of quads, r6 = corners (48 bytes each), r7 = texture places (32), r8 = colours (4), r9 = flag
 .text
 .align 4
 .globl qd_quads
qd_quads: lis 12,0x1cc
 extsh 5,5
 lwz 10,0x5438(12)               # number of open 3D windows
 addis 11,4,-0x1cb
 addi 0,5,-1
 addi 11,11,-0x2a08
 cmplwi 7,0,512
 cmpwi 5,10,0
 cmplwi 1,11,0xfa00              # image out of the table 1cb2a08..1cc2408
 li 11,0                         # window as it stands in the command
 std 28,-32(1)
 std 29,-24(1)
 std 30,-16(1)
 std 31,-8(1)
 bge 7,9f
 bne 5,5f
1: li 28,16
 li 29,32
 blt 1,6f
 cmpwi 4,0
 li 30,0                         # 1.0 = image that lies turned in the big one
 beq 2f
 lwz 0,28(4)
 rlwinm 0,0,15,30,31
 cmpwi 0,2
 beq 9f
2: lvlx 2,0,7
 lvrx 3,7,28
 lvlx 4,7,28
 lvrx 5,7,29
 vor 2,2,3                       # u0 v0 u1 v1
 vor 3,4,5                       # u2 v2 u3 v3
3: vspltisw 8,-1                 # the box: positive numbers are ordered like whole numbers
 vspltisw 9,-9
 vminuw 6,2,3
 vmaxuw 7,2,3
 vslw 9,8,9
 vslw 8,8,8
 lis 31,0xe1
 vsldoi 10,6,6,8
 vsldoi 11,7,7,8
 vxor 9,9,8                      # 7f800000
 addi 31,31,-0x41a4              # lock of the buffer
 vminuw 6,6,10
 vmaxuw 7,7,11
 vsldoi 10,6,7,8                 # smallest u, v, largest u, v
 vcmpgtuw. 9,7,9
31: lwarx 0,0,31
 li 12,1
 bne 6,9f
 cmpwi 0,0
 bne 9f
 stwcx. 12,0,31
 bne- 31b
 lwsync
 lis 12,0x1b8
 mulli 29,5,84
 lwz 12,-0x1afc(12)
 lwz 10,16(12)
 lwz 0,4(12)                     # used bytes
 addi 29,29,52
 lwz 28,8(12)
 subf 10,0,10
 add 10,10,28
 addi 10,10,-25600
 cmpw 29,10
 lwz 10,0(12)
 bgt 8f
 add 28,0,29
 add 10,10,0                     # the command
 stw 28,4(12)
 li 0,23
 stw 10,12(12)
 stb 0,4(10)
 stb 11,5(10)
 bne 5,7f
4: li 0,0
 stw 29,0(10)
 stw 0,0(31)
 cmpwi 3,0
 bge 1,41f
 lwz 4,4(4)
41: bne 42f
 lis 3,0x198
 lwz 3,0x7068(3)
42: cmpwi 9,0
 stw 3,8(10)
 stw 4,12(10)
 bne 10f
43: sth 5,16(10)
 mulli 11,5,48
 sth 9,18(10)
 slwi 12,5,5
 lis 9,0x42c7
 addi 3,10,20
 mtctr 5
 ori 9,9,0xcccd
 add 4,3,11
 add 10,10,29
 add 5,4,12
 stw 30,-16(10)
 li 28,16
 stw 9,-12(10)
 li 29,32
 stw 0,-8(10)
 li 30,48
 stw 0,-4(10)
 addi 10,10,-32
 li 31,64
 stvlx 10,0,10
 stvrx 10,10,28
44: lvlx 4,0,6
 lvrx 5,6,28
 lvlx 6,6,28
 lvrx 7,6,29
 lvlx 8,6,29
 lvrx 9,6,30
 lwz 0,0(8)
 vor 4,4,5
 vor 6,6,7
 vor 8,8,9
 addi 6,6,48
 addi 8,8,4
 stvlx 4,0,3
 stvrx 4,3,28
 stvlx 6,3,28
 stvrx 6,3,29
 stvlx 8,3,29
 stvrx 8,3,30
 stvlx 2,0,4
 stvrx 2,4,28
 stvlx 3,4,28
 stvrx 3,4,29
 stw 0,0(5)
 addi 3,3,48
 addi 4,4,32
 addi 5,5,4
 bdz 45f
 lvlx 2,7,29
 lvrx 3,7,30
 lvlx 4,7,30
 lvrx 5,7,31
 addi 7,7,32
 vor 2,2,3
 vor 3,4,5
 b 44b
45: ld 28,-32(1)
 ld 29,-24(1)
 ld 30,-16(1)
 ld 31,-8(1)
 blr

5: addi 12,12,0x542c             # drawn into a 3D window
 blt 5,9f                        # more windows closed than opened (the old code opens at most 3, but closes always): 10 would become an address above 32 bits
 slwi 10,10,2
 add 10,10,12
 cmpwi 9,0
 lwz 11,-4(10)
 blt 9f
 cmplwi 11,22
 mulli 10,11,14
 bge 9f
 add 10,10,12
 lbz 0,0x1d(10)                  # 1cc543c + 14 * window + 13: has its place in the big texture
 ori 11,11,128
 cmpwi 0,0
 bne 1b
 b 9f

6: lwz 12,8(4)                   # image out of the table: where it lies in the big one (u0, v0, u1, v1)
 cmpwi 5,1
 cmpwi 6,12,0
 bne 9f
 beq 6,9f
 lwz 10,0(12)
 vspltisw 8,-1
 lwz 31,8(12)
 lvlx 4,0,12
 or 0,10,31
 lvrx 5,12,28
 cmplw 7,10,31
 rlwinm 0,0,9,23,31
 vxor 9,9,9
 cmpwi 0,255
 vor 4,4,5
 bge 9f
 bgt 7,61f
 vsldoi 6,9,8,4                  # 0 0 0 -1
 vspltw 2,4,1
 vspltw 3,4,3
 vsldoi 7,6,9,8                  # 0 -1 0 0
 li 30,0
 vsel 2,4,2,6                    # u0 v0 u1 v0
 vsel 3,4,3,7                    # u0 v1 u1 v1
 b 3b
61: vsldoi 7,9,8,4               # turned
 vspltw 2,4,0
 vspltw 3,4,2
 vsldoi 6,7,9,4                  # 0 0 -1 0
 vsldoi 7,7,9,12                 # -1 0 0 0
 lis 30,0x3f80
 vsel 2,4,2,6                    # u0 v0 u0 v1
 vsel 3,4,3,7                    # u1 v0 u1 v1
 b 3b

7: clrlwi 11,11,25               # counters of the 3D window, 43ce60
 lis 12,0x1cc
 mulli 11,11,14
 addi 12,12,0x5444
 add 11,11,12
 lis 12,0xe1
 lhz 28,0(11)
 lbz 12,-0x4189(12)              # e0be60 + 23
 lhz 0,2(11)
 addi 28,28,1
 add 0,0,12
 sth 28,0(11)
 sth 0,2(11)
 b 4b
8: li 0,0
 stw 0,0(31)
9: ld 28,-32(1)
 ld 29,-24(1)
 ld 30,-16(1)
 ld 31,-8(1)
 stdu 1,-304(1)
 b a411aa0
10: sradi 12,9,63                # flag: its size up to 255 and a bit for negative ones
 xor 11,9,12
 subf 11,12,11
 subfic 28,11,255
 sradi 12,28,63
 and 28,28,12
 add 11,11,28
 slwi 11,11,8
 rlwimi 11,9,8,24,24
 mr 9,11
 b 43b
