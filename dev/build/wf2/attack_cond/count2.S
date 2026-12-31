/* count2.S: pixel counters for the movable models (list 2) in the depth pass and the matching conditions in the light pass.
   This is sim's count.S (build/wf2/sim/cond/move) with one repair, marked with REPAIR:
   the depth pass draws with GREATER, the light pass with GREATER OR EQUAL. A surface that lies exactly on another one (the same model drawn a second time with
   another material, a cover plate) got the count 0 in the depth pass and vanished, although the light pass would have drawn it. Now our surfaces are counted with
   GREATER OR EQUAL (the depth picture stays the same), and only surfaces with the plain state are counted or asked at all: depth test on with the usual function,
   no polygon offset, no own stencil state, no alpha test, back faces turned away. So a count of 0 really means: no pixel can pass in the light pass.
   The code of the repair lies in a library function of the program that nothing calls (30 words, .more). */
/*
   One source for both SPE programs of the game: -DDEPTH = r_draw_depth, -DLIT = r_draw_lit. The code lies in the space of four small helper functions of the
   program ("always", "condition", "report", "clear": 156 instructions), which are written shorter here (same entry addresses, same result).
   Numbers of the counters: first + word address of the surface record / 8, both programs work the same record, so nothing has to be handed over.
   All addresses are addresses inside the program image; the image lies at 0x4000 in the local store. */
/* Places of the game's program that are used here (given to the linker by build.sh, a plain number would be taken relative to the instruction):
              depth    lit
   K_ALWAYS   15560    1fcd0   the four command templates always, condition, report, clear (16 bytes each)
   FETCH      4728     83c0    loads the next block of surface records, $4 = list entry {key, record block}
   DRAW       4428     80c8    draws one surface: $3 = command struct, $4 = number of indices, $6 = words needed
   BACK       4ab4     92e4    behind the draw call
   AGAIN      4a78     92a8    sets up the arguments of the draw call again
   READ       12a38    1cfd8   $3 = address in main memory -> word; uses only $2..$20
   START      1a8      1258    the work of the program, called with $3 = $81
   RETLS      1610c    20544   behind that call, address in the local store
   MORE       15260    1f9d0   30 words of a function that nobody calls */
#ifdef DEPTH
#define INDEX $86               /* number of the surface in the block + 1 */
#define FIRST 0x104             /* 0x01000000 (kind of report) | 16384 * 16 */
#define UNDO  0xff00
#define STATE $92               /* REPAIR: state block of the pass; the two words at 1160 and 1164 are the state that the chip has now */
#define PLAIN 4                 /* GREATER */
#else
#define INDEX $84
#define FIRST 0x204             /* 0x02000000 (condition) | 16384 * 16 */
#define UNDO  0xfe00
#define STATE $83
#define PLAIN 12                /* GREATER OR EQUAL */
#endif
#define K_COND   K_ALWAYS + 0x10
#define K_REPORT K_ALWAYS + 0x20
#define K_CLEAR  K_ALWAYS + 0x30
#define SMALL 24                /* up to 8 triangles: drawing is cheaper than asking */

        .text
        .global _start
_start:
/* ---- 000: helper 1: draw always */
        lqr     $12,K_ALWAYS
        br      put4
/* ---- the draw call of one surface; $3..$10 are its arguments */
draw:   il      $11,0
        lqr     $11,base                /* 0 = off, or first number * 16 with the kind bits. THE SWITCH: with the game's old word here (it loads $27) the program works as before */
        lqr     $12,entry
        shli    $13,INDEX,3
        a       $13,$13,INDEX           /* 9 words per record, the head of the block has 9 too */
        shlqbyi $12,$12,6
        rotmi   $12,$12,-16             /* the block: low half of the second word of the list entry */
        a       $12,$12,$13             /* word address of the record: the same in both programs */
        clgti   $15,$4,SMALL
        rotmi   $14,$12,-15
        and     $11,$11,$15
        ceqi    $14,$14,0
        shli    $12,$12,1
        and     $11,$11,$14
        andi    $12,$12,-16
        brz     $11,DRAW                /* off, too small or address too high: as before */
        a       $30,$12,$11
        lqd     $15,0($3)               /* start, limit, cursor, function for new memory */
        ai      $16,$6,8                /* four words before and four behind the draw */
        shli    $17,$16,2
        rotqbyi $18,$15,8
        rotqbyi $19,$15,4
        a       $17,$17,$18
        clgt    $17,$17,$19
        brnz    $17,noroom
        br      more                    /* REPAIR: plain depth state? */
ready:
#ifdef DEPTH
        brsl    $28,out4
        brsl    $0,DRAW
        cwd     $9,4($1)
        lqr     $12,t_report
        shufb   $12,$80,$12,$9
#else
        cwd     $29,12($1)
        lqr     $12,K_COND
        shufb   $12,$30,$12,$29
        brsl    $28,out4
        brsl    $0,DRAW
        lqr     $12,K_ALWAYS
#endif
        brsl    $28,out4
        br      BACK
/* ---- 090: helper 2: condition, $4 = number of the counter */
        .org    0x90
        ilhu    $5,0x200
        lqr     $12,K_COND
        cwd     $9,12($1)
num:    shli    $4,$4,4
        or      $4,$4,$5
        shufb   $12,$4,$12,$9
put4:   lqd     $17,0($3)               /* $3: cursor, 16 bytes later the quad around the cursor */
        brsl    $2,words4
        lqd     $18,0($17)
        stqd    $17,0($3)
        stqd    $18,16($3)
        bi      $0
/* four words $12 to any word address $17; $17 += 16; link $2 */
words4: andi    $14,$17,12
        il      $15,-1
        lqd     $16,0($17)
        sfi     $18,$14,0
        sfi     $21,$14,16
        rotqmby $22,$12,$18
        rotqmby $15,$15,$18
        shlqby  $23,$12,$21
        ai      $24,$17,12
        selb    $16,$16,$22,$15
        stqd    $23,0($24)
        stqd    $16,0($17)
        ai      $17,$17,16
        bi      $2
/* four words $12 into the command list of the job; link $28; keeps $3..$10 */
#ifdef DEPTH
#define CMD $97
#else
#define CMD $90
#endif
out4:   lqd     $11,0(CMD)
        rotqbyi $17,$11,8
        brsl    $2,words4
        cwd     $14,8(CMD)
        shufb   $11,$17,$11,$14
        stqd    $11,0(CMD)
        bi      $28
/* the block of records that is worked on now */
fetch:  stqr    $4,entry
        br      FETCH
noroom: ori     $4,$16,0
        rotqbyi $5,$15,12
        bisl    $0,$5
        brnz    $3,BACK                 /* no command memory left: the game leaves the draw out too */
        br      AGAIN
/* ---- 138: helper 3: report, $4 = number of the counter */
        .org    0x138
        ilhu    $5,0x100
        lqr     $12,K_REPORT
        cwd     $9,4($1)
        br      num
/* ---- start of the job, $81 = its parameters: picture block, view block, view, list type << 24 or list record; + 16: part, parts, first and last list type */
hook:   lqd     $21,0($81)
        il      $31,0
        ilhu    $22,0xd
        iohl    $22,0xa2d0
        stqr    $31,base
        rotqbyi $23,$21,4
        a       $22,$22,$21
#ifdef DEPTH
        rotmi   $24,$21,-24
        ceq     $23,$23,$22             /* first view of the picture */
        ceqi    $24,$24,29              /* the depth pass */
        rotqbyi $24,$24,12
#else
        lqd     $24,16($81)
        ila     $25,0xffff
        ila     $26,0x202
        and     $24,$24,$25
        ceq     $23,$23,$22
        ceq     $24,$24,$26             /* figures and movable models */
#endif
        and     $23,$23,$24
        brz     $23,out
        ilhu    $3,0xd
        iohl    $3,0xac7c
        a       $3,$3,$21
        brsl    $0,READ                 /* how many numbers the game has given to static models in this picture (at most 12288) */
#ifdef DEPTH
        rotmi   $3,$3,-13
        brnz    $3,out                  /* 8192 or more: they would touch ours */
#else
        rotmi   $3,$3,-10
        clgti   $3,$3,6
        brnz    $3,out                  /* a little earlier than the depth job */
#endif
        ilhu    $3,0x20d
        iohl    $3,0x4074
        brsl    $0,READ                 /* place of the report memory */
        andi    $25,$21,128             /* picture A or B */
        ilhu    $26,FIRST
        mpyi    $25,$25,384
#ifdef DEPTH
        ilhu    $27,UNDO
        shli    $25,$25,2               /* 0 or 12288 * 16 */
        a       $25,$25,$26
        a       $23,$3,$25
        stqr    $25,base
        a       $23,$23,$27             /* our 4096 counters: all 1 = draw, also if a surface is not in the depth pass */
        il      $28,1
        br      part2
#else
        br      part2
#endif
/* ---- 1e0: helper 4: clear */
        .org    0x1e0
        lqr     $12,K_CLEAR
        br      put4
base:   .long   0,0,0,0
entry:  .long   0,0,0,0
part2:
#ifdef DEPTH
        ai      $29,$1,-128
        il      $4,4096
        andi    $29,$29,-128
        ori     $5,$4,0
        sf      $29,$4,$29              /* free stack below us */
fl:     ai      $5,$5,-16
        stqx    $28,$5,$29
        brnz    $5,fl
        il      $6,16
        il      $9,0x20
pl:     wrch    $ch16,$29
        wrch    $ch17,$31
        wrch    $ch18,$23
        wrch    $ch19,$4
        wrch    $ch20,$31
        wrch    $ch21,$9
        a       $23,$23,$4
        ai      $6,$6,-1
        brnz    $6,pl
        wrch    $ch22,$28
        il      $5,2
        wrch    $ch23,$5
        rdch    $5,$ch24
#else
        ilhu    $27,UNDO
        shli    $25,$25,2
        a       $25,$25,$26
        a       $3,$3,$25
        a       $3,$3,$27
        ai      $3,$3,12
        brsl    $0,READ                 /* the 1 in the unused counter 0: the depth job has our part too and has filled the counters */
        ceqi    $3,$3,1
        and     $25,$25,$3
        stqr    $25,base
#endif
out:    ori     $3,$81,0
        ila     $0,RETLS
        br      START
        .org    0x270
/* ---- REPAIR: our own piece in the dead function */
        .section .more,"ax"
more:   lqd     $15,1152(STATE)
        rotqbyi $14,$15,8               /* word 1160: c000 = culling (4000 none, 8000 back faces, c000 front faces), 1800 = alpha test (800 = none) */
        rotqbyi $15,$15,12              /* word 1164: 40 = stencil, 30 = polygon offset, c = depth function, 2 = no depth test, 1 = depth write */
        rotmi   $14,$14,-11
        andi    $15,$15,0x7e
        andi    $14,$14,0x1b
        ceqi    $15,$15,PLAIN
        ceqi    $14,$14,0x11
        and     $15,$15,$14
        brz     $15,DRAW                /* another state: draw as before, without a counter or a condition */
#ifdef DEPTH
        ori     $80,$30,0               /* number of indices: not needed behind the call any more */
        lqr     $12,t_clear
        br      ready
        .balign 16
t_clear: .long  0x417c8,1,0x40a6c,0x206 /* counter = 0, depth function GREATER OR EQUAL */
t_report: .long 0x41800,0,0x40a6c,0x204 /* report, depth function GREATER as the state word says */
#else
        br      ready
#endif
