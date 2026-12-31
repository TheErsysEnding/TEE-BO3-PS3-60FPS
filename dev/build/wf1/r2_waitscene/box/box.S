/* box.S: does a moving box touch another one?  Stands in front of 966828 (physics, 600 to 1000 calls per picture while many cartridges and bodies are on the way).
   966828 makes two divisions per axis one after the other and leaves by jumps nobody can guess.  Nearly all calls have a trivial answer that needs no division:
     "never": on one axis the way is shorter than the gap (or it goes the other way)       -> 0, nothing written
     "touch already": the boxes overlap on all three axes at the start                      -> 1, time 0.0
   Only these two are answered here, with a distance of 2^-16 to every border, everything else (also numbers that are none, unaligned addresses, giant ways) goes to the old function with all registers as they were.
   bx_v: r3 low corner of the moving box, r4 its high corner, r5 way (the caller has it in v2 as well), r6 / r7 corners of the other box, r8 -> time.  Changes r0 r9 r10 v0 and v2 to v16, cr6, cr7 */
    .text
    .balign 128
    .globl bx_v
bx_v:
    or     %r0,%r3,%r4
    lvx    %v3,0,%r6                     # low corner of the other box
    or     %r9,%r6,%r7
    vspltisw %v13,-1
    or     %r0,%r0,%r9
    lvx    %v4,0,%r4                     # high corner of the moving box
    rlwinm %r0,%r0,0,28,31
    vxor   %v0,%v0,%v0
    lvx    %v5,0,%r7                     # high corner of the other box
    cmpwi  %cr7,%r0,0
    vspltisw %v12,1
    lvx    %v6,0,%r3                     # low corner of the moving box
    vsldoi %v11,%v13,%v0,4               # three axes: ffffffff ffffffff ffffffff 0
    vcfsx  %v13,%v13,16                  # -2^-16
    vsubfp %v3,%v3,%v4                   # A = way until they touch
    vcfsx  %v12,%v12,16                  # 2^-16
    vsubfp %v5,%v5,%v6                   # B = way until they have left each other
    vand   %v2,%v2,%v11
    vspltisb %v14,14
    vspltisb %v15,3
    vmaxfp %v7,%v2,%v12
    vminfp %v8,%v2,%v13
    vslb   %v14,%v14,%v15                # 70707070 = 3e29
    vcmpgtfp %v9,%v3,%v7                 # gap longer than the way
    vcmpgtfp %v10,%v8,%v5                # already behind it
    vcmpbfp. %v16,%v2,%v14               # way inside of +-3e29: no quotient below the smallest number
    vor    %v9,%v9,%v10
    bne-   %cr7,old
    bf-    26,old
    vand   %v9,%v9,%v11
    vcmpgtuw. %v9,%v9,%v0
    bf     26,no
    vcmpgtfp %v9,%v13,%v3                # A < -2^-16
    vcmpgtfp %v10,%v5,%v12               # B > 2^-16
    li     %r9,0
    vand   %v9,%v9,%v10
    vandc  %v9,%v11,%v9
    vcmpgtuw. %v9,%v9,%v0
    bf-    26,old
    li     %r3,1
    stw    %r9,0(%r8)
    blr
no: li     %r3,0
    blr
old:
    b      a966828
    .balign 128
