/* drawcache.S: a small memory of lines for the four drawing programs of the SPEs (r_draw_depth, r_draw_lit, r_draw_lit_bsp, r_draw_lit_static_model).
   Built after spe_lib/linecache.S of r2_waitscene.  Different: 16 lines of 128 bytes in 4 sets of 4 (r_draw_depth: 8 lines in 2 sets; new line in front, the oldest one goes), every line may lie anywhere in the local store, a block fetches all its missing lines at once
   and waits ONE time, the code lies in library functions of the same image that nobody calls: nothing is loaded, no main memory is needed.
   The programs read the tables of the materials, techniques, pictures and models word by word with a transfer of its own each time and wait for it, the same lines again and again.

   What keeps it right:
   - only chosen call places read through the lines (mk.py: SITES), all others still see main memory;
   - the lines are thrown away at the start of every job (word 4004), in every atomic operation, in every write that is not a plain block write; plain block writes (putw, puta) throw exactly their own lines away;
   - so a word that comes out of the lines is never older than the last atomic operation or the start of the job: the old program would have read the same word if it had come to this place a moment earlier.
   Registers: the readers change only registers that the functions they stand for change too, the hooks only 75 to 79 (no function with a hook uses them). */
/* MASK (lines.inc) = 0x30: 4 sets, address bits 7 and 8; 0x10: 2 sets, bit 7 */

/* ---------------------------------------------------------------- piece C: the lines, blocks */
    .section .c,"ax"
    .balign 16
    .globl tags
tags:                                    /* address of the line in every place, all ones = empty */
    .fill  16,4,0xffffffff
    .globl adrs
adrs:                                    /* where the line of this place lies in the local store; the addresses move together with the tags, they are never lost */
    .include "lines.inc"

/* cgetw: $3 address, $4 bytes, $5 buffer (border of 128), $6 its size -> $3 = buffer + (address & 127), like 21798.  Writes the same units of 16 bytes as the transfer did */
    .globl cgetw
    .balign 8
cgetw:
    ai     $7,$4,-1
    brz    $4,5f
    clgti  $8,$7,255
    lnop
    a      $7,$3,$7                    /* last byte */
    brnz   $8,oldgetw                  /* more than 256 bytes: the old function */
    andi   $9,$3,127
    ila    $16,0x10203
    andi   $10,$3,-16                  /* the unit that comes next */
    a      $12,$5,$9                   /* result */
    andi   $11,$7,-16                  /* last unit */
    ila    $18,tags
    ila    $19,adrs
    andi   $13,$12,-16                 /* where the next unit goes to */
    .balign 8
seg:
    rotmi  $15,$10,-3
    andi   $14,$10,-128                /* the line of this unit */
    ori    $24,$10,112                 /* last unit of this line */
    shufb  $17,$14,$14,$16
    clgt   $25,$11,$24                 /* does the block go on behind it? */
    andi   $15,$15,MASK
    selb   $26,$11,$24,$25             /* last unit out of this line */
    lnop
    sf     $27,$10,$26                 /* 16 * (units - 1) */
    lqx    $20,$15,$18
    rotmi  $38,$27,-2
    lqx    $21,$15,$19
    ila    $39,st0
    andi   $28,$10,127
    ceq    $22,$20,$17
    and    $23,$21,$22
    sf     $39,$38,$39                 /* the store of the last unit */
    orx    $23,$23                     /* place of the line, 0 = not there */
    a      $29,$23,$28
    brz    $23,miss
    nop
    hbr    4f,$39
    nop
    lqd    $30,0($29)
    nop
    lqd    $31,16($29)
    nop
    lqd    $32,32($29)
    nop
    lqd    $33,48($29)
    nop
    lqd    $34,64($29)
    nop
    lqd    $35,80($29)
    nop
    lqd    $36,96($29)
    ai     $10,$24,16
    lqd    $37,112($29)
    nop
4:  bi     $39
    stqd   $37,112($13)
    stqd   $36,96($13)
    stqd   $35,80($13)
    stqd   $34,64($13)
    stqd   $33,48($13)
    stqd   $32,32($13)
    stqd   $31,16($13)
st0:
    stqd   $30,0($13)
    ai     $27,$27,16
    a      $13,$13,$27
    brnz   $25,seg
    ori    $3,$12,0
    bi     $0
5:  ori    $3,$5,0
    bi     $0
/* a line of the block is not there: fetch this one and all behind it that are not there, wait once, go on.  A block has at most 3 lines, a set has 4 places: none of them can push out another one that was fetched here */
miss:
    ilhu   $40,0x5f
    iohl   $40,0xffff
    clgt   $40,$3,$40
    heqi   $0,$40,0                    /* addresses below 600000 stop the program, as before */
    andi   $41,$11,-128
    ori    $42,$14,0
    fsmbi  $43,0xf000
    il     $44,0
    il     $45,128
    il     $46,0x40
1:  rotmi  $15,$42,-3
    shufb  $17,$42,$42,$16
    andi   $15,$15,MASK
    lqx    $20,$15,$18
    lqx    $21,$15,$19
    ceq    $22,$20,$17
    orx    $22,$22
    ceq    $47,$42,$41
    brnz   $22,2f
    rotqbyi $20,$20,12                 /* the oldest place comes to the front ... */
    rotqbyi $21,$21,12
    selb   $20,$20,$17,$43             /* ... and gets the new line */
    stqx   $21,$15,$19
    stqx   $20,$15,$18
    wrch   $ch16,$21
    wrch   $ch17,$44
    wrch   $ch18,$42
    wrch   $ch19,$45
    wrch   $ch20,$44
    wrch   $ch21,$46
2:  ai     $42,$42,128
    brz    $47,1b
    il     $41,1
    il     $42,2
    wrch   $ch22,$41
    wrch   $ch23,$42
    rdch   $2,$ch24
    br     seg
    .globl c_end
c_end:

/* ---------------------------------------------------------------- piece B: single words, throwing away */
    .section .b,"ax"
    .balign 8
    .macro LOOK
    rotmi  $5,$3,-3
    hbr    9f,$0
    andi   $4,$3,-128
    ila    $8,0x10203
    ila    $6,tags
    ila    $10,adrs
    andi   $5,$5,MASK
    shufb  $7,$4,$4,$8
    andi   $13,$3,127
    lqx    $9,$5,$6
    nop
    lqx    $11,$5,$10
    ceq    $9,$9,$7
    lnop
    and    $11,$11,$9
    lnop
    nop
    orx    $11,$11
    .endm
/* cget4: $3 address -> the word in $3, like 20fd8 and (8 bytes) 21070 */
    .globl cget4
cget4:
    LOOK
    nop
    lqx    $2,$11,$13
    nop
    brz    $11,8f
    nop
    rotqby $3,$2,$3
    nop
9:  bi     $0
8:  brsl   $15,fill
    br     cget4
/* cget1: $3 address -> the byte in $3, like 20e18 */
    .balign 8
    .globl cget1
cget1:
    LOOK
    ai     $14,$3,13
    lqx    $2,$11,$13
    nop
    brz    $11,8f
    nop
    rotqby $2,$2,$14
    andi   $3,$2,255
9:  bi     $0
8:  brsl   $15,fill
    br     cget1
fill:                                   /* $3 address, $4 its line, $5 set, $6 tags, $7 the line four times, $10 places.  Back over 15 */
    ilhu   $11,0x5f
    fsmbi  $12,0xf000
    iohl   $11,0xffff
    lqx    $9,$5,$6
    clgt   $11,$3,$11
    heqi   $0,$11,0
    lqx    $11,$5,$10
    rotqbyi $9,$9,12
    il     $13,0
    rotqbyi $11,$11,12
    selb   $9,$9,$7,$12
    stqx   $11,$5,$10
    il     $14,128
    stqx   $9,$5,$6
    il     $16,0x40
    wrch   $ch16,$11
    il     $17,1
    wrch   $ch17,$13
    il     $12,2
    wrch   $ch18,$4
    wrch   $ch19,$14
    wrch   $ch20,$13
    wrch   $ch21,$16
    wrch   $ch22,$17
    wrch   $ch23,$12
    rdch   $2,$ch24
    bi     $15
    .globl b_end
b_end:

/* ---------------------------------------------------------------- piece A: hooks.  Back over register 79 */
    .section .a,"ax"
    .balign 8
    .globl drop_puta, drop_putw, flush
drop_puta:                              /* stands for 'wrch $ch21,$13' in the function that writes without waiting: $52 address, $51 bytes of this transfer */
    andi   $78,$52,-128
    a      $77,$52,$51
    wrch   $ch21,$13
    br     1f
drop_putw:                              /* stands for 'wrch $ch21,$12' in the function that writes and waits: $47 address, $46 bytes */
    andi   $78,$47,-128
    a      $77,$47,$46
    wrch   $ch21,$12
1:  ai     $77,$77,-1
    ila    $76,0x10203
    sf     $77,$78,$77                  /* a line is hit when (its address - first line) <= this, without sign */
    shufb  $78,$78,$78,$76
    shufb  $77,$77,$77,$76
    .set   k,0
    .rept  4
    lqa    $76,tags+k
    sf     $75,$78,$76
    clgt   $75,$75,$77
    orc    $76,$76,$75
    stqa   $76,tags+k
    .set   k,k+16
    .endr
    bi     $79
flush:                                  /* all lines away */
    il     $78,-1
    stqa   $78,tags
    stqa   $78,tags+16
    stqa   $78,tags+32
    stqa   $78,tags+48
    bi     $79
    .include "stubs.inc"               /* the instruction that stood at the place of the hook, then flush */
    .globl a_end
a_end:
