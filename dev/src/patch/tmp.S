# The scene walks through the openings (portals) of the level and takes 128 KB of temporary memory for their corner points. The game clears all
# of it in every picture, although every block is filled before it is read (3ec33c: count = 0, then point after point). That costs the time of the
# clearing and pushes a quarter of the shared second level cache out. Now the memory is taken without clearing it.
# 3f046c bl 627010: r3 = {address, size}, r4 = size, r5 = name, r6 = line; 62d300 = take temporary memory (heap, size, alignment, name, line)
 .text
 .align 4
 .globl tmp_take
tmp_take: mflr 0
 stdu 1,-144(1)
 std 0,160(1)
 std 31,128(1)
 std 30,120(1)
 mr 31,3
 mr 30,4
 lis 8,228
 lwz 3,-24708(8)
 mr 7,6
 mr 6,5
 li 5,8
 clrldi 4,4,32
 bl a62d300
 stw 3,0(31)
 stw 30,4(31)
 ld 0,160(1)
 ld 31,128(1)
 ld 30,120(1)
 addi 1,1,144
 mtlr 0
 blr
