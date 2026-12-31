/* Texture streaming, second round (tx_use = 437560): every texture of the pictures drawn last (U 1c9a200, 132 words) gets the mark 10 in its record set or cleared; X 1c99f80 = for which
 * ones it was cleared.  The original waits for two lines out of memory per texture, one after the other: the record of the image (80 bytes at 132b9c0) and the texture it points to (+76).
 * Here 32 textures at a time: first all records are asked for, then all textures, then the work is done, in the old order.  X is made on the stack: first every texture that was seen,
 * then the few without a usable record are taken out again. */
 .text
 .align 7
.Ltab:                                 # for the bit number k from the left: the bit, k records
 .long 0x80000000,0
 .long 0x40000000,80
 .long 0x20000000,160
 .long 0x10000000,240
 .long 0x08000000,320
 .long 0x04000000,400
 .long 0x02000000,480
 .long 0x01000000,560
 .long 0x00800000,640
 .long 0x00400000,720
 .long 0x00200000,800
 .long 0x00100000,880
 .long 0x00080000,960
 .long 0x00040000,1040
 .long 0x00020000,1120
 .long 0x00010000,1200
 .long 0x00008000,1280
 .long 0x00004000,1360
 .long 0x00002000,1440
 .long 0x00001000,1520
 .long 0x00000800,1600
 .long 0x00000400,1680
 .long 0x00000200,1760
 .long 0x00000100,1840
 .long 0x00000080,1920
 .long 0x00000040,2000
 .long 0x00000020,2080
 .long 0x00000010,2160
 .long 0x00000008,2240
 .long 0x00000004,2320
 .long 0x00000002,2400
 .long 0x00000001,2480
 .globl tx_use
tx_use:
 mflr 0
 stdu 1,-1120(1)
 std 0,1136(1)
 std 31,1112(1)
 std 30,1104(1)
 std 29,1096(1)
 std 28,1088(1)
 std 27,1080(1)
 std 26,1072(1)
 std 25,1064(1)
 std 24,1056(1)
 lis 31,0x1ca9b48@ha
 addi 3,1,112
 li 4,68
 li 5,0
 lwz 31,0x1ca9b48@l(31)                # number of the picture
 bl a5ad828                            # lock
 lis 30,0x1c9a200@ha
 lis 29,0x1ca9500@ha
 lis 28,.Ltab@ha
 addi 30,30,0x1c9a200@l                # U: textures to look at
 addi 29,29,0x1ca9500@l                # W: seen now
 addi 28,28,.Ltab@l
 lis 27,0x132ba0c+31*80-32*80@ha
 addi 26,1,128                         # list: address of the pointer in the record; 128 bytes behind it the pointer, 256 bytes behind it not 0 = not seen now
 addi 27,27,0x132ba0c+31*80-32*80@l    # record of the highest bit
 addi 25,28,4
 li 10,-4                              # place of the word
 addi 24,1,512                         # X
 li 12,0                               # length of the list
.Lword:
 addi 10,10,4
 addi 27,27,32*80
 cmpwi 10,528
 beq .Llist
 lwzx 3,30,10
 lwzx 4,29,10
 and 5,3,4
 andc 4,3,4
 stwx 5,24,10
.Lbits:
 cmpwi 3,0
 beq .Lword
 cntlzw 5,3
 rlwinm 5,5,3,0,28
 lwzx 6,28,5
 lwzx 7,25,5
 add 8,26,12
 andc 3,3,6
 subf 7,7,27
 and 6,6,4
 dcbt 0,7
 addi 12,12,4
 stw 7,0(8)
 cmpwi 12,128
 stw 6,256(8)
 bne .Lbits
.Llist:
 rlwinm 12,12,30,2,31
 mr 8,26
 cmpwi 12,0
 mtctr 12
 beq .Lempty
1: lwz 7,0(8)
 lwz 7,0(7)
 dcbt 0,7
 stw 7,128(8)
 addi 8,8,4
 bdnz 1b
 mtctr 12
 mr 8,26
2: lwz 7,128(8)
 lwz 5,256(8)
 cmpwi 7,0
 beq 3f
 lwz 6,0(7)
 rlwinm 9,6,0,29,31
 cmpwi 9,3
 bne 3f
 cmpwi 5,0
 rlwinm 9,6,0,28,26
 bne 4f
 stw 9,0(7)                            # seen: mark away
 addi 8,8,4
 bdnz 2b
.Lempty:
 cmpwi 10,528
 li 12,0
 bne .Lbits
 lis 3,0x1c99f80@ha
 li 12,33
 addi 3,3,0x1c99f80@l
 mtctr 12
5: lvx 0,0,24
 addi 24,24,16
 stvx 0,0,3
 addi 3,3,16
 bdnz 5b
 addi 3,1,112
 bl a5ad8cc
 ld 0,1136(1)
 ld 31,1112(1)
 ld 30,1104(1)
 ld 29,1096(1)
 ld 28,1088(1)
 ld 27,1080(1)
 ld 26,1072(1)
 ld 25,1064(1)
 ld 24,1056(1)
 mtlr 0
 addi 1,1,1120
 blr
3: li 9,0                              # no record or not usable
4: lwz 0,0(8)
 lis 11,0x132ba0c@ha
 addi 11,11,0x132ba0c@l
 subf 0,11,0
 li 11,80
 divwu 11,0,11                         # number of the texture
 cmpwi 5,0
 rlwinm 0,11,29,3,29
 bne 6f
 not 11,11                             # seen, but not usable: not in X
 rlwinm 11,11,3,24,28
 lwzx 9,24,0
 lwzx 11,28,11
 andc 9,9,11
 stwx 9,24,0
 b 7f
6: cmpwi 9,0
 beq 7f
 lis 9,0x1ca5300@ha                    # not seen now: mark when that is more than 15 pictures ago
 rlwinm 11,11,2,0,29
 addi 9,9,0x1ca5300@l
 lwzx 11,9,11
 subf 11,11,31
 cmplwi 11,15
 ble 7f
 ori 6,6,16
 stw 6,0(7)
7: addi 8,8,4
 bdnz 2b
 b .Lempty
