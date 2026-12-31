# api.S: short versions of the functions with which the program gives values to the scripts and wakes up waiting scripts.
# No own memory. Everything rare (variable not there yet, stack full, somebody waits) goes to the old function before anything is changed.
#
# state of the machine (1110c80 + 17188 * instance): +4 end of the stack +16 top +28 number of results +32 number of parameters that are still on the stack
        .set    TV,0x3980
        .set    TH,0x3900
        .text

        .macro  ent d,i,b               # d = entry of variable i, b = table
        slwi    0,\i,2
        slwi    \d,\i,5
        subf    \d,0,\d
        add     \d,\d,\b
        .endm
        .macro  state d,i               # state of the machine
        mulli   \d,\i,17188
        addis   \d,\d,0x111
        addi    \d,\d,0xc80
        .endm
# looks for the variable with the name N of the object P: e = entry, f = its flags, i is used; not there: nf.  Table of the variables in r11, hash table in r12
        .macro  find P,N,e,f,i,nf
        mulli   \i,\P,101
        add     \i,\i,\N
        rlwinm  \i,\i,2,14,29
        lwzx    \i,12,\i
        cmpwi   \i,0
        beq-    \nf
771:    ent     \e,\i,11
        lwz     0,24(\e)
        lwz     \f,4(\e)
        srwi    \i,0,16
        rlwimi  \i,\f,15,15,15          # parent
        cmpw    cr1,\i,\P
        clrlwi  \i,0,16
        lwz     0,16(\e)
        rlwimi  \i,\f,16,15,15          # next one with the same hash
        cmpw    0,\N
        bne-    772f
        beq+    cr1,773f
772:    cmpwi   \i,0
        bne     771b
        b       \nf
773:
        .endm

# 37bf74: r3 instance, r4 entity, r5 class: its object becomes a result
        .globl  ga_enp
ga_enp: lwz     4,0(4)
        li      6,0
# 1c117c: r3 instance, r4 number of the entity, r5 class, r6 part of the screen
        .globl  ga_ent
ga_ent: slwi    7,5,4
        slwi    8,5,2
        lis     9,0xe0
        slwi    10,3,2
        add     7,7,8
        add     9,9,10
        slwi    8,3,8
        lwz     9,0x40e8(9)
        addis   8,8,0x110
        add     9,9,7
        lbz     0,16(9)
        lwz     10,4(9)                 # object that holds the entities of this class
        lwz     11,TV(8)
        cmpwi   0,0
        lwz     12,TH(8)
        bne-    en_old
        find    10,4,7,8,9,en_old
        rlwinm  0,8,13,27,31
        lwz     10,0(7)
        cmpwi   0,0
        ent     7,10,11
        beq-    en_old                  # has no object yet
        lwz     8,4(7)
        mr      11,10
        li      12,1
        addi    0,8,64
        rlwimi  8,0,0,13,25
        stw     8,4(7)
# result r11 with the type r12 (-1: only the place for it), r3 instance
ga_push:
        state   4,3
        lwz     5,32(4)
        lwz     6,16(4)
        lwz     7,4(4)
        cmpwi   5,0
        lwz     8,28(4)
        bne     ps_rel
ps_1:   cmpw    6,7
        cmpwi   cr1,12,0
        cmpwi   cr6,12,2
        beq-    ps_full
        addi    6,6,8
        addi    8,8,1
        stw     6,16(4)
        stw     8,28(4)
        bltlr-  cr1
ps_2:   stw     12,4(6)
        beq     cr6,ps_str
        stw     11,0(6)
        blr
ps_str: rlwinm  9,11,4,12,27            # string: one reference more
        sth     11,0(6)
        rlwinm  0,11,2,14,29
        lis     10,0x10e
        add     9,9,0
        lwz     10,0x17a4(10)
        add     9,9,10
1:      lwarx   0,0,9
        addic   0,0,1
        stwcx.  0,0,9
        bne-    1b
        blr
en_old: stdu    1,-128(1)
        b       a1c1180
ps_full:
        cmpwi   12,0                    # the stack is full: the old function ends the game
        blt     ga_old_pre
        mflr    0
        stdu    1,-144(1)
        std     0,160(1)
        stw     3,112(1)
        stw     11,116(1)
        stw     12,120(1)
        bl      ga_old_pre
        lwz     3,112(1)
        lwz     11,116(1)
        lwz     12,120(1)
        state   4,3
        ld      0,160(1)
        cmpwi   cr6,12,2
        lwz     6,16(4)
        mtlr    0
        addi    1,1,144
        b       ps_2
ga_old_pre:
        stdu    1,-144(1)
        b       a1bbce0
# the parameters of the function that gives the result are taken away first: r4 state, r5 number, r6 top
ps_rel: slwi    10,5,3
        li      0,0
        subf    10,10,6
        stw     0,32(4)
        stw     10,16(4)
1:      lwz     9,4(6)
        addi    5,5,-1
        addi    9,9,-1
        cmplwi  9,3
        ble-    3f                      # object, string or vector: with the function for it
        stw     0,4(6)
2:      cmpwi   5,0
        addi    6,6,-8
        bne     1b
        b       ps_1
3:      mflr    0
        stdu    1,-160(1)
        std     0,176(1)
        stw     3,112(1)
        stw     4,116(1)
        mr      4,6
        stw     5,120(1)
        stw     6,124(1)
        stw     11,128(1)
        stw     12,132(1)
        bl      a1af2e4
        ld      0,176(1)
        lwz     4,116(1)
        lwz     3,112(1)
        lwz     5,120(1)
        mtlr    0
        lwz     6,124(1)
        li      0,0
        lwz     11,128(1)
        lwz     12,132(1)
        lwz     7,4(4)
        lwz     8,28(4)
        addi    1,1,160
        b       2b

# 1c0f48, 1c0fa4: r3 instance, r4 number: a number is the result
        .globl  ga_int
ga_int: mr      11,4
        li      12,7
        b       ga_push
# 1bbe00: r3 instance, r4 string
        .globl  ga_str
ga_str: mr      11,4
        li      12,2
        b       ga_push
# 1bbcdc: r3 instance: place for a result
        .globl  ga_pre
ga_pre: li      12,-1
        b       ga_push

# 1b52e0: r3 instance, r4 number of the entity, r5 class, r6 part of the screen -> its object
        .globl  ga_eid
ga_eid: slwi    7,5,4
        slwi    8,5,2
        lis     9,0xe0
        slwi    10,3,2
        add     7,7,8
        add     9,9,10
        slwi    8,3,8
        lwz     9,0x40e8(9)
        addis   8,8,0x110
        add     9,9,7
        lbz     0,16(9)
        lwz     10,4(9)
        lwz     11,TV(8)
        cmpwi   0,0
        lwz     12,TH(8)
        bne-    ei_old
        find    10,4,7,8,9,ei_old
        rlwinm  0,8,13,27,31
        cmpwi   0,0
        beq-    ei_old
        lwz     3,0(7)
        blr
ei_old: stdu    1,-160(1)
        b       a1b52e4

# 1b5108: the same, but 0 when it has no object
        .globl  ga_fid
ga_fid: slwi    7,5,4
        slwi    8,5,2
        lis     9,0xe0
        slwi    10,3,2
        add     7,7,8
        add     9,9,10
        slwi    8,3,8
        lwz     9,0x40e8(9)
        addis   8,8,0x110
        add     9,9,7
        lbz     0,16(9)
        lwz     10,4(9)
        lwz     11,TV(8)
        cmpwi   0,0
        lwz     12,TH(8)
        bne-    fi_old
        find    10,4,7,8,9,fi_no
        lwz     3,0(7)
        blr
fi_no:  li      3,0
        blr
fi_old: stdu    1,-128(1)
        b       a1b510c

# 1bcd70: r3 number of the entity (server, class 0), r4 name of the event, r5 number of values with it (they lie on the stack)
        .globl  ga_ntf
ga_ntf: lis     9,0xe0
        lis     8,0x110
        lwz     9,0x40e8(9)
        lwz     11,TV(8)
        lbz     0,16(9)
        lwz     10,4(9)
        cmpwi   0,0
        lwz     12,TH(8)
        bne-    nt_old
        mr      6,4
        find    10,3,4,8,9,nt_non
        lwz     4,0(4)
        mr      7,5
        li      3,0
        mr      5,4
        b       nt_2
nt_non: mr      7,5
        li      3,0
        b       nt_done
nt_old: stdu    1,-144(1)
        b       a1bcd74

# 1bcb1c: r3 instance, r5 object, r6 name of the event, r7 number of values with it
        .globl  ga_nt2
ga_nt2: slwi    8,3,8
        addis   8,8,0x110
        lwz     11,TV(8)
        lwz     12,TH(8)
nt_2:   cmpwi   5,0
        lis     9,0x8779                # two names are treated in a special way
        lis     10,0xcf77
        beq     nt_done
        ori     9,9,0xdc53
        ori     10,10,0x77ad
        cmpw    6,9
        cmpw    cr1,6,10
        lis     4,2
        cmpwi   cr6,3,1
        ori     4,4,0x7318              # name of the list of those who wait: 65536 + number of variables
        beq-    n2_old
        beq-    cr1,n2_old
        bne+    cr6,1f
        lis     4,1
        ori     4,4,0xc350
1:      find    5,4,8,9,10,nt_done
        lwz     4,0(8)
        find    4,6,8,9,10,nt_done
n2_old: stdu    1,-176(1)               # somebody waits for it
        b       a1bcb20
# nobody waits: only the values are taken away.  r3 instance, r7 number of values
nt_done:
        state   4,3
        lwz     5,32(4)
        lwz     6,16(4)
        lwz     8,28(4)
        or      9,5,7
        li      0,0
        cmpwi   9,0
        cmpwi   cr1,5,0
        beqlr
        subf    8,7,8
        beq     cr1,3f
        slwi    10,5,3                  # first the parameters that are still there
        stw     0,32(4)
        subf    10,10,6
        stw     10,16(4)
1:      lwz     9,4(6)
        addi    5,5,-1
        addi    9,9,-1
        cmplwi  9,3
        ble-    6f
        stw     0,4(6)
2:      cmpwi   5,0
        addi    6,6,-8
        bne     1b
3:      cmpwi   7,0
        beqlr
4:      lwz     9,4(6)
        addi    7,7,-1
        addi    9,9,-1
        cmplwi  9,3
        ble-    7f
        stw     0,4(6)
5:      cmpwi   7,0
        addi    6,6,-8
        bne     4b
        stw     8,28(4)
        stw     6,16(4)
        blr
6:      li      12,0
        b       8f
7:      li      12,1
        stw     6,16(4)
8:      mflr    0                       # object, string or vector: with the function for it
        stdu    1,-160(1)
        std     0,176(1)
        stw     3,112(1)
        stw     4,116(1)
        mr      4,6
        stw     5,120(1)
        stw     6,124(1)
        stw     7,128(1)
        stw     8,132(1)
        stw     12,136(1)
        bl      a1af2e4
        ld      0,176(1)
        lwz     12,136(1)
        lwz     3,112(1)
        lwz     4,116(1)
        mtlr    0
        cmpwi   12,0
        lwz     5,120(1)
        lwz     6,124(1)
        li      0,0
        lwz     7,128(1)
        lwz     8,132(1)
        addi    1,1,160
        beq     2b
        b       5b

# 1afd70: r3 where the value goes, r4 instance, r5 object, r6 name: value of a field that the game itself keeps for an entity
        .globl  ga_eng
ga_eng: lis     8,0x110
        cmpwi   4,0
        lwz     11,TV(8)
        bne-    ge_old
        ent     7,5,11
        lwz     12,TH(8)
        lwz     9,4(7)
        lis     10,0xe0
        lhz     8,8(7)                  # class
        rlwinm  9,9,13,27,31
        lwz     10,0x40e8(10)
        cmpwi   9,24
        slwi    0,8,4
        slwi    8,8,2
        bne-    ge_typ
        add     8,8,0
        lwzx    10,10,8                 # object with the names of the fields of this class
        find    10,6,5,9,8,ge_no
        lwz     4,0(5)                  # number of the field
        mflr    0
        stdu    1,-144(1)
        lis     9,0x111
        std     0,160(1)
        li      0,0
        std     30,128(1)
        addi    30,9,-13240             # the value goes to a place of its own (110cc48) and not to the stack
        std     29,120(1)
        std     31,136(1)
        mr      31,3
        lwz     29,0xc90(9)
        addi    10,30,-8
        lhz     8,8(7)
        stw     0,4(30)
        lwz     3,12(7)
        cmpwi   8,0
        extsw   4,4
        stw     10,0xc90(9)
        bne     2f
        extsw   3,3
        bl      a37c228
1:      lis     9,0x111
        lwz     3,0(30)
        li      0,0
        lwz     4,4(30)
        stw     29,0xc90(9)
        stw     0,0xc9c(9)
        stw     3,0(31)
        stw     4,4(31)
        ld      0,160(1)
        ld      31,136(1)
        ld      30,128(1)
        mtlr    0
        ld      29,120(1)
        addi    1,1,144
        blr
2:      mr      5,4
        mr      4,3
        mr      3,8
        bl      a37c398
        b       1b
ge_no:  li      9,0
ge_typ: li      0,0
        stw     9,0(3)
        stw     0,4(3)
        blr
ge_old: stdu    1,-176(1)
        b       a1afd74
