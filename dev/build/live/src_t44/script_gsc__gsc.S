# gsc.S: the variables of the script machine (GSC). The same results in memory as the old functions, but every word is
# loaded once and written once, the table pointers stay in registers and the usual cases need no calls.
#
# Entry of a variable (28 bytes): +0 value or first child : last child, +4 flags, +8, +12 next free one / size / self object,
#   +16 name, +20 next child : previous child, +24 parent : next one in the hash chain (halves with 16 bits each)
# Flags: 0-2 kind of the name, 7 is just being cleared, 8-12 type, 13-25 count of references, then the 17th bits of
#   26 next child, 27 previous child, 28 first child, 29 last child, 30 parent, 31 next one in the chain
# Types: 0 nothing, 1 object, 2 3 string, 4 vector, 6 float, 7 int, 15 stack of a thread, 17-20 26 threads, 21 instance of a class,
#   22 25 arrays, 23 24 entities, 27 free
# Kinds of names: 1 int, 2 field name, 3 string (counted), 4 object (counted), 5 hash

        .set    TV,0x3980               # 1103980 + 256 * instance: table of the variables
        .set    TH,0x3900               # 1103900 + 256 * instance: table with the starts of the hash chains
        .text

        .macro  base d                  # r3 = instance
        slwi    \d,3,8
        addis   \d,\d,0x110
        .endm
        .macro  entry d,i,s             # d = entry of variable i, r6 = table
        slwi    \s,\i,2
        slwi    \d,\i,5
        subf    \d,\s,\d
        add     \d,\d,6
        .endm
        .macro  objdec id,e,f,s,slow    # one reference less to an object; the last one and the special cases (24, 21 with one left) go to "slow" before anything is changed
        entry   \e,\id,\s
        lwz     \f,4(\e)
        rlwinm  \s,\f,26,19,31
        cmplwi  \s,2
        bgt+    771f
        blt-    \slow
        rlwinm  \s,\f,13,27,31
        cmpwi   \s,24
        beq-    \slow
        cmpwi   \s,21
        beq-    \slow
771:    addi    \f,\f,-64
        stw     \f,4(\e)
        .endm
        .macro  vecdec p,s,slow         # one reference less to a vector
        lbz     \s,-1(\p)
        cmpwi   \s,0
        bne     772f
        lhz     \s,-4(\p)
        cmpwi   \s,0
        beq-    \slow
        addic   \s,\s,-1
        sth     \s,-4(\p)
772:
        .endm

# Takes a variable out of its hash chain, its parent and its row of children.
# in: r4 variable, r5 hash table, r6 table, r9 flags, r10 name, r11 word 20, r12 word 24; out: r12 = new word 24, r9 bit 31 right; uses r0 r3 r5 r7 r10 cr0 cr1 cr6
        .macro  unlink
        srwi    7,12,16
        rlwimi  7,9,15,15,15            # parent
        cmpwi   7,0
        mulli   0,7,101
        beq-    709f
        add     0,0,10
        rlwinm  0,0,2,14,29
        lwzx    3,5,0                   # first one of the chain
        clrlwi  10,12,16
        rlwimi  10,9,16,15,15           # the one behind this variable
        cmpw    cr1,3,4
        bne-    cr1,701f
        stwx    10,5,0
700:    li      12,0
        rlwinm  9,9,0,0,30
702:    entry   10,7,0                  # parent (cr1 eq: was in the chain)
        lwz     7,4(10)
        lwz     0,0(10)
        rlwinm  5,7,13,27,31
        addi    3,5,-17
        cmplwi  3,9
        cmplwi  cr6,5,20
        bgt-    705f
        bgt     cr6,703f
704:    srwi    3,0,16
        rlwimi  3,7,13,15,15
        cmpw    3,4                     # first child?
        bne     711f
        rlwimi  0,11,0,0,15
        rlwimi  7,9,30,28,28
711:    clrlwi  3,0,16
        rlwimi  3,7,14,15,15
        cmpw    3,4                     # last child?
        bne     712f
        rlwimi  0,11,0,16,31
        rlwimi  7,9,30,29,29
712:    stw     0,0(10)
        stw     7,4(10)
705:    clrlwi  3,11,16
        rlwimi  3,9,12,15,15            # previous child
        srwi    5,11,16
        cmpwi   3,0
        beq     713f
        entry   3,3,0
        lwz     0,4(3)
        sth     5,20(3)
        rlwimi  0,9,0,26,26
        stw     0,4(3)
713:    rlwimi  5,9,11,15,15            # next child
        cmpwi   5,0
        beq     710f
        entry   5,5,0
        lwz     0,4(5)
        sth     11,22(5)
        rlwimi  0,9,0,27,27
        stw     0,4(5)
        b       710f
701:    cmpwi   3,0                     # not the first one of the chain
        beq-    708f
        entry   5,3,0
        lwz     0,4(5)
        lhz     3,26(5)
        rlwimi  3,0,16,15,15
        cmpw    cr1,3,4
        bne-    cr1,701b
        rlwimi  0,10,16,31,31
        sth     10,26(5)
        stw     0,4(5)
        b       700b
708:    clrlwi  12,12,16                # is in no chain
        b       702b
709:    clrlwi  12,12,16                # no parent
        b       710f
703:    cmpwi   5,25                    # arrays count their children
        beq     714f
        cmpwi   5,22
        bne     704b
714:    bne-    cr1,704b
        lwz     3,12(10)
        addi    3,3,-1
        stw     3,12(10)
        b       704b
710:
        .endm

# 1afb8c: r3 instance, r4 parent, r5 name -> variable or 0
        .globl  gs_find
gs_find:
        slwi    9,3,8
        mulli   7,4,101
        addis   9,9,0x110
        lwz     8,TH(9)
        add     7,7,5
        lwz     6,TV(9)
        rlwinm  7,7,2,14,29
        lwzx    3,8,7
        cmpwi   3,0
        beqlr
1:      entry   7,3,8
        lwz     9,24(7)
        lwz     8,4(7)
        lwz     10,16(7)
        srwi    11,9,16
        rlwimi  11,8,15,15,15
        cmpw    11,4
        cmpw    cr1,10,5
        bne     2f
        beqlr+  cr1
2:      clrlwi  3,9,16
        rlwimi  3,8,16,15,15
        cmpwi   3,0
        bne     1b
        blr

# 1b08a4: r3 instance, r4 variable -> count of the references that are left; frees the variable with the last one
        .globl  gs_rel
gs_rel: cmpwi   4,0
        slwi    5,3,8
        slwi    7,4,2
        slwi    8,4,5
        beq-    9f
        addis   5,5,0x110
        subf    8,7,8
        lwz     6,TV(5)
        add     8,8,6
        lwz     9,4(8)
        rlwinm  10,9,26,19,31
        addi    11,9,-64
        cmplwi  10,2
        ble     1f
        stw     11,4(8)
        addi    3,10,-1
        blr
9:      li      3,0
        blr
1:      blt     2f
        rlwinm  7,9,13,27,31            # one is left
        cmpwi   7,24
        beq-    gs_old_rel              # entity without fields
        cmpwi   7,21
        beq-    gs_old_rel              # instance of a class: destructor
        stw     11,4(8)
        li      3,1
        blr
2:      cmpwi   10,1
        bne-    gs_old_rel
# the last reference: free it
        rlwinm  0,9,3,29,31
        rlwinm  7,9,13,26,31            # type, +32 when it is just being cleared
        addic   0,0,-3
        cmplwi  0,1
        cmplwi  cr1,7,16
        ble-    rl_gen                  # the name holds a reference
        bgt     cr1,rl_obj
        addi    0,7,-1
        cmplwi  0,3
        ble     rl_val
rl_go:  lwz     12,24(8)
        lwz     10,16(8)
        lwz     11,20(8)
        lwz     5,TH(5)
        unlink
        lwz     3,12(6)
        rlwinm  0,9,0,28,29
        rlwimi  0,9,0,31,31
        stw     4,12(6)
        rlwimi  0,9,0,0,6
        stw     3,12(8)
        oris    0,0,0xd8                # type 27, count 0
        li      3,0
        stw     0,4(8)
        stw     3,20(8)
        stw     12,24(8)
        blr
rl_val: cmpwi   7,1                     # the value holds a reference
        lwz     12,0(8)
        bne     1f
rl_od:  objdec  12,11,10,0,rl_gen
        b       rl_go
1:      cmpwi   7,4
        bne     2f
        vecdec  12,0,rl_gen
        b       rl_go
2:      rlwinm  10,12,20,12,27          # string: id * 20
        lis     11,0x10e
        rlwinm  0,12,18,14,29
        lwz     11,0x17a4(11)
        add     10,10,0
        add     10,10,11
3:      lwarx   0,0,10
        clrlwi  12,0,16
        cmplwi  12,1
        ble-    rl_gen                  # the last one: with the lock
        addic   0,0,-1
        stwcx.  0,0,10
        bne-    3b
        b       rl_go
rl_obj: cmplwi  7,26
        lwz     10,0(8)
        bgt-    rl_gen
        srwi    10,10,16
        rlwimi  10,9,13,15,15
        cmpwi   10,0
        bne     rl_gen                  # has children
        cmplwi  7,20
        lwz     12,12(8)                # object "self" of the thread
        ble     rl_od
        cmpwi   7,26
        beq     rl_od
        b       rl_go

rl_gen: mflr    0                       # step by step like the old function
        stdu    1,-160(1)
        std     0,176(1)
        std     31,152(1)
        std     30,144(1)
        std     29,136(1)
        slwi    5,3,8
        addis   5,5,0x110
        mr      29,3
        lwz     6,TV(5)
        mr      30,4
        entry   31,4,0
        lwz     9,4(31)
        rlwinm  7,9,13,27,31
        addi    9,9,-64
        stw     9,4(31)
        cmplwi  7,16
        ble     1f
        cmplwi  7,20
        ble     2f
        cmpwi   7,26
        bne     1f
2:      lwz     4,12(31)
        bl      gs_rel
        li      0,0
        stw     0,12(31)
        mr      3,29
        mr      4,30
1:      bl      gs_unl
        mr      3,29
        mr      4,30
        bl      gs_clr
        lwz     9,4(31)
        lwz     4,16(31)
        rlwinm  0,9,3,29,31
        cmpwi   0,4
        beq     3f
        cmpwi   0,3
        bne     4f
        clrlwi  3,4,16
        bl      gs_str
        b       4f
3:      mr      3,29
        bl      gs_rel
4:      slwi    5,29,8
        addis   5,5,0x110
        lwz     9,4(31)
        lwz     6,TV(5)
        rlwinm  9,9,0,13,7
        oris    9,9,0xd8
        lwz     0,12(6)
        stw     9,4(31)
        stw     0,12(31)
        stw     30,12(6)
        li      3,0
        ld      0,176(1)
        ld      31,152(1)
        ld      30,144(1)
        ld      29,136(1)
        mtlr    0
        addi    1,1,160
        blr

# one reference less to the string r3 (0..ffff)
gs_str: lis     11,0x10e
        slwi    10,3,4
        lwz     11,0x17a4(11)
        slwi    0,3,2
        add     10,10,0
        add     10,10,11
1:      lwarx   0,0,10
        clrlwi  12,0,16
        cmplwi  12,1
        ble-    2f
        addic   0,0,-1
        stwcx.  0,0,10
        bne-    1b
        blr
2:      mflr    0                       # the last one: with the lock, like the old code
        stdu    1,-160(1)
        std     0,176(1)
        std     31,152(1)
        std     30,144(1)
        mr      31,3
        mr      30,10
        addi    3,1,112
        li      4,45
        li      5,0
        bl      a5ad828
3:      lwarx   4,0,30
        addi    4,4,-1
        stwcx.  4,0,30
        bne-    3b
        clrlwi  4,4,16
        cmpwi   4,0
        bne-    4f
        mr      3,31
        mr      4,30
        bl      a1ad3d0
4:      addi    3,1,112
        bl      a5ad8cc
        ld      0,176(1)
        ld      31,152(1)
        ld      30,144(1)
        mtlr    0
        addi    1,1,160
        blr

# 1af7c0: r3 instance, r4 variable: takes it away from its parent
        .globl  gs_unl
gs_unl: slwi    5,3,8
        addis   5,5,0x110
        lwz     6,TV(5)
        entry   8,4,0
        lwz     9,4(8)
        lwz     12,24(8)
        lwz     10,16(8)
        lwz     11,20(8)
        lwz     5,TH(5)
        unlink
        rlwinm  9,9,0,28,25
        li      0,0
        rlwinm  9,9,0,31,29
        stw     0,20(8)
        stw     9,4(8)
        stw     12,24(8)
        blr

# 1af9e8: r3 instance, r4 variable: removes all children, then the value
        .globl  gs_clr
gs_clr: slwi    5,3,8
        addis   5,5,0x110
        lwz     6,TV(5)
        entry   8,4,0
        lwz     9,4(8)
        rlwinm  7,9,13,26,31
        cmplwi  7,16
        ble     gs_vr1                  # simple value
        cmplwi  7,31
        bgtlr-                          # is just being cleared
        cmplwi  7,26
        lwz     10,0(8)
        bgt-    gs_old_clr
        srwi    0,10,16
        rlwimi  0,9,13,15,15            # first child
        cmpwi   0,0
        bne     cl_all
cl_none:
        rlwinm  9,9,0,13,7
        stw     9,4(8)
        blr

cl_all: mflr    12
        stdu    1,-176(1)
        std     12,192(1)
        std     31,168(1)
        std     30,160(1)
        std     29,152(1)
        std     28,144(1)
        std     27,136(1)
        std     26,128(1)
        mr      31,8                    # entry of the parent
        mr      30,4
        mr      29,3
        mr      8,0
cl_re:  lwz     9,12(6)                 # free list
        lwz     5,TH(5)
        li      10,0                    # children removed here and not yet noted in the parent
        mulli   7,30,101
# r5 hash table, r6 table, r7 parent * 101, r8 child, r9 free list, r10 count
cl_loop:
        entry   11,8,0
        lwz     12,4(11)
        lwz     28,20(11)
        lwz     3,16(11)
        rlwinm  0,12,26,19,31
        rlwinm  4,12,3,29,31
        cmpwi   0,1
        addi    4,4,-3
        add     3,3,7
        cmplwi  cr1,4,1
        bne-    cl_gen
        rlwinm  3,3,2,14,29
        ble-    cr1,cl_gen
        lwzx    0,5,3
        rlwinm  4,12,13,26,31
        cmpw    0,8
        cmplwi  cr1,4,16
        bne-    cl_gen
        bgt     cr1,cl_gen
        addi    0,4,-1
        cmplwi  0,3
        ble     cl_val
