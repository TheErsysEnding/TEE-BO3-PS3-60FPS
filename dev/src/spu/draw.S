/* Changed part of the job programs that write the drawing commands (r_draw_lit and r_draw_depth have the same function).
 * A part of a figure gets its bones with one call of the ready commands of the bone job instead of a texture;
 * models with more than 122 bones keep the texture, and all of them do while the limit of the command memory is not ROOM
 * (the main program sets the old limit when it meets a vertex program it cannot change). The answer goes into bit 1 of the branch bits for the vertex program.
 * $81 part entry (word 0 = offset of the matrices, byte 13 = number of bones), $84 state (+160 command context) */
        .text
        .global bones, bones_end, bits, bits_end
        .space  BONES & 15                      /* the section starts at a multiple of 16 */
bones:  lqd     $13,160($84)
        rotqby  $80,$13,$84
        ai      $82,$80,8
        ai      $6,$80,4
        lqd     $10,0($82)
        lqd     $8,0($6)
        rotqby  $9,$10,$82
        rotqby  $3,$8,$6
        ai      $7,$9,32
        clgt    $2,$7,$3
        brz     $2,1f
        ai      $57,$80,12
        ori     $3,$80,0
        il      $4,8
        lqd     $56,0($57)
        rotqby  $55,$56,$57
        bisl    $0,$55
        brnz    $3,DONE
1:      lqd     $12,0($81)
        ai      $20,$81,13
        rotqby  $85,$12,$81                     /* offset of the matrices, multiple of 128 */
        lqd     $14,0($20)
        ai      $21,$81,10
        lqr     $15,POOL                        /* command memory of this picture */
        lqr     $58,TABLE                       /* shared values of the drawing jobs, +608 = limit of the command memory */
        rotqby  $14,$14,$21
        rotmi   $16,$85,-7
        ilhu    $60,ROOM@h
        lqd     $59,608($58)
        iohl    $60,ROOM@l
        andi    $14,$14,255
        lqr     $11,DESC
        rotqby  $59,$59,$58
        clgti   $14,$14,122                     /* all ones: too many bones for the constants */
        ceq     $59,$59,$60
        mpyi    $16,$16,144
        ilhu    $17,CALLOFF@h
        a       $15,$15,$16
        iohl    $17,CALLOFF@l
        ai      $4,$11,8
        a       $15,$15,$17                     /* call command */
        orc     $14,$14,$59
        lqd     $5,0($4)
        cwd     $22,4($1)
        rotqby  $5,$5,$4
        ilhu    $35,0x7fff
        lqr     $18,old0
        iohl    $35,0xffff
        lqr     $19,old1
        and     $5,$5,$35
        fsmbi   $24,0
        a       $5,$5,$85                       /* texture address as before */
        cwd     $23,0($1)
        il      $25,2
        shufb   $18,$5,$18,$22
        shufb   $26,$15,$24,$23
        fsm     $27,$14
        andc    $25,$25,$14
        selb    $18,$26,$18,$27
        and     $19,$19,$27
        stqr    $25,flag
        lqd     $28,0($82)
        rotqby  $28,$28,$82                     /* write position, any multiple of 4 */
        andi    $29,$28,15
        fsmbi   $30,0xffff
        sfi     $29,$29,0
        lqd     $31,0($28)
        lqd     $32,32($28)
        rotqby  $18,$18,$29
        rotqby  $19,$19,$29
        rotqmby $30,$30,$29
        ai      $33,$28,32
        selb    $31,$31,$18,$30
        selb    $18,$18,$19,$30
        selb    $32,$19,$32,$30
        stqd    $31,0($28)
        lqd     $34,0($82)
        stqd    $18,16($28)
        cwd     $36,8($80)
        stqd    $32,32($28)
        shufb   $34,$33,$34,$36
        stqd    $34,0($82)
        br      DONE
        .balignl 16,0x40200000
old0:   .long   0x00080900, 0, 0x0001bb11, 0x00040910
old1:   .long   0x00004000, 0x00040918, 0x04000001, 0
flag:   .long   0, 0, 0, 0
bones_end:
/* the branch bits: old value (0 or 1) plus 2 if the bones are in the constants; $82 != 0 -> 0 */
        .org    BITS - (BONES & ~15)
bits:   lqr     $53,flag
        lqd     $52,0($81)
        ceqi    $54,$82,0
        ilhu    $50,4
        rotqby  $47,$52,$81
        sf      $44,$54,$53
        iohl    $50,0x1ff8
        lqd     $49,0($47)
        cwd     $51,0($47)
        shufb   $48,$50,$49,$51
        stqd    $48,0($47)
        ai      $41,$47,4
        lqd     $43,0($41)
        cwd     $45,0($41)
        shufb   $42,$44,$43,$45
        stqd    $42,0($41)
        lqd     $36,0($81)
        cwd     $37,8($80)
        ai      $35,$47,8
        shufb   $36,$35,$36,$37
        stqd    $36,0($81)
bits_end:
