# In which room of the sound map is a point? The original writes the result of every plane from the vector unit to memory and
# reads it back with the floating point unit, which stops the processor for some 50 cycles each time. Here the vector unit
# compares by itself. Same calculation in the same order, same result.
# 5f4288: r3 = x,y  r4 = z,-  r5 number of maps, r6 their addresses -> r3 = entry of the room with the highest rank (76 bytes each) or 0
# map: +0 nodes (32 bytes: plane, 2 x next, 2 x number of parts or -1), +4 has nodes, +8 planes, +16 parts (12 bytes: room, first plane, number), +20 number of parts, +24 rooms
 .text
 .align 4
 .globl snd_room
snd_room: stdu 1,-80(1)
 cmpwi 5,0
 std 3,32(1)
 li 7,16
 std 4,40(1)
 li 8,32
 std 31,64(1)
 lis 9,0x5f
 li 3,0                        # best room
 mr 31,5
 li 4,-1                       # its rank
 ble 9f
 ori 9,9,0x4260                # 1.0 / arrangement / -0.01
 lvx 11,0,9
 vspltisw 3,0
 lvx 12,7,9
 lvx 10,8,9
 vspltw 11,11,0
 vspltw 10,10,0                # -0.01
 lvx 5,8,1                     # x y z -
 vsldoi 6,5,5,8                # z - x y
 vsldoi 7,5,5,4                # y z - x
 vmrghw 8,6,11                 # z 1 - 1
 vmrghw 9,11,5                 # 1 x 1 y
 vperm 2,5,8,12                # x y z 1
 vperm 4,7,9,12                # y z 1 x
1: lwz 5,0(6)
 addi 6,6,4
 lwz 0,4(5)
 lwz 12,20(5)                  # number of parts
 li 10,0                       # first part
 lwz 7,8(5)                    # planes
 lwz 8,16(5)                   # parts
 cmpwi 0,0
 lwz 9,0(5)                    # nodes
 bne 5f
2: cmpwi 12,0
 mulli 10,10,12
 ble 8f
 add 8,8,10
 mtctr 12
3: lwz 11,4(8)                 # first plane of the part
 lwz 10,8(8)                   # their number
 li 0,128
 cmpwi 10,0
 slwi 11,11,4
 dcbt 8,0
 addi 0,11,256
 ble 6f
 dcbt 7,0
4: lvx 0,7,11
 addic. 10,10,-1
 addi 11,11,16
 vsldoi 1,0,0,4
 vmaddfp 0,2,0,3
 vmaddfp 0,4,1,0
 vsldoi 1,0,0,8
 vaddfp 0,1,0
 vspltw 0,0,0
 vcmpgtfp. 0,10,0              # more than 0.01 behind the plane: not in this part
 blt 6,7f
 bgt 4b
6: lwz 11,0(8)                 # inside: its room
 lwz 10,24(5)
 mulli 11,11,76
 add 10,10,11
 clrldi 10,10,32
 lwz 11,4(10)
 cmpw 11,4
 ble 7f
 mr 4,11
 mr 3,10
7: addi 8,8,12
 bdnz 3b
8: addic. 31,31,-1
 bgt 1b
9: ld 31,64(1)
 addi 1,1,80
 blr
5: slwi 10,10,5                # one node further
 add 11,9,10
 lvx 0,9,10
 vsldoi 1,0,0,4
 vmaddfp 0,2,0,3
 vmaddfp 0,4,1,0
 vsldoi 1,0,0,8
 lwz 10,16(11)
 vaddfp 0,1,0
 lwz 12,24(11)
 vspltw 0,0,0
 vcmpgtfp. 0,3,0
 bnl 6,1f
 lwz 10,20(11)
 lwz 12,28(11)
1: cmpwi 12,-1
 beq 5b
 b 2b
