/* near.S: drawing order of the figures in the lit pass (list 2 = movable models and figures).
 * The game sorts this list by a key of 64 bits: sort key (6 bits), prepass (2), kind (4: 5 = movable model, 7 = figure; 6 and 8 = the same without its own light entry), light, material ...
 * So all movable models are drawn before the figures and the figures in the order of their materials. The figures are not in the depth pass, so everything that is drawn too early is calculated in vain.
 * Here a figure gets another sort key: its class by the distance between the middle of its box and the eye (level distance): below 35, 60, 120 units, farther.
 * NEARW = 0: as the game; 1: movable models first (as the game), then the figures from near to far (sort key 4 to 7); 2: figures from near to far, then the movable models (sort key 0 to 3).
 * The two drawing jobs do not read these 6 bits, only the sorting and the splitting of the lists do (they split at 16 and above).
 * Called instead of 415744 (adds one key to a list) at the three places of 416074 where the surfaces of a figure are added:
 * r3 = place of the key, r4 = number of the list in the two arrays, r5, r6 = the two arrays of the lists, r17 = the thing in the scene (+52 and +64: corners of its box). */
        .text
        .globl so_near
so_near:
        lis     10,NEARW@ha
        cmpwi   4,0                     /* number 0 here = list 2, what is drawn solid (3e80a8) */
        lwz     0,NEARW@l(10)
        ld      7,0(3)
        cmpwi   1,0,0
        bne     9f                      /* another list */
        beq     1,9f                    /* switched off */
        rldicl  8,7,6,58                /* sort key */
        rldicl  9,7,12,60               /* kind */
        cmpwi   8,4
        addi    9,9,-7
        cmplwi  1,9,1
        bne     9f                      /* only the usual ones; 9 = surfaces that have to come later, 56 = transparent */
        bgt     1,9f                    /* no figure */
        lis     11,0xe1
        lwz     11,-0x41a8(11)          /* e0be58: block of the picture */
        lis     9,limits@ha
        addi    9,9,limits@l
        addis   11,11,8                 /* + 85100: eye of its first camera */
        lfs     0,52(17)
        lfs     1,64(17)
        lfs     2,0x5100(11)
        lfs     3,56(17)
        lfs     4,68(17)
        lfs     5,0x5104(11)
        fadds   0,0,1
        fadds   2,2,2
        lfs     6,0(9)
        fadds   3,3,4
        fadds   5,5,5
        lfs     7,4(9)
        fsubs   0,0,2                   /* twice the distance */
        fsubs   3,3,5
        fmuls   0,0,0
        lfs     8,8(9)
        fmadds  0,3,3,0                 /* four times its square */
        cmpwi   0,2
        li      8,0
        beq     1f
        li      8,4
1:      fcmpu   1,0,6
        fcmpu   6,0,7
        fcmpu   7,0,8
        blt     1,2f
        addi    8,8,1
        blt     6,2f
        addi    8,8,1
        blt     7,2f
        addi    8,8,1
2:      rldimi  7,8,58,0
        std     7,0(3)
9:      b       a415744
limits: .float  4900, 14400, 57600      /* 4 x 35, 60, 120 squared */
