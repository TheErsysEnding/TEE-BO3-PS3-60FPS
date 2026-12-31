# Portal walk 3f03f4: temporary buffer of 128 KB without clearing it first (build/wf1/prefetch, part 5 of the task).
# The walk makes 256 blocks of 512 bytes out of it, writes the link word of every block (3f049c) and reads only what it has written.
# Place: 3f046c  bl 0x627010  ->  bl nopool        r3 = {pointer, size} on the stack, r4 = size, r5 = file name, r6 = line
# Same as 627010 + 62dbc4, only the call of the clear routine at 62dc04 is missing.
        .globl nopool
nopool: stdu 1,-128(1)
        mflr 0
        std 0,144(1)
        std 30,112(1)
        std 31,120(1)
        mr 30,4
        mr 31,3
        mr 7,6                  # line
        mr 6,5                  # file name
        li 5,8                  # alignment
        clrldi 4,30,32          # size
        lis 8,0xe4
        lwz 3,-24708(8)         # [e39f7c] = the allocator
        bl a62d300
        stw 3,0(31)
        stw 30,4(31)
        ld 0,144(1)
        mtlr 0
        ld 30,112(1)
        ld 31,120(1)
        addi 1,1,128
        blr
