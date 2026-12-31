/* draw.S - the change of the drawing job r_draw_lit: the draw of one skinned surface. Replaces the 225 instructions of the game at 1584c..15bd0 (14 words of commands
 * written in five steps) by a shorter form, and uses the rest of the place for "hook", which is called instead of the function that writes the index commands (11218):
 * a surface whose back sides are left out gets only one word, a call of the table that the bone job has filled (cull.c), if
 *  - this is the job of the opaque lit step (byte 19 of the command = 2) or of the weapon in front of it (13: the same camera, only the near plane is another one),
 *  - the list of this picture is complete (line HEAD: picture of the list = picture with finished camera = number of this picture, state without 1 and 2),
 *  - the camera that the lists were made for (copy behind the line HEAD) is the one of this job (all 64 bytes of the matrix and the eye are compared).
 * In all other cases the game's own function writes the whole list. Addresses count from the first byte of the program (it runs at 0x4000).
 * $80 command context (+4 end, +8 write position, +12 function that makes room), $83 local copy of the surface, $84 state, $86 local copy of its buffers, $99 fd, 1840($1) key of the draw (low 16 bits: place of the surface / 4) */
        .text
        .global draw14, hook, view
        .long   0x40200000, 0x40200000, 0x40200000      /* 15840: the lead's code ends here with empty instructions */
draw14: ai      $81,$80,8
        ai      $82,$80,4
        lqd     $10,0($81)
        lqd     $8,0($82)
        rotqby  $9,$10,$81
        rotqby  $3,$8,$82
        ai      $7,$9,64
        clgt    $2,$7,$3
        brz     $2,1f
        ai      $57,$80,12
        ori     $3,$80,0
        il      $4,16
        lqd     $56,0($57)
        rotqby  $55,$56,$57
        bisl    $0,$55
        brnz    $3,DONE
1:      lqd     $30,64($83)                     /* word 0: 0 = other way in the vertex program, word 1: first corner in the weights */
        lqd     $29,48($86)                     /* word 3: address of the weights */
        lqr     $53,FLAG
        ceqi    $54,$30,0
        rotqbyi $11,$30,4
        rotqbyi $12,$29,12
        sf      $44,$54,$53
        shli    $13,$11,3
        cwd     $20,4($1)
        a       $14,$12,$13
        lqr     $16,w0
        ai      $15,$14,4
        lqr     $17,w1
        lqr     $18,w2
        lqr     $19,w3
        shufb   $17,$44,$17,$20
        shufb   $18,$14,$18,$20
        shufb   $19,$15,$19,$20
        lqd     $10,0($81)
        rotqby  $9,$10,$81
        fsmbi   $22,0xffff
        andi    $21,$9,15
        sfi     $21,$21,0
        rotqmby $22,$22,$21                     /* ones from the write position on */
        rotqby  $16,$16,$21
        rotqby  $17,$17,$21
        rotqby  $18,$18,$21
        rotqby  $19,$19,$21
        lqd     $23,0($9)
        lqd     $24,64($9)
        selb    $23,$23,$16,$22
        selb    $25,$16,$17,$22
        selb    $26,$17,$18,$22
        selb    $27,$18,$19,$22
        selb    $24,$19,$24,$22
        stqd    $23,0($9)
        stqd    $25,16($9)
        stqd    $26,32($9)
        stqd    $27,48($9)
        stqd    $24,64($9)
        ai      $28,$9,56
        cwd     $31,8($80)
        lqd     $32,0($81)
        shufb   $32,$28,$32,$31
        stqd    $32,0($81)
        br      DONE
/* $3 state, $4 and $5 for the function of the game */
hook:   lqr     $6,view
        clgti   $7,$6,1
        brz     $7,3f
        /* first figure of this job: is the table valid for it? */
        ai      $1,$1,-192
        lqr     $8,CMD
        ai      $9,$8,16
        lqd     $10,0($9)
        rotqby  $10,$10,$9
        andi    $10,$10,255
        ceqi    $7,$10,2                        /* step */
        ceqi    $10,$10,13
        or      $7,$7,$10
        ilhu    $11,0x000c
        iohl    $11,0xa600
        a       $11,$99,$11
        ai      $12,$1,32
        il      $13,16
        brsl    $14,get                         /* number of the picture */
        lqr     $15,POOL
        ilhu    $16,HEAD@h
        iohl    $16,HEAD@l
        a       $11,$15,$16
        ai      $12,$1,16
        brsl    $14,get                         /* state of the list */
        ilhu    $17,(TABLE - 0x30000000 + 2)@h
        iohl    $17,(TABLE - 0x30000000 + 2)@l
        a       $17,$15,$17
        stqr    $17,call
        ai      $11,$11,128
        ai      $12,$1,48
        il      $13,80
        brsl    $14,get                         /* camera of the lists */
        wrch    $ch22,$2
        il      $18,2
        wrch    $ch23,$18
        rdch    $18,$ch24
        lqd     $19,32($1)
        lqd     $20,16($1)
        rotqbyi $21,$19,12                      /* picture */
        ceq     $22,$20,$21
        and     $7,$7,$22
        rotqbyi $22,$20,4
        ceq     $22,$22,$21
        and     $7,$7,$22
        rotqbyi $23,$20,8
        ceqi    $23,$23,0
        and     $7,$7,$23
        fsmbi   $30,0xffff
        ai      $24,$1,48
        ai      $25,$6,128
        il      $26,4
4:      lqd     $27,0($24)
        lqd     $28,0($25)
        ceq     $29,$27,$28
        and     $30,$30,$29
        ai      $24,$24,16
        ai      $25,$25,16
        ai      $26,$26,-1
        brnz    $26,4b
        lqd     $27,0($24)                      /* eye: behind the copy of the matrix, +256 of the view */
        lqd     $28,64($25)
        ceq     $29,$27,$28
        and     $30,$30,$29
        gb      $30,$30
        ceqi    $30,$30,15
        and     $7,$7,$30
        sfi     $6,$7,0                         /* 1 or 0 */
        stqr    $6,view
        ai      $1,$1,192
3:      brz     $6,5f
        il      $8,1160
        a       $9,$3,$8
        lqx     $10,$3,$8
        rotqby  $10,$10,$9
        ila     $11,0xc000
        and     $10,$10,$11
        ilh     $12,0
        iohl    $12,0x8000
        ceq     $10,$10,$12
        brz     $10,5f                          /* this material shows its back sides, too */
        ai      $13,$80,8
        ai      $14,$80,4
        lqd     $15,0($13)
        lqd     $16,0($14)
        rotqby  $17,$15,$13
        rotqby  $18,$16,$14
        ai      $19,$17,4
        clgt    $20,$19,$18
        brnz    $20,5f                          /* no room for one word: the function of the game makes some */
        lqd     $21,1840($1)
        rotqbyi $21,$21,4
        ila     $22,0xffff
        and     $21,$21,$22
        rotmi   $21,$21,-3
        lqr     $23,call
        shli    $21,$21,2
        a       $21,$21,$23
        lqd     $24,0($17)
        cwd     $25,0($17)
        shufb   $24,$21,$24,$25
        stqd    $24,0($17)
        lqd     $15,0($13)
        cwd     $26,0($13)
        shufb   $15,$19,$15,$26
        stqd    $15,0($13)
        bi      $0
5:      br      INDEX
/* starts the transfer of $13 bytes from the address $11 to $12; return address in $14, sets $2 = mask */
get:    il      $2,1
        wrch    $ch16,$12
        il      $18,0
        wrch    $ch17,$18
        wrch    $ch18,$11
        wrch    $ch19,$13
        wrch    $ch20,$2
        il      $18,0x40
        shli    $2,$2,1
        wrch    $ch21,$18
        bi      $14
        .balignl 16,0x40200000
w0:     .long   0x00040908, 0x00000505, 0x0004090c, 0x80000000
w1:     .long   0x00041ff8, 0, 0x00041778, 0x00010844
w2:     .long   0x000416b8, 0, 0x0004177c, 0x00010847
w3:     .long   0x000416bc, 0, 0, 0
view:   .long   0, 0, 0, 0                      /* address of the view, set by the start of the job (132c); then 1 = use the table, 0 = do not */
call:   .long   0, 0, 0, 0
draw_end:
