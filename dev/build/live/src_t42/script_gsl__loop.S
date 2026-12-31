# loop.S: the loop of the script machine (old: 1bd988 ... 1bd9f0) with the frequent opcodes inside.
# This file is made by mkloop.py out of loop_src.S (numbers of the slots, table of the opcodes).
#
# The old loop wrote position and top of the stack to memory for every opcode, called a function and read them back again.
# Here they stay in registers; an opcode that is not treated here, or a case that is not simple, goes to the old function
# (op_slow): nothing has been changed then and everything is in memory that the old loop would have written.
#
# r31 state of the machine (1110c80 + 17188 * instance), r30 instance, r29 not touched (top at the start, needed at the end),
# r28 state of the running function (11192d4 + 20 * instance): +0 position +4 top +8 variable with the locals +12 number of them
# r27 position (opcode that runs), r26 top of the stack, r25 table of the variables, r24 hash table, r23 table of the strings,
# r22 table opcode -> slot, r21 place of the first slot + 8, r20 variable that holds the object in use (1103b30), r19 value on top, r18 its type
#
# Every function has two starts: slot + 0 reads the value on top (after functions that took something away), slot + 8 has it in r19 r18

        .set    TV,0x3980
        .set    TH,0x3900
        .text

        .macro  ent d,i,s               # d = entry of variable i
        slwi    \s,\i,2
        slwi    \d,\i,5
        subf    \d,\s,\d
        add     \d,\d,25
        .endm
        .macro  objdec id,e,f,s,slow    # one reference less to an object; the last one and the special cases go to "slow" before anything is changed
        ent     \e,\id,\s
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
        .macro  strdec w,a,b,slow       # one reference less to the string in the upper half of w; the last one goes to "slow"
        rlwinm  \a,\w,20,12,27
        rlwinm  \b,\w,18,14,29
        add     \a,\a,\b
        add     \a,\a,23
773:    lwarx   0,0,\a
        clrlwi  \b,0,16
        cmplwi  \b,1
        ble-    \slow
        addic   0,0,-1
        stwcx.  0,0,\a
        bne-    773b
        .endm
        .macro  fetch                   # opcode at the position -> its slot
        lbz     10,0(27)
        lbzx    11,22,10
        .endm
        .macro  goc                     # next function, r19 r18 are right
        slwi    11,11,6
        add     11,11,21
        mtctr   11
        bctr
        .endm
        .macro  gou                     # next function has to read the top of the stack
        slwi    11,11,6
        addi    11,11,-8
        add     11,11,21
        mtctr   11
        bctr
        .endm
        .macro  sync np                 # writes what the old functions expect in memory while an opcode runs; np = position they would have written
        lwz     7,24(31)
        lis     11,0x112
        lbz     9,0(27)
        slwi    8,30,4
        stw     27,124(1)
        add     7,7,8
        stw     26,128(1)
        add     7,7,11
        stw     \np,0(28)
        stw     26,4(28)
        stw     26,16(31)
        stb     9,-0x6d04(7)
        .endm
        .macro  top                     # start of a function that needs the value on top
        lwz     19,0(26)
        lwz     18,4(26)
        .endm
        .macro  notop
        nop
        nop
        .endm

        .balign 128
gl_tab:
        .byte   0,0,0,0,81,0,0,50,0,80,0,0,0,0,0,0
        .byte   0,0,78,86,32,0,48,52,0,0,0,55,0,0,51,0
        .byte   0,0,34,0,0,0,0,0,0,0,0,0,0,0,0,0
        .byte   0,25,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        .byte   32,0,0,0,63,0,55,56,0,43,24,0,0,0,0,0
        .byte   0,0,77,54,0,0,0,0,0,0,54,0,60,0,0,24
        .byte   0,0,0,0,72,17,0,0,0,0,56,0,0,0,0,60
        .byte   54,0,41,0,0,0,0,0,0,0,0,0,0,0,0,48
        .byte   0,32,0,0,0,22,0,0,86,40,0,3,0,0,0,66
        .byte   0,0,0,0,78,0,0,0,14,0,0,0,40,0,52,30
        .byte   0,0,0,0,0,0,77,0,0,0,0,55,40,0,0,0
        .byte   25,0,0,0,0,0,0,0,37,0,0,0,40,51,0,43
        .byte   0,0,30,0,0,0,0,43,0,0,0,0,0,66,0,0
        .byte   0,0,0,0,0,0,0,0,0,17,0,40,0,0,0,72
        .byte   0,0,0,0,0,0,30,0,0,53,0,0,0,0,0,0
        .byte   0,0,0,0,3,0,0,0,0,0,0,0,0,0,0,0

# entry: jump from 1bd988
        .globl  gl_loop
gl_loop:
        slwi    8,30,8
        slwi    9,30,6
        slwi    10,30,4
        addis   8,8,0x110
        add     9,9,10
        lis     11,0x10e
        addis   9,9,0x110
        lwz     25,TV(8)
        lwz     24,TH(8)
        lwz     4,0x3b30(9)
        lwz     23,0x17a4(11)
        lis     22,gl_tab@ha
        lis     21,gl_base@ha
        li      20,0
        addi    22,22,gl_tab@l
        cmpwi   4,0
        addi    21,21,gl_base@l
        beq-    1f
        ent     20,4,0
1:      addi    21,21,8
        lwz     27,0(28)
        lwz     26,4(28)
        fetch
        gou

        .balign 128
gl_base:
# ---- everything else: the old function of this opcode
        .org    gl_base + 0 * 64
op_old:
        notop
op_slow:
        lwz     7,24(31)
        lis     11,0x112
        lbz     9,0(27)
        slwi    8,30,4
        stw     27,124(1)
        add     7,7,8
        stw     26,128(1)
        add     7,7,11
        addi    6,27,1
        slwi    10,9,2
        stw     6,0(28)
        lis     12,0xe0
        stw     26,4(28)
        add     12,12,10
        stw     26,16(31)
        lwz     12,0x40f4(12)           # descriptor of the old function
        stb     9,-0x6d04(7)
        lwz     8,0(12)
        mr      3,30
        mr      4,28
        addi    5,1,112
        mtctr   8
        addi    6,1,132
        bctrl
op_ret: lbz     3,132(1)
        lwz     27,0(28)
        lwz     26,4(28)
        cmpwi   3,0
        bne-    1f
        fetch
        gou
1:      b       a1bd9f4

# ---- 1a5ea4: value of a local variable
op_old_end:
        .org    gl_base + 3 * 64
h_loc:
        notop
        lwz     3,0(31)
        lbz     4,1(27)
        slwi    4,4,2
        subf    3,4,3
        lwz     5,0(3)
        ent     8,5,0
        cmpwi   5,0
        lwz     18,4(8)
        lwz     19,0(8)
        beq-    op_slow
        addi    27,27,2
        rlwinm  18,18,13,27,31
# puts value r19 with type r18 on the stack; its reference is not counted yet. The opcode at the position r27 follows: "is it defined"
# and "use this object" take the reference away again at once, so it is not counted at all then
v_push: lbz     10,0(27)
        stw     19,8(26)
        addi    9,18,-1
        lbzx    11,22,10
        cmplwi  9,3
        stw     18,12(26)
        addi    26,26,8
        cmpwi   cr1,11,25
        cmpwi   cr6,11,14
        beq     cr1,vp_def
        bgt     vp_go                   # nothing to count
        cmpwi   18,1
        bne     vp_oth
        ent     8,19,0
        lwz     9,4(8)
        beq     cr6,vp_obj
vp_c1:  addi    0,9,64
        rlwimi  9,0,0,13,25
        stw     9,4(8)
vp_go:  goc
vp_oth: cmpwi   18,4
        bne     1f
        lbz     0,-1(19)
        cmpwi   0,0
        bne     vp_go
        lhz     9,-4(19)
        addi    9,9,1
        sth     9,-4(19)
        goc
1:      rlwinm  8,19,20,12,27
        rlwinm  0,19,18,14,29
        add     8,8,0
        add     8,8,23
2:      lwarx   0,0,8
        addic   0,0,1
        stwcx.  0,0,8
        bne-    2b
        goc
vp_def: cmpwi   18,1                    # "is it defined" of a value that was just read
        cmplwi  cr1,18,26
        li      19,0
        beq     3f
        bge-    cr1,2f
        cmpwi   18,0
        beq     2f
1:      li      19,1
2:      li      18,7
        lbz     10,1(27)
        addi    27,27,1
        stw     19,0(26)
        lbzx    11,22,10
        stw     18,4(26)
        goc
3:      lwz     19,0(26)
        ent     8,19,0
        lwz     9,4(8)
        rlwinm  5,9,26,19,31
        rlwinm  7,9,13,27,31
        cmplwi  5,2
        cmpwi   cr1,7,24
        cmpwi   cr6,7,21
        bge+    4f
        beq-    cr1,vp_c1               # with the last reference something happens to these types: the long way
        beq-    cr6,vp_c1
4:      cmplwi  cr1,7,26
        cmpwi   7,23
        li      19,0
        bge-    cr1,2b
        beq     2b
        cmpwi   7,0
        bne+    1b
        b       2b

vp_obj: cmpwi   20,0                    # "use this object" of an object that was just read
        rlwinm  7,9,13,27,31
        addi    7,7,-17
        beq-    vp_c1
        lwz     10,4(20)
        cmplwi  7,7
        lwz     12,0(20)
        bgt-    vp_c1
        rlwinm  7,10,13,27,31
        cmpwi   7,1
        cmpw    cr1,12,19
        bne-    2f
        beq     cr1,3f
        objdec  12,3,4,0,vp_c1
        lwz     9,4(8)
        stw     19,0(20)
        addi    0,9,64
        rlwimi  9,0,0,13,25
        stw     9,4(8)
ob_out: addi    27,27,1                 # the object in use is r19 now
        stw     19,120(1)
        addi    26,26,-8
        lbz     10,0(27)
        mr      5,19
        lbzx    11,22,10
        cmpwi   11,17
        beq+    f_get
        gou
2:      addi    0,7,-1
        li      3,1
        cmplwi  0,3
        rlwimi  10,3,19,8,12
        ble-    vp_c1
        addi    0,9,64
        stw     19,0(20)
        rlwimi  9,0,0,13,25
        stw     10,4(20)
        stw     9,4(8)
        b       ob_out
3:      rlwinm  0,9,26,19,31            # the same object as before: one more and one less
        cmplwi  0,2
        bge+    ob_out
        b       vp_c1

# ---- 1a67e4: takes an object from the stack, it is the object in use then
h_loc_end:
        .org    gl_base + 14 * 64
h_obj:
        top
        cmpwi   18,1
        cmpwi   cr1,20,0
        ent     8,19,0
        bne-    op_slow
        beq-    cr1,op_slow
        lwz     9,4(8)
        lwz     10,4(20)
        rlwinm  7,9,13,27,31
        lwz     12,0(20)
        addi    7,7,-17
        cmplwi  7,7
        rlwinm  7,10,13,27,31
        bgt-    op_slow
        cmpwi   7,1
        bne-    2f
        objdec  12,3,4,0,op_slow
        stw     19,0(20)
        b       ob_out
2:      addi    0,7,-1
        li      3,1
        cmplwi  0,3
        rlwimi  10,3,19,8,12
        ble-    op_slow
        stw     19,0(20)
        stw     10,4(20)
        b       ob_out

# ---- 1a6418: field of the object in use
h_obj_end:
        .org    gl_base + 17 * 64
h_fld:
        notop
        lwz     5,120(1)
f_get:  addi    7,27,4                  # field of object r5, the opcode with the name is at r27
        mulli   3,5,101
        rlwinm  7,7,0,0,29
        lwz     6,0(7)
        add     3,3,6
        rlwinm  3,3,2,14,29
        lwzx    4,24,3
        cmpwi   4,0
        beq-    2f
1:      ent     8,4,0
        lwz     9,24(8)
        lwz     10,4(8)
        lwz     12,16(8)
        srwi    11,9,16
        lwz     19,0(8)
        rlwimi  11,10,15,15,15
        xor     12,12,6
        xor     11,11,5
        clrlwi  4,9,16
        or      11,11,12
        rlwimi  4,10,16,15,15
        cmpwi   11,0
        cmpwi   cr1,4,0
        beq+    3f
        bne     cr1,1b
2:      ent     8,5,0                   # there is no such field
        lwz     9,4(8)
        addi    3,7,4
        li      18,0
        rlwinm  19,9,13,27,31
        cmpwi   19,24
        beq     4f
        mr      27,3
        b       v_push
3:      rlwinm  18,10,13,27,31
        addi    27,7,4
        b       v_push
4:      sync    3                       # field of the game itself
        mr      4,30
        mr      27,3
        addi    3,1,136
        bl      a1afd70
        lwz     19,136(1)
        lwz     18,140(1)
        lbz     10,0(27)
        stw     19,8(26)
        lbzx    11,22,10
        stw     18,12(26)
        addi    26,26,8
        goc

# ---- 1a6ae0: field of the object "self"
h_fld_end:
        .org    gl_base + 22 * 64
h_slf:
        notop
        lwz     4,8(28)
        ent     8,4,0
        lwz     5,12(8)
f_chk:  ent     8,5,0
        lwz     9,4(8)
        rlwinm  9,9,13,27,31
        addi    9,9,-17
        cmplwi  9,7
        bgt-    op_slow
        stw     5,120(1)
        b       f_get

# ---- 1a6d38: field of the object "level"
h_slf_end:
        .org    gl_base + 24 * 64
h_lev:
        notop
        slwi    3,30,6
        slwi    4,30,4
        add     3,3,4
        addis   3,3,0x110
        lwz     5,0x3b20(3)
        b       f_chk

# ---- 1a6e78: is the value on top defined?
h_lev_end:
        .org    gl_base + 25 * 64
h_def:
        top
        addi    9,18,-1
        cmplwi  cr1,18,26
        cmplwi  9,3
        cmpwi   cr6,18,1
        ble     3f
        cmpwi   18,0
        li      19,0
        bge-    cr1,2f
        beq     2f
1:      li      19,1
2:      li      18,7
        lbz     10,1(27)
        addi    27,27,1
        stw     19,0(26)
        lbzx    11,22,10
        stw     18,4(26)
        goc
3:      bne     cr6,5f
        ent     8,19,0
        lwz     9,4(8)
        rlwinm  5,9,26,19,31
        rlwinm  7,9,13,27,31
        cmplwi  5,2
        addi    9,9,-64
        cmpwi   cr1,7,24
        cmpwi   cr6,7,21
        bgt+    4f
        blt-    op_slow
        beq-    cr1,op_slow
        beq-    cr6,op_slow
4:      cmplwi  cr1,7,26
        cmpwi   7,23
        stw     9,4(8)
        li      19,0
        bge-    cr1,2b
        beq     2b
        cmpwi   7,0
        bne+    1b
        b       2b
5:      cmpwi   18,4
        bne     6f
        vecdec  19,0,op_slow
        b       1b
6:      strdec  19,8,9,op_slow
        b       1b

# ---- 1a2c78: jump when the value on top is false; takes it away
h_def_end:
        .org    gl_base + 30 * 64
h_jf:
        top
        cmpwi   18,7
        addi    7,27,2
        bne-    3f
1:      rlwinm  7,7,0,0,30
        cmpwi   19,0
        lhz     8,0(7)
        addi    26,26,-8
        addi    27,7,2
        bne     2f
        extsh   8,8
        add     27,27,8
2:      fetch
        gou
3:      cmpwi   18,6
        clrlwi  19,19,1
        beq     1b
        bne     op_slow

# ---- 1a2d90: jump when it is true
h_jf_end:
        .org    gl_base + 32 * 64
h_jt:
        top
        cmpwi   18,7
        addi    7,27,2
        bne-    3f
1:      rlwinm  7,7,0,0,30
        cmpwi   19,0
        lhz     8,0(7)
        addi    26,26,-8
        addi    27,7,2
        beq     2f
        extsh   8,8
        add     27,27,8
2:      fetch
        gou
3:      cmpwi   18,6
        clrlwi  19,19,1
        beq     1b
        bne     op_slow

# ---- 1a2ea4: makes 0 or 1 out of the value; false: jump, the value stays; true: takes it away
h_jt_end:
        .org    gl_base + 34 * 64
h_jfs:
        top
        cmpwi   18,7
        addi    7,27,2
        bne-    3f
1:      rlwinm  7,7,0,0,30
        cmpwi   19,0
        lhz     8,0(7)
        li      3,1
        addi    27,7,2
        beq     2f
        stw     3,0(26)
        addi    26,26,-8
        fetch
        gou
2:      extsh   8,8
        add     27,27,8
        fetch
        goc
3:      cmpwi   18,6
        clrlwi  19,19,1
        bne     op_slow
        li      18,7
        stw     19,0(26)
        stw     18,4(26)
        b       1b

# ---- 1a2f18: makes 0 or 1; true: jump, the value stays; false: takes it away
h_jfs_end:
        .org    gl_base + 37 * 64
h_jts:
        top
        cmpwi   18,7
        addi    7,27,2
        bne-    3f
1:      rlwinm  7,7,0,0,30
        cmpwi   19,0
        lhz     8,0(7)
        addi    27,7,2
        bne     2f
        addi    26,26,-8
        fetch
        gou
2:      extsh   8,8
        li      19,1
        add     27,27,8
        stw     19,0(26)
        fetch
        goc
3:      cmpwi   18,6
        clrlwi  19,19,1
        bne     op_slow
        li      18,7
        stw     19,0(26)
        stw     18,4(26)
        b       1b

# ---- 1a2f8c, 1a2fb4: jump
h_jts_end:
        .org    gl_base + 40 * 64
h_jmp:
        top
        addi    7,27,2
        rlwinm  7,7,0,0,30
        lhz     8,0(7)
        extsh   8,8
        add     27,7,8
        addi    27,27,2
        fetch
        goc

# ---- 1a6690: a local variable is the target of what follows
h_jmp_end:
        .org    gl_base + 41 * 64
h_ref:
        top
        lwz     3,0(31)
        lbz     4,1(27)
        slwi    4,4,2
        subf    3,4,3
        lbz     10,2(27)
        addi    27,27,2
        lwz     4,0(3)
        li      0,0
        lbzx    11,22,10
        stb     0,116(1)
        cmpwi   11,43
        cmpwi   cr1,11,48
        stw     4,112(1)
        beq+    s_set
        beq     cr1,s_inc
        goc

# ---- 1a66d4: takes the value from the stack and puts it into the variable
h_ref_end:
        .org    gl_base + 43 * 64
h_set:
        top
        lwz     4,112(1)
        cmpwi   18,0
        lbz     5,116(1)
        bne+    s_set
        cmpwi   5,0
        bne-    op_slow                 # "undefined" removes fields
s_set:  cmpwi   4,0
        ent     8,4,0
        beq-    op_slow
        lwz     9,4(8)
        rlwinm  7,9,13,27,31
        addi    3,7,-1
        rlwimi  9,18,19,8,12
        cmplwi  3,3
        ble     2f
1:      lbz     10,1(27)
        addi    27,27,1
        stw     19,0(8)
        lbzx    11,22,10
        stw     9,4(8)
        addi    26,26,-8
        gou
2:      cmpwi   7,1                     # the old value holds a reference
        lwz     12,0(8)
        bne     3f
        objdec  12,3,5,0,op_slow
        b       1b
3:      cmpwi   7,4
        bne     4f
        vecdec  12,0,op_slow
        b       1b
4:      strdec  12,3,5,op_slow
        b       1b

# ---- 1a1eb8: variable + 1
h_set_end:
        .org    gl_base + 48 * 64
h_inc:
        top
        lwz     4,112(1)
s_inc:  cmpwi   4,0
        ent     8,4,0
        beq-    op_slow
        lwz     9,4(8)
        lwz     3,0(8)
        rlwinm  9,9,13,27,31
        cmpwi   9,7
        addi    3,3,1
        bne-    op_slow
        lbz     10,1(27)
        addi    27,27,1
        stw     3,0(8)
        lbzx    11,22,10
        goc

# ---- 1a39f8: mark in front of the parameters of a call
h_inc_end:
        .org    gl_base + 50 * 64
h_mrk:
        notop
        lbz     10,1(27)
        addi    27,27,1
        li      18,12
        mr      19,27
        lbzx    11,22,10
        stw     19,8(26)
        stw     18,12(26)
        addi    26,26,8
        goc

# ---- 1a26d8: 0
h_mrk_end:
        .org    gl_base + 51 * 64
h_zer:
        notop
        li      19,0
        lbz     10,1(27)
        addi    27,27,1
c_int:  li      18,7
        lbzx    11,22,10
        stw     19,8(26)
        stw     18,12(26)
        addi    26,26,8
        goc
# ---- 1a26f8: one byte
h_zer_end:
        .org    gl_base + 52 * 64
h_byt:
        notop
        lbz     19,1(27)
        lbz     10,2(27)
        addi    27,27,2
        b       c_int
# ---- 1a2754: two bytes
h_byt_end:
        .org    gl_base + 53 * 64
h_wrd:
        notop
        addi    7,27,2
        rlwinm  7,7,0,0,30
        lhz     19,0(7)
        lbz     10,2(7)
        addi    27,7,2
        b       c_int
# ---- 1a2838: floating point number
h_wrd_end:
        .org    gl_base + 54 * 64
h_flt:
        notop
        addi    7,27,4
        rlwinm  7,7,0,0,29
        li      18,6
        lwz     19,0(7)
        lbz     10,4(7)
        addi    27,7,4
        lbzx    11,22,10
        stw     19,8(26)
        stw     18,12(26)
        addi    26,26,8
        goc
# ---- 1a2870: string
h_flt_end:
        .org    gl_base + 55 * 64
h_str:
        notop
        addi    7,27,2
        lwz     19,8(26)                # the lower half stays as it is
        rlwinm  7,7,0,0,30
        li      18,2
        lhz     4,0(7)
        addi    27,7,2
        rlwimi  19,4,16,0,15
        b       v_push

# ---- 1a67a4: takes the value away
h_str_end:
        .org    gl_base + 56 * 64
h_pop:
        top
        addi    9,18,-1
        cmpwi   18,1
        cmplwi  cr1,9,3
        cmpwi   cr6,18,4
        ble     cr1,2f
1:      lbz     10,1(27)
        li      9,0
        addi    27,27,1
        lbzx    11,22,10
        stw     9,4(26)
        addi    26,26,-8
        gou
2:      bne     3f
        objdec  19,8,9,0,op_slow
        b       1b
3:      bne     cr6,4f
        vecdec  19,0,op_slow
        b       1b
4:      strdec  19,8,9,op_slow
        b       1b

# ---- 1a6850: size of an array
h_pop_end:
        .org    gl_base + 60 * 64
h_siz:
        top
        cmpwi   18,1
        bne-    op_slow
        ent     8,19,0
        lwz     9,4(8)
        rlwinm  5,9,26,19,31
        rlwinm  7,9,13,27,31
        cmplwi  5,2
        cmpwi   cr1,7,24
        cmpwi   cr6,7,21
        addi    9,9,-64
        bgt+    1f
        blt-    op_slow
        beq-    cr1,op_slow
        beq-    cr6,op_slow
1:      cmpwi   7,25
        li      19,1
        bne-    2f
        lwz     19,12(8)
2:      li      18,7
        stw     9,4(8)
        lbz     10,1(27)
        addi    27,27,1
        stw     19,0(26)
        lbzx    11,22,10
        stw     18,4(26)
        goc

# ---- 1a2330: smaller
h_siz_end:
        .org    gl_base + 63 * 64
h_les:
        top
        lwz     4,-4(26)
        cmpwi   18,7
        lwz     3,-8(26)
        cmpwi   cr1,4,7
        bne     2f
        bne-    cr1,op_slow
        cmpw    3,19
        li      19,1
        blt     1f
        li      19,0
1:      lbz     10,1(27)
        addi    27,27,1
        stw     19,-8(26)
        lbzx    11,22,10
        addi    26,26,-8
        goc
2:      cmpwi   18,6                    # floating point numbers
        cmpwi   cr1,4,6
        bne-    op_slow
        bne-    cr1,op_slow
        lfs     1,-8(26)
        lfs     2,0(26)
        li      18,7
        li      19,0
        fcmpu   cr0,1,2
        stw     18,-4(26)
        bgt     1b
        beq     1b
        li      19,1
        b       1b

# ---- 1a2210: equal
h_les_end:
        .org    gl_base + 66 * 64
h_equ:
        top
        lwz     4,-4(26)
        cmpwi   18,7
        lwz     3,-8(26)
        cmpwi   cr1,4,7
        bne     2f
        bne-    cr1,op_slow
        cmpw    3,19
        li      19,1
        beq     1f
        li      19,0
1:      lbz     10,1(27)
        addi    27,27,1
        stw     19,-8(26)
        lbzx    11,22,10
        addi    26,26,-8
        goc
2:      cmpwi   18,2                    # strings
        cmpwi   cr1,4,2
        bne-    op_slow
        bne-    cr1,op_slow
        strdec  3,8,9,op_slow
        rlwinm  5,19,20,12,27
        rlwinm  6,19,18,14,29
        add     5,5,6
        add     5,5,23
3:      lwarx   0,0,5
        clrlwi  6,0,16
        cmplwi  6,1
        ble-    5f
        addic   0,0,-1
        stwcx.  0,0,5
        bne-    3b
        xor     3,3,19
        li      18,7
        srwi    3,3,16
        cmpwi   3,0
        stw     18,-4(26)
        li      19,1
        beq     1b
        li      19,0
        b       1b
5:      xor     3,3,19                  # the last reference to the second one: the old function gives it back (the first one is not touched again: without
        li      18,7                    # our reference another thread may have given it back completely)
        srwi    3,3,16
        addi    6,27,1
        cntlzw  3,3
        srwi    19,3,5
        stw     18,-4(26)
        sync    6
        mr      3,30
        mr      4,26
        bl      a1af2e4
        li      0,2
        stw     0,4(26)
        b       1b

# ---- 1a5f34: element of an array; the array is on top, the index below
h_equ_end:
        .org    gl_base + 72 * 64
h_arr:
        top
        cmpwi   18,1
        lwz     3,-4(26)
        bne-    op_slow
        ent     8,19,0
        lwz     6,-8(26)
        cmpwi   3,7
        lwz     9,4(8)
        cmpwi   cr1,3,2
        rlwinm  5,9,26,19,31
        rlwinm  7,9,13,27,31
        addi    9,9,-64
        cmplwi  cr6,5,2
        cmpwi   cr7,7,25
        blt-    cr6,op_slow             # the array would be freed
        bne-    cr7,op_slow
        mulli   7,19,101
        bne     5f
        mr      5,6
1:      add     7,7,5
        stw     9,4(8)                  # one reference less to the array
        rlwinm  7,7,2,14,29
        addi    27,27,1
        lwzx    4,24,7
        addi    26,26,-16
        cmpwi   4,0
        beq     3f
2:      ent     8,4,0
        lwz     9,24(8)
        lwz     10,4(8)
        lwz     12,16(8)
        srwi    11,9,16
        rlwimi  11,10,15,15,15
        xor     12,12,5
        xor     11,11,19
        clrlwi  4,9,16
        or      11,11,12
        rlwimi  4,10,16,15,15
        cmpwi   11,0
        cmpwi   cr1,4,0
        beq+    4f
        bne     cr1,2b
3:      mr      19,6                    # no such element: the index stays, type 0
        li      18,0
        b       v_push
4:      lwz     19,0(8)
        rlwinm  18,10,13,27,31
        b       v_push
5:      bne-    cr1,op_slow
        srwi    5,6,16                  # string as index
        rlwinm  10,6,20,12,27
        slwi    11,5,2
        add     10,10,11
        add     10,10,23
6:      lwarx   0,0,10
        clrlwi  11,0,16
        cmplwi  11,1
        ble-    op_slow
        addic   0,0,-1
        stwcx.  0,0,10
        bne-    6b
        b       1b

# ---- 1a5b40: "self"
h_arr_end:
        .org    gl_base + 77 * 64
h_sel:
        notop
        lwz     4,8(28)
        ent     8,4,0
        addi    27,27,1
        li      18,1
        lwz     19,12(8)
        b       v_push

# ---- 1a2670: not
h_sel_end:
        .org    gl_base + 78 * 64
h_not:
        top
        cmpwi   18,7
        bne-    3f
1:      cntlzw  19,19
        li      18,7
        srwi    19,19,5
        lbz     10,1(27)
        addi    27,27,1
        stw     19,0(26)
        lbzx    11,22,10
        stw     18,4(26)
        goc
3:      cmpwi   18,6
        clrlwi  19,19,1
        beq     1b
        b       op_slow

# ---- 1a4e14: end of the parameters
h_not_end:
        .org    gl_base + 80 * 64
h_m11:
        top
        cmpwi   18,12
        li      18,11
        bne-    op_slow
        lbz     10,1(27)
        addi    27,27,1
        lbzx    11,22,10
        stw     18,4(26)
        goc

# ---- 1a3a18: call of a function of the game
h_m11_end:
        .org    gl_base + 81 * 64
h_cal:
        notop
        addi    4,27,5
        rlwinm  4,4,0,0,29
        lbz     5,1(27)
        addi    3,4,4
        lwz     12,0(4)
        sync    3
        lwz     10,12(31)
        stw     5,32(31)
        lwz     8,0(12)
        stw     3,0(10)
        mr      3,30
        mtctr   8
        bctrl
        lwz     18,32(31)
        lwz     9,12(31)
        cmpwi   18,0
        lwz     26,16(31)
        lwz     27,0(9)
        beq     3f
        li      0,0
        slwi    8,18,3
        subf    8,8,26
        stw     0,32(31)
        stw     8,16(31)
1:      lwz     7,4(26)
        addi    9,7,-1
        cmplwi  9,3
        ble     4f
        li      0,0
        stw     0,4(26)
2:      addi    18,18,-1
        addi    26,26,-8
        cmpwi   18,0
        bne     1b
3:      lwz     8,28(31)
        cmpwi   8,0
        li      0,0
        fetch
        beq-    5f
        lwz     19,0(26)
        lwz     18,4(26)
        stw     0,28(31)
        stw     19,-8(26)
        stwu    18,-4(26)
        addi    26,26,-4
        goc
4:      mr      3,30
        mr      4,26
        stw     27,0(28)
        stw     26,4(28)
        bl      a1af2e4
        b       2b
5:      lwz     19,0(26)
        li      18,0
        stw     0,4(26)
        goc

# ---- 1a4e60: the parameters of a function become local variables
h_cal_end:
        .org    gl_base + 86 * 64
h_par:
        notop
        lbz     6,1(27)
        addi    3,27,2
        sync    3
        lwz     5,0(31)
        cmpwi   6,0
        mr      27,3
        lwz     12,8(28)                # variable with the locals
        beq-    p_end
        ent     9,12,0
        lwz     7,4(9)
        lwz     8,0(9)
        rlwinm  10,7,13,27,31
        lwz     4,12(25)                # first free variable
        addi    10,10,-17
        cmplwi  10,3
        clrlwi  10,8,16
        bgt-    p_slow0                 # not a thread
        rlwimi  10,7,14,15,15           # last child until now
        mulli   3,12,101
        cmpwi   10,0
        li      20,0
        beq     p_loop
        ent     20,10,0
        lwz     23,4(20)
p_loop: addi    27,27,3
        rlwinm  27,27,0,0,29
        ent     9,4,10                  # new variable
        lbz     11,4(27)
        lwz     18,4(9)
        lwz     19,4(26)
        andi.   11,11,3                 # by reference, or any number of them
        rlwinm  0,18,13,27,31
        lwz     10,0(27)                # name
        cmpwi   cr1,0,27
        cmpwi   cr6,19,1
        bne-    p_slow
        bne-    cr1,p_slow
        cmpwi   19,12
        beq     cr6,p_ob
1:      beq-    p_none
        lwz     0,0(26)
        addi    26,26,-8
        stw     0,0(9)
2:      add     11,3,10
        lis     18,0x4000
        stw     10,16(9)
        rlwinm  11,11,2,14,29
        rlwimi  18,19,19,8,12
        lwzx    0,24,11
        lwz     10,12(9)                # the next free one
        ori     18,18,0x40
        rlwimi  18,12,17,30,30
        rlwimi  18,0,16,31,31
        rlwimi  0,12,16,0,15
        rlwimi  18,7,2,27,27
        cmpwi   20,0
        stw     0,24(9)
        clrlwi  0,8,16
        stw     18,4(9)
        stw     0,20(9)
        beq-    p_first
        rlwimi  23,4,21,26,26
        sth     4,20(20)
        stw     23,4(20)
3:      rlwimi  8,4,0,16,31
        rlwimi  7,4,18,29,29
        mr      20,9
        mr      23,18
        stwu    4,4(5)
        stwx    4,24,11
        addi    6,6,-1
        mr      4,10
        cmpwi   6,0
        addi    27,27,5
        bne     p_loop
        bl      p_flush
p_end:  lwz     7,24(31)
        lwz     18,4(26)
        lis     11,0x112
        slwi    8,30,4
        cmpwi   18,12
        add     7,7,8
        li      9,9
        add     7,7,11
        bne-    p_err
        lwz     19,0(26)
        li      18,11
        fetch
        stb     9,-0x6d04(7)
        stw     18,4(26)
        goc
p_first:
        rlwimi  8,4,16,0,15
        rlwimi  7,4,19,28,28
        b       3b
p_none: li      0,0
        li      19,0
        stw     0,0(9)
        b       2b
p_ob:   lwz     11,0(26)                # arrays are copied
        ent     11,11,0
        lwz     0,4(11)
        rlwinm  0,0,13,27,31
        cmpwi   0,25
        beq-    p_slow
        cmpwi   19,12
        b       1b
# writes everything that was only in registers: parent, list of the free variables, number of the locals
p_flush:
        ent     11,12,0
        lwz     0,0(31)
        lwz     10,12(28)
        stw     8,0(11)
        subf    0,0,5
        stw     7,4(11)
        srwi    0,0,2
        stw     4,12(25)
        add     10,10,0
        stw     5,0(31)
        slwi    11,30,6
        stw     10,12(28)
        slwi    0,30,4
        lis     8,0x10e
        add     11,11,0
        addis   11,11,0x110
        lwz     23,0x17a4(8)
        li      20,0
        lwz     11,0x3b30(11)
        cmpwi   11,0
        beqlr-
        ent     20,11,0
        blr
# the rest goes on in the old function 1a4e60, from the parameter that needs it
p_slow: bl      p_flush
p_slow0:
        li      12,0
        b       1f
p_err:  li      12,1
        li      6,0
1:      lwz     9,124(1)
        lbz     5,1(9)
        stw     27,0(28)
        stw     26,4(28)
        bl      p_old
        b       op_ret
p_old:  mflr    0                       # the frame of 1a4e60
        stdu    1,-192(1)
        std     0,208(1)
        std     31,184(1)
        std     30,176(1)
        std     29,168(1)
        std     28,160(1)
        std     27,152(1)
        std     26,144(1)
        std     25,136(1)
        std     24,128(1)
        mr      31,28
        mulli   29,30,17188
        mr      26,5
        subf    25,6,5
        cmpwi   12,0
        li      28,0
        bne-    1f
        b       a1a4ebc                 # plain jumps: tools that rewrite the program must see that these two places are entered from here
1:      b       a1a50f0
gl_last:
h_par_end:
