/* copy.S: the copy loop of r_shaderpatch_ps3 (4100: $3 target, $4 source, $5 bytes; copies whole units of 16 bytes).
   The old loop takes 28 cycles for every 16 bytes: one load, one store, a compare and a jump without a hint.  A pixel program of the game (about 2000 bytes) is copied with it 560 times per picture.
   New: 128 bytes in 18 cycles.  Lies in the function 5900 that nobody calls (a checksum); word 4100 (andi $5,$5,-16) jumps here.
   A target that lies less than 272 bytes behind its source (never seen) and everything below 128 bytes still goes through the old loop.  The registers 2 to 6 are the same as before at the end, 7 to 16 are changed (free by the calling rules). */
    .text
    .globl newcopy
newcopy:
    andi   $5,$5,-16
    hbrr   2f,1f
    sf     $6,$4,$3                    /* distance target - source, a target in front of the source is a huge number */
    lnop
    clgti  $8,$5,127
    lnop
    clgti  $7,$6,271
    lnop
    and    $7,$7,$8
    brz    $7,9f
    .balign 8
1:  nop
    hbrr   2f,1b
    ai     $3,$3,128
    lqd    $9,0($4)
    ai     $5,$5,-128
    lqd    $10,16($4)
    nop
    lqd    $11,32($4)
    clgti  $7,$5,127
    lqd    $12,48($4)
    nop
    lqd    $13,64($4)
    nop
    lqd    $14,80($4)
    nop
    lqd    $15,96($4)
    nop
    lqd    $16,112($4)
    nop
    stqd   $9,-128($3)
    ai     $4,$4,128
    stqd   $10,-112($3)
    nop
    stqd   $11,-96($3)
    nop
    stqd   $12,-80($3)
    nop
    stqd   $13,-64($3)
    nop
    stqd   $14,-48($3)
    nop
    stqd   $15,-32($3)
    ori    $2,$16,0
    stqd   $16,-16($3)
    nop
2:  brnz   $7,1b
    il     $6,-1
    brz    $5,5f
    nop
    hbrr   4f,3f
    .balign 8
3:  ai     $5,$5,-16
    lqd    $2,0($4)
    ai     $4,$4,16
    lnop
    ai     $3,$3,16
    lnop
    nop
    stqd   $2,-16($3)
    nop
4:  brnz   $5,3b
5:  ori    $5,$4,0
    bi     $0
9:  br     a4104                       /* the rest of the old function: $5 is rounded already */
newend:
    .globl newend
