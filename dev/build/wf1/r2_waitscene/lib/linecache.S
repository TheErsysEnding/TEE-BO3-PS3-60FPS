/* linecache.S: a small memory of lines for the job programs of the SPEs (r2_waitscene, 2026-12-31).  First user: entity_offload_spu, 65,000 -> 31,600 waited transfers per picture, main memory at the end identical.
   The programs of the game fetch every single word of main memory with a transfer of its own and wait for it (get8 get16 get32 of the common library).  The places that are chosen call the functions here instead: the whole line of 128 bytes is
   fetched once, the following words come out of the local store (24 to 28 cycles instead of about 560 of waiting on the console).  linecache.py finds the library functions in any program and writes all changed words.

   Two banks of N lines (one place per line, chosen by the address bits above 7; the tag is the address of the line, all ones = empty):
     bank M (m8 m16 m32 m64 mblk): emptied by every lock, by every other atomic operation of the library and by every wait for jobs of the processor
     bank C (c8 c16 c32 c64): only for words that nobody changes while a job runs; emptied only at the start of a job
   RULES (what the tool does by itself is marked *)
   1* put8 put16 put32 and the atomic add throw the line out of both banks (drop1, dropx), all other puts every line they touch (dropn).  2* All other atomic operations (cas = lock, reservation ...) empty bank M in front of the operation:
      no cached read happens between that and the end of the operation, so every word that is read under a lock is fetched after the lock was taken.  3* wait_ppe_jobs empties bank M.  4* At the start of every job (free word 4004 of the program)
      the loader fetches this code again out of main memory and both banks are emptied: the job kernel does not load a program again when the same one ran before.
   5  YOU: a loop that waits until a word changes must not read it through the memory of lines ("not" in the configuration).  6  YOU: programs that write to main memory without the library functions (own wrch ch21, list commands, fx_* and draw programs have
      some) need drop1 / dropn / flush in front of these writes too when cached places read what they write.  The same for reads: getnowait and getbig are not touched, they always see main memory.  7  YOU: the old read waited for its transfer with tag 0;
      if your program starts transfers with tag 0 without waiting and trusts the next get32 to wait for them, that place needs its own wait.  8  YOU: which words are read through the lines and who can write them while the job runs?  Print the list
      (address, place) out of a replay and compare it with everything that the main thread, the server and the other jobs write.  In the simulator compare EVERY word that comes out of the lines with main memory at that moment and count the differences.
   9  Free local store: fill it with a pattern, run all jobs, look what was touched.  Code about 1.5 KB (at most 128 KB away from every changed call), tags 32 * N bytes, data 256 * N bytes.  Rows of jobs without loading the program again must be tested too.
   Registers: the readers change only 2 and 4 to 17, mblk 2 and 4 to 21, the functions they stand for change the same ones and more; drop1 6 7 8 10 12 to 15, dropx 5 to 8 10 12 to 15, dropn 7 8 9 11 12 13 15 to 19, flush 9 10, all of them 2 (link).
   The numbers TAGM TAGC DATM DATC N come from linecache.py. */
    .text
    .globl _start
_start:
/* start of a job: both banks are empty.  Back over register 79 */
init:
    il     $4,-1
    ila    $5,TAGM
    ila    $6,TAGM+32*N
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
    ila    $5,128*N-1
    hbr    9f,$0
    ila    $7,\data
    rotmi  $6,$3,-3
    selb   $5,$7,$3,$5
    ila    $8,16*N-1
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
    R32 m64,TAGM,DATM                  /* 8 bytes on a border of 8: the same, the result stands in the first two words like after get64 */
    R32 c64,TAGC,DATC
    R8  m16,TAGM,DATM,14,0xffff
    R8  m8,TAGM,DATM,13,0xff
    R8  c16,TAGC,DATC,14,0xffff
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
1:  ila    $5,128*N-1
    ila    $7,DATM
    rotmi  $6,$18,-3
    selb   $5,$7,$18,$5
    ila    $8,16*N-1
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
    ila    $7,16*N-1
    clgt   $15,$3,$15
    ila    $8,TAGM
    heqi   $0,$15,0
    hbr    9f,$2
    DROP   $3
    .balign 8
    .globl dropx
dropx:
    ila    $7,16*N-1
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
    ila    $7,16*N-1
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
    .rept  N
    stqd   $9,k($10)
    .set   k,k+16
    .endr
    bi     $2

/* 210f0 = wait until the jobs of a kind are finished (work given to the processor): bank M is empty afterwards */
    .balign 8
    .globl await
await:
    brsl   $2,flushn
    br     wait_ppe_jobs
_end:
    .globl _end
