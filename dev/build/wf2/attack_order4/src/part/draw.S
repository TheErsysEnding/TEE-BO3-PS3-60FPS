/* draw.S - the change of the drawing job r_draw_lit: the draw of one skinned surface. Replaces the 225 instructions of the game at 1584c..15bd0 (14 words of commands
 * written in five steps) by a shorter form, and uses the rest of the place (and 19 words of a function that nobody calls, 1f9fc) for the own index lists of the figures (cull.c):
 * pre   is called instead of the function that draws one surface with bones (15570). It reads the word of the surface in the table that the bone jobs fill. If nothing is left of the surface, it goes back at once:
 *       no bones, no state, no call for the chip (every jump in the command stream costs the chip 0.9 microseconds, a surface that cannot be seen cost it four of them and 700 words).
 * hook  is called instead of the function that writes the index commands (11218): it gives that function the new list (address and number of triangles stand in the 32 bytes where the ready commands begin; the number is in front of them, the chip never sees it).
 *       If the word was not there yet, it writes one word, a call of the word in the table: the chip reads it later, when all jobs are finished.
 * All this only if
 *  - this is the job of the opaque lit step (byte 19 of the command = 2) or of the weapon in front of it (13: the same camera, only the near plane is another one),
 *  - the list of this picture is complete (line HEAD: picture of the list = picture with finished camera = number of this picture, state without 1 and 2),
 *  - the camera that the lists were made for (copy behind the line HEAD) is the one of this job (all 64 bytes of the matrix and the eye are compared),
 *  - the material leaves out back sides (bits c000 of the state = 8000; the state is set in front of the loop over the surfaces and does not change in it).
 * In all other cases the game's own function writes the whole list. Addresses count from the first byte of the program (it runs at 0x4000).
 * $80 command context (+4 end, +8 write position, +12 function that makes room), $83 local copy of the surface, $84 state, $86 local copy of its buffers, $99 fd, 928($1) in front of pre: key of the draw (low 16 bits of word 1: place of the surface / 4)
 * words of the table (one for every 32 bytes behind fd), low 4 bits: 0 = not known yet (20000 = return), or written by an older version of the bone job: the chip follows it; 8 = jump to the ready commands; c = jump to a return, nothing left */
        .text
        .global draw14, hook, pre, view
/* the last three words of "call" */
call3:  shufb   $15,$19,$15,$26                 /* 15840: the lead's code ends here with empty instructions */
        stqd    $15,0($13)
        bi      $0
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
/* $3 = four addresses for the function of the game (the last one = state), $4 = the surface in the list of the job: both stay */
pre:    lqr     $6,view
        clgti   $7,$6,1
        brnz    $7,first
1:      il      $9,0
        brz     $6,2f
        shlqbyi $10,$3,12
        il      $8,1160
        a       $11,$10,$8
        lqx     $12,$10,$8
        rotqby  $12,$12,$11
        rotmi   $12,$12,-14
        andi    $12,$12,3
        ceqi    $12,$12,2
        brz     $12,2f                          /* this material shows its back sides, too */
        lqd     $13,928($1)
        rotqbyi $13,$13,4
        shli    $13,$13,16
        rotmi   $13,$13,-19
        lqr     $14,tab
        shli    $13,$13,2
        a       $11,$13,$14
        stqr    $11,slot
        ai      $12,$1,-16                      /* the place below the stack is free */
        il      $13,16
        brsl    $15,get
        lqd     $9,-16($1)
        rotqby  $9,$9,$11
        andi    $10,$9,4
        binz    $10,$0                          /* nothing left of this surface */
2:      stqr    $9,word
        br      DRAW

/* $3 state, $4 and $5 for the function of the game: $4 = { command context, index address with the bit "main memory" }, $5 = { triangles, first index, 5, - } */
hook:   lqr     $6,word
        lqr     $11,slot
        brz     $6,INDEX
        andi    $7,$6,8
        brz     $7,call
        ilhu    $8,0x1000
        a       $11,$6,$8                       /* 8 behind the start: triangles, 0; 41714, 0, 8181c, address, type, 41808 */
        ai      $12,$1,-32
        il      $13,32
        brsl    $15,get
        lqd     $6,-32($1)
        lqd     $7,-16($1)
        brz     $6,INDEX                        /* the whole list of the game */
        lqd     $8,0($5)
        cdd     $9,0($5)
        shufb   $8,$6,$8,$9                     /* triangles, first index 0 */
        stqd    $8,0($5)
        rotqbyi $7,$7,4
        ilhu    $8,0x8000
        or      $7,$7,$8
        lqd     $8,0($4)
        cwd     $9,4($4)
        shufb   $8,$7,$8,$9
        stqd    $8,0($4)
        br      INDEX
/* not known yet: "call the word in the table" */
call:   ai      $13,$80,8
        ai      $14,$80,4
        lqd     $15,0($13)
        lqd     $16,0($14)
        rotqby  $17,$15,$13
        rotqby  $18,$16,$14
        ai      $19,$17,4
        clgt    $20,$19,$18
        brnz    $20,INDEX                       /* no room for one word: the function of the game makes some */
        ilhu    $21,0xd000
        a       $21,$21,$11
        ai      $21,$21,2
        lqd     $24,0($17)
        cwd     $25,0($17)
        shufb   $24,$21,$24,$25
        stqd    $24,0($17)
        cwd     $26,0($13)
        br      call3

/* first figure of this job: is the table valid for it? view: address of the view -> 1 or 0 */
first:  lqr     $8,CMD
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
        ai      $12,$1,-240
        il      $13,16
        brsl    $15,get                         /* number of the picture */
        lqr     $16,POOL
        ilhu    $17,HEAD@h
        iohl    $17,HEAD@l
        a       $11,$16,$17
        ai      $12,$1,-224
        il      $13,208
        brsl    $15,get                         /* line HEAD and the camera of the lists */
        il      $18,0x2000                      /* TABLE - HEAD */
        a       $18,$18,$11
        stqr    $18,tab
        lqd     $19,-240($1)
        lqd     $20,-224($1)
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
        ai      $24,$1,-96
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
        br      first2
first3: sfi     $6,$7,0
        stqr    $6,view
        br      1b
        .balignl 16,0x40200000
w0:     .long   0x00040908, 0x00000505, 0x0004090c, 0x80000000
w1:     .long   0x00041ff8, 0, 0x00041778, 0x00010844
w2:     .long   0x000416b8, 0, 0x0004177c, 0x00010847
w3:     .long   0x000416bc, 0, 0, 0
view:   .long   0, 0, 0, 0                      /* address of the view, set by the start of the job (132c); then 1 = use the table, 0 = do not */
tab:    .long   0, 0, 0, 0                      /* address of the table */
slot:   .long   0, 0, 0, 0                      /* address of the word of this surface */
word:   .long   0, 0, 0, 0                      /* the word, 0 = use the whole list */
draw_end:

        .section .more,"ax"                     /* 1f9fc..1fa48: rest of a function that nobody calls */
/* loads $13 bytes from the address $11 (rounded down to 16) to $12 and waits; return address in $15, changes only $2 */
get:    andi    $2,$11,-16
        wrch    $ch16,$12
        wrch    $ch18,$2
        il      $2,0
        wrch    $ch17,$2
        wrch    $ch19,$13
        il      $2,1
        wrch    $ch20,$2
        il      $2,0x40
        wrch    $ch21,$2
        il      $2,2
        wrch    $ch22,$2
        wrch    $ch23,$2
        rdch    $2,$ch24
        bi      $15
first2: ceqi    $30,$30,15
        and     $7,$7,$30
        br      first3
more_end:
