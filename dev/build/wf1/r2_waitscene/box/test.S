/* test.S: calls a box test for many cases: r3 cases (80 bytes: low, high, way, other low, other high), r4 number, r5 function, r6 answers (time, answer), r7 shift of the pointers */
    .text
    .globl tst
tst:
    mflr   %r0
    std    %r0,16(%r1)
    stdu   %r1,-192(%r1)
    std    %r26,112(%r1)
    std    %r27,120(%r1)
    std    %r28,128(%r1)
    std    %r29,136(%r1)
    std    %r30,144(%r1)
    std    %r31,152(%r1)
    mr     %r31,%r3
    mr     %r30,%r4
    mr     %r29,%r5
    mr     %r28,%r6
    mr     %r27,%r7
    lis    %r26,0x7f12
1:  addi   %r5,%r31,32
    add    %r5,%r5,%r27
    lvlx   %v2,0,%r5
    li     %r9,16
    lvrx   %v3,%r9,%r5
    vor    %v2,%v2,%v3
    add    %r3,%r31,%r27
    addi   %r4,%r3,16
    addi   %r6,%r3,48
    addi   %r7,%r3,64
    mr     %r8,%r28
    stw    %r26,0(%r28)
    mtctr  %r29
    bctrl
    stw    %r3,4(%r28)
    addi   %r31,%r31,80
    addi   %r28,%r28,8
    addi   %r30,%r30,-1
    cmpwi  %r30,0
    bgt    1b
    ld     %r26,112(%r1)
    ld     %r27,120(%r1)
    ld     %r28,128(%r1)
    ld     %r29,136(%r1)
    ld     %r30,144(%r1)
    ld     %r31,152(%r1)
    addi   %r1,%r1,192
    ld     %r0,16(%r1)
    mtlr   %r0
    blr
