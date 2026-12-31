/* rsxsim: pixel programs. Decoded once into FI, calculated for up to 16 blocks of 2x2 pixels at once (64 lanes, AVX-512).
   Registers are kept as 16 bit halves, so that a 32 bit register read as two 16 bit ones gives what the chip gives */
#ifndef FPROG_H
#define FPROG_H
#include "common.h"
#include "texture.h"
enum { F_NOP = 0, F_MOV = 1, F_MUL = 2, F_ADD = 3, F_MAD = 4, F_DP3 = 5, F_DP4 = 6, F_DST = 7, F_MIN = 8, F_MAX = 9, F_SLT = 10, F_SGE = 11, F_SLE = 12, F_SGT = 13, F_SNE = 14, F_SEQ = 15, F_FRC = 16, F_FLR = 17, F_KIL = 18, F_PK4 = 19, F_UP4 = 20, F_DDX = 21, F_DDY = 22, F_TEX = 23, F_TXP = 24, F_TXD = 25,
    F_RCP = 26, F_RSQ = 27, F_EX2 = 28, F_LG2 = 29, F_LIT = 30, F_LRP = 31, F_STR = 32, F_SFL = 33, F_COS = 34, F_SIN = 35, F_PK2 = 36, F_UP2 = 37, F_POW = 38, F_DP2A = 46, F_TXL = 47, F_TXB = 49, F_REFL = 54, F_DP2 = 56, F_NRM = 57, F_DIV = 58, F_DIVSQ = 59, F_LIF = 60, F_FENCT = 61, F_FENCB = 62 };
typedef struct { u8 t, r, h, neg, ab, mod, sw[4]; } FS;
typedef struct { u8 op, n, dst, half, mask, cc, prec, nod, sat, scale, at, tex, bx2, cond, cct, ccw, csw[4], persp, br; FS s[3]; float k[4]; int els, end, cnt; } FI;
typedef struct { int n, len, ninst, ntex, nk, kil, br; FI *i; u64 hash; u32 shape, inmask, texmask; u8 incomp[16]; u32 *raw; } FP;
static const u8 FN[64] = { 0, 1, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 0, 1, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1, 1, 3, 0, 0, 1, 1, 1, 1, 2, 1, 1, 1, 1, 3, 1, 1, 3, 2, 1, 2, 1, 2, 2, 2, 2, 1, 2, 1, 2, 2, 1, 0, 0, 0 };
#define MAXFP 8192
typedef struct { u32 key; FP *p; u32 ct; } FpEnt; static FpEnt fpc[2][MAXFP]; static int nfpc[2]; static FP *fps[MAXFP]; static int nfps;
typedef struct { u64 hash; FP *p; int ct; char file[200]; } FpRep; static FpRep fprep[4096]; static int nfprep;
static u32 op_seen[128], mod_seen[8], in_seen[16];
INL u32 swh(u32 x) { return x >> 16 | x << 16; }
/* b = program as it lies in memory (big endian, halves swapped) */
static FP *fp_make(const u8 *b, u32 lim) {
    FP *p = calloc(1, sizeof *p); int cap = 64, j, c; u32 o = 0, sh = 0x811c9dc5u; p->i = malloc(cap * sizeof(FI));
    while (o + 16 <= lim && p->n < 1000) {
        u32 w[4], fl = 0; for (j = 0; j < 4; j++) w[j] = swh(be32(b + o + 4 * j)); if (p->n == cap) p->i = realloc(p->i, (cap *= 2) * sizeof(FI)); FI *i = &p->i[p->n++]; memset(i, 0, sizeof *i); i->end = i->els = -1;
        u32 at0 = o; o += 16; i->br = w[2] >> 31; i->op = w[0] >> 24 & 63; i->dst = w[0] >> 1 & 63; i->half = w[0] >> 7 & 1; i->cc = w[0] >> 8 & 1; i->mask = w[0] >> 9 & 15; i->at = w[0] >> 13 & 15; i->tex = w[0] >> 17 & 15; i->bx2 = w[0] >> 21 & 1; i->prec = w[0] >> 22 & 3; i->nod = w[0] >> 30 & 1; i->sat = w[0] >> 31;
        i->cond = w[1] >> 18 & 7; for (c = 0; c < 4; c++) i->csw[c] = w[1] >> (21 + 2 * c) & 3; i->ccw = w[1] >> 30 & 1; i->cct = w[1] >> 31; i->scale = w[2] >> 28 & 7; i->persp = w[3] >> 31; for (j = 0; j < 4; j++) sh = (sh ^ w[j]) * 16777619u; (void)at0;
        if (i->br) { p->br = 1; i->op |= 64; i->n = 0; if ((i->op & 7) == 2) { i->els = (w[2] & 0x7fffffff) >> 2; i->end = w[3] >> 2; } else if ((i->op & 7) == 3 || (i->op & 7) == 4) { i->end = w[3] >> 2; i->cnt = w[2] >> 2 & 255; } op_seen[i->op]++; if (w[0] & 1) break; continue; }
        i->n = FN[i->op]; op_seen[i->op]++;
        for (j = 0; j < i->n; j++) { u32 v = w[1 + j]; FS *s = &i->s[j]; s->t = v & 3; s->r = v >> 2 & 63; s->h = v >> 8 & 1; for (c = 0; c < 4; c++) s->sw[c] = v >> (9 + 2 * c) & 3; s->neg = v >> 17 & 1; s->ab = j ? v >> 18 & 1 : v >> 29 & 1; s->mod = w[2] >> (19 + 3 * j) & 7; mod_seen[s->mod]++; if (s->t == 2) fl = 1; if (s->t == 1) { p->inmask |= 1u << i->at; in_seen[i->at]++; } }
        if (fl) { for (c = 0; c < 4; c++) i->k[c] = asf(swh(be32(b + o + 4 * c))); o += 16; p->nk++; }
        if (i->op == F_TEX || i->op == F_TXP || i->op == F_TXL || i->op == F_TXB || i->op == F_TXD) { p->ntex++; p->texmask |= 1u << i->tex; } if (i->op == F_KIL) p->kil = 1;
        if (i->op != F_NOP && i->op != F_FENCT && i->op != F_FENCB) p->ninst++;
        if (w[0] & 1) break;
    }
    /* which components of the inputs are read */
    for (j = 0; j < p->n; j++) { FI *i = &p->i[j]; int q; for (q = 0; q < i->n; q++) if (i->s[q].t == 1) for (c = 0; c < 4; c++) p->incomp[i->at] |= 1 << i->s[q].sw[c]; }
    p->len = o / 16; p->hash = fnv(b, o); p->shape = sh; p->raw = malloc(o); memcpy(p->raw, b, o);
    if (p->br) { /* places given in units of 16 bytes -> number of the instruction */ int *pos = calloc(p->len + 2, sizeof(int)), u = 0; for (j = 0; j < p->n; j++) { pos[u] = j; u += 1; int q, k = 0; for (q = 0; q < p->i[j].n; q++) k |= p->i[j].s[q].t == 2; if (k) { if (u <= p->len) pos[u] = j + 1; u++; } } pos[p->len] = p->n; for (j = 0; j < p->n; j++) { FI *i = &p->i[j]; if (i->els >= 0) i->els = i->els <= p->len ? pos[i->els] : p->n; if (i->end >= 0) i->end = i->end <= p->len ? pos[i->end] : p->n; } free(pos); }
    return p;
}
static FP *fp_get(Ctx *c, u32 *ct) {
    u32 a = R(c, 0x8e4), k; int loc = (a & 3) == 2, id = c->id; for (k = a >> 4;; k++) { FpEnt *e = &fpc[id][k & (MAXFP - 1)]; if (e->p && e->key == a) { if (e->ct) *ct = e->ct; return e->p; } if (!e->p) break; }
    u32 of = a & ~3u; u8 *b = ptr(c, loc, of); FP *p = fp_make(b, b == zero_page ? 16 : c->msize[loc] - of), *q; int j; for (j = 0; j < nfps; j++) if (fps[j]->hash == p->hash) { q = fps[j]; free(p->i); free(p->raw); free(p); p = q; goto have; } if (nfps < MAXFP) fps[nfps++] = p;
have:; u32 nct = 0; if (id) for (j = 0; j < nfprep; j++) if (fprep[j].hash == p->hash) { p = fprep[j].p; nct = fprep[j].ct; break; }
    if (nfpc[id] < MAXFP / 2) { for (k = a >> 4; fpc[id][k & (MAXFP - 1)].p; k++) { } FpEnt *e = &fpc[id][k & (MAXFP - 1)]; e->p = p; e->key = a; e->ct = nct; nfpc[id]++; } if (nct) *ct = nct; return p;
}
/* ---- calculation ---- */
typedef struct { u16 reg[64][8][64] ALN(64); __m512 in[16][4][4]; __m512 cc[2][4][4]; u64 kill; Blk *blk; const Tex *tex; } Px;
typedef __m512 V4[4];
INL void rd_reg(Px *P, int h, int r, int q, int nv, __m512 *o) { int v; if (h) { const u16 *p = P->reg[r >> 1][(r & 1) * 4 + q]; for (v = 0; v < nv; v++) o[v] = _mm512_cvtph_ps(_mm256_load_si256((const __m256i *)(p + 16 * v))); } else { const u16 *p = P->reg[r][2 * q], *s = P->reg[r][2 * q + 1]; for (v = 0; v < nv; v++) o[v] = _mm512_castsi512_ps(_mm512_or_si512(_mm512_slli_epi32(_mm512_cvtepu16_epi32(_mm256_load_si256((const __m256i *)(p + 16 * v))), 16), _mm512_cvtepu16_epi32(_mm256_load_si256((const __m256i *)(s + 16 * v))))); } }
static void rd_src(Px *P, const FI *i, int j, int c, int nv, __m512 *o) {
    const FS *s = &i->s[j]; int q = s->sw[c], v; if (s->t == 0) rd_reg(P, s->h, s->r, q, nv, o); else if (s->t == 1) { if (i->persp) for (v = 0; v < nv; v++) o[v] = _mm512_mul_ps(P->in[i->at][q][v], P->in[0][3][v]); else for (v = 0; v < nv; v++) o[v] = P->in[i->at][q][v]; } else for (v = 0; v < nv; v++) o[v] = _mm512_set1_ps(i->k[q]);
    if (s->ab) for (v = 0; v < nv; v++) o[v] = _mm512_abs_ps(o[v]); if (s->neg) for (v = 0; v < nv; v++) o[v] = _mm512_castsi512_ps(_mm512_xor_si512(_mm512_castps_si512(o[v]), _mm512_set1_epi32(0x80000000)));
    if (s->mod > 1 && s->mod < 5) { float a = s->mod == 2 ? -2 : s->mod == 3 ? -1 : 0, b = s->mod == 2 ? 2 : 1; for (v = 0; v < nv; v++) o[v] = _mm512_min_ps(_mm512_max_ps(o[v], _mm512_set1_ps(a)), _mm512_set1_ps(b)); }
}
INL __mmask16 cc_test(__m512 v, int cond) { __m512 z = _mm512_setzero_ps(); __mmask16 m = 0; if (cond & 1) m |= _mm512_cmp_ps_mask(v, z, _CMP_LT_OQ); if (cond & 2) m |= _mm512_cmp_ps_mask(v, z, _CMP_EQ_OQ); if (cond & 4) m |= _mm512_cmp_ps_mask(v, z, _CMP_GT_OQ); return m; }
#define EACH for (v = 0; v < nv; v++)
#define COMP for (c = 0; c < 4; c++) if (need >> c & 1)
static float s_pow2(float x) { return exp2f(x); }
int o_rnd = 3;   /* bits: 1 = 32 bit arithmetic cuts off, 2 = conversion to 16 bit cuts off, 4 = texture filter cuts off */
INL __m256i to_half(__m512 x) { return o_rnd & 2 ? _mm512_cvtps_ph(x, 3) : _mm512_cvtps_ph(x, 0); }
#define RM_CUT() _mm_setcsr((_mm_getcsr() & ~0x6000u) | (o_rnd & 1 ? 0x6000u : 0) | 0x8040u)
#define RM_TEX() _mm_setcsr((_mm_getcsr() & ~0x6000u) | (o_rnd & 4 ? 0x6000u : 0) | 0x8040u)
#define RM_STD() _mm_setcsr((_mm_getcsr() & ~0x6000u) | 0x8040u)
static int tr_lane = -1;   /* this pixel of the batch is printed instruction by instruction */
static void fp_run(Px *P, const FP *p, int nq) {
    int nv = (4 * nq + 15) / 16, pc, c, v, j; u64 all = nq == 16 ? ~0ull : (1ull << (4 * nq)) - 1, ex = all; struct { int els, end, loop, cnt; u64 old, cm; } st[16]; int sp = 0; static const float F[8] = { 1, 2, 4, 8, 1, .5f, .25f, .125f };
    const __m512 zero = _mm512_setzero_ps(), one = _mm512_set1_ps(1), tiny = _mm512_set1_ps(1e-30f); P->kill = 0; RM_CUT();
    for (pc = 0; pc < p->n; pc++) {
        const FI *i = &p->i[pc]; V4 a[3][1], r[4]; V4 A[4], B[4], C[4]; (void)a;
        while (sp && pc >= st[sp - 1].end && !st[sp - 1].loop) { ex = st[--sp].old & ~P->kill; }
        if (sp && !st[sp - 1].loop && pc == st[sp - 1].els && st[sp - 1].els < st[sp - 1].end) ex = st[sp - 1].old & ~st[sp - 1].cm;
        if (i->br) { u64 m = 0; for (v = 0; v < nv; v++) { __mmask16 q = 0; if (i->cond == 7) q = 0xffff; else for (c = 0; c < 4; c++) q |= cc_test(P->cc[i->cct][i->csw[c]][v], i->cond); m |= (u64)q << (16 * v); } if ((i->op & 7) == 2 && sp < 16) { st[sp].els = i->els; st[sp].end = i->end; st[sp].loop = 0; st[sp].old = ex; st[sp].cm = m; sp++; ex &= m; } continue; }
        int op = i->op, need = i->mask; if (op == F_NOP || op == F_FENCT || op == F_FENCB) continue;
        if (op == F_KIL) { u64 m = 0; for (v = 0; v < nv; v++) { __mmask16 q = 0; if (i->cond == 7) q = 0xffff; else for (c = 0; c < 4; c++) q |= cc_test(P->cc[i->cct][i->csw[c]][v], i->cond); m |= (u64)q << (16 * v); } P->kill |= m & ex; continue; }
        switch (op) {
        case F_MOV: COMP rd_src(P, i, 0, c, nv, r[c]); break;
        case F_MUL: COMP { rd_src(P, i, 0, c, nv, A[c]); rd_src(P, i, 1, c, nv, B[c]); EACH r[c][v] = _mm512_mul_ps(A[c][v], B[c][v]); } break;
        case F_ADD: COMP { rd_src(P, i, 0, c, nv, A[c]); rd_src(P, i, 1, c, nv, B[c]); EACH r[c][v] = _mm512_add_ps(A[c][v], B[c][v]); } break;
        case F_MAD: COMP { rd_src(P, i, 0, c, nv, A[c]); rd_src(P, i, 1, c, nv, B[c]); rd_src(P, i, 2, c, nv, C[c]); EACH r[c][v] = _mm512_add_ps(_mm512_mul_ps(A[c][v], B[c][v]), C[c][v]); } break;
        case F_DP2: case F_DP3: case F_DP4: case F_DP2A: { int n = op == F_DP3 ? 3 : op == F_DP4 ? 4 : 2; for (c = 0; c < n; c++) { rd_src(P, i, 0, c, nv, A[c]); rd_src(P, i, 1, c, nv, B[c]); } EACH { __m512 t = _mm512_mul_ps(A[0][v], B[0][v]); for (c = 1; c < n; c++) t = _mm512_add_ps(t, _mm512_mul_ps(A[c][v], B[c][v])); if (op == F_DP2A) { __m512 q[4]; rd_src(P, i, 2, 0, nv, q); t = _mm512_add_ps(t, q[v]); } r[0][v] = r[1][v] = r[2][v] = r[3][v] = t; } break; }
#define CMP(X) COMP { rd_src(P, i, 0, c, nv, A[c]); rd_src(P, i, 1, c, nv, B[c]); EACH r[c][v] = _mm512_maskz_mov_ps(_mm512_cmp_ps_mask(A[c][v], B[c][v], X), one); } break
        case F_SLT: CMP(_CMP_LT_OQ); case F_SGE: CMP(_CMP_GE_OQ); case F_SLE: CMP(_CMP_LE_OQ); case F_SGT: CMP(_CMP_GT_OQ); case F_SNE: CMP(_CMP_NEQ_UQ); case F_SEQ: CMP(_CMP_EQ_OQ);
        case F_MIN: COMP { rd_src(P, i, 0, c, nv, A[c]); rd_src(P, i, 1, c, nv, B[c]); EACH r[c][v] = _mm512_min_ps(A[c][v], B[c][v]); } break;
        case F_MAX: COMP { rd_src(P, i, 0, c, nv, A[c]); rd_src(P, i, 1, c, nv, B[c]); EACH r[c][v] = _mm512_max_ps(A[c][v], B[c][v]); } break;
        case F_FRC: COMP { rd_src(P, i, 0, c, nv, A[c]); EACH r[c][v] = _mm512_sub_ps(A[c][v], _mm512_floor_ps(A[c][v])); } break;
        case F_FLR: COMP { rd_src(P, i, 0, c, nv, A[c]); EACH r[c][v] = _mm512_floor_ps(A[c][v]); } break;
        case F_DDX: COMP { rd_src(P, i, 0, c, nv, A[c]); EACH r[c][v] = _mm512_sub_ps(_mm512_permute_ps(A[c][v], 0xf5), _mm512_permute_ps(A[c][v], 0xa0)); } break;
        case F_DDY: COMP { rd_src(P, i, 0, c, nv, A[c]); EACH r[c][v] = _mm512_sub_ps(_mm512_permute_ps(A[c][v], 0xee), _mm512_permute_ps(A[c][v], 0x44)); } break;
        case F_STR: COMP EACH r[c][v] = one; break; case F_SFL: COMP EACH r[c][v] = zero; break;
        case F_RCP: { rd_src(P, i, 0, 0, nv, A[0]); EACH r[0][v] = r[1][v] = r[2][v] = r[3][v] = _mm512_div_ps(one, A[0][v]); break; }
        case F_RSQ: { rd_src(P, i, 0, 0, nv, A[0]); EACH r[0][v] = r[1][v] = r[2][v] = r[3][v] = _mm512_div_ps(one, _mm512_sqrt_ps(_mm512_abs_ps(A[0][v]))); break; }
        case F_EX2: case F_LG2: case F_COS: case F_SIN: { rd_src(P, i, 0, 0, nv, A[0]); float q[64] ALN(64); EACH _mm512_store_ps(q + 16 * v, A[0][v]); RM_STD(); for (j = 0; j < 4 * nq; j++) q[j] = op == F_EX2 ? s_pow2(q[j]) : op == F_LG2 ? log2f(fabsf(q[j])) : op == F_COS ? cosf(q[j]) : sinf(q[j]); RM_CUT(); EACH r[0][v] = r[1][v] = r[2][v] = r[3][v] = _mm512_load_ps(q + 16 * v); break; }
        case F_POW: { rd_src(P, i, 0, 0, nv, A[0]); rd_src(P, i, 1, 0, nv, B[0]); float q[64] ALN(64), w[64] ALN(64); EACH { _mm512_store_ps(q + 16 * v, A[0][v]); _mm512_store_ps(w + 16 * v, B[0][v]); } for (j = 0; j < 4 * nq; j++) q[j] = powf(q[j], w[j]); EACH r[0][v] = r[1][v] = r[2][v] = r[3][v] = _mm512_load_ps(q + 16 * v); break; }
        case F_LRP: COMP { rd_src(P, i, 0, c, nv, A[c]); rd_src(P, i, 1, c, nv, B[c]); rd_src(P, i, 2, c, nv, C[c]); EACH r[c][v] = _mm512_add_ps(_mm512_mul_ps(A[c][v], _mm512_sub_ps(B[c][v], C[c][v])), C[c][v]); } break;
        case F_NRM: { for (c = 0; c < 3; c++) rd_src(P, i, 0, c, nv, A[c]); EACH { __m512 t = _mm512_add_ps(_mm512_add_ps(_mm512_mul_ps(A[0][v], A[0][v]), _mm512_mul_ps(A[1][v], A[1][v])), _mm512_mul_ps(A[2][v], A[2][v])); __m512 q = _mm512_maskz_div_ps(_mm512_cmp_ps_mask(t, tiny, _CMP_GE_OQ), one, _mm512_sqrt_ps(t)); for (c = 0; c < 3; c++) r[c][v] = _mm512_mul_ps(A[c][v], q); r[3][v] = zero; } if (need & 8) { rd_src(P, i, 0, 3, nv, A[3]); EACH { __m512 t = _mm512_add_ps(_mm512_add_ps(_mm512_mul_ps(A[0][v], A[0][v]), _mm512_mul_ps(A[1][v], A[1][v])), _mm512_mul_ps(A[2][v], A[2][v])); r[3][v] = _mm512_mul_ps(A[3][v], _mm512_maskz_div_ps(_mm512_cmp_ps_mask(t, tiny, _CMP_GE_OQ), one, _mm512_sqrt_ps(t))); } } break; }
        case F_DIV: rd_src(P, i, 1, 0, nv, B[0]); COMP { rd_src(P, i, 0, c, nv, A[c]); EACH r[c][v] = _mm512_div_ps(A[c][v], B[0][v]); } break;
        case F_DIVSQ: rd_src(P, i, 1, 0, nv, B[0]); EACH { B[0][v] = _mm512_abs_ps(B[0][v]); B[0][v] = _mm512_sqrt_ps(_mm512_max_ps(B[0][v], tiny)); } COMP { rd_src(P, i, 0, c, nv, A[c]); EACH r[c][v] = _mm512_div_ps(A[c][v], B[0][v]); } break;
        case F_LIT: { rd_src(P, i, 0, 0, nv, A[0]); rd_src(P, i, 0, 1, nv, A[1]); rd_src(P, i, 0, 3, nv, A[3]); float x[64] ALN(64), y[64] ALN(64), w[64] ALN(64); EACH { _mm512_store_ps(x + 16 * v, A[0][v]); _mm512_store_ps(y + 16 * v, A[1][v]); _mm512_store_ps(w + 16 * v, A[3][v]); } for (j = 0; j < 4 * nq; j++) { y[j] = x[j] > 0 ? powf(y[j] > 0 ? y[j] : 0, w[j]) : 0; } EACH { r[0][v] = one; r[1][v] = _mm512_max_ps(A[0][v], zero); r[2][v] = _mm512_load_ps(y + 16 * v); r[3][v] = one; } break; }
        case F_TEX: case F_TXP: case F_TXL: case F_TXB: { float s[4][64] ALN(64), l[64] ALN(64); __m128 o[4]; float q[4][64] ALN(64); for (c = 0; c < 4; c++) { rd_src(P, i, 0, c, nv, A[c]); EACH _mm512_store_ps(s[c] + 16 * v, A[c][v]); } if (op == F_TXL || op == F_TXB) { rd_src(P, i, 1, 0, nv, B[0]); EACH _mm512_store_ps(l + 16 * v, B[0][v]); } if (op == F_TXP) for (j = 0; j < 4 * nq; j++) { float w = 1.f / s[3][j]; s[0][j] *= w; s[1][j] *= w; s[2][j] *= w; }
            const Tex *t = &P->tex[i->tex]; RM_TEX(); for (j = 0; j < nq; j++) { sample4(P->blk, t, s[0] + 4 * j, s[1] + 4 * j, s[2] + 4 * j, op == F_TXL ? 1 : op == F_TXB ? 2 : 0, l + 4 * j, o); _MM_TRANSPOSE4_PS(o[0], o[1], o[2], o[3]); for (c = 0; c < 4; c++) _mm_store_ps(q[c] + 4 * j, o[c]); } RM_CUT();
            for (c = 0; c < 4; c++) EACH { r[c][v] = _mm512_load_ps(q[c] + 16 * v); if (i->bx2) r[c][v] = _mm512_sub_ps(_mm512_add_ps(r[c][v], r[c][v]), one); } break; }
        default: COMP EACH r[c][v] = zero; op_seen[op] |= 0x80000000u; break; }
        /* result: factor, precision, limits, condition */
        V4 occ[4]; int cu = i->cond != 7; if (cu) for (c = 0; c < 4; c++) EACH occ[c][v] = P->cc[i->cct][i->csw[c]][v];
        COMP { u64 wm = ex; if (cu) { u64 m = 0; EACH m |= (u64)cc_test(occ[c][v], i->cond) << (16 * v); wm &= m; }
            EACH { __m512 x = r[c][v]; if (i->scale) x = _mm512_mul_ps(x, _mm512_set1_ps(F[i->scale])); if (i->prec == 1) x = _mm512_cvtph_ps(to_half(x)); else if (i->prec == 2) { x = _mm512_min_ps(_mm512_max_ps(x, _mm512_set1_ps(-2)), _mm512_set1_ps(2)); x = _mm512_mul_ps(_mm512_roundscale_ps(_mm512_mul_ps(x, _mm512_set1_ps(1024)), 0), _mm512_set1_ps(1 / 1024.f)); } if (i->sat) x = _mm512_min_ps(_mm512_max_ps(x, zero), one);
                __mmask16 k = wm >> (16 * v); if (!k) continue;
                if (!i->nod) { if (i->half) { u16 *d = P->reg[i->dst >> 1][(i->dst & 1) * 4 + c] + 16 * v; _mm256_mask_storeu_epi16(d, k, to_half(x)); } else { __m512i u = _mm512_castps_si512(x); _mm256_mask_storeu_epi16(P->reg[i->dst][2 * c] + 16 * v, k, _mm512_cvtepi32_epi16(_mm512_srli_epi32(u, 16))); _mm256_mask_storeu_epi16(P->reg[i->dst][2 * c + 1] + 16 * v, k, _mm512_cvtepi32_epi16(u)); } }
                if (i->cc) P->cc[i->ccw][c][v] = _mm512_mask_mov_ps(P->cc[i->ccw][c][v], k, x); if (__builtin_expect(tr_lane >= 0, 0) && tr_lane >> 4 == v) { float q[16]; _mm512_storeu_ps(q, x); printf("   %3d op %02x %c%d.%c = %g%s\n", pc, op, i->half ? 'H' : 'R', i->dst, "xyzw"[c], q[tr_lane & 15], k >> (tr_lane & 15) & 1 ? "" : " (not written)"); } } }
    }
    RM_STD();
}
#endif
