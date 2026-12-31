/* stamp.S - for a job that wants to use the bones of a figure while other jobs of the picture still run (first user: the shadow lists):
 * puts the bone commands of the job r_model_skin like before and then, when the matrices and the commands of this job are complete in main memory, writes the number of the
 * picture (fd + ca60c) into the second word of the first piece of every surface:  pool + 379b04 + o / 8 * 9   (o = offset of the matrices of the surface, a multiple of 80 hex).
 * Whoever reads the number of its own picture there may read the matrices and the commands. The chip never reads that word: it stands behind the jump back (00020000) of the piece before.
 * The jump back behind the last piece goes out as ONE word, not as 16 bytes like before: the other 12 bytes belong to the first piece of the next figure, whose job may have finished earlier (its number would be lost).
 * Called at 22f8 instead of the transfer function with the same values: $3 target, $4 = OUT, $5 bytes = pieces * 144 + 16 (at least one piece). Uses only registers that a called function may change.
 * Addresses inside the program count from its first byte (it runs at 0x4000). */
        .text
        .global stamp_put
stamp_put:
        stqd    $0,16($1)
        stqd    $1,-80($1)
        ai      $1,$1,-80
        lqr     $6,CTX
        ai      $7,$6,360
        lqd     $8,0($7)
        rotqby  $8,$8,$7                /* fd */
        ilhu    $9,0x000c
        iohl    $9,0xa600
        a       $8,$8,$9
        ai      $9,$1,64
        il      $10,0
        il      $11,16
        il      $12,0x40
        ai      $5,$5,-16               /* without the jump back */
        stqd    $3,32($1)
        stqd    $5,48($1)
        wrch    $ch16,$9                /* the number of the picture is fetched while the commands go out (same tag 0, the function waits for both) */
        wrch    $ch17,$10
        wrch    $ch18,$8
        wrch    $ch19,$11
        wrch    $ch20,$10
        wrch    $ch21,$12
        brsl    $0,DMAPUT
        lqd     $3,64($1)
        lqd     $7,32($1)
        lqd     $8,48($1)
        cwd     $13,4($1)
        rotqbyi $3,$3,12
        ila     $4,OUT
        il      $10,0
        il      $9,4
        il      $11,0x22                /* put with fence */
1:      lqd     $5,0($4)
        ai      $8,$8,-144
        ai      $15,$7,4
        rotqbyi $6,$5,12                /* number of the first constant: 0 = first piece of a surface */
        shufb   $5,$3,$5,$13
        ai      $14,$4,4
        brnz    $6,2f
        stqd    $5,0($4)
        wrch    $ch16,$14
        wrch    $ch17,$10
        wrch    $ch18,$15
        wrch    $ch19,$9
        wrch    $ch20,$10
        wrch    $ch21,$11
2:      ai      $4,$4,144
        ai      $7,$7,144
        brnz    $8,1b
        wrch    $ch16,$4                /* the jump back: first word of what the job has behind its last piece */
        wrch    $ch17,$10
        wrch    $ch18,$7
        wrch    $ch19,$9
        wrch    $ch20,$10
        wrch    $ch21,$11
        il      $2,1
        il      $3,2
        wrch    $ch22,$2
        wrch    $ch23,$3
        rdch    $2,$ch24
        ai      $1,$1,80
        lqd     $0,16($1)
        bi      $0
