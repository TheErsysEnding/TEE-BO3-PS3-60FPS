/* Addition to the job program that computes the bone matrices (r_model_skin).
 * Besides the matrices in graphics memory it writes them a second time into main memory, there as ready graphics commands
 * ("load 8 vertex constants" per 128 bytes, "return" after the last piece). The drawing jobs then only have to call them.
 * Lies in a function of the program that nothing calls. Addresses inside the program count from its first byte (it runs at 0x4000).
 *   piece k of 144 bytes: { return if it is the first one of a model, 0, load command, 8 * k } + 32 words of matrices */
        .text
        .global skin_part, skin_put
/* called after each model instead of the function that gives its scratch memory back (goes on there): $97 matrices of the figure, $84 start of this model in them, $87 = 3 * bones */
skin_part:
        rotmi   $4,$84,-7
        a       $3,$97,$84
        mpyi    $4,$4,144
        ila     $5,OUT
        a       $4,$4,$5
        ai      $5,$87,7
        rotmi   $5,$5,-3
        lqr     $6,head
        brz     $5,3f
        lqr     $7,step
        fsmbi   $8,0x0fff
1:      lqd     $9,0($3)
        lqd     $10,16($3)
        lqd     $11,32($3)
        lqd     $12,48($3)
        lqd     $13,64($3)
        lqd     $14,80($3)
        lqd     $15,96($3)
        lqd     $16,112($3)
        stqd    $6,0($4)
        a       $6,$6,$7
        stqd    $9,16($4)
        and     $6,$6,$8
        stqd    $10,32($4)
        ai      $3,$3,128
        stqd    $11,48($4)
        ai      $5,$5,-1
        stqd    $12,64($4)
        stqd    $13,80($4)
        stqd    $14,96($4)
        stqd    $15,112($4)
        stqd    $16,128($4)
        ai      $4,$4,144
        brnz    $5,1b
        lqr     $6,head
        stqd    $6,0($4)
3:      ai      $3,$1,32
        br      NEXT
/* called instead of the transfer at the end: $3 $4 $5 = target, source, size of the original transfer, $94 first offset, $83 size */
skin_put:
        stqd    $0,16($1)
        stqd    $1,-32($1)
        ai      $1,$1,-32
        brsl    $0,DMAPUT
        brz     $83,2f
        lqr     $5,CTX
        ai      $4,$5,360
        lqd     $3,0($4)
        rotqby  $3,$3,$4
        ilhu    $6,0x000c
        iohl    $6,0xa508
        a       $3,$3,$6
        brsl    $0,READWORD
        ilhu    $6,ROOM@h
        iohl    $6,ROOM@l
        a       $3,$3,$6
        rotmi   $4,$94,-7
        mpyi    $4,$4,144
        a       $3,$3,$4
        ai      $5,$83,127
        rotmi   $5,$5,-7
        mpyi    $5,$5,144
        ai      $5,$5,16
        ila     $4,OUT
        brsl    $0,DMAPUT
2:      ai      $1,$1,32
        lqd     $0,16($1)
        bi      $0
        .balignl 16,0x40200000
head:   .long   0x00020000, 0, 0x00841efc, 0
step:   .long   0, 0, 0, 8
