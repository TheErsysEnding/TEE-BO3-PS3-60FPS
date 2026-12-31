/* ext.S: a small memory of lines for the figures program of the SPEs (entity_offload_spu).
   The program fetches every single word of the main memory with a transfer of its own and waits for it, about 65,000 times per picture; many words again and again.
   The chosen read places call the functions here instead: they fetch the whole line of 128 bytes once and take the following words of it out of the local store.
   Two banks of 64 lines each (one place per line, chosen by address bits 7 to 12):
     bank M: everything; it is emptied whenever the program takes a lock, uses any other atomic operation on shared lists or waits for work of the processor: after that every word is fetched fresh
     bank C: only words that nobody changes while the figure jobs of a picture run (time of the picture, pointers); emptied at the start of every job
   Everything the program itself writes throws the line out of both banks.
   The place of a line holds its address in the first word (all ones = empty).  Free registers: the readers change only 2 and 4 to 17, like the functions they stand for. */
    .equ TAGM, 0x27000
    .equ TAGC, 0x27400
    .equ DATM, 0x28000
    .equ DATC, 0x2a000
    .text
    .globl _start
_start:
/* start of a job: both banks are empty.  Back over register 79 */
init:
    il     $4,-1
    ila    $5,TAGM
    ila    $6,TAGM+0x800
1:  stqd   $4,0($5)
    stqd   $4,16($5)
    stqd   $4,32($5)
    stqd   $4,48($5)
    ai     $5,$5,64
    ceq    $7,$5,$6
    brz    $7,1b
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

    .macro LOOK tags,data              /* $3 address -> $4 line, $5 place of the word, $6 place of the tag, $2 its 16 bytes, $10 tag */
    ila    $5,0x1fff
    hbr    9f,$0
    ila    $7,\data
    rotmi  $6,$3,-3
    selb   $5,$7,$3,$5
    ila    $8,0x3ff
    ila    $9,\tags
    lqd    $2,0($5)
    selb   $6,$9,$6,$8
    .endm
    .macro R32 name,tags,data
    .balign 8
    .globl \name
\name:
    LOOK   \tags,\data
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
    .macro R8 name,tags,data,add,mask
    .balign 8
    .globl \name
\name:
    LOOK   \tags,\data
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
    R32 m32,TAGM,DATM
    R32 c32,TAGC,DATC
    R8  m16,TAGM,DATM,14,0xffff
    R8  m8,TAGM,DATM,13,0xff
    R8  c8,TAGC,DATC,13,0xff

/* a block (address $3, bytes $4, target $5 on 128 bytes, size of the target $6) line by line out of bank M: like 1fb48, result = target + (address & 127) */
    .balign 8
    .globl mblk
mblk:
    brz    $4,7f
    andi   $11,$3,127
    a      $4,$3,$4
    andi   $18,$3,-16                  /* first 16 bytes */
    ai     $4,$4,-1
    a      $19,$5,$11                  /* result */
    andi   $20,$4,-16                  /* last 16 bytes */
    andi   $21,$19,-16                 /* target */
1:  ila    $5,0x1fff
    ila    $7,DATM
    rotmi  $6,$18,-3
    selb   $5,$7,$18,$5
    ila    $8,0x3ff
    ila    $9,TAGM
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

/* before a write of up to 4 bytes to address $3 and before an atomic add there: out of both banks.  Back over register 2; changes 6 7 8 10 12 to 15.
   The check of the address (above 5fffff) that stood in the place of the call is done here.  dropx: the address is the second word of $4 (atomic add of the job system), no check, changes 5 too */
    .macro DROP ad
    selb   $6,$8,$6,$7
    lnop
    andi   $10,\ad,-128
    lqd    $12,0($6)
    nop
    lqd    $13,TAGC-TAGM($6)
    ceq    $14,$12,$10
    ceq    $15,$13,$10
    or     $12,$12,$14
    or     $13,$13,$15
    stqd   $12,0($6)
    stqd   $13,TAGC-TAGM($6)
9:  bi     $2
    .endm
    .balign 8
    .globl drop1
drop1:
    ilhu   $15,0x5f
    rotmi  $6,$3,-3
    iohl   $15,0xffff
    ila    $7,0x3ff
    clgt   $15,$3,$15
    ila    $8,TAGM
    heqi   $0,$15,0
    hbr    9f,$2
    DROP   $3
    .balign 8
    .globl dropx
dropx:
    ila    $7,0x3ff
    shlqbyi $5,$4,4
    ila    $8,TAGM
    hbr    9f,$2
    rotmi  $6,$5,-3
    DROP   $5

/* before a write of $5 bytes to address $3: all its lines out of both banks.  Back over register 2; changes 7 8 9 11 12 13 15 to 19 */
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
    ila    $7,0x3ff
    andi   $16,$16,-128                /* last line */
    ila    $8,TAGM
1:  rotmi  $15,$9,-3
    clgt   $17,$16,$9
    nop
    selb   $15,$8,$15,$7
    lqd    $12,0($15)
    lqd    $13,TAGC-TAGM($15)
    ceq    $18,$12,$9
    ceq    $19,$13,$9
    or     $12,$12,$18
    or     $13,$13,$19
    stqd   $12,0($15)
    ai     $9,$9,128
    stqd   $13,TAGC-TAGM($15)
    brnz   $17,1b
    bi     $2

/* a lock was asked for, or another atomic operation: bank M is empty.  Back over register 2; changes 9 and 10 */
    .balign 8
    .globl flush
flush:
    ilhu   $9,0x5f
    iohl   $9,0xffff
    clgt   $9,$3,$9
    heqi   $0,$9,0                     /* the check of the address that stood in the place of the call */
flushn:
    il     $9,-1
    ila    $10,TAGM
    .set   k,0
    .rept  64
    stqd   $9,k($10)
    .set   k,k+16
    .endr
    bi     $2

/* 210f0 = wait until the jobs of a kind are finished (work given to the processor): bank M is empty afterwards */
    .balign 8
    .globl await
await:
    brsl   $2,flushn
    br     a210f0
_end:
    .globl _end
