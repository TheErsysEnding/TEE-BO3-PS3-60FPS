/* trimspe.S (second form): own code for the job fx_draw_sprite_geo (writes the four corners of one effect sprite, function 2908 of the job).
   It stands at 2f84..3517 of the job.  There the game writes the corners with a dozen function calls and converts the eight picture coordinates one by one; the part "write" does the same
   four numbers at a time, bit for bit the same result.  That makes room for the part "cut" (2ed0 keeps the context in $79):
   an element with a table (made by trimtab.c, 36 unused bytes +e4 of the element definition) gets its corners drawn in to the part of the picture that is not empty:
     +e4  float: margin factor (the job multiplies it with the tangent of half the angle of its camera); its last 8 bits: 7..5 number of brightness levels - 1, 4..0 turn left of the cell number (n cells < 8: 8 / n entries per cell, one per level; n > 8: neighbours share an entry)
          0 = no table, the sprite is written as before
     +e8  8 words: how much is empty at the left, right, top, bottom, in 1/128 of the cell (1 byte each; left + right and top + bottom < 128)
   Level = number of zeros in front of the alpha of the sprite's colour (8 bit): the darker the sprite, the more texels change nothing.
   Place and picture coordinate are cut at the same line, so no pixel moves; only the empty border is not drawn.
   A margin of 3.3 screen pixels stays (the chip reads coarser picture levels for small sprites), measured where the picture is squeezed most:
     z = D.F (D = centre - camera, F = its direction), s = |U.F| + |V.F|, e = s / z, Wu = U - (U.F / z) D, Wv = V - (V.F / z) D, h = |Wu x Wv|
     margin = factor * t * (z + s) (1 + 2 e) sqrt(max(|Wu|^2, |Wv|^2) + |Wu.Wv|) / h      (sprite parallel to the picture: factor * t * z / shorter half axis)
     t = the larger one of tan x and 16/9 tan y (half the angles of the camera, +352 / +356 of its data): 480 pixels / t is the smallest focal length of the picture, whole (16:9 and 4:3), upper / lower half or side by side
   Which sprites: a) parallel to the picture (every normal billboard): depth, soft edge, fading near the camera and fog are the same at all corners;
                  b) any other one without soft edge ($100 = 0) whose corners are all at least 20 units away (no fading near the camera).
   Part of the BO3 PS3 60 FPS patcher. */
    .text
    .align 4
before:
    .long 0                         /* place of the instruction at 2f80 (stays the game's): so the constants below lie on 16 byte borders */
start:
    .set job, before - 0x2f80
    lqd   $20,0($3)
    andi  $22,$3,15
    lqd   $21,16($3)
    ai    $23,$22,-16
    lqd   $30,288($1)               /* U, V: the half axes */
    shlqby $20,$20,$22
    lqd   $31,240($1)
    rotqmby $21,$21,$23
    fa    $88,$87,$85
    lqr   $52,AABB
    fa    $90,$91,$85
    fsmbi $51,0x0f0f
    or    $20,$20,$21               /* P: the centre */
    shufb $53,$87,$89,$52           /* u0 u0 v0 v0   first picture */
    shufb $54,$88,$95,$52           /* u1 u1 v1 v1 */
    shufb $55,$91,$93,$52           /* second picture */
    shufb $56,$90,$97,$52
    lqd   $6,48($79)
    selb  $58,$53,$54,$51           /* u0 u1 v0 v1 */
    rotqby $6,$6,$79                /* element definition */
    selb  $62,$55,$56,$51
    ai    $7,$6,228
    lqd   $8,0($7)
    rotqby $8,$8,$7
    brz   $8,write

    lqd   $9,64($1)                 /* picture A, picture B, weight, columns / rows */
    ila   $48,0x10203
    lqd   $10,80($1)                /* colour: alpha is its last byte */
    ai    $24,$79,56
    rotmi $14,$8,-5
    lqd   $25,0($24)
    shli  $10,$10,24
    rotmi $11,$9,-24
    clz   $10,$10
    shli  $12,$9,8
    andi  $14,$14,7
    rotqby $25,$25,$24              /* camera data: +0 its place, +112 its direction */
    clgt  $15,$10,$14
    rotmi $12,$12,-24
    selb  $10,$10,$14,$15           /* level */
    rot   $11,$11,$8
    rot   $12,$12,$8
    lqd   $26,0($25)
    andi  $11,$11,7
    andi  $12,$12,7
    lqd   $27,16($25)
    a     $11,$11,$10
    a     $12,$12,$10
    lqd   $28,112($25)
    shli  $11,$11,2
    shli  $12,$12,2
    lqd   $29,128($25)
    a     $11,$11,$7
    lqd   $70,352($25)              /* tangent of half the angle: x, y (the camera data stand on a 16 byte border) */
    a     $12,$12,$7
    ai    $11,$11,4
    ai    $12,$12,4
    lqd   $13,0($11)
    andi  $22,$25,15
    lqd   $14,0($12)
    ai    $23,$22,-16
    shlqby $26,$26,$22
    rotqmby $27,$27,$23
    shlqby $28,$28,$22
    rotqmby $29,$29,$23
    or    $26,$26,$27               /* C: place of the camera */
    or    $28,$28,$29               /* F: its direction */
    rotqby $13,$13,$11
    fs    $32,$20,$26               /* D */
    rotqby $14,$14,$12
    fm    $34,$30,$28
    lqr   $16,UNP
    fm    $35,$31,$28
    clgtb $15,$13,$14
    fm    $33,$32,$28
    selb  $13,$13,$14,$15           /* the smaller cut of both pictures, byte by byte */
    rotqbyi $2,$34,4
    shufb $13,$13,$13,$16           /* left right top bottom */
    rotqbyi $3,$34,8
    fa    $34,$34,$2
    rotqbyi $4,$35,4
    ilhu  $46,0x8000
    rotqbyi $5,$35,8
    fa    $35,$35,$4
    rotqbyi $2,$33,4
    fa    $34,$34,$3                /* U.F */
    rotqbyi $3,$33,8
    fa    $33,$33,$2
    fa    $35,$35,$5                /* V.F */
    andc  $36,$34,$46
    fa    $33,$33,$3                /* z */
    andc  $37,$35,$46
    ilhu  $64,0x3f80                /* 1.0 */
    frest $38,$33
    fa    $36,$36,$37               /* s */
    fi    $38,$33,$38
    ilhu  $71,0x3fe3
    rotqbyi $72,$70,4
    iohl  $71,0x8e39                /* 16 / 9 */
    fm    $72,$72,$71
    ilhu  $73,0x3e00                /* 1/8: not less, whatever stands there */
    fcgt  $71,$72,$70
    selb  $70,$70,$72,$71
    fcgt  $71,$73,$70
    selb  $70,$70,$73,$71
    fm    $70,$70,$8                /* margin factor of this camera */
    fm    $39,$34,$38
    fm    $40,$35,$38
    shufb $39,$39,$39,$48
    shufb $40,$40,$40,$48
    fnms  $41,$39,$32,$30           /* Wu */
    fnms  $42,$40,$32,$31           /* Wv */
    fm    $43,$41,$41
    fm    $44,$42,$42
    fm    $45,$41,$42
    rotqbyi $2,$43,4
    rotqbyi $3,$43,8
    rotqbyi $4,$44,4
    fa    $43,$43,$2
    rotqbyi $5,$44,8
    fa    $44,$44,$4
    rotqbyi $2,$45,4
    fa    $43,$43,$3                /* |Wu|^2 */
    rotqbyi $3,$45,8
    fa    $45,$45,$2
    ilhu  $50,0x3f7f
    fa    $44,$44,$5                /* |Wv|^2 */
    iohl  $50,0xf000                /* 1 - 1/4096: room for the rounding of h */
    fa    $45,$45,$3                /* Wu.Wv */
    fcgt  $47,$43,$44
    fm    $49,$43,$44
    andc  $45,$45,$46
    selb  $47,$44,$43,$47
    fm    $49,$49,$50
    fa    $47,$47,$45               /* Q = larger square + |Wu.Wv| */
    fnms  $49,$45,$45,$49           /* h^2 */
    il    $57,0
    fm    $60,$36,$38               /* e */
    fa    $61,$33,$36               /* z + s: depth of the farthest corner */
    fcgt  $57,$49,$57
    fm    $49,$47,$49
    fa    $60,$60,$60
    fs    $63,$33,$36               /* depth of the nearest corner */
    frsqest $59,$49
    fa    $60,$60,$64
    ilhu  $65,0x3d4c
    fi    $59,$49,$59
    fcgt  $65,$65,$36               /* parallel: depth of the corners equal within 0.05 */
    fm    $47,$47,$61
    fcgt  $66,$33,$64
    fm    $60,$60,$70
    ilhu  $67,0x41a0                /* 20.0 */
    and   $65,$65,$66
    fcgt  $67,$63,$67
    ceqi  $68,$100,0                /* no soft edge */
    fm    $59,$59,$47
    and   $67,$67,$68
    or    $65,$65,$67
    and   $65,$65,$57
    fm    $59,$59,$60               /* margin in 1/128 of the cell */
    shufb $65,$65,$65,$48
    cflts $59,$59,0
    ai    $59,$59,1
    shufb $59,$59,$59,$48
    sf    $13,$59,$13
    and   $13,$13,$65               /* any other sprite stays as it is */
    cgti  $49,$13,0
    and   $13,$13,$49
    orx   $49,$13
    brz   $49,write

    sfi   $50,$13,128
    il    $57,-8192                 /* ffffe000: what a half float keeps of a number */
    selb  $50,$13,$50,$51           /* the four new edges in 1/128 of the cell: left right top bottom */
    and   $53,$53,$57
    csflt $50,$50,7
    and   $54,$54,$57
    and   $55,$55,$57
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

write:                              /* $20 centre, $30 U, $31 V, $58 u0 u1 v0 v1 of the first picture, $62 of the second */
    ilhu  $6,0x8000
    fs    $32,$20,$30
    a     $10,$58,$58
    fa    $33,$20,$30
    a     $11,$62,$62
    il    $7,-16384
    xor   $10,$10,$6
    xor   $11,$11,$6
    il    $8,16383
    rotmai $10,$10,-14
    rotmai $11,$11,-14
    ila   $9,0xc000
    fa    $34,$32,$31               /* corner 0: P - U + V */
    fs    $35,$32,$31               /* corner 1: P - U - V */
    rotmai $14,$58,-16
    fs    $36,$33,$31               /* corner 2: P + U - V */
    fa    $37,$33,$31               /* corner 3: P + U + V */
    rotmai $15,$62,-16
    cgt   $12,$10,$7
    cgt   $13,$11,$7
    selb  $10,$7,$10,$12
    selb  $11,$7,$11,$13
    cgt   $12,$10,$8
    cgt   $13,$11,$8
    selb  $10,$10,$8,$12
    selb  $11,$11,$8,$13
    and   $10,$10,$8
    lqr   $16,P01
    and   $11,$11,$8
    lqr   $17,P23
    selb  $10,$10,$14,$9            /* half floats in the low 16 bits: u0 u1 v0 v1 */
    lqd   $2,112($1)                /* word for +28 */
    selb  $11,$11,$15,$9
    lqd   $3,80($1)                 /* colour, for +16 */
    shli  $5,$94,24
    cbd   $6,1($1)
    shufb $38,$10,$11,$16           /* (u0 v1) (u0' v1') (u0 v0) (u0' v0'): corners 0 and 1 */
    cbd   $7,2($1)
    shufb $39,$10,$11,$17           /* (u1 v0) (u1' v0') (u1 v1) (u1' v1'): corners 2 and 3 */
    lqd   $4,96($1)                 /* word for +32 */
    shufb $5,$92,$5,$6
    shufb $2,$2,$3,$52
    cwd   $6,4($1)
    shufb $5,$100,$5,$7
    rotqbyi $2,$2,12                /* . . (word +28) (colour) */
    ori   $5,$5,255
    ilhu  $40,49024                 /* bf800000, for +12 */
    shufb $4,$5,$4,$6               /* (word +32) (word +36) . . */
    fsmbi $41,0x000f
    fsmbi $42,0x00ff
    il    $43,4
next:
    selb  $44,$34,$40,$41           /* x y z -1 */
    cdd   $47,0($86)
    selb  $45,$38,$2,$42
    cdd   $49,8($86)
    ai    $50,$86,8
    rotqbyi $45,$45,12              /* colour, first, second picture, word +28 */
    lqd   $53,0($86)
    shufb $53,$44,$53,$47
    rotqbyi $44,$44,8
    stqd  $53,0($86)
    lqd   $53,0($50)
    shufb $53,$44,$53,$49
    stqd  $53,0($50)
    lqd   $53,16($86)
    shufb $53,$45,$53,$47
    rotqbyi $45,$45,8
    stqd  $53,16($86)
    lqd   $53,16($50)
    shufb $53,$45,$53,$49
    stqd  $53,16($50)
    lqd   $53,32($86)
    shufb $53,$4,$53,$47
    stqd  $53,32($86)
    rotqbyi $38,$38,8
    ori   $34,$35,0
    rotqbyi $39,$39,8
    ori   $35,$36,0
    ai    $43,$43,-1
    ori   $36,$37,0
    selb  $38,$38,$39,$42
    ai    $86,$86,40
    brnz  $43,next
    il    $86,640                   /* the end of the function wants it */
    br    job+0x3518
    .align 4
AABB: .long 0x00010203,0x00010203,0x10111213,0x10111213
UNP:  .long 0x80808000,0x80808001,0x80808002,0x80808003
P01:  .long 0x02030e0f,0x12131e1f,0x02030a0b,0x12131a1b
P23:  .long 0x06070a0b,0x16171a1b,0x06070e0f,0x16171e1f
end:
