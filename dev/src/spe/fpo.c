/* fpo.c - shortens a pixel program of the RSX whose constants are all known: constant folding, neutral operations, copies, dead code.
   Works on any program, contains nothing of the game. In doubt (unknown instruction, jumps) the program stays as it is.
   Built twice from the same source: for the PC (fpotest.c compares both programs with random inputs) and for the SPE. */
#include "fpo.h"
#ifndef __SPU__
#include <math.h>
#define SQRT sqrtf
#define FABS fabsf
#define FLOOR floorf
#else
#include <spu_intrinsics.h>
static inline float FABS(float x) { return x < 0 ? -x : x; }
static inline float FLOOR(float x) { int i = (int)x; float f = (float)i; return f > x ? f - 1.f : f; }
static float SQRT(float x) { vector float v = spu_promote(x, 0), y = spu_rsqrte(v), h = spu_splats(.5f), t = spu_splats(3.f); if (x <= 0) return 0; y = spu_mul(spu_mul(h, y), spu_nmsub(spu_mul(v, y), y, t)); y = spu_mul(spu_mul(h, y), spu_nmsub(spu_mul(v, y), y, t)); return spu_extract(spu_mul(v, y), 0); }
#endif
#define SWP(x) ((x) >> 16 | (x) << 16)
#define BIG 1e30f
#ifndef FEAT
#define FEAT 255                                          /* for the PC: single steps off: 1 copies, 2 simpler instructions, 4 packing of several numbers, 8 only identical numbers of two operands, 16 zero products */
#endif
#ifndef LOOSE
#define LOOSE 0                                           /* 1: also copies that would only lose a little accuracy */
#endif
typedef union { u32 u; float f; } UF;
enum { CX, C1, C2, C3, CDP2, CDP3, CDP4, CNRM, CSC, CDIV, CTEX, CTXP, CTXL, CKIL, CFENC, CD };   /* kind of operand use */
static const u8 kind[64] = { CFENC, C1, C2, C2, C3, CDP3, CDP4, CX, C2, C2, C2, C2, C2, C2, C2, C2, C1, C1, CKIL, CX, CX, CD, CD, CTEX, CTXP, CX, CSC, CSC, CSC, CSC, CX, CX, CX, CX, CSC, CSC,
    CX, CX, CX, CX, CX, CX, CX, CX, CX, CX, CX, CTXL, CX, CTXL, CX, CX, CX, CX, CX, CX, CDP2, CNRM, CDIV, CDIV, CX, CFENC, CFENC, CX };
static const u8 nsrc[16] = { 0, 1, 2, 3, 2, 2, 2, 1, 1, 2, 1, 1, 2, 0, 0, 1 };
/* which positions of operand k count, if the components need are wanted */
static int uses(int kd, int k, int need) {
    switch (kd) {
    case C1: case C2: case C3: case CD: return need;
    case CDP2: return 3; case CDP3: case CNRM: return 7; case CDP4: return 15;
    case CSC: return 1; case CDIV: return k ? 1 : need;
    case CTEX: return 7; case CTXP: return 15; case CTXL: return k ? 1 : 7; }
    return 0;
}
typedef struct { float v, lo, hi; u8 k, tag, hascp; u16 ver, cver; Src cp; } Slot;       /* tag: 1 half, 2 full */
static Slot S[FPO_REGS][8]; static float ccv[4]; static u8 cck[4]; static Ins P[FPO_MAX];
static int low(int half, int r, int c) { return half ? (r & 1) * 4 + c : 2 * c; }
static Slot *slot(const Src *q, int comp) { return &S[q->h ? q->r >> 1 : q->r][low(q->h, q->r, comp)]; }
static int same(const Src *q, int comp) {                 /* the register component was written in the width it is read with */
    Slot *s = slot(q, comp); if (q->h) return s->tag == 1; return s->tag == 2 && s[1].tag == 2 && s->ver == s[1].ver; }
static float quant(int prec, int half, float v) {
    if (prec == 2) { v = v < -2.f ? -2.f : v > 2.f ? 2.f : v; v = FLOOR(v * 1024.f + .5f) * (1.f / 1024.f); }
    if (half || prec == 1) { UF u; u.f = v; u.u = (u.u + 0x1000) & 0xffffe000u; v = u.f; }                         /* 11 bits like a half register */
    return v; }
static float scl(int s, float v) { static const float f[8] = { 1, 2, 4, 8, 1, .5f, .25f, .125f }; return v * f[s]; }
static int ev(int op, const float *a, float *r) {
    float v;
    switch (op) {
    case MOV: v = a[0]; break; case MUL: v = a[0] * a[1]; break; case ADD: v = a[0] + a[1]; break; case MAD: v = a[0] * a[1] + a[2]; break;
    case MIN_: v = a[0] < a[1] ? a[0] : a[1]; break; case MAX_: v = a[0] > a[1] ? a[0] : a[1]; break;
    case SLT: v = a[0] < a[1]; break; case SGE: v = a[0] >= a[1]; break; case SLE: v = a[0] <= a[1]; break; case SGT: v = a[0] > a[1]; break; case SNE: v = a[0] != a[1]; break; case SEQ: v = a[0] == a[1]; break;
    case FLR: if (FABS(a[0]) > 1e6f) return 0; v = FLOOR(a[0]); break; case FRC: if (FABS(a[0]) > 1e6f) return 0; v = a[0] - FLOOR(a[0]); break;
    case RCP: if (FABS(a[0]) < 1e-20f) return 0; v = 1.f / a[0]; break;
    case RSQ: if (FABS(a[0]) < 1e-20f) return 0; v = 1.f / SQRT(FABS(a[0])); break;
    case DIV: if (FABS(a[1]) < 1e-20f) return 0; v = a[0] / a[1]; break;
    case DIVSQ: if (FABS(a[1]) < 1e-20f) return 0; v = a[0] / SQRT(FABS(a[1])); break;
    default: return 0; }
    if (!(FABS(v) < BIG)) return 0;
    *r = v; return 1;
}
static int cct(int cond, float v) { return (cond & 1 && v < 0) || (cond & 2 && v == 0) || (cond & 4 && v > 0); }
static int decode(const u32 *p, int nq) {
    int n = 0, o = 0;
    while (o < nq) {
        if (n >= FPO_MAX) return 0;
        Ins *i = &P[n++]; u32 d, a, b, c; int k, x, cst = 0;
        for (k = 0; k < 4; k++) i->w[k] = SWP(p[4 * o + k]);
        o++; d = i->w[0]; a = i->w[1]; b = i->w[2]; c = i->w[3];
        i->op = d >> 24 & 63; i->kd = kind[i->op]; i->n = nsrc[i->kd]; i->dst = d >> 1 & 63; i->half = d >> 7 & 1; i->cc = d >> 8 & 1; i->mask = d >> 9 & 15; i->attr = d >> 13 & 15; i->prec = d >> 22 & 3; i->nod = d >> 30 & 1; i->sat = d >> 31;
        i->cond = a >> 18 & 7; for (k = 0; k < 4; k++) i->cs[k] = a >> (21 + 2 * k) & 3;
        i->scale = b >> 28 & 7;
        if (b >> 31 || i->kd == CX || a >> 30) return 0;
        (void)c;
        for (k = 0; k < i->n; k++) { u32 v = i->w[1 + k]; Src *q = &i->src[k]; q->t = v & 3; q->r = v >> 2 & 63; q->h = v >> 8 & 1; for (x = 0; x < 4; x++) q->s[x] = v >> (9 + 2 * x) & 3; q->neg = v >> 17 & 1; q->abs = k ? v >> 18 & 1 : v >> 29 & 1; cst |= q->t == 2; if (q->t == 3) return 0; if (q->t == 0 && (q->h ? q->r >> 1 : q->r) >= FPO_REGS) return 0; }
        if (!i->nod && i->kd != CKIL && i->kd != CFENC && (i->half ? i->dst >> 1 : i->dst) >= FPO_REGS) return 0;
        if (cst) { if (o >= nq) return 0; for (k = 0; k < 4; k++) { UF u; u.u = SWP(p[4 * o + k]); i->c[k] = u.f; } o++; }
        if (d & 1) return n;
    }
    return 0;                                             /* no end mark */
}
static void forward(int n) {
    int x, k, c, j; u16 ver = 1;
    for (x = 0; x < FPO_REGS; x++) for (k = 0; k < 8; k++) { Slot *s = &S[x][k]; s->k = s->tag = s->hascp = 0; s->ver = 0; }
    for (k = 0; k < 4; k++) cck[k] = 0;
    for (j = 0; j < n; j++) {
        Ins *i = &P[j]; int m = i->mask; float lo[3][4], hi[3][4];
        i->rk = 0; i->alive = 0;
        if (i->kd == CFENC) continue;
        /* condition known? */
        i->ck = i->cond == 7;
        if (i->cond != 7) { int t = 0, f = 0; for (c = 0; c < 4; c++) if (m >> c & 1 || i->kd == CKIL) { int q = i->cs[c]; if (i->cond == 0) f |= 1 << c; else if (cck[q]) { if (cct(i->cond, ccv[q])) t |= 1 << c; else f |= 1 << c; } }
            if (i->kd == CKIL) { if (f == 15) i->mask = 0, m = 0; } else { m &= ~f; i->mask = m; }
            if (i->kd != CKIL && (t & m) == m) i->ck = 1; }
        if (i->kd == CKIL) continue;
        if (!m) continue;
        /* operands: known numbers, limits, copies */
        for (k = 0; k < i->n; k++) { Src *q = &i->src[k]; int u = uses(i->kd, k, m), cp = 1; Src a; a.t = 9;
            i->sk[k] = 0;
            for (c = 0; c < 4; c++) if (u >> c & 1) { float v = 0; int kn = 0; float l = -BIG, h = BIG;
                if (q->t == 2) { v = i->c[q->s[c]]; kn = 1; cp = 0; }
                else if (q->t == 0) { Slot *s = slot(q, q->s[c]); if (same(q, q->s[c])) { kn = s->k; v = s->v; l = s->lo; h = s->hi;
                        if (s->hascp && slot(&s->cp, s->cp.s[0])->ver == s->cver && same(&s->cp, s->cp.s[0])) { if (a.t == 9) { a = s->cp; } else if (a.r != s->cp.r || a.h != s->cp.h || a.neg != s->cp.neg || a.abs != s->cp.abs) cp = 0; a.s[c] = s->cp.s[0]; } else cp = 0; } else cp = 0; }
                else cp = 0;
                if (kn) l = h = v;
                if (q->abs) { v = FABS(v); if (l < 0 && h > 0) { h = -l > h ? -l : h; l = 0; } else if (h <= 0) { float t = l; l = -h; h = -t; } }
                if (q->neg) { float t = l; v = -v; l = -h; h = -t; }
                if (kn) i->sk[k] |= 1 << c;
                i->sv[k][c] = v; lo[k][c] = l; hi[k][c] = h; }
            if (FEAT & 1 && cp && a.t == 0) { int f = 0; Src b = a; for (c = 0; c < 4; c++) if (u >> c & 1) { f = a.s[c]; break; } for (c = 0; c < 4; c++) b.s[c] = u >> c & 1 ? a.s[c] : f;
                if (q->abs) { b.abs = 1; b.neg = q->neg; } else b.neg = a.neg ^ q->neg;
                *q = b; }                                 /* same value, read from where it came from */
        }
        /* result */
        { float rl[4], rh[4]; int kd = i->kd;
        for (c = 0; c < 4; c++) if (m >> c & 1) { float a[3] = { 0, 0, 0 }, v = 0; int ok = 0; rl[c] = -BIG; rh[c] = BIG;
            if (kd == C1 || kd == C2 || kd == C3) { int all = 1; for (k = 0; k < i->n; k++) { a[k] = i->sv[k][c]; all &= i->sk[k] >> c & 1; }
                if (all) ok = ev(i->op, a, &v);
                else {
                    int k0 = i->sk[0] >> c & 1, k1 = i->n > 1 && i->sk[1] >> c & 1, k2 = i->n > 2 && i->sk[2] >> c & 1, z = FEAT & 16 && ((k0 && a[0] == 0) || (k1 && a[1] == 0));
                    if (i->op == MUL && z) ok = 1, v = 0;
                    if (i->op == MAD && z && k2) ok = 1, v = a[2];
                    switch (i->op) {
                    case MOV: rl[c] = lo[0][c]; rh[c] = hi[0][c]; break;
                    case ADD: rl[c] = lo[0][c] + lo[1][c]; rh[c] = hi[0][c] + hi[1][c]; break;
                    case MUL: case MAD: { float p = lo[0][c] * lo[1][c], q = lo[0][c] * hi[1][c], r = hi[0][c] * lo[1][c], s = hi[0][c] * hi[1][c], l, h; if (z) p = q = r = s = 0; l = p < q ? p : q; l = l < r ? l : r; l = l < s ? l : s; h = p > q ? p : q; h = h > r ? h : r; h = h > s ? h : s; if (i->op == MAD) l += lo[2][c], h += hi[2][c]; rl[c] = l; rh[c] = h; break; }
                    case MIN_: rl[c] = lo[0][c] < lo[1][c] ? lo[0][c] : lo[1][c]; rh[c] = hi[0][c] < hi[1][c] ? hi[0][c] : hi[1][c]; break;
                    case MAX_: rl[c] = lo[0][c] > lo[1][c] ? lo[0][c] : lo[1][c]; rh[c] = hi[0][c] > hi[1][c] ? hi[0][c] : hi[1][c]; break;
                    case SLT: case SGE: case SLE: case SGT: case SNE: case SEQ: case FRC: rl[c] = 0; rh[c] = 1; break; } } }
            else if (kd == CDP2 || kd == CDP3 || kd == CDP4) { int N = kd == CDP2 ? 2 : kd == CDP3 ? 3 : 4, y; ok = 1; v = 0; for (y = 0; y < N; y++) { int k0 = i->sk[0] >> y & 1, k1 = i->sk[1] >> y & 1; if (k0 && k1) v += i->sv[0][y] * i->sv[1][y]; else if (!((k0 && i->sv[0][y] == 0) || (k1 && i->sv[1][y] == 0))) ok = 0; } }
            else if (kd == CSC) { if (i->sk[0] & 1) { a[0] = i->sv[0][0]; ok = ev(i->op, a, &v); } }
            else if (kd == CDIV) { if (i->sk[1] & 1 && i->sk[0] >> c & 1) { a[0] = i->sv[0][c]; a[1] = i->sv[1][0]; ok = ev(i->op, a, &v); } }
            if (ok) { v = scl(i->scale, v); v = quant(i->prec, i->half, v); if (i->sat) v = v < 0 ? 0 : v > 1 ? 1 : v; if (i->half && FABS(v) > 65504.f) ok = 0; }
            if (ok) { i->rk |= 1 << c; i->rv[c] = v; rl[c] = rh[c] = v; }
            else { rl[c] = scl(i->scale, rl[c]); rh[c] = scl(i->scale, rh[c]); if (i->prec == 2) { if (rl[c] < -2.f) rl[c] = -2.f; if (rh[c] > 2.f) rh[c] = 2.f; if (rl[c] > 2.f) rl[c] = -2.f; if (rh[c] < -2.f) rh[c] = 2.f; }
                if (i->sat) { if (rl[c] < 0) rl[c] = 0; if (rh[c] > 1) rh[c] = 1; if (rl[c] > 1) rl[c] = 0; if (rh[c] < 0) rh[c] = 1; } }
        }
        i->wide = 0; for (c = 0; c < 4; c++) if (m >> c & 1 && (rl[c] < -2.f || rh[c] > 2.f)) i->wide = 1;
        /* write it down */
        ver++;
        if (!i->nod) { Src q; q.r = i->dst; q.h = i->half; int cpok = i->op == MOV && i->ck && !i->sat && !i->scale && i->src[0].t == 0 && i->prec != 3, y; Src from = i->src[0]; u16 fv[4]; u8 fo[4];
            for (c = 0; c < 4; c++) { fo[c] = 0; if (cpok && m >> c & 1) { Slot *f = slot(&from, from.s[c]); fv[c] = f->ver; fo[c] = same(&from, from.s[c]) && (i->prec != 2 || (lo[0][c] >= -2.f && hi[0][c] <= 2.f)) && (LOOSE || (from.h ? i->prec != 2 : !i->half && !i->prec)); } }
            for (c = 0; c < 4; c++) if (m >> c & 1) { Slot *s = slot(&q, c); int w = i->half ? 1 : 2; int merge = !i->ck; float ol = -BIG, oh = BIG; int ok = 0; float ov = 0;
                if (merge && same(&q, c)) { ol = s->lo; oh = s->hi; ok = s->k; ov = s->v; }
                for (y = 0; y < w; y++) { Slot *t = s + y; t->ver = ver; t->tag = w; t->hascp = 0;
                    if (!merge) { t->k = i->rk >> c & 1; t->v = i->rv[c]; t->lo = rl[c]; t->hi = rh[c]; if (fo[c] && !(i->rk >> c & 1)) { t->hascp = 1; t->cp = from; t->cp.s[0] = from.s[c]; t->cver = fv[c]; } }
                    else { t->k = ok && i->rk >> c & 1 && ov == i->rv[c]; t->v = ov; t->lo = ol < rl[c] ? ol : rl[c]; t->hi = oh > rh[c] ? oh : rh[c]; } } }
            /* a register copied onto itself or whose source was just overwritten: the version check above takes care */ }
        if (i->cc) for (c = 0; c < 4; c++) if (m >> c & 1) { if (i->ck) { cck[c] = i->rk >> c & 1; ccv[c] = i->rv[c]; } else if (!(cck[c] && i->rk >> c & 1 && ccv[c] == i->rv[c])) cck[c] = 0; }
        }
    }
}
static u8 L[FPO_REGS][8]; static u8 lcc;
static int isall(const Ins *i, int k, int u, float v) { int c; if ((i->sk[k] & u) != u) return 0; for (c = 0; c < 4; c++) if (u >> c & 1 && i->sv[k][c] != v) return 0; return 1; }
static void movop(Ins *i, int to, int from) { i->src[to] = i->src[from]; i->sk[to] = i->sk[from]; int c; for (c = 0; c < 4; c++) i->sv[to][c] = i->sv[from][c]; }
static void negop(Ins *i, int k) { int c; i->src[k].neg ^= 1; for (c = 0; c < 4; c++) i->sv[k][c] = -i->sv[k][c]; }
static void setop(Ins *i, int op) { i->op = op; i->kd = kind[op]; i->n = nsrc[i->kd]; }
static void simplify(Ins *i, int need) {
    if (i->op == MAD) {
        if (isall(i, 0, need, 0) || isall(i, 1, need, 0)) { movop(i, 0, 2); setop(i, MOV); return; }
        if (isall(i, 0, need, 1)) { movop(i, 0, 1); movop(i, 1, 2); setop(i, ADD); }
        else if (isall(i, 1, need, 1)) { movop(i, 1, 2); setop(i, ADD); }
        else if (isall(i, 0, need, -1)) { movop(i, 0, 1); negop(i, 0); movop(i, 1, 2); setop(i, ADD); }
        else if (isall(i, 1, need, -1)) { negop(i, 0); movop(i, 1, 2); setop(i, ADD); }
        else if (isall(i, 2, need, 0)) setop(i, MUL);
    }
    if (i->op == DIV && i->sk[1] & 1 && FABS(i->sv[1][0]) > 1e-15f) { int c; float v = 1.f / i->sv[1][0]; for (c = 0; c < 4; c++) i->sv[1][c] = v; i->sk[1] = 15; setop(i, MUL); }
    if (i->op == DIVSQ && i->sk[1] & 1 && i->sv[1][0] > 1e-15f) { int c; float v = 1.f / SQRT(i->sv[1][0]); for (c = 0; c < 4; c++) i->sv[1][c] = v; i->sk[1] = 15; setop(i, MUL); }
    if (i->op == MUL) {
        if (isall(i, 0, need, 1)) { movop(i, 0, 1); setop(i, MOV); } else if (isall(i, 1, need, 1)) setop(i, MOV);
        else if (isall(i, 0, need, -1)) { movop(i, 0, 1); negop(i, 0); setop(i, MOV); } else if (isall(i, 1, need, -1)) { negop(i, 0); setop(i, MOV); }
    }
    if (i->op == ADD) { if (isall(i, 0, need, 0)) { movop(i, 0, 1); setop(i, MOV); } else if (isall(i, 1, need, 0)) setop(i, MOV); }
}
static void backward(int n, u32 ct) {
    int j, c, k, x;
    for (x = 0; x < FPO_REGS; x++) for (k = 0; k < 8; k++) L[x][k] = 0;
    for (k = 0; k < (ct & 0x40 ? 8 : 4); k++) L[0][k] = 1;
    if (ct & 0xe) L[1][4] = L[1][5] = 1;
    lcc = 0;
    for (j = n - 1; j >= 0; j--) {
        Ins *i = &P[j]; int need = 0, nc = 0;
        if (i->kd == CFENC) { i->alive = i->op != NOP; continue; }
        if (i->kd == CKIL) { if (i->mask) { i->alive = 1; if (i->cond != 7) for (c = 0; c < 4; c++) lcc |= 1 << i->cs[c]; } continue; }
        if (!i->mask) continue;
        x = i->half ? i->dst >> 1 : i->dst;
        for (c = 0; c < 4; c++) if (i->mask >> c & 1) { int o = low(i->half, i->dst, c); if (!i->nod && (L[x][o] || (!i->half && L[x][o + 1]))) need |= 1 << c; if (i->cc && lcc >> c & 1) nc |= 1 << c; }
        if (!(need | nc)) continue;
        i->alive = 1; if (!nc) i->cc = 0;
        if (i->cc && !need) i->nod = 1;
        need |= nc; i->mask = need;
        if (i->ck) { i->cond = 7; for (c = 0; c < 4; c++) i->cs[c] = c; for (c = 0; c < 4; c++) if (need >> c & 1) { if (!i->nod) { int o = low(i->half, i->dst, c); L[x][o] = 0; if (!i->half) L[x][o + 1] = 0; } if (i->cc) lcc &= ~(1 << c); } }
        else for (c = 0; c < 4; c++) if (need >> c & 1) lcc |= 1 << i->cs[c];
        if ((i->rk & need) == need) { setop(i, MOV); i->scale = i->sat = i->prec = 0; i->src[0].t = 2; i->src[0].neg = i->src[0].abs = 0; i->sk[0] = i->rk; for (c = 0; c < 4; c++) i->sv[0][c] = i->rv[c]; }
        else if (FEAT & 2) simplify(i, need);
        /* one built-in vector of four numbers per instruction: numbers of the program first, then registers with a known number */
        i->nc = 0;
        for (x = 0; x < 2; x++) for (k = 0; k < i->n; k++) { Src *s = &i->src[k]; int u = uses(i->kd, k, need), t, m = i->nc, id[4];
            int must = s->t == 2 || (i->sk[k] == 15 && i->kd == C2 && i->op == MUL && k == 1 && 0);
            if ((i->sk[k] & u) != u || s->t == 1) { if (s->t != 2 || (i->sk[k] & u) != u) continue; }
            if (x == 0 ? !must : must || s->t == 8) continue;
            for (c = 0; c < 4; c++) if (u >> c & 1) { for (t = 0; t < m; t++) if (i->k[t] == i->sv[k][c]) break; if (t == m) { if (m == 4) break; i->k[m++] = i->sv[k][c]; } id[c] = t; }
            if (c < 4 || (!(FEAT & 4) && x && i->nc)) continue; /* no room: stays a register */
            i->nc = m; s->t = 8; s->r = 0; s->h = 0; s->neg = s->abs = 0; { int f = 0; for (c = 0; c < 4; c++) if (u >> c & 1) { f = id[c]; break; } for (c = 0; c < 4; c++) s->s[c] = u >> c & 1 ? id[c] : f; } }
        for (k = 0; k < i->n; k++) { Src *s = &i->src[k]; int u = uses(i->kd, k, need); if (s->t == 8) { s->t = 2; continue; } if (s->t) continue;
            for (c = 0; c < 4; c++) if (u >> c & 1) { int r = s->h ? s->r >> 1 : s->r, o = low(s->h, s->r, s->s[c]); L[r][o] = 1; if (!s->h) L[r][o + 1] = 1; }
            { int f = 0; for (c = 0; c < 4; c++) if (u >> c & 1) { f = s->s[c]; break; } for (c = 0; c < 4; c++) if (!(u >> c & 1)) s->s[c] = f; } }
    }
}
static u32 enc(const Src *q) { return q->t | q->r << 2 | q->h << 8 | q->s[0] << 9 | q->s[1] << 11 | q->s[2] << 13 | q->s[3] << 15 | q->neg << 17; }
static int encode(int n, u32 *out, int room, int *regs) {
    int j, k, o = 0, last = -1, R = 0, all = 0;
    for (j = 0; j < n; j++) if (P[j].alive && P[j].kd != CFENC) last = j;
    if (last < 0) return 0;
    for (j = 0; j <= last; j++) { Ins *i = &P[j]; u32 w[4]; int x;
        if (!i->alive) continue;
        if (o + 2 > room) return 0;
        for (k = 0; k < 4; k++) w[k] = i->w[k];
        all++;
        w[0] = (w[0] & ~1u) | (j == last);
        if (i->kd != CFENC && i->kd != CKIL) {
            if (i->nod) { i->dst = 63; i->half = 1; }
            w[0] = (w[0] & 0x003fe000) | (j == last) | i->dst << 1 | i->half << 7 | i->cc << 8 | i->mask << 9 | i->prec << 22 | (u32)i->op << 24 | (u32)i->nod << 30 | (u32)i->sat << 31;
            w[1] = (w[1] & 0xc0000000) | i->cond << 18 | i->cs[0] << 21 | i->cs[1] << 23 | i->cs[2] << 25 | i->cs[3] << 27; w[2] = i->scale << 28; w[3] &= 0xfff80000;
            for (k = 0; k < i->n; k++) { w[1 + k] |= enc(&i->src[k]) | (u32)i->src[k].abs << (k ? 18 : 29); if (i->src[k].t == 0) { x = i->src[k].h ? i->src[k].r >> 1 : i->src[k].r; if (x + 1 > R) R = x + 1; } }
            if (!i->nod) { x = i->half ? i->dst >> 1 : i->dst; if (x + 1 > R) R = x + 1; }
        }
        for (k = 0; k < 4; k++) out[4 * o + k] = SWP(w[k]);
        o++;
        if (i->kd != CFENC && i->kd != CKIL && i->nc) { for (k = 0; k < 4; k++) { UF u; u.f = k < i->nc ? i->k[k] : 0; out[4 * o + k] = SWP(u.u); } o++; }
    }
    *regs = R; (void)all; return o;
}
#ifndef __SPU__
void fpo_dirty(int x) { int i; for (i = 0; i < (int)sizeof S; i++) ((u8 *)S)[i] = x; for (i = 0; i < (int)sizeof P; i++) ((u8 *)P)[i] = x; for (i = 0; i < 4; i++) cck[i] = x, ccv[i] = x; }
#endif
/* prog: nq units of 16 bytes; ct: control word 0x1d60; result: new length (0 = leave the program as it is), registers in *regs */
int fpo(const u32 *prog, int nq, u32 ct, u32 *out, int room, int *regs) {
    int n = decode(prog, nq); if (!n) return 0;
    forward(n); backward(n, ct); return encode(n, out, room, regs);
}