cl_go:  lwz     4,24(11)
        rlwinm  0,12,0,28,29
        clrlwi  4,4,16
        rlwimi  0,12,0,0,6
        rlwimi  4,12,16,15,15
        oris    0,0,0xd8
        stwx    4,5,3
        stw     0,4(11)
        li      0,0
        stw     9,12(11)
        srwi    3,28,16
        stw     0,20(11)
        rlwimi  3,12,11,15,15           # next child
        stw     0,24(11)
        mr      9,8
        cmpwi   3,0
        addi    10,10,1
        mr      8,3
        bne     cl_loop
cl_end: stw     9,12(6)                 # all children are gone
        lwz     12,4(31)
        li      0,0
        rlwinm  7,12,13,27,31
        rlwinm  12,12,0,30,27
        stw     0,0(31)
        cmpwi   7,25
        rlwinm  12,12,0,13,6            # type 0, no longer being cleared
        beq     1f
        cmpwi   7,22
        beq     1f
2:      stw     12,4(31)
cl_out: ld      0,192(1)
        ld      31,168(1)
        ld      30,160(1)
        mtlr    0
        ld      29,152(1)
        ld      28,144(1)
        ld      27,136(1)
        ld      26,128(1)
        addi    1,1,176
        blr
1:      lwz     3,12(31)
        subf    3,10,3
        stw     3,12(31)
        b       2b

cl_val: cmpwi   4,1                     # the value of the child holds a reference
        lwz     4,0(11)
        bne     1f
        objdec  4,27,26,0,cl_gen
        b       cl_go
1:      rlwinm  0,12,13,27,31
        cmpwi   0,4
        bne     2f
        vecdec  4,0,cl_gen
        b       cl_go
2:      rlwinm  27,4,20,12,27           # string: id * 20
        lis     26,0x10e
        rlwinm  0,4,18,14,29
        lwz     26,0x17a4(26)
        add     27,27,0
        add     27,27,26
3:      lwarx   0,0,27
        clrlwi  4,0,16
        cmplwi  4,1
        ble-    cl_gen
        addic   0,0,-1
        stwcx.  0,0,27
        bne-    3b
        b       cl_go

cl_gen: stw     9,12(6)                 # this child needs calls: bring the memory to the state the old function has here
        lwz     9,4(31)
        cmpwi   10,0
        oris    9,9,0x100               # is being cleared
        beq     2f
        rlwinm  7,9,13,27,31
        cmpwi   7,25
        beq     1f
        cmpwi   7,22
        bne     3f
1:      lwz     3,12(31)
        subf    3,10,3
        stw     3,12(31)
3:      rlwimi  9,8,19,28,28            # it is the first child now
        rlwinm  12,12,0,28,26
        sth     8,0(31)
        li      0,0
        stw     12,4(11)
        sth     0,22(11)
2:      stw     9,4(31)
        srwi    26,28,16
        rlwimi  26,12,11,15,15          # next child
cl_one: mr      28,8
        mr      3,29
        mr      4,8
        bl      gs_rel
        cmpwi   3,0
        beq     4f
        mr      3,29
        mr      4,28
        bl      gs_unl
4:      cmpwi   26,0
        slwi    5,29,8
        addis   5,5,0x110
        lwz     6,TV(5)
        beq     5f
        mr      8,26                    # go on; quick only when it is the first child of this parent
        entry   11,8,0
        lwz     9,4(31)
        lwz     0,0(31)
        lwz     12,4(11)
        lwz     3,24(11)
        srwi    0,0,16
        rlwinm  7,9,13,26,31            # "is being cleared" and type of the parent
        rlwimi  0,9,13,15,15
        srwi    3,3,16
        addi    7,7,-49
        cmpw    0,8
        rlwimi  3,12,15,15,15
        cmplwi  cr6,7,9
        cmpw    cr1,3,30
        bne-    6f
        bgt-    cr6,6f                  # the child held the last reference to the parent: it is a free variable now, nothing may be written there
        beq+    cr1,cl_re
6:      lwz     26,20(11)
        srwi    26,26,16
        rlwimi  26,12,11,15,15
        b       cl_one
5:      lwz     9,4(31)                 # the last child went the slow way: parent is up to date
        rlwinm  0,9,13,27,31
        rlwinm  9,9,0,8,6
        cmpwi   0,27
        stw     9,4(31)
        mr      3,29
        mr      4,30
        beq-    7f
        bl      gs_vr
7:      b       cl_out

# 1af48c: r3 instance, r4 variable: gives back the value, type 0
        .globl  gs_vr
gs_vr:  slwi    5,3,8
        addis   5,5,0x110
        lwz     6,TV(5)
        entry   8,4,0
        lwz     9,4(8)
gs_vr1: rlwinm  7,9,13,27,31
        addi    0,7,-1
        cmplwi  0,3
        ble     2f
1:      rlwinm  9,9,0,13,7
        stw     9,4(8)
        blr
2:      cmpwi   7,1
        lwz     12,0(8)
        bne     3f
        objdec  12,11,10,0,vr_obj
        b       1b
3:      cmpwi   7,4
        bne     vr_str
        vecdec  12,0,vr_vec
        b       1b
vr_str: rlwinm  10,12,20,12,27
        lis     11,0x10e
        rlwinm  0,12,18,14,29
        lwz     11,0x17a4(11)
        add     10,10,0
        add     10,10,11
4:      lwarx   0,0,10
        clrlwi  7,0,16
        cmplwi  7,1
        ble-    vr_slo
        addic   0,0,-1
        stwcx.  0,0,10
        bne-    4b
        b       1b
vr_slo: mflr    0
        stdu    1,-144(1)
        srwi    3,12,16
        std     0,160(1)
        std     31,136(1)
        mr      31,8
        bl      gs_str
        b       5f
vr_obj: mflr    0
        stdu    1,-144(1)
        mr      4,12
        std     0,160(1)
        std     31,136(1)
        mr      31,8
        bl      gs_rel
        b       5f
vr_vec: mflr    0
        stdu    1,-144(1)
        addi    3,12,-4
        std     0,160(1)
        std     31,136(1)
        mr      31,8
        bl      a1a00c0
5:      lwz     9,4(31)
        ld      0,160(1)
        rlwinm  9,9,0,13,7
        stw     9,4(31)
        mtlr    0
        ld      31,136(1)
        addi    1,1,144
        blr

# 1af2e4: r3 instance, r4 address of a value (value, type): gives it back, type 0
        .globl  gs_vv
gs_vv:  lwz     7,4(4)
        li      5,0
        addi    0,7,-1
        cmplwi  0,3
        ble     2f
1:      stw     5,4(4)
        blr
2:      cmpwi   7,1
        lwz     12,0(4)
        bne     3f
        slwi    8,3,8
        addis   8,8,0x110
        lwz     6,TV(8)
        objdec  12,11,10,0,vv_obj
        b       1b
3:      cmpwi   7,4
        bne     vv_str
        vecdec  12,0,vv_vec
        b       1b
vv_str: rlwinm  10,12,20,12,27
        lis     11,0x10e
        rlwinm  0,12,18,14,29
        lwz     11,0x17a4(11)
        add     10,10,0
        add     10,10,11
4:      lwarx   0,0,10
        clrlwi  7,0,16
        cmplwi  7,1
        ble-    vv_slo
        addic   0,0,-1
        stwcx.  0,0,10
        bne-    4b
        b       1b
vv_slo: mflr    0
        stdu    1,-144(1)
        srwi    3,12,16
        std     0,160(1)
        std     31,136(1)
        mr      31,4
        bl      gs_str
        b       5f
vv_obj: mflr    0
        stdu    1,-144(1)
        std     0,160(1)
        std     31,136(1)
        mr      31,4
        mr      4,12
        bl      gs_rel
        b       5f
vv_vec: mflr    0
        stdu    1,-144(1)
        addi    3,12,-4
        std     0,160(1)
        std     31,136(1)
        mr      31,4
        bl      a1a00c0
5:      li      0,0
        ld      5,160(1)
        stw     0,4(31)
        mtlr    5
        ld      31,136(1)
        addi    1,1,144
        blr

# 1b1b44: r3 instance, r4 variable (0: field of the entity in 1103b3c), r5 address of the new value
        .globl  gs_set
gs_set: cmpwi   4,0
        slwi    7,3,8
        beq-    gs_old_set
        addis   7,7,0x110
        lwz     6,TV(7)
        entry   8,4,0
        lwz     9,4(8)
        rlwinm  7,9,13,27,31
        addi    0,7,-1
        cmplwi  0,3
        ble     2f
1:      lwz     11,4(5)
        lwz     10,0(5)
        rlwimi  9,11,19,8,12
        stw     10,0(8)
        stw     9,4(8)
        blr
2:      cmpwi   7,1
        lwz     12,0(8)
        bne     3f
        objdec  12,11,10,0,gs_set2
        b       1b
3:      cmpwi   7,4
        bne     gs_set2
        vecdec  12,0,gs_set2
        b       1b
gs_set2:
        mflr    0
        stdu    1,-144(1)
        std     0,160(1)
        std     31,136(1)
        std     30,128(1)
        mr      31,8
        mr      30,5
        bl      gs_vr
        lwz     9,4(31)
        lwz     11,4(30)
        lwz     10,0(30)
        rlwimi  9,11,19,8,12
        ld      0,160(1)
        stw     10,0(31)
        stw     9,4(31)
        mtlr    0
        ld      31,136(1)
        ld      30,128(1)
        addi    1,1,144
        blr

# 1afc90: r3 instance, r4 entry: one more reference to its value
        .globl  gs_inc
gs_inc: lwz     5,4(4)
        lwz     12,0(4)
        rlwinm  5,5,13,27,31
        b       1f
# 1b170c: r3 instance, r4 address of a value: one more reference to it
        .globl  gs_incv
gs_incv:
        lwz     5,4(4)
        lwz     12,0(4)
1:      addi    0,5,-1
        cmplwi  0,3
        bgtlr
        cmpwi   5,1
        bne     2f
        slwi    7,3,8
        addis   7,7,0x110
        lwz     6,TV(7)
        entry   8,12,0
        lwz     9,4(8)
        addi    0,9,64
        rlwimi  9,0,0,13,25
        stw     9,4(8)
        blr
2:      cmpwi   5,4
        bne     3f
        lbz     0,-1(12)
        cmpwi   0,0
        bnelr
        lhz     0,-4(12)
        addic   0,0,1
        sth     0,-4(12)
        blr
3:      rlwinm  10,12,20,12,27
        lis     11,0x10e
        rlwinm  0,12,18,14,29
        lwz     11,0x17a4(11)
        add     10,10,0
        add     10,10,11
4:      lwarx   0,0,10
        addic   0,0,1
        stwcx.  0,0,10
        bne-    4b
        blr

# 1afeb8: r3 where to, r4 instance, r5 variable (0: field of the entity in 1103b3c): value and type with one more reference
        .globl  gs_get
gs_get: cmpwi   5,0
        slwi    7,4,8
        beq-    gs_old_get
        addis   7,7,0x110
        lwz     6,TV(7)
        entry   8,5,0
gs_get1:
        lwz     9,4(8)
        lwz     12,0(8)
        rlwinm  9,9,13,27,31
        addi    0,9,-1
        stw     12,0(3)
        cmplwi  0,3
        stw     9,4(3)
        bgtlr
        cmpwi   9,1
        bne     2f
        entry   8,12,0
        lwz     9,4(8)
        addi    0,9,64
        rlwimi  9,0,0,13,25
        stw     9,4(8)
        blr
2:      cmpwi   9,4
        bne     3f
        lbz     0,-1(12)
        cmpwi   0,0
        bnelr
        lhz     0,-4(12)
        addic   0,0,1
        sth     0,-4(12)
        blr
3:      rlwinm  10,12,20,12,27
        lis     11,0x10e
        rlwinm  0,12,18,14,29
        lwz     11,0x17a4(11)
        add     10,10,0
        add     10,10,11
4:      lwarx   0,0,10
        addic   0,0,1
        stwcx.  0,0,10
        bne-    4b
        blr

# 1b064c: r3 where to, r4 instance, r5 object, r6 name: value of a field
        .globl  gs_fld
gs_fld: slwi    9,4,8
        mulli   7,5,101
        addis   9,9,0x110
        mr      12,6
        lwz     8,TH(9)
        add     7,7,6
        lwz     6,TV(9)
        rlwinm  7,7,2,14,29
        lwzx    7,8,7
        cmpwi   7,0
        beq     3f
1:      entry   8,7,0
        lwz     9,24(8)
        lwz     10,4(8)
        lwz     0,16(8)
        srwi    11,9,16
        rlwimi  11,10,15,15,15
        cmpw    11,5
        cmpw    cr1,0,12
        bne     2f
        beq+    cr1,gs_get1
2:      clrlwi  7,9,16
        rlwimi  7,10,16,15,15
        cmpwi   7,0
        bne     1b
3:      entry   8,5,0                   # there is no such field
        lwz     9,4(8)
        rlwinm  9,9,13,27,31
        li      0,0
        cmpwi   9,24
        beq     4f
        stw     9,0(3)
        stw     0,4(3)
        blr
4:      mr      6,12
        b       a1afd70

# new variable with a name below a parent: r3 instance, r4 parent, r5 name -> variable
        .globl  gs_new1
gs_new1:                                # 1b12c4
        li      7,1
        b       gs_new
        .globl  gs_new4
gs_new4:                                # 1b1f14
        li      7,4
        b       gs_new
        .globl  gs_new5
gs_new5:                                # 1b21cc
        li      7,5
        b       gs_new
        .globl  gs_new3
gs_new3:                                # 1b206c
        li      7,3
        clrlwi  5,5,16
        b       gs_new
        .globl  gs_newn
gs_newn:                                # 1b2554: r5 kind, r6 name
        mr      7,5
        mr      5,6
        b       gs_new
        .globl  gs_new2
gs_new2:                                # 1b1930
        li      7,2
gs_new: slwi    9,3,8
        addis   9,9,0x110
        lwz     6,TV(9)
        lwz     10,12(6)                # first free variable
        entry   12,4,0                  # parent
        entry   11,10,0
        lwz     8,4(12)
        lwz     0,4(11)
        rlwinm  0,0,13,27,31
        cmpwi   0,27
        rlwinm  0,8,13,27,31
        addic   0,0,-17
        cmplwi  cr1,0,9
        bne-    nw_slow                 # free list is empty or strange
        bgt-    cr1,nw_slow             # parent can have no children
        lwz     0,12(11)
        lwz     9,TH(9)
        mulli   3,4,101
        slwi    7,7,29
        stw     0,12(6)
        add     3,3,5
        ori     7,7,0x40                # kind of the name, one reference
        rlwinm  3,3,2,14,29
        lwzux   0,9,3                   # first one of the hash chain; r9 = its place
        rlwimi  7,4,17,30,30
        lwz     3,0(12)                 # first : last child
        rlwimi  7,0,16,31,31
        rlwimi  0,4,16,0,15
        rlwimi  7,8,2,27,27
        stw     0,24(11)                # parent : next one in the chain
        clrlwi  0,3,16
        stw     5,16(11)
        stw     7,4(11)
        stw     0,20(11)                # no next child, previous = the last one until now
        li      0,0
        stw     0,0(11)
        stw     10,0(9)
        mr      9,3
        clrlwi  3,3,16
        rlwimi  3,8,14,15,15
        cmpwi   3,0
        beq     3f
        entry   3,3,0
        lwz     0,4(3)
        sth     10,20(3)
        rlwimi  0,10,21,26,26
        stw     0,4(3)
1:      rlwimi  9,10,0,16,31
        rlwinm  0,8,13,27,31
        rlwimi  8,10,18,29,29
        cmplwi  0,20
        stw     9,0(12)
        stw     8,4(12)
        bgt     4f
2:      rlwinm  0,7,3,29,31
        cmplwi  0,2
        mr      3,10
        blelr
        cmpwi   0,4
        bne     5f
        entry   8,5,0                   # the name is an object
        lwz     9,4(8)
        addi    0,9,64
        rlwimi  9,0,0,13,25
        stw     9,4(8)
        blr
3:      rlwimi  9,10,16,0,15            # first child
        rlwimi  8,10,19,28,28
        b       1b
4:      cmpwi   0,25                    # arrays count their children
        beq     6f
        cmpwi   0,22
        bne     2b
6:      lwz     3,12(12)
        addi    3,3,1
        stw     3,12(12)
        b       2b
5:      cmpwi   0,3
        bnelr
        clrlwi  0,5,16                  # the name is a string
        lis     11,0x10e
        slwi    8,0,4
        lwz     11,0x17a4(11)
        slwi    0,0,2
        add     8,8,0
        add     8,8,11
7:      lwarx   0,0,8
        addic   0,0,1
        stwcx.  0,0,8
        bne-    7b
        blr
nw_slow:
        mflr    0                       # the old functions one after the other
        stdu    1,-144(1)
        std     0,160(1)
        std     31,136(1)
        std     30,128(1)
        std     29,120(1)
        mr      31,3
        mr      30,4
        mr      6,4
        mr      4,7
        bl      gs_old_alc
        slwi    9,31,8
        mr      29,3
        addis   9,9,0x110
        lwz     6,TV(9)
        entry   12,30,0
        lwz     8,4(12)
        rlwinm  0,8,13,27,31
        addic   0,0,-17
        cmplwi  0,9
        bgt     1f
        mr      3,31
        mr      4,30
        mr      5,29
        bl      a1b0ee8
1:      mr      3,29
        ld      0,160(1)
        ld      31,136(1)
        ld      30,128(1)
        mtlr    0
        ld      29,120(1)
        addi    1,1,144
        blr

# 1aef04: r3 instance, r4 kind of the name, r5 name, r6 parent: new variable, not yet linked
        .globl  gs_alc
gs_alc: slwi    9,3,8
        mr      12,6
        addis   9,9,0x110
        lwz     6,TV(9)
        lwz     10,12(6)
        entry   11,10,0
        lwz     8,4(11)
        rlwinm  0,8,13,27,31
        cmpwi   0,27
        lwz     9,12(11)
        bne-    1f
        clrlwi  8,8,31
        stw     9,12(6)
        rlwimi  8,4,29,0,2
        ori     8,8,0x40
        li      0,0
        rlwimi  8,12,17,30,30
        stw     0,0(11)
        cmplwi  4,2
        stw     8,4(11)
        mr      3,10
        stw     5,16(11)
        stw     0,20(11)
        sth     12,24(11)
        blelr
        cmpwi   4,4
        beq     2f
        cmpwi   4,3
        bnelr
        clrlwi  0,5,16
        lis     11,0x10e
        slwi    8,0,4
        lwz     11,0x17a4(11)
        slwi    0,0,2
        add     8,8,0
        add     8,8,11
3:      lwarx   0,0,8
        addic   0,0,1
        stwcx.  0,0,8
        bne-    3b
        blr
2:      entry   8,5,0
        lwz     9,4(8)
        addi    0,9,64
        rlwimi  9,0,0,13,25
        stw     9,4(8)
        blr
1:      mr      6,12
        b       gs_old_alc

# 1af1ac (type 25) and 1b11e4 (type 22): r3 instance -> new empty array
        .globl  gs_a25
gs_a25: lis     7,0xc8
        b       1f
        .globl  gs_a22
gs_a22: lis     7,0xb0
1:      slwi    9,3,8
        addis   9,9,0x110
        lwz     6,TV(9)
        lwz     10,12(6)
        entry   11,10,0
        lwz     8,4(11)
        rlwinm  0,8,13,27,31
        cmpwi   0,27
        lwz     9,12(11)
        bne-    2f
        clrlwi  8,8,31
        stw     9,12(6)
        or      8,8,7
        li      0,0
        oris    8,8,0x2000
        stw     0,0(11)
        ori     8,8,0x40
        stw     0,12(11)
        mr      3,10
        stw     8,4(11)
        stw     0,16(11)
        stw     0,20(11)
        sth     0,24(11)
        blr
2:      stdu    1,-128(1)               # the old functions from their second instruction on
        rlwinm  0,7,13,27,31
        cmpwi   0,25
        beq     3f
        b       a1b11e8
3:      b       a1af1b0

# 1b0e04: r3 instance, r4 object: new thread of this object
        .globl  gs_thr
gs_thr: slwi    9,3,8
        addis   9,9,0x110
        lwz     6,TV(9)
        lwz     10,12(6)
        entry   11,10,0
        lwz     8,4(11)
        rlwinm  0,8,13,27,31
        cmpwi   0,27
        lwz     9,12(11)
        bne-    1f
        entry   12,4,0
        clrlwi  8,8,31
        stw     9,12(6)
        li      0,0
        oris    8,8,0x2088              # kind 1, type 17
        stw     0,0(11)
        ori     8,8,0x40
        stw     4,12(11)
        mr      3,10
        stw     8,4(11)
        lwz     9,4(12)
        stw     0,16(11)
        stw     0,20(11)
        sth     0,24(11)
        addi    0,9,64
        rlwimi  9,0,0,13,25
        stw     9,4(12)
        blr
1:      stdu    1,-128(1)
        b       a1b0e08

# 1b10d4: r3 instance, r4 object, r5 parent: new thread of this object as a child of another thread (is in no hash chain)
        .globl  gs_thc
gs_thc: slwi    9,3,8
        addis   9,9,0x110
        lwz     6,TV(9)
        lwz     10,12(6)
        entry   12,5,0                  # parent
        entry   11,10,0
        lwz     8,4(11)
        rlwinm  0,8,13,27,31
        cmpwi   0,27
        lwz     9,12(11)
        bne-    9f
        clrlwi  7,8,31
        lwz     8,4(12)
        lwz     0,24(11)
        stw     9,12(6)
        lwz     9,0(12)
        oris    7,7,0x20a0              # kind 1, type 20
        rlwimi  0,5,16,0,15
        rlwimi  7,5,17,30,30
        clrlwi  3,9,16
        rlwimi  7,8,2,27,27
        ori     7,7,0x40
        stw     0,24(11)
        li      0,0
        stw     3,20(11)
        rlwimi  3,8,14,15,15
        stw     0,0(11)
        cmpwi   3,0
        stw     7,4(11)
        stw     4,12(11)
        stw     0,16(11)
        beq     3f
        entry   3,3,0
        lwz     0,4(3)
        sth     10,20(3)
        rlwimi  0,10,21,26,26
        stw     0,4(3)
1:      rlwimi  9,10,0,16,31
        rlwinm  0,8,13,27,31
        rlwimi  8,10,18,29,29
        cmplwi  0,20
        stw     9,0(12)
        stw     8,4(12)
        bgt     4f
2:      entry   12,4,0
        lwz     9,4(12)
        mr      3,10
        addi    0,9,64
        rlwimi  9,0,0,13,25
        stw     9,4(12)
        blr
3:      rlwimi  9,10,16,0,15
        rlwimi  8,10,19,28,28
        b       1b
4:      cmpwi   0,25
        beq     6f
        cmpwi   0,22
        bne     2b
6:      lwz     3,12(12)
        addi    3,3,1
        stw     3,12(12)
        b       2b
9:      stdu    1,-144(1)
        b       a1b10d8

# the old functions behind their first instruction (that one is a jump now)
gs_old_rel:
        stdu    1,-176(1)
        b       a1b08a8
gs_old_clr:
        stdu    1,-176(1)
        b       a1af9ec
gs_old_set:
        stdu    1,-144(1)
        b       a1b1b48
gs_old_get:
        stdu    1,-144(1)
        b       a1afebc
gs_old_alc:
        stdu    1,-176(1)
        b       a1aef08
