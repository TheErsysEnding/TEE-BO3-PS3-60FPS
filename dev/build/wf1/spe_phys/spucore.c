/* spucore.c: interpreter of one SPE with a model of its two pipes, its transfers and its atomic operations.  Used by cap.c (inside ppcrun) and by simrun.c (alone).
   The user gives ea_get / ea_put (main memory).  Several SPEs = several spe structures; run(s, until) goes on until the SPE has done something that others can see. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <immintrin.h>
#ifndef PLUGIN
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64; typedef int i32; typedef short i16; typedef signed char i8; typedef long long i64;
#endif
typedef unsigned __int128 uq;
#include "spuops.h"
typedef union { __m128i m; __m128 f; u32 w[4]; i32 sw[4]; u16 h[8]; i16 sh[8]; u8 b[16]; i8 sb[16]; float s[4]; u64 d[2]; uq q; } qw;                     /* element 3 = word 0 of the SPE (whole register as a 128 bit number) */
typedef struct { u8 op, rt, ra, rb, rc, pipe, lat, ns; u8 s[3]; u8 dst; i32 imm; } dins;
typedef struct { u8 used, cmd, tag; u32 ls, ea, n; double t; u8 buf[0x4000]; } xfer;
typedef struct spe {
    u8 LS[0x40000] __attribute__((aligned(128))); qw R[128]; dins D[0x10000]; u32 pc; u64 cyc, ninst, taken, missed; u64 rdy[128]; int lastpipe; u64 lastcyc; u32 lastpc; u32 hat, hto; u64 ht; int hvalid;
    u32 c16, c17, c18, c19, c20, tagmask, atst; u64 att; u8 resl[128]; u32 resea; int resv; double mfcfree; u64 waitdma, waitatom, nget, nput, natom, bget, bput, nwait; xfer *Q; int nq; int id; int why; char msg[200]; u32 stopat; int sawpos; u64 polls;
    u32 *hits; u64 *prof; u32 *tk; u64 bhint;
} spe;
static double LAT = 700, ATL = 600, BW = 8; static int LATE = 1; static u32 rnd = 1;                                                        /* LATE 1: a transfer happens at its end, 0: at once, 2: at random in between */
static void ea_get(spe *s, u32 ea, void *p, u32 n); static void ea_put(spe *s, u32 ea, const void *p, u32 n); static void ea_log(spe *s, int kind, u32 cmd, u32 ls, u32 ea, u32 n);
#define REV _mm_set_epi8(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
static inline qw ld(spe *s, u32 a) { qw v; v.m = _mm_shuffle_epi8(_mm_load_si128((void *)(s->LS + (a & 0x3fff0))), REV); return v; }
static u8 lsw[0x4000]; static u32 dumppc; static FILE *dumpf; static int dumpn; static u32 glo, ghi; static u8 *pois; static int itemlog; static u32 isize, icur1, ibase; static u32 pois_end; static u16 *pathbuf; static u64 pathn, pathmax;                        /* list of all executed instructions (address / 4) */
static inline void st(spe *s, u32 a, qw v) { a &= 0x3fff0; lsw[a >> 4] |= 1; _mm_store_si128((void *)(s->LS + a), _mm_shuffle_epi8(v.m, REV)); for (int i = 0; i < 4; i++) s->D[(a >> 2) + i].op = 0; }
static int sx(u32 v, int n) { return (i32)(v << (32 - n)) >> (32 - n); }
static void decode(spe *s, u32 pc)
{
    u32 w = (u32)s->LS[pc] << 24 | s->LS[pc + 1] << 16 | s->LS[pc + 2] << 8 | s->LS[pc + 3]; dins *i = s->D + (pc >> 2); int op = iop[w >> 21]; memset(i, 0, sizeof *i); i->op = op; i->pipe = ipipe[op]; i->lat = ilat[op]; u8 a = w & 127, b = w >> 7 & 127, c = w >> 14 & 127; i->dst = 255;
    switch (ifmt[op]) {
    case F_RRR: i->rt = i->dst = w >> 21 & 127; i->ra = b; i->rb = c; i->rc = a; i->ns = 3; i->s[0] = b; i->s[1] = c; i->s[2] = a; break;
    case F_RI18: if (op == I_ila) { i->rt = i->dst = a; i->imm = w >> 7 & 0x3ffff; } else { i->imm = op == I_hbrr ? (pc + 4 * sx(w >> 7 & 0xffff, 16)) & 0x3fffc : 4 * (w >> 7 & 0xffff) & 0x3fffc; int ro = sx((w >> 23 & 3) << 7 | a, 9); *(u16 *)&i->ra = ((pc >> 2) + ro) & 0xffff; } break;
    case F_RI10: i->rt = a; i->ra = b; i->imm = sx(w >> 14 & 1023, 10); i->ns = 1; i->s[0] = b; if (op == I_stqd) { i->ns = 2; i->s[1] = a; } else if (op != I_heqi && op != I_hgti && op != I_hlgti) i->dst = a; break;
    case F_RI16: i->rt = a; i->imm = w >> 7 & 0xffff;
        if (op == I_br || op == I_brsl || op == I_brz || op == I_brnz || op == I_brhz || op == I_brhnz) i->imm = (pc + 4 * sx(i->imm, 16)) & 0x3fffc; else if (op == I_bra || op == I_brasl) i->imm = 4 * i->imm & 0x3fffc;
        else if (op == I_lqa || op == I_stqa) i->imm = 4 * i->imm & 0x3fff0; else if (op == I_lqr || op == I_stqr) i->imm = (pc + 4 * sx(i->imm, 16)) & 0x3fff0; else if (op == I_il) i->imm = sx(i->imm, 16);
        if (op == I_stqa || op == I_stqr || op == I_brz || op == I_brnz || op == I_brhz || op == I_brhnz) { i->ns = 1; i->s[0] = a; } else if (op == I_iohl) { i->ns = 1; i->s[0] = a; i->dst = a; } else if (op != I_br && op != I_bra) i->dst = a; break;
    case F_RI8: i->rt = i->dst = a; i->ra = b; i->ns = 1; i->s[0] = b; i->imm = (op == I_cflts || op == I_cfltu ? 173 : 155) - (int)(w >> 14 & 255); break;
    case F_RI7: i->rt = i->dst = a; i->ra = b; i->ns = 1; i->s[0] = b; i->imm = sx(c, 7); break;
    case F_RR: i->rt = i->dst = a; i->ra = b; i->rb = c; i->ns = 2; i->s[0] = b; i->s[1] = c; if (op == I_stqx || op == I_addx || op == I_sfx || op == I_cgx || op == I_bgx || op == I_mpyhha || op == I_mpyhhau || op == I_dfma || op == I_dfms || op == I_dfnms || op == I_dfnma) { i->ns = 3; i->s[2] = a; } if (op == I_stqx || op == I_heq || op == I_hgt || op == I_hlgt) i->dst = 255; break;
    case F_R1: i->rt = i->dst = a; i->ra = b; i->ns = 1; i->s[0] = b; break;
    case F_SP: i->rt = a; i->ra = b;
        if (op == I_bi || op == I_iret) { i->ns = 1; i->s[0] = b; } else if (op == I_bisl) { i->dst = a; i->ns = 1; i->s[0] = b; } else if (op == I_biz || op == I_binz || op == I_bihz || op == I_bihnz) { i->ns = 2; i->s[0] = a; i->s[1] = b; }
        else if (op == I_hbr) { if (w >> 20 & 1) i->op = I_lnop; else { i->ns = 1; i->s[0] = b; i->rb = b; int ro = sx((w >> 14 & 3) << 7 | a, 9); *(u16 *)&i->ra = ((pc >> 2) + ro) & 0xffff; } }
        else if (op == I_rdch || op == I_rchcnt || op == I_fscrrd) i->dst = a, i->imm = b; else if (op == I_wrch) { i->ns = 1; i->s[0] = a; i->imm = b; } else if (op == I_stop) i->imm = w & 0x3fff; break;
    }
}
static void dirty(spe *s, u32 a, u32 n) { for (u32 x = (a & 0x3ffff) >> 2; x <= ((a + n - 1) & 0x3ffff) >> 2; x++) s->D[x].op = 0; }
static void one(spe *s, u32 cmd, u32 ls, u32 ea, u32 n, int tag, double t)
{
    ls &= 0x3ffff; if (!n) return; if (n > 0x4000 || (n > 15 ? ((ls | ea | n) & 15) : ((ls ^ ea) & 15 || (n & (n - 1)) || (ea & (n - 1))))) { s->why = 20; snprintf(s->msg, sizeof s->msg, "bad transfer ls %x ea %x n %x", ls, ea, n); return; }
    ea_log(s, cmd & 0x40 ? 0 : 1, cmd, ls, ea, n); if (cmd & 0x40) s->nget++, s->bget += n; else s->nput++, s->bput += n;
    if (!s->Q) s->Q = calloc(16, sizeof(xfer)); int k; for (k = 0; k < 16; k++) if (!s->Q[k].used) break;
    int late = LATE == 2 && !(glo && s->pc >= glo && s->pc < ghi) && !(glo && s->lastpc >= glo && s->lastpc < ghi) ? (rnd = rnd * 1103515245 + 12345) >> 16 & 1 : LATE != 0;
    if (k == 16 || !late) { if (cmd & 0x40) { u8 b[0x4000]; ea_get(s, ea, b, n); memcpy(s->LS + ls, b, n); dirty(s, ls, n); } else ea_put(s, ea, s->LS + ls, n); late = 0; if (k == 16) return; }
    xfer *q = s->Q + k; q->used = 1; q->cmd = late ? cmd : 0; q->tag = tag; q->ls = ls; q->ea = ea; q->n = n; q->t = t; if (late && !(cmd & 0x40)) memcpy(q->buf, s->LS + ls, n);        /* a put takes its data at the start, main memory sees it at the end */
}
static void settle(spe *s, double t)
{
    if (!s->Q) return;
    for (;;) { int b = -1; for (int k = 0; k < 16; k++) if (s->Q[k].used && s->Q[k].t <= t && (b < 0 || s->Q[k].t < s->Q[b].t)) b = k; if (b < 0) return; xfer *q = s->Q + b; q->used = 0; if (!q->cmd) continue; if (q->cmd & 0x40) { ea_get(s, q->ea, s->LS + q->ls, q->n); dirty(s, q->ls, q->n); } else ea_put(s, q->ea, q->buf, q->n); }
}
static void mfc(spe *s, u32 cmd)
{
    cmd &= 0xff; double t = s->cyc > s->mfcfree ? s->cyc : s->mfcfree; u32 n = s->c19 & 0x7fff; settle(s, s->cyc);
    if (s->c18 < 0x1000 && (cmd == 0xd0 || cmd == 0xb4 || cmd == 0xb0 || cmd == 0xb8)) { if (cmd == 0xd0) memset(s->LS + (s->c16 & 0x3ff80), 0, 128), dirty(s, s->c16 & 0x3ff80, 128); s->atst = cmd == 0xd0 ? 4 : cmd == 0xb4 ? 0 : 2; s->att = s->cyc + ATL; return; }
    if (cmd == 0xd0) { ea_log(s, 2, cmd, s->c16, s->c18, 128); ea_get(s, s->c18 & ~127u, s->resl, 128); memcpy(s->LS + (s->c16 & 0x3ff80), s->resl, 128); dirty(s, s->c16 & 0x3ff80, 128); s->resea = s->c18 & ~127u; s->resv = 1; s->atst = 4; s->att = s->cyc + ATL; s->natom++; }
    else if (cmd == 0xb4) { u8 b[128]; ea_get(s, s->c18 & ~127u, b, 128); s->atst = 1; if (s->resv && s->resea == (s->c18 & ~127u) && !memcmp(b, s->resl, 128)) { ea_put(s, s->resea, s->LS + (s->c16 & 0x3ff80), 128); s->atst = 0; ea_log(s, 3, cmd, s->c16, s->c18, 128); } s->resv = 0; s->att = s->cyc + ATL * .7; s->natom++; }
    else if (cmd == 0xb0 || cmd == 0xb8) { ea_put(s, s->c18 & ~127u, s->LS + (s->c16 & 0x3ff80), 128); s->atst = 2; s->att = s->cyc + ATL * .7; s->natom++; ea_log(s, 3, cmd, s->c16, s->c18, 128); }
    else if ((cmd & 0xf4) == 0x40 || (cmd & 0xf4) == 0x20) { if (n) { t += n / BW; one(s, cmd, s->c16, s->c18, n, s->c20 & 31, t + LAT); s->mfcfree = t; } }
    else if ((cmd & 0xf4) == 0x44 || (cmd & 0xf4) == 0x24) { u32 ls = s->c16 & 0x3ffff, l = s->c18 & 0x3fff8, e = l + n; for (; l < e; l += 8) { u32 m = (s->LS[l + 2] << 8 | s->LS[l + 3]) & 0x7fff, ea = (u32)s->LS[l + 4] << 24 | s->LS[l + 5] << 16 | s->LS[l + 6] << 8 | s->LS[l + 7]; ls = (ls & ~15u) | (ea & 15); t += m / BW + 20; one(s, cmd & 0xf8 & ~4, ls, ea, m, s->c20 & 31, t + LAT); ls += (m + 15) & ~15u; } s->mfcfree = t; }
    else if (cmd == 0xc0 || cmd == 0xc8 || cmd == 0xcc) ; else { s->why = 21; snprintf(s->msg, sizeof s->msg, "unknown transfer command %x", cmd); }
}
#define P(x) ((x).w[3])
static inline qw ins(u32 a, int n) { qw v; int o = a & 15 & ~(n - 1); for (int i = 0; i < 16; i++) v.b[15 - i] = 16 + i; for (int i = 0; i < n; i++) v.b[15 - o - i] = (n == 1 ? 3 : n == 2 ? 2 : 0) + i; return v; }
static inline __m128i shuf(__m128i a, __m128i b, __m128i c)
{
    __m128i x = _mm_and_si128(_mm_xor_si128(c, _mm_set1_epi8(15)), _mm_set1_epi8(15)), r = _mm_blendv_epi8(_mm_shuffle_epi8(a, x), _mm_shuffle_epi8(b, x), _mm_slli_epi16(c, 3));
    __m128i z = _mm_blendv_epi8(_mm_setzero_si128(), _mm_blendv_epi8(_mm_set1_epi8(-1), _mm_set1_epi8(-128), _mm_slli_epi16(c, 2)), _mm_slli_epi16(c, 1)); return _mm_blendv_epi8(r, z, c);
}
static inline uq qshl(uq q, u32 n) { return n > 127 ? 0 : q << n; }
static inline uq qshr(uq q, u32 n) { return n > 127 ? 0 : q >> n; }
static inline uq qrol(uq q, u32 n) { n &= 127; return n ? q << n | q >> (128 - n) : q; }
#define FW for (int i = 0; i < 4; i++)
#define FH for (int i = 0; i < 8; i++)
#define FB for (int i = 0; i < 16; i++)
#define RZ 0xffc0
static void spe_reset(spe *s) { xfer *q = s->Q; u32 *h = s->hits; u64 *p = s->prof; u32 *t = s->tk; int id = s->id; memset(s->LS, 0, sizeof s->LS); memset(s->R, 0, sizeof *s - __builtin_offsetof(spe, R)); s->Q = q; if (q) for (int i = 0; i < 16; i++) q[i].used = 0; s->hits = h; s->prof = p; s->tk = t; s->id = id; s->lastpipe = 1; }
#define TRAP(n, ...) do { s->why = n; snprintf(s->msg, sizeof s->msg, __VA_ARGS__); goto out; } while (0)
/* runs until the program ends (1), an error (-1) or, with step = 1, until a transfer, atomic operation or wait has been done (0) */
static int spe_run(spe *s, u32 endpc, int step, u64 maxinst)
{
    u32 pc = s->pc; int old = _mm_getcsr(), ret = 0; _mm_setcsr(RZ); s->why = 0; qw Z; Z.m = _mm_setzero_si128(); qw *R = s->R;
    for (;;) {
        if (pc == endpc) { ret = 1; settle(s, 1e300); break; }
        dins *d = s->D + (pc >> 2); if (!d->op) { decode(s, pc); if (!d->op) TRAP(1, "unknown instruction %02x%02x%02x%02x at %x (from %x)", s->LS[pc], s->LS[pc + 1], s->LS[pc + 2], s->LS[pc + 3], pc, s->lastpc); }
        { u64 t = s->cyc; for (int k = 0; k < d->ns; k++) if (s->rdy[d->s[k]] > t) t = s->rdy[d->s[k]];
          if (!(s->lastpipe == 0 && d->pipe == 1 && (pc & 7) == 4 && t <= s->lastcyc && s->lastpc + 4 == pc)) { if (t <= s->lastcyc && s->ninst) t = s->lastcyc + 1; } else t = s->lastcyc;
          if (pois && pc >= 0x4000 && pc < pois_end) { u8 *m = pois + 16 * ((pc - 0x4000) >> 2); for (int r = 0; r < 128; r++) if (!(m[r >> 3] >> (r & 7) & 1)) s->R[r].d[0] = s->R[r].d[1] = 0x7ffc3a5b7ff1c2d3ull ^ ((u64)(r * 0x01010101u) << 32) ^ pc * 0x10001u; } if (dumpf && pc == dumppc && dumpn < 40) { dumpn++; fwrite(s->R, 16, 128, dumpf); fwrite(s->LS, 1, 0x40000, dumpf); } if (itemlog) { if (pc == 0xe19c) isize = s->LS[(s->R[3].w[3] & 0x3fff0) + 352 + 0] << 24 | s->LS[(s->R[3].w[3] & 0x3fff0) + 353] << 16 | s->LS[(s->R[3].w[3] & 0x3fff0) + 354] << 8 | s->LS[(s->R[3].w[3] & 0x3fff0) + 355]; if (pc == 0xe358) { u8 *h = s->LS + 0x162c0; icur1 = h[8] << 24 | h[9] << 16 | h[10] << 8 | h[11]; ibase = h[0] << 24 | h[1] << 16 | h[2] << 8 | h[3]; } if (pc == 0xe490) { u8 *h = s->LS + ((s->R[85].w[3] + 32) & 0x3fff0); u32 q = h[8] << 24 | h[9] << 16 | h[10] << 8 | h[11], e = h[4] << 24 | h[5] << 16 | h[6] << 8 | h[7]; printf("item size word %u  heap base %x cur after loading %x (%u)  at the end %x (%u) end %x  slack %d\n", isize, ibase, icur1, icur1 - ibase, q, q - ibase, e, (int)(isize - (q - ibase))); } } if (pathbuf && pathn < pathmax) pathbuf[pathn++] = pc >> 2; if (s->prof) { s->prof[pc >> 2] += t - s->lastcyc; s->hits[pc >> 2]++; } s->cyc = t; s->lastcyc = t; s->lastpipe = d->pipe; if (d->dst != 255) s->rdy[d->dst] = t + d->lat; s->ninst++; s->lastpc = pc; }
        if (s->ninst > maxinst) TRAP(2, "too long, at %x", pc);
        u32 nx = pc + 4; qw *T = R + d->rt; const qw A = R[d->ra & 127], B = R[d->rb & 127]; qw v; int I = d->imm; u32 n; int taken = 0, vis = 0;
        switch (d->op) {
        case I_nop: case I_lnop: case I_sync: case I_dsync: break;
        case I_hbr: s->hat = *(u16 *)&d->ra << 2; s->hto = P(R[d->rb]) & 0x3fffc; s->ht = s->cyc; s->hvalid = 1; break;
        case I_hbrr: case I_hbra: s->hat = *(u16 *)&d->ra << 2; s->hto = I; s->ht = s->cyc; s->hvalid = 1; break;
        case I_a: T->m = _mm_add_epi32(A.m, B.m); break; case I_ai: T->m = _mm_add_epi32(A.m, _mm_set1_epi32(I)); break;
        case I_ah: T->m = _mm_add_epi16(A.m, B.m); break; case I_ahi: T->m = _mm_add_epi16(A.m, _mm_set1_epi16(I)); break;
        case I_sf: T->m = _mm_sub_epi32(B.m, A.m); break; case I_sfi: T->m = _mm_sub_epi32(_mm_set1_epi32(I), A.m); break;
        case I_sfh: T->m = _mm_sub_epi16(B.m, A.m); break; case I_sfhi: T->m = _mm_sub_epi16(_mm_set1_epi16(I), A.m); break;
        case I_addx: FW T->w[i] = A.w[i] + B.w[i] + (T->w[i] & 1); break; case I_sfx: FW T->w[i] = B.w[i] - A.w[i] - 1 + (T->w[i] & 1); break;
        case I_cg: FW v.w[i] = (u32)(((u64)A.w[i] + B.w[i]) >> 32); *T = v; break; case I_bg: FW v.w[i] = B.w[i] >= A.w[i]; *T = v; break;
        case I_cgx: FW v.w[i] = (u32)(((u64)A.w[i] + B.w[i] + (T->w[i] & 1)) >> 32); *T = v; break; case I_bgx: FW v.w[i] = T->w[i] & 1 ? B.w[i] >= A.w[i] : B.w[i] > A.w[i]; *T = v; break;
        case I_and: T->m = _mm_and_si128(A.m, B.m); break; case I_andc: T->m = _mm_andnot_si128(B.m, A.m); break;
        case I_andi: T->m = _mm_and_si128(A.m, _mm_set1_epi32(I)); break; case I_andhi: T->m = _mm_and_si128(A.m, _mm_set1_epi16(I)); break; case I_andbi: T->m = _mm_and_si128(A.m, _mm_set1_epi8(I)); break;
        case I_or: T->m = _mm_or_si128(A.m, B.m); break; case I_orc: T->m = _mm_or_si128(A.m, _mm_xor_si128(B.m, _mm_set1_epi32(-1))); break;
        case I_ori: T->m = _mm_or_si128(A.m, _mm_set1_epi32(I)); break; case I_orhi: T->m = _mm_or_si128(A.m, _mm_set1_epi16(I)); break; case I_orbi: T->m = _mm_or_si128(A.m, _mm_set1_epi8(I)); break;
        case I_nor: T->m = _mm_xor_si128(_mm_or_si128(A.m, B.m), _mm_set1_epi32(-1)); break; case I_nand: T->m = _mm_xor_si128(_mm_and_si128(A.m, B.m), _mm_set1_epi32(-1)); break; case I_eqv: T->m = _mm_xor_si128(_mm_xor_si128(A.m, B.m), _mm_set1_epi32(-1)); break;
        case I_xor: T->m = _mm_xor_si128(A.m, B.m); break; case I_xori: T->m = _mm_xor_si128(A.m, _mm_set1_epi32(I)); break; case I_xorhi: T->m = _mm_xor_si128(A.m, _mm_set1_epi16(I)); break; case I_xorbi: T->m = _mm_xor_si128(A.m, _mm_set1_epi8(I)); break;
        case I_orx: v = Z; P(v) = A.w[0] | A.w[1] | A.w[2] | A.w[3]; *T = v; break;
        case I_selb: T->m = _mm_or_si128(_mm_and_si128(R[d->rc].m, B.m), _mm_andnot_si128(R[d->rc].m, A.m)); break;
        case I_shufb: T->m = shuf(A.m, B.m, R[d->rc].m); break;
        case I_il: case I_ila: T->m = _mm_set1_epi32(I); break; case I_ilh: T->m = _mm_set1_epi16(I); break; case I_ilhu: T->m = _mm_set1_epi32((u32)I << 16); break; case I_iohl: T->m = _mm_or_si128(T->m, _mm_set1_epi32(I)); break;
        case I_fsmbi: FB T->b[i] = -(I >> i & 1); break; case I_fsmb: n = P(A); FB T->b[i] = -(n >> i & 1); break; case I_fsmh: n = P(A); FH T->h[i] = -(n >> i & 1); break; case I_fsm: n = P(A); FW T->w[i] = -(n >> i & 1); break;
        case I_gb: n = 0; FW n |= (A.w[i] & 1) << i; *T = Z; P(*T) = n; break; case I_gbh: n = 0; FH n |= (A.h[i] & 1) << i; *T = Z; P(*T) = n; break; case I_gbb: n = 0; FB n |= (A.b[i] & 1) << i; *T = Z; P(*T) = n; break;
        case I_clz: FW T->w[i] = A.w[i] ? __builtin_clz(A.w[i]) : 32; break; case I_cntb: FB T->b[i] = __builtin_popcount(A.b[i]); break;
        case I_sumb: FW { v.h[2 * i] = A.b[4 * i] + A.b[4 * i + 1] + A.b[4 * i + 2] + A.b[4 * i + 3]; v.h[2 * i + 1] = B.b[4 * i] + B.b[4 * i + 1] + B.b[4 * i + 2] + B.b[4 * i + 3]; } *T = v; break;
        case I_avgb: FB v.b[i] = (A.b[i] + B.b[i] + 1) >> 1; *T = v; break; case I_absdb: FB v.b[i] = B.b[i] > A.b[i] ? B.b[i] - A.b[i] : A.b[i] - B.b[i]; *T = v; break;
        case I_xsbh: FH v.sh[i] = (i8)A.h[i]; *T = v; break; case I_xshw: FW v.sw[i] = (i16)A.w[i]; *T = v; break; case I_xswd: v.d[0] = (i64)(i32)A.d[0]; v.d[1] = (i64)(i32)A.d[1]; *T = v; break;
        case I_ceq: T->m = _mm_cmpeq_epi32(A.m, B.m); break; case I_ceqi: T->m = _mm_cmpeq_epi32(A.m, _mm_set1_epi32(I)); break; case I_ceqh: T->m = _mm_cmpeq_epi16(A.m, B.m); break; case I_ceqhi: T->m = _mm_cmpeq_epi16(A.m, _mm_set1_epi16(I)); break; case I_ceqb: T->m = _mm_cmpeq_epi8(A.m, B.m); break; case I_ceqbi: T->m = _mm_cmpeq_epi8(A.m, _mm_set1_epi8(I)); break;
        case I_cgt: T->m = _mm_cmpgt_epi32(A.m, B.m); break; case I_cgti: T->m = _mm_cmpgt_epi32(A.m, _mm_set1_epi32(I)); break; case I_cgth: T->m = _mm_cmpgt_epi16(A.m, B.m); break; case I_cgthi: T->m = _mm_cmpgt_epi16(A.m, _mm_set1_epi16(I)); break; case I_cgtb: T->m = _mm_cmpgt_epi8(A.m, B.m); break; case I_cgtbi: T->m = _mm_cmpgt_epi8(A.m, _mm_set1_epi8(I)); break;
        case I_clgt: FW v.w[i] = -(A.w[i] > B.w[i]); *T = v; break; case I_clgti: FW v.w[i] = -(A.w[i] > (u32)I); *T = v; break; case I_clgth: FH v.h[i] = -(A.h[i] > B.h[i]); *T = v; break; case I_clgthi: FH v.h[i] = -(A.h[i] > (u16)I); *T = v; break; case I_clgtb: FB v.b[i] = -(A.b[i] > B.b[i]); *T = v; break; case I_clgtbi: FB v.b[i] = -(A.b[i] > (u8)I); *T = v; break;
        case I_shl: FW { n = B.w[i] & 63; v.w[i] = n > 31 ? 0 : A.w[i] << n; } *T = v; break; case I_shli: n = I & 63; FW v.w[i] = n > 31 ? 0 : A.w[i] << n; *T = v; break; case I_shlh: FH { n = B.h[i] & 31; v.h[i] = n > 15 ? 0 : A.h[i] << n; } *T = v; break; case I_shlhi: n = I & 31; FH v.h[i] = n > 15 ? 0 : A.h[i] << n; *T = v; break;
        case I_rot: FW { n = B.w[i] & 31; v.w[i] = n ? A.w[i] << n | A.w[i] >> (32 - n) : A.w[i]; } *T = v; break; case I_roti: n = I & 31; FW v.w[i] = n ? A.w[i] << n | A.w[i] >> (32 - n) : A.w[i]; *T = v; break;
        case I_roth: FH { n = B.h[i] & 15; v.h[i] = A.h[i] << n | A.h[i] >> ((16 - n) & 15); } *T = v; break; case I_rothi: n = I & 15; FH v.h[i] = A.h[i] << n | A.h[i] >> ((16 - n) & 15); *T = v; break;
        case I_rotm: FW { n = -B.w[i] & 63; v.w[i] = n > 31 ? 0 : A.w[i] >> n; } *T = v; break; case I_rotmi: n = -I & 63; FW v.w[i] = n > 31 ? 0 : A.w[i] >> n; *T = v; break; case I_rotma: FW { n = -B.w[i] & 63; v.sw[i] = A.sw[i] >> (n > 31 ? 31 : n); } *T = v; break; case I_rotmai: n = -I & 63; FW v.sw[i] = A.sw[i] >> (n > 31 ? 31 : n); *T = v; break;
        case I_rothm: FH { n = -B.h[i] & 31; v.h[i] = n > 15 ? 0 : A.h[i] >> n; } *T = v; break; case I_rothmi: n = -I & 31; FH v.h[i] = n > 15 ? 0 : A.h[i] >> n; *T = v; break; case I_rotmah: FH { n = -B.h[i] & 31; v.sh[i] = A.sh[i] >> (n > 15 ? 15 : n); } *T = v; break; case I_rotmahi: n = -I & 31; FH v.sh[i] = A.sh[i] >> (n > 15 ? 15 : n); *T = v; break;
        case I_shlqbyi: T->q = qshl(A.q, 8 * (I & 31)); break; case I_shlqby: T->q = qshl(A.q, 8 * (P(B) & 31)); break; case I_shlqbybi: T->q = qshl(A.q, 8 * (P(B) >> 3 & 31)); break; case I_shlqbii: T->q = A.q << (I & 7); break; case I_shlqbi: T->q = A.q << (P(B) & 7); break;
        case I_rotqbyi: T->q = qrol(A.q, 8 * (I & 15)); break; case I_rotqby: T->q = qrol(A.q, 8 * (P(B) & 15)); break; case I_rotqbybi: T->q = qrol(A.q, 8 * (P(B) >> 3 & 15)); break; case I_rotqbii: T->q = qrol(A.q, I & 7); break; case I_rotqbi: T->q = qrol(A.q, P(B) & 7); break;
        case I_rotqmbyi: T->q = qshr(A.q, 8 * (-I & 31)); break; case I_rotqmby: T->q = qshr(A.q, 8 * (-P(B) & 31)); break; case I_rotqmbybi: T->q = qshr(A.q, 8 * (-(P(B) >> 3) & 31)); break; case I_rotqmbii: T->q = A.q >> (-I & 7); break; case I_rotqmbi: T->q = A.q >> (-P(B) & 7); break;
        case I_mpy: FW v.sw[i] = (i32)(i16)A.w[i] * (i16)B.w[i]; *T = v; break; case I_mpyi: FW v.sw[i] = (i32)(i16)A.w[i] * I; *T = v; break; case I_mpyui: FW v.w[i] = (A.w[i] & 0xffff) * (u32)(I & 0xffff); *T = v; break; case I_mpyu: FW v.w[i] = (A.w[i] & 0xffff) * (B.w[i] & 0xffff); *T = v; break; case I_mpyh: FW v.w[i] = (A.w[i] >> 16) * (B.w[i] & 0xffff) << 16; *T = v; break;
        case I_mpyhh: FW v.sw[i] = (A.sw[i] >> 16) * (B.sw[i] >> 16); *T = v; break; case I_mpyhhu: FW v.w[i] = (A.w[i] >> 16) * (B.w[i] >> 16); *T = v; break; case I_mpys: FW v.sw[i] = ((i32)(i16)A.w[i] * (i16)B.w[i]) >> 16; *T = v; break; case I_mpya: { const qw c = R[d->rc]; FW v.sw[i] = (i32)(i16)A.w[i] * (i16)B.w[i] + c.sw[i]; *T = v; break; }
        case I_fa: T->f = _mm_add_ps(A.f, B.f); break; case I_fs: T->f = _mm_sub_ps(A.f, B.f); break; case I_fm: T->f = _mm_mul_ps(A.f, B.f); break; case I_fma: T->f = _mm_fmadd_ps(A.f, B.f, R[d->rc].f); break; case I_fnms: T->f = _mm_fnmadd_ps(A.f, B.f, R[d->rc].f); break; case I_fms: T->f = _mm_fmsub_ps(A.f, B.f, R[d->rc].f); break;
        case I_fcgt: T->f = _mm_cmpgt_ps(A.f, B.f); break; case I_fceq: T->f = _mm_cmpeq_ps(A.f, B.f); break;
        case I_fcmgt: { const __m128 m = _mm_castsi128_ps(_mm_set1_epi32(0x7fffffff)); T->f = _mm_cmpgt_ps(_mm_and_ps(A.f, m), _mm_and_ps(B.f, m)); break; } case I_fcmeq: { const __m128 m = _mm_castsi128_ps(_mm_set1_epi32(0x7fffffff)); T->f = _mm_cmpeq_ps(_mm_and_ps(A.f, m), _mm_and_ps(B.f, m)); break; }
        case I_frest: FW v.s[i] = A.s[i] ? 1.f / A.s[i] : 0; *T = v; break; case I_frsqest: FW { float q = fabsf(A.s[i]); v.s[i] = q ? 1.f / sqrtf(q) : 0; } *T = v; break;
        case I_fi: FW v.w[i] = B.w[i] ^ ((A.w[i] * 2654435761u) >> 30); *T = v; break;                                      /* the finished value of the estimate with two wrong last bits that depend on the input: so a mixed up operand is seen */
        case I_fesd: { __m128d q = _mm_set_pd(A.s[3], A.s[1]); _mm_storeu_pd((double *)&v, q); *T = v; break; } case I_frds: { v = Z; double q[2]; _mm_storeu_pd(q, _mm_castsi128_pd(A.m)); v.s[1] = q[0]; v.s[3] = q[1]; *T = v; break; }
        case I_dfs: case I_dfa: case I_dfm: { _mm_setcsr(0x1f80); __m128d x = _mm_castsi128_pd(A.m), y = _mm_castsi128_pd(B.m), q = d->op == I_dfs ? _mm_sub_pd(x, y) : d->op == I_dfa ? _mm_add_pd(x, y) : _mm_mul_pd(x, y); _mm_setcsr(RZ); T->m = _mm_castpd_si128(q); break; }
        case I_dfma: case I_dfms: case I_dfnms: case I_dfnma: { _mm_setcsr(0x1f80); __m128d x = _mm_castsi128_pd(A.m), y = _mm_castsi128_pd(B.m), z = _mm_castsi128_pd(T->m), q = d->op == I_dfma ? _mm_fmadd_pd(x, y, z) : d->op == I_dfms ? _mm_fmsub_pd(x, y, z) : d->op == I_dfnms ? _mm_fnmadd_pd(x, y, z) : _mm_fnmsub_pd(x, y, z); _mm_setcsr(RZ); T->m = _mm_castpd_si128(q); break; }
        case I_csflt: FW v.s[i] = (float)A.sw[i]; { float k = ldexpf(1, -I); FW v.s[i] *= k; } *T = v; break; case I_cuflt: FW v.s[i] = (float)A.w[i]; { float k = ldexpf(1, -I); FW v.s[i] *= k; } *T = v; break;
        case I_cflts: { float k = ldexpf(1, I); FW { double q = (double)A.s[i] * k; v.sw[i] = q >= 2147483647. ? 0x7fffffff : q <= -2147483648. ? (i32)0x80000000 : (i32)q; } *T = v; break; } case I_cfltu: { float k = ldexpf(1, I); FW { double q = (double)A.s[i] * k; v.w[i] = q >= 4294967295. ? ~0u : q <= 0 ? 0 : (u32)q; } *T = v; break; }
        case I_cbd: *T = ins(P(A) + I, 1); break; case I_chd: *T = ins(P(A) + I, 2); break; case I_cwd: *T = ins(P(A) + I, 4); break; case I_cdd: *T = ins(P(A) + I, 8); break; case I_cbx: *T = ins(P(A) + P(B), 1); break; case I_chx: *T = ins(P(A) + P(B), 2); break; case I_cwx: *T = ins(P(A) + P(B), 4); break; case I_cdx: *T = ins(P(A) + P(B), 8); break;
        case I_lqd: *T = ld(s, P(A) + 16 * I); break; case I_lqx: *T = ld(s, P(A) + P(B)); break; case I_lqa: case I_lqr: *T = ld(s, I); break; case I_stqd: st(s, P(A) + 16 * I, *T); break; case I_stqx: st(s, P(A) + P(B), *T); break; case I_stqa: case I_stqr: st(s, I, *T); break;
        case I_br: case I_bra: nx = I; taken = 1; break; case I_brsl: case I_brasl: v = Z; P(v) = pc + 4; *T = v; nx = I; taken = 1; break;
        case I_brz: if (!P(*T)) { nx = I; taken = 1; } break; case I_brnz: if (P(*T)) { nx = I; taken = 1; } break; case I_brhz: if (!(P(*T) & 0xffff)) { nx = I; taken = 1; } break; case I_brhnz: if (P(*T) & 0xffff) { nx = I; taken = 1; } break;
        case I_bi: nx = P(A) & 0x3fffc; taken = 1; break; case I_bisl: nx = P(A) & 0x3fffc; v = Z; P(v) = pc + 4; *T = v; taken = 1; break;
        case I_biz: if (!P(*T)) { nx = P(A) & 0x3fffc; taken = 1; } break; case I_binz: if (P(*T)) { nx = P(A) & 0x3fffc; taken = 1; } break; case I_bihz: if (!(P(*T) & 0xffff)) { nx = P(A) & 0x3fffc; taken = 1; } break; case I_bihnz: if (P(*T) & 0xffff) { nx = P(A) & 0x3fffc; taken = 1; } break;
        case I_heqi: if (P(A) == (u32)I) TRAP(3, "the program stopped itself (heqi) at %x", pc); break; case I_heq: if (P(A) == P(B)) TRAP(3, "heq at %x", pc); break; case I_hgt: if ((i32)P(A) > (i32)P(B)) TRAP(3, "hgt at %x", pc); break; case I_hlgt: if (P(A) > P(B)) TRAP(3, "hlgt at %x", pc); break; case I_hgti: if ((i32)P(A) > I) TRAP(3, "hgti at %x", pc); break; case I_hlgti: if (P(A) > (u32)I) TRAP(3, "hlgti at %x", pc); break;
        case I_stop: s->stopat = pc; TRAP(4, "stop %x at %x", I, pc); break;
        case I_wrch: n = P(*T);
            switch (I) { case 16: s->c16 = n; break; case 17: s->c17 = n; if (n) TRAP(5, "upper address %x at %x", n, pc); break; case 18: s->c18 = n; break; case 19: s->c19 = n; break; case 20: s->c20 = n; break; case 21: mfc(s, n); vis = 1; if (s->why) goto out; break; case 22: s->tagmask = n; break; case 23: case 0: case 1: case 2: case 7: break; case 28: break; default: TRAP(7, "wrch %d at %x", I, pc); } break;
        case I_rdch: v = Z;
            switch (I) { case 8: P(v) = ~(u32)(s->cyc / 40); break; case 11: break; case 12: P(v) = s->tagmask; break;
            case 24: { double t = 0; if (s->Q) for (int k = 0; k < 16; k++) if (s->Q[k].used && s->tagmask >> s->Q[k].tag & 1 && s->Q[k].t > t) t = s->Q[k].t; s->nwait++; if (t > s->cyc) { s->waitdma += (u64)t + 1 - s->cyc; s->cyc = (u64)t + 1; s->lastcyc = s->cyc; } settle(s, s->cyc); P(v) = s->tagmask; vis = 1; break; }
            case 27: if (s->att > s->cyc) { s->waitatom += s->att - s->cyc; s->cyc = s->lastcyc = s->att; } settle(s, s->cyc); P(v) = s->atst; vis = 1; break; case 0: P(v) = 0x400; s->cyc += 2000; s->lastcyc = s->cyc; s->polls++; vis = 1; break; default: TRAP(8, "rdch %d at %x", I, pc); } *T = v; s->rdy[d->rt] = s->cyc + 6; break;
        case I_rchcnt: *T = Z; P(*T) = I == 0 ? 0 : 1; if (I == 23 || I == 24) { double t = 0; if (s->Q) for (int k = 0; k < 16; k++) if (s->Q[k].used && s->tagmask >> s->Q[k].tag & 1 && s->Q[k].t > t) t = s->Q[k].t; P(*T) = t <= s->cyc; } vis = 1; break;
        default: TRAP(9, "%s is not built, at %x", iname[d->op], pc); }
        /* branches: with a right hint free from 15 cycles after the hint on, taken without a hint or hinted wrongly 18 cycles */
        if (d->pipe == 1 && (taken || (s->hvalid && s->hat == pc))) {
            if (taken) s->taken++;
            if (s->hvalid && s->hat == pc && s->cyc >= s->ht + 4) { if (taken && nx == s->hto) { if (s->cyc < s->ht + 15) { s->bhint += s->ht + 15 - s->cyc; s->cyc = s->ht + 15; } } else { s->cyc += 18; s->missed++; } s->lastpipe = 1; s->lastcyc = s->cyc; }
            else if (taken) { s->cyc += 18; s->lastcyc = s->cyc; s->missed++; s->lastpipe = 1; }
            if (s->tk && taken) s->tk[pc >> 2]++;
        }
        if (vis && glo && pc >= glo && pc < ghi) vis = 0;   /* transfers of the glue code take no turn: the turns stay the same as with the original program */
        pc = nx; if (vis && step) break;
        continue;
    out: ret = -1; break;
    }
    s->pc = pc; _mm_setcsr(old); return ret;
}
