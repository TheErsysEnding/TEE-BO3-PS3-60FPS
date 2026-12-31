/* ext.S (second form): a small memory of lines for the figures program of the SPEs (entity_offload_spu).
   The program fetches every single word of the main memory with a transfer of its own and waits for it, about 65,000 times per picture; many words again and again.
   The chosen read places call the functions here instead: they fetch the whole line of 128 bytes once and take the following words of it out of the local store.  One place per line, the tag is the address of the line, all ones = empty.
     bank M, 256 lines (address bits 7 to 14): everything that is read outside of the locks.  Emptied at the start of every job, by every atomic operation of the library except the two locks below, and by every wait for work of the processor
     bank P, 64 lines (address bits 7 to 12): only the ten places that read the tree of the scene (f058e0.., f05e30.., two pictures) while the program holds lock 111; also emptied each time when lock 111 is taken
   Lock 111 (word 2612de8) protects that tree and nothing else (processor: c60b0, c6408; here: 12c40 with 125b0, 128a8, 129e8), lock 136 (word 2612e4c) protects the list of figures that is being filled (processor: 43ec00, 43ec68, 43ed34;
   here: 1a3f0), which is read and written with 6ce0 / 6c70 and never through the lines.  So these two locks need not empty bank M.
   Everything the program itself writes throws the line out of both banks.  Free registers: the readers change only 2 and 4 to 21, like the functions they stand for. */
    .equ TAGP, 0x26c00
    .equ TAGM, 0x27000
    .equ DATM, 0x28000
    .equ DATP, 0x30000
    .equ LOCK111, 0x2612de8
    .equ LOCK136, 0x2612e4c
    .text
    .globl _start
_start:
/* start of a job: both banks are empty.  Back over register 79 */
init:
    il     $4,-1
    ila    $5,TAGP
    ila    $6,TAGM+0x1000
1:  stqd   $4,0($5)
    stqd   $4,16($5)
    stqd   $4,32($5)
    stqd   $4,48($5)
    ai     $5,$5,64
    nop
    ceq    $7,$5,$6
    hbrr   2f,1b
2:  brz    $7,1b
    bi     $79

/* the line of address $3 is fetched: $4 its address, $5 place of the word in the local store, $6 place of the tag.  Back over register 15 */
    .balign 8
fill:
    ilhu   $11,0x5f
    andi   $12,$5,-128
    iohl   $11,0xffff
    il     $13,0
    clgt   $11,$3,$11
    il     $14,128
    heqi   $0,$11,0                    /* addresses below 600000 stop the program, as before */
    wrch   $ch16,$12
    wrch   $ch17,$13
    wrch   $ch18,$4
    wrch   $ch19,$14
    il     $16,0x40
    wrch   $ch20,$13
    wrch   $ch21,$16
    il     $17,1
    il     $11,2
    wrch   $ch22,$17
    stqd   $4,0($6)
    wrch   $ch23,$11
    rdch   $2,$ch24
    bi     $15

    .macro LOOK tags,data,mt,md        /* $3 address -> $4 line, $5 place of the word, $6 place of the tag, $2 its 16 bytes, $10 tag */
    ila    $5,\md
    hbr    9f,$0
    ila    $7,\data
    rotmi  $6,$3,-3
    selb   $5,$7,$3,$5
    ila    $8,\mt
    ila    $9,\tags
    lqd    $2,0($5)
    selb   $6,$9,$6,$8
    .endm
    .macro R32 name,tags,data,mt,md
    .balign 8
    .globl \name
\name:
    LOOK   \tags,\data,\mt,\md
    andi   $4,$3,-128
    lqd    $10,0($6)
    nop
    rotqby $2,$2,$3
    ceq    $10,$10,$4
    brz    $10,8f
    ori    $3,$2,0
9:  bi     $0
8:  brsl   $15,fill
    br     \name
    .endm
    .macro R8 name,tags,data,mt,md,add,mask
    .balign 8
    .globl \name
\name:
    LOOK   \tags,\data,\mt,\md
    andi   $4,$3,-128
    lqd    $10,0($6)
    ai     $12,$3,\add
    ila    $13,\mask
    rotqby $2,$2,$12
    ceq    $10,$10,$4
    brz    $10,8f
    and    $3,$2,$13
9:  bi     $0
8:  brsl   $15,fill
    br     \name
    .endm
    R32 m32,TAGM,DATM,0xfff,0x7fff
    R32 p32,TAGP,DATP,0x3ff,0x1fff
    R8  m16,TAGM,DATM,0xfff,0x7fff,14,0xffff
    R8  p16,TAGP,DATP,0x3ff,0x1fff,14,0xffff
    R8  m8,TAGM,DATM,0xfff,0x7fff,13,0xff

/* a block (address $3, bytes $4, target $5 on 128 bytes, size of the target $6) line by line out of a bank: like 1fb48, result = target + (address & 127) */
    .macro BLK name,tags,data,mt,md
    .balign 8
    .globl \name
\name:
    brz    $4,7f
    andi   $11,$3,127
    a      $4,$3,$4
    andi   $18,$3,-16                  /* first 16 bytes */
    ai     $4,$4,-1
    a      $19,$5,$11                  /* result */
    andi   $20,$4,-16                  /* last 16 bytes */
    andi   $21,$19,-16                 /* target */
1:  ila    $5,\md
    ila    $7,\data
    rotmi  $6,$18,-3
    selb   $5,$7,$18,$5
    ila    $8,\mt
    ila    $9,\tags
    selb   $6,$9,$6,$8
    andi   $4,$18,-128
    lqd    $10,0($6)
    ceq    $10,$10,$4
    brz    $10,8f
2:  lqd    $2,0($5)
    ceq    $12,$18,$20
    ai     $18,$18,16
    ai     $5,$5,16
    andi   $13,$18,127
    stqd   $2,0($21)
    ai     $21,$21,16
    brnz   $12,6f
    brnz   $13,2b
    br     1b
6:  ori    $3,$19,0
    bi     $0
7:  ori    $3,$5,0
    bi     $0
8:  ori    $3,$18,0
    brsl   $15,fill
    br     1b
    .endm
    BLK mblk,TAGM,DATM,0xfff,0x7fff
    BLK pblk,TAGP,DATP,0x3ff,0x1fff

/* before a write of up to 4 bytes to address $3 and before an atomic add there: out of both banks.  Back over register 2; changes 6 7 8 10 12 to 16.
   The check of the address (above 5fffff) that stood in the place of the call is done here.  dropx: the address is the second word of $4 (atomic add of the job system), no check, changes 5 too */
    .macro DROP ad
    ila    $7,0xfff
    ila    $8,TAGM
    ila    $13,0x3ff
    ila    $14,TAGP
    selb   $16,$14,$6,$13
    selb   $6,$8,$6,$7
    lqd    $13,0($16)
    andi   $10,\ad,-128
    lqd    $12,0($6)
    hbr    9f,$2
    ceq    $15,$13,$10
    ceq    $14,$12,$10
    or     $13,$13,$15
    or     $12,$12,$14
    stqd   $13,0($16)
    nop
    stqd   $12,0($6)
9:  bi     $2
    .endm
    .balign 8
    .globl drop1
drop1:
    ilhu   $15,0x5f
    iohl   $15,0xffff
    rotmi  $6,$3,-3
    clgt   $15,$3,$15
    heqi   $0,$15,0
    DROP   $3
    .balign 8
    .globl dropx
dropx:
    shlqbyi $5,$4,4
    rotmi  $6,$5,-3
    DROP   $5

/* before a write of $5 bytes to address $3: all its lines out of both banks.  Back over register 2; changes 7 8 9 11 12 13 15 to 23 */
    .balign 8
    .globl dropn
dropn:
    ilhu   $15,0x5f
    a      $16,$3,$5
    iohl   $15,0xffff
    andi   $9,$3,-128
    clgt   $15,$3,$15
    ai     $16,$16,-1
    heqi   $0,$15,0
    ila    $7,0xfff
    andi   $16,$16,-128                /* last line */
    ila    $8,TAGM
    ila    $20,0x3ff
    ila    $21,TAGP
1:  rotmi  $15,$9,-3
    clgt   $17,$16,$9
    selb   $22,$21,$15,$20
    selb   $15,$8,$15,$7
    lqd    $13,0($22)
    lqd    $12,0($15)
    ceq    $19,$13,$9
    ceq    $18,$12,$9
    or     $13,$13,$19
    or     $12,$12,$18
    stqd   $13,0($22)
    ai     $9,$9,128
    stqd   $12,0($15)
    brnz   $17,1b
    bi     $2

/* a lock is asked for (20ba8, address $3): lock 111 empties bank P, lock 136 nothing, every other one both banks.  Back over register 2; changes 7 9 10 11 */
    .balign 8
    .globl lock
lock:
    ilhu   $9,LOCK111@h
    ilhu   $11,0x5f
    iohl   $9,LOCK111@l
    iohl   $11,0xffff
    ai     $10,$9,LOCK136-LOCK111
    clgt   $11,$3,$11
    ceq    $10,$3,$10
    heqi   $0,$11,0                    /* the check of the address that stood in the place of the call */
    ceq    $9,$3,$9
    brnz   $10,9f
    brz    $9,flushn
    il     $9,-1
    ila    $10,TAGP
    .set   k,0
    .rept  64
    stqd   $9,k($10)
    .set   k,k+16
    .endr
9:  bi     $2

/* any other atomic operation of the library: both banks are empty.  Back over register 2; changes 7 9 10 */
    .balign 8
    .globl flush
flush:
    ilhu   $9,0x5f
    iohl   $9,0xffff
    clgt   $9,$3,$9
    heqi   $0,$9,0                     /* the check of the address that stood in the place of the call */
flushn:
    il     $9,-1
    ila    $10,TAGP
1:  stqd   $9,0($10)
    stqd   $9,16($10)
    stqd   $9,32($10)
    stqd   $9,48($10)
    ai     $10,$10,64
    ila    $7,TAGM+0x1000
    ceq    $7,$7,$10
    brz    $7,1b
    bi     $2

/* 210f0 = wait until the jobs of a kind are finished (work given to the processor): both banks are empty afterwards */
    .balign 8
    .globl await
await:
    brsl   $2,flushn
    br     a210f0
_end:
    .globl _end
