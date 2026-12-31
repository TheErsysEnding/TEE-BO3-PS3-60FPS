/* trimspe.S: own code for the job fx_draw_sprite_geo (writes the four corners of one effect sprite, function 2908 of the job).
   It stands at 30c0..3517 of the job, where the game converts the eight picture coordinates one by one (276 instructions).
   conv: the same conversion, four numbers at a time, bit for bit the same result.  That makes room for
   cut:  reached by the branch at 2f84 (2ed0 keeps the context in $79).  An element with a table (made by trimtab.c, 36 unused bytes +e4 of the element definition)
         gets its corners drawn in to the part of the picture that is not empty:
           +e4  float: margin factor, its last 3 bits: how many cells share one entry (as a power of two);  0 = no table, the sprite is written as before
           +e8  8 words, one per cell: how much is empty at the left, right, top, bottom, in 1/128 of the cell (1 byte each)
         Place and picture coordinate are cut at the same line, so no pixel moves; only the empty border is not drawn.
         A margin of 3 screen pixels stays (the chip reads coarser picture levels for small sprites): factor * depth / shorter half axis.
         Only sprites parallel to the picture plane (every normal billboard): on them depth, soft edge and fading near the camera are the same at all corners,
         so the corners can move without changing them.
   Part of the BO3 PS3 60 FPS patcher. */
    .text
    .align 4
conv:
    .set job, conv - 0x30c0
    lqr   $70,PZ
    lqr   $71,P01
    shufb $2,$87,$91,$70            /* u0 . u0' . */
    lqr   $72,P23
    shufb $3,$89,$93,$70            /* v0 . v0' . */
    ilhu  $6,0x8000
    shufb $4,$88,$90,$70            /* u1 . u1' . */
    il    $7,-16384
    shufb $5,$95,$97,$70            /* v1 . v1' . */
    il    $8,16383
    rotqmbyi $3,$3,-4
    ila   $9,0xc000
    rotqmbyi $5,$5,-4
    or    $2,$2,$3                  /* u0 v0 u0' v0' */
    or    $4,$4,$5                  /* u1 v1 u1' v1' */
    a     $10,$2,$2
    a     $11,$4,$4
    xor   $10,$10,$6
    xor   $11,$11,$6
    rotmai $10,$10,-14
    rotmai $11,$11,-14
    rotmai $14,$2,-16
    rotmai $15,$4,-16
    cgt   $12,$10,$7
    cgt   $13,$11,$7
    selb  $10,$7,$10,$12
    selb  $11,$7,$11,$13
    cgt   $12,$10,$8
    cgt   $13,$11,$8
    selb  $10,$10,$8,$12
    selb  $11,$11,$8,$13
    and   $10,$10,$8
    and   $11,$11,$8
    selb  $10,$10,$14,$9            /* half floats in the low 16 bits */
    selb  $11,$11,$15,$9
    il    $20,20
    shufb $16,$10,$11,$71           /* corner 0: (u0 v1) (u0' v1')   corner 1: (u0 v0) (u0' v0') */
    il    $24,24
    shufb $17,$10,$11,$72           /* corner 2: (u1 v0) (u1' v0')   corner 3: (u1 v1) (u1' v1') */
    cwd   $30,4($86)
    cwd   $31,8($86)
    lqx   $32,$86,$20
    rotqbyi $33,$16,4
    shufb $32,$16,$32,$30
    stqx  $32,$86,$20
    lqx   $34,$86,$24
    shufb $34,$33,$34,$31
    stqx  $34,$86,$24
    cwd   $30,4($99)
    cwd   $31,8($99)
    rotqbyi $35,$16,8
    lqx   $32,$99,$20
    rotqbyi $33,$16,12
    shufb $32,$35,$32,$30
    stqx  $32,$99,$20
    lqx   $34,$99,$24
    shufb $34,$33,$34,$31
    stqx  $34,$99,$24
    cwd   $30,4($96)
    cwd   $31,8($96)
    lqx   $32,$96,$20
    rotqbyi $33,$17,4
    shufb $32,$17,$32,$30
    stqx  $32,$96,$20
    lqx   $34,$96,$24
    shufb $34,$33,$34,$31
    stqx  $34,$96,$24
    cwd   $30,4($92)
    cwd   $31,8($92)
    rotqbyi $35,$17,8
    lqx   $32,$92,$20
    rotqbyi $33,$17,12
    shufb $32,$35,$32,$30
    stqx  $32,$92,$20
    lqx   $34,$92,$24
    il    $86,640                   /* the end of the function wants it */
    shufb $34,$33,$34,$31
    stqx  $34,$92,$24
    br    job+0x3518

cut:                                /* $3 centre, $4 U, $5 place for P + U, $79 context */
    lqd   $6,48($79)
    lqd   $9,64($1)                 /* picture A, picture B, weight, columns / rows */
    rotqby $6,$6,$79                /* element definition */
    ai    $7,$6,228
    lqd   $8,0($7)
    rotqby $8,$8,$7
    brz   $8,plain
    andi  $10,$8,7
    rotmi $11,$9,-24
    shli  $12,$9,8
    sfi   $10,$10,0
    rotmi $12,$12,-24
    rotm  $11,$11,$10
    rotm  $12,$12,$10
    andi  $11,$11,7
    andi  $12,$12,7
    shli  $11,$11,2
    shli  $12,$12,2
    a     $11,$11,$7
    a     $12,$12,$7
    ai    $11,$11,4
    ai    $12,$12,4
    lqd   $13,0($11)
    lqd   $14,0($12)
    rotqby $13,$13,$11
    rotqby $14,$14,$12
    clgtb $15,$13,$14
    lqr   $16,UNP
    selb  $13,$13,$14,$15           /* the smaller cut of both pictures, byte by byte */
    lqd   $20,0($3)
    shufb $13,$13,$13,$16           /* left right top bottom */
    lqd   $21,16($3)
    andi  $22,$3,15
    ai    $24,$79,56
    ai    $23,$22,-16
    lqd   $25,0($24)
    shlqby $20,$20,$22
    rotqmby $21,$21,$23
    rotqby $25,$25,$24              /* camera data: +0 its place, +112 its direction */
    or    $20,$20,$21               /* centre */
    lqd   $26,0($25)
    andi  $22,$25,15
    lqd   $27,16($25)
    ai    $23,$22,-16
    lqd   $28,112($25)
    lqd   $29,128($25)
    shlqby $26,$26,$22
    rotqmby $27,$27,$23
    shlqby $28,$28,$22
    rotqmby $29,$29,$23
    lqd   $30,288($1)               /* U */
    or    $26,$26,$27
    lqd   $31,240($1)               /* V */
    or    $28,$28,$29               /* direction */
    fs    $32,$20,$26
    fm    $34,$30,$28
    fm    $35,$31,$28
    fm    $36,$30,$30
    fm    $37,$31,$31
    fm    $33,$32,$28
    rotqbyi $38,$34,4
    rotqbyi $39,$34,8
    fa    $34,$34,$38
    rotqbyi $40,$35,4
    fa    $34,$34,$39               /* U . direction */
    rotqbyi $41,$35,8
    fa    $35,$35,$40
    rotqbyi $42,$36,4
    fa    $35,$35,$41               /* V . direction */
    rotqbyi $43,$36,8
    fa    $36,$36,$42
    rotqbyi $38,$37,4
    fa    $36,$36,$43               /* |U|^2 */
    rotqbyi $39,$37,8
    fa    $37,$37,$38
    rotqbyi $40,$33,4
    fa    $37,$37,$39               /* |V|^2 */
    rotqbyi $41,$33,8
    fa    $33,$33,$40
    ilhu  $46,0x8000
    fa    $33,$33,$41               /* depth of the centre */
    andc  $34,$34,$46
    andc  $35,$35,$46
    fcgt  $43,$36,$37
    fa    $34,$34,$35
    selb  $36,$36,$37,$43
    ilhu  $45,0x3d4c
    frsqest $42,$36
    ilhu  $64,0x3f80                /* 1.0 */
    fi    $42,$36,$42
    fcgt  $45,$45,$34               /* parallel to the picture: depth of the corners equal within 0.05 */
    fcgt  $44,$33,$64
    fm    $47,$33,$42
    and   $45,$45,$44
    ila   $48,0x10203
    fm    $47,$47,$8                /* margin in 1/128 of the cell */
    shufb $45,$45,$45,$48
    cflts $47,$47,0
    ai    $47,$47,1
    shufb $47,$47,$47,$48
    sf    $13,$47,$13
    and   $13,$13,$45               /* any other sprite stays as it is */
    cgti  $49,$13,0
    and   $13,$13,$49
    orx   $49,$13
    brz   $49,plain
    sfi   $50,$13,128
    fsmbi $51,0x0f0f
    lqr   $52,AABB
    selb  $50,$13,$50,$51           /* the four new edges in 1/128 of the cell: left right top bottom */
    csflt $50,$50,7
    fa    $88,$87,$85
    fa    $90,$91,$85
    il    $57,-8192                 /* ffffe000: what a half float keeps of a number */
    shufb $53,$87,$89,$52           /* u0 u0 v0 v0 */
    shufb $55,$91,$93,$52
    shufb $54,$88,$95,$52           /* u1 u1 v1 v1 */
    shufb $56,$90,$97,$52
    and   $53,$53,$57
    and   $55,$55,$57
    and   $54,$54,$57
    and   $56,$56,$57
    fs    $54,$54,$53               /* width and height of the cell, first and second picture */
    fs    $56,$56,$55
    fma   $58,$50,$54,$53
    and   $58,$58,$57               /* new picture coordinates: numbers a half float can hold */
    frest $60,$54
    fi    $60,$54,$60
    fnms  $61,$60,$54,$64
    fma   $60,$61,$60,$60
    fs    $59,$58,$53
    fm    $59,$59,$60               /* the same edges as part of the old sprite */
    il    $63,4096
    fma   $62,$59,$56,$55
    a     $62,$62,$63
    and   $62,$62,$57               /* second picture: nearest half float */
    rotqbyi $65,$59,4
    fa    $66,$59,$65
    fs    $67,$65,$59
    fs    $66,$66,$64
    shufb $70,$67,$67,$48
    rotqbyi $71,$67,8
    shufb $68,$66,$66,$48
    rotqbyi $69,$66,8
    shufb $71,$71,$71,$48
    shufb $69,$69,$69,$48
    fma   $20,$30,$68,$20           /* new centre and half axes */
    fm    $30,$30,$70
    fma   $20,$31,$69,$20
    fm    $31,$31,$71
    stqd  $30,288($1)
    fs    $72,$20,$30
    fa    $73,$20,$30
    stqd  $31,240($1)
    stqd  $72,224($1)
    stqd  $73,208($1)
    ori   $87,$58,0
    rotqbyi $88,$58,4
    rotqbyi $89,$58,8
    rotqbyi $95,$58,12
    ori   $91,$62,0
    rotqbyi $90,$62,4
    rotqbyi $93,$62,8
    rotqbyi $97,$62,12
    br    job+0x2f94
plain:
    brsl  $0,job+0x168
    br    job+0x2f88
    .align 4
PZ:   .long 0x00010203,0x80808080,0x10111213,0x80808080
P01:  .long 0x02031617,0x0a0b1e1f,0x02030607,0x0a0b0e0f
P23:  .long 0x12130607,0x1a1b0e0f,0x12131617,0x1a1b1e1f
UNP:  .long 0x80808000,0x80808001,0x80808002,0x80808003
AABB: .long 0x00010203,0x00010203,0x10111213,0x10111213
end:
