/* start.S: ways into the code of cut.c from the game's job r_draw_depth (image address = local address - 4000) */
#include "cut.h"
        .section .entry,"ax"
        .global _start
_start: br      entry                   /* 27000: instead of the callback that draws one shadow map */
        br      stat                    /* 27004: loop of the fixed models, behind the call of 2ce8 */
        br      rigid                   /* 27008: instead of the call of 4428 (models of entities) */
        lnop
        .long   HEAD_EA, 0, 0, 0        /* 27010: address of the header in the work memory (cut.S puts the real one in) */
        .text
        .align 3
entry:  ila     $76,FIRST
        a       $78,$78,$76             /* mesh: the stub has loaded the first SIZE bytes (address in $78), here comes the rest */
        ila     $79,LS_CODE+FIRST
        ila     $76,_size2
        wrch    $ch16,$79
        wrch    $ch17,$77
        wrch    $ch18,$78
        wrch    $ch19,$76
        wrch    $ch20,$77
        wrch    $ch21,$74
        wrch    $ch22,$75
        wrch    $ch23,$75
        rdch    $72,$ch24
        sync                            /* checked: the code has just been loaded; from here on the SPE fetches everything anew (remark of attack_models_b) */
        stqd    $0,16($1)
        stqd    $1,-96($1)
        ai      $1,$1,-96
        stqd    $3,32($1)
        stqd    $4,48($1)
        stqd    $5,64($1)
        ori     $3,$4,0
        ori     $4,$90,0                /* address of the callback, its two lowest bits say which one is meant */
        brsl    $0,init
        lqd     $3,32($1)
        lqd     $4,48($1)
        lqd     $5,64($1)
        andi    $2,$90,3
        brnz    $2,1f
        brasl   $0,0x7af8               /* sun: 3af8 */
        br      2f
1:      brasl   $0,0x13b98              /* lamps: fb98 */
2:      brsl    $0,fini
        ai      $1,$1,96
        lqd     $0,16($1)
        bi      $0

/* $83 number of indices, $1+32 word of the index offset, $1+96 four rows of the placement, $89 surface, $1+304 word 3 state; goes back to 2f78 */
        .align 3
stat:   hbrr    3f,look
        lqd     $7,304($1)
        ori     $3,$83,0
        lqd     $4,32($1)
        ai      $5,$1,96
        ori     $6,$89,0
        ori     $9,$82,0                /* command context */
        rotqbyi $7,$7,12
        stqd    $1,-48($1)
        ai      $1,$1,-48
        ai      $8,$1,32
3:      brsl    $0,look
        lqd     $5,32($1)               /* new offset */
        ai      $1,$1,48
        brz     $3,5f
        lqd     $6,32($1)
        cwd     $7,0($1)
        ori     $83,$3,0
        shufb   $5,$5,$6,$7
        stqd    $5,32($1)
        bra     0x6f78
5:      bra     0x7398                  /* 3398: next model, the way the game takes for a part without indices */

/* $3 command context, $4 number of indices, $5 offset word, $6 words to reserve, $7..$10 rows; $82 surface, $83 state */
        .align 3
rigid:  stqd    $0,16($1)
        stqd    $1,-192($1)
        ai      $1,$1,-192
        stqd    $3,32($1)
        stqd    $6,48($1)
        stqd    $7,64($1)
        stqd    $8,80($1)
        stqd    $9,96($1)
        stqd    $10,112($1)
        ori     $9,$3,0                 /* command context */
        ori     $3,$4,0
        ori     $4,$5,0
        hbrr    7f,look
        ai      $5,$1,64
        ori     $6,$82,0
        ori     $7,$83,0
        ai      $8,$1,128
7:      brsl    $0,look
        ori     $4,$3,0
        lqd     $5,128($1)
        lqd     $3,32($1)
        lqd     $6,48($1)
        lqd     $7,64($1)
        lqd     $8,80($1)
        lqd     $9,96($1)
        lqd     $10,112($1)
        ai      $1,$1,192
        lqd     $0,16($1)
        biz     $4,$0
        bra     0x8428                  /* 4428 */
