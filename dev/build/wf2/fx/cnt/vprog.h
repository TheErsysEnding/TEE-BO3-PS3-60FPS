/* rsxsim: vertex programs. Decoded once into VI, then calculated per vertex with 4 wide vectors */
#ifndef VPROG_H
#define VPROG_H
#include "common.h"
enum { V_NOP, V_MOV, V_MUL, V_ADD, V_MAD, V_DP3, V_DPH, V_DP4, V_DST, V_MIN, V_MAX, V_SLT, V_SGE, V_ARL, V_FRC, V_FLR, V_SEQ, V_SFL, V_SGT, V_SLE, V_SNE, V_STR, V_SSG, V_TXL = 25 };
enum { S_NOP, S_MOV, S_RCP, S_RCC, S_RSQ, S_EXP, S_LOG, S_LIT, S_BRA, S_BRI, S_CAL, S_CLI, S_RET, S_LG2, S_EX2, S_SIN, S_COS, S_BRB, S_CLB, S_PSH, S_POP };
typedef struct { __m128i sh; __m128 sgn, am; u16 c; u8 t, r, ix; } VSrc;
typedef struct { VSrc s[3]; __m128 vm, sm; __m128i csw; u16 tgt; u8 vop, sop, vt, st, vo, so, sat, cte, cond, ccw, cr, asel, acomp, ixin, in, tex, end, bidx, btrue; } VI;
typedef struct { u64 hash; int n, start; u32 inmask, outmask; VI *i; u32 (*w)[4]; int txl; } VP;
#define MAXVP 4096
static VP *vps[MAXVP]; static int nvps;
typedef struct { u64 hash; VP *p; char file[200]; } VpRep; static VpRep vprep[256]; static int nvprep;

static VP *vp_make(const u32 (*w)[4], int start, int nmax, u64 hash) {
    VP *p = calloc(1, sizeof *p); int n = nmax, k, j;
    p->hash = hash; p->n = n; p->start = start; p->i = aligned_alloc(64, (sizeof(VI) * n + 63) & ~63ul); memset(p->i, 0, sizeof(VI) * n); p->w = malloc(16 * n); memcpy(p->w, w, 16 * n);
    for (k = 0; k < n; k++) {
        u32 d0 = w[k][0], d1 = w[k][1], d2 = w[k][2], d3 = w[k][3]; VI *i = &p->i[k];
#define B(v, s, c) ((v) >> (s) & ((1u << (c)) - 1))
        u32 src[3] = { B(d1, 0, 8) << 9 | B(d2, 23, 9), B(d2, 6, 17), B(d2, 0, 6) << 11 | B(d3, 21, 11) };
        i->vop = B(d1, 22, 5); i->sop = B(d1, 27, 5); i->in = B(d1, 8, 4); i->end = d3 & 1; i->sat = B(d0, 26, 1); i->ixin = B(d0, 27, 1);
        i->cte = B(d0, 13, 1); i->cond = B(d0, 10, 3); i->ccw = B(d0, 14, 1) | B(d0, 29, 1); i->cr = B(d0, 25, 1); i->asel = B(d0, 24, 1); i->acomp = B(d0, 0, 2);
        i->csw = _mm_setr_epi32(B(d0, 8, 2), B(d0, 6, 2), B(d0, 4, 2), B(d0, 2, 2)); i->tex = B(d2, 8, 2);
        int dst = B(d3, 2, 5), vres = B(d0, 30, 1); i->vt = B(d0, 15, 6); i->st = B(d3, 7, 6); i->vo = vres && dst < 31 ? dst : 255; i->so = !vres && dst < 31 ? dst : 255; if (i->vt == 63) i->vt = 255; if (i->st == 63) i->st = 255;
        i->vm = _mm_castsi128_ps(_mm_setr_epi32(-(int)B(d3, 16, 1), -(int)B(d3, 15, 1), -(int)B(d3, 14, 1), -(int)B(d3, 13, 1))); i->sm = _mm_castsi128_ps(_mm_setr_epi32(-(int)B(d3, 20, 1), -(int)B(d3, 19, 1), -(int)B(d3, 18, 1), -(int)B(d3, 17, 1)));
        i->tgt = (B(d2, 0, 6) << 3 | B(d3, 29, 3)) | B(d0, 23, 1) << 9; i->bidx = B(d3, 23, 5); i->btrue = B(d3, 28, 1);
        static const u8 US[32] = { 0, 1, 3, 5, 7, 3, 3, 3, 3, 3, 3, 3, 3, 1, 1, 1, 3, 0, 3, 3, 3, 0, 1, 0, 0, 1 }; int us = US[i->vop]; if (i->sop && !(i->sop >= S_BRA && i->sop <= S_RET) && i->sop != S_BRB && i->sop != S_CLB) us |= 4;
        for (j = 0; j < 3; j++) { u32 v = src[j]; VSrc *s = &i->s[j]; s->t = us >> j & 1 ? v & 3 : 0; s->r = v >> 2 & 63; s->c = B(d1, 12, 10); s->ix = B(d3, 1, 1); s->sh = _mm_setr_epi32(v >> 14 & 3, v >> 12 & 3, v >> 10 & 3, v >> 8 & 3);
            s->sgn = _mm_castsi128_ps(_mm_set1_epi32(v >> 16 & 1 ? 0x80000000 : 0)); s->am = _mm_castsi128_ps(_mm_set1_epi32(d0 >> (21 + j) & 1 ? 0x7fffffff : -1)); if (s->t == 2) p->inmask |= 1u << i->in; }
        if (i->vo != 255) p->outmask |= 1u << i->vo; if (i->so != 255 && i->sop) p->outmask |= 1u << i->so; if (i->vop == V_TXL) p->txl = 1;
    }
    return p;
}
/* program that is loaded now; the hash is over the words from the start slot to the END bit */
static VP *vp_get(Ctx *c) {
    static VP *last[2]; static u32 lgen[2], lst[2]; u32 st = R(c, 0x1ea0) & 0x3ff; int n = 0, k; if (last[c->id] && lgen[c->id] == c->vpgen && lst[c->id] == st) return last[c->id];
    while (st + n < 1023 && !(c->vp[st + n][3] & 1)) n++; n++;
    /* a program can have a way behind its END bit that a jump leads to (and back from): then everything that was loaded belongs to it */
    { int e = n; for (k = 0; k < e; k++) { u32 so = c->vp[st + k][1] >> 27, t = (c->vp[st + k][2] & 63) << 3 | c->vp[st + k][3] >> 29 | (c->vp[st + k][0] >> 23 & 1) << 9; if ((so == S_BRI || so == S_BRB || so == S_BRA || so == S_CAL || so == S_CLI) && (int)t >= (int)st + e && c->vpl > (int)st + e) n = c->vpl - st; } }
    u64 h = fnv(c->vp[st], 16 * n); VP *p = 0;
    for (k = 0; k < nvps; k++) if (vps[k]->hash == h) { p = vps[k]; break; }
    if (!p) { p = vp_make((const u32 (*)[4])c->vp[st], st, n, h); if (nvps < MAXVP) vps[nvps++] = p; }
    if (c->id) for (k = 0; k < nvprep; k++) if (vprep[k].hash == h) { VP *o = p; int j, far = 0; p = vprep[k].p; for (j = 0; j < p->n; j++) if ((p->i[j].sop == S_BRI || p->i[j].sop == S_BRA || p->i[j].sop == S_BRB || p->i[j].sop == S_CAL || p->i[j].sop == S_CLI || p->i[j].sop == S_CLB) && p->i[j].tgt >= p->n) far = 1; p->start = far ? o->start : 0; }   /* jump targets as in the original (from slot 0 of the chip) or from the start of the file */
    last[c->id] = p; lgen[c->id] = c->vpgen; lst[c->id] = st; return p;
}
typedef struct { const u8 *base; int w; } VTex;
INL __m128 ccmask(__m128 v, int cond) { __m128 z = _mm_setzero_ps(), m = z; if (cond & 1) m = _mm_cmplt_ps(v, z); if (cond & 2) m = _mm_or_ps(m, _mm_cmpeq_ps(v, z)); if (cond & 4) m = _mm_or_ps(m, _mm_cmpgt_ps(v, z)); return m; }
INL float s0(__m128 v) { return _mm_cvtss_f32(v); }
INL __m128 hsum4(__m128 m) { __m128 t = _mm_add_ps(m, _mm_shuffle_ps(m, m, 0xb1)); t = _mm_add_ps(t, _mm_shuffle_ps(t, t, 0x4e)); return _mm_shuffle_ps(t, t, 0); }
/* runs the program for one vertex; returns the number of instructions */
static int vp_run(Ctx *c, const VP *p, const __m128 *in, const VTex *vt, __m128 *o) {
    __m128 T[64], CC[2]; int A[2][4]; int pc = 0, cnt = 0, stk[8], sp = 0, k; const __m128 one = _mm_set1_ps(1), zero = _mm_setzero_ps(); u32 bits = R(c, 0x1ff8);
    for (k = 0; k < 48; k++) T[k] = zero; memset(A, 0, sizeof A); CC[0] = CC[1] = zero; for (k = 1; k < 17; k++) o[k] = zero; o[0] = _mm_setr_ps(0, 0, 0, 1);
    while (pc < p->n && cnt < 2000) {
        const VI *i = &p->i[pc]; __m128 s[3], v = zero, x = zero, wm = _mm_castsi128_ps(_mm_set1_epi32(-1)); int a = A[i->asel][i->acomp]; cnt++;
        for (k = 0; k < 3; k++) { const VSrc *q = &i->s[k]; __m128 y; if (!q->t) { s[k] = zero; continue; } y = q->t == 1 ? T[q->r] : q->t == 2 ? in[(i->ixin ? i->in + a : i->in) & 15] : _mm_loadu_ps(c->vc[(q->ix ? q->c + a : q->c) & 1023]); s[k] = _mm_xor_ps(_mm_and_ps(_mm_permutevar_ps(y, q->sh), q->am), q->sgn); }
        if (i->cte) wm = ccmask(_mm_permutevar_ps(CC[i->cr], i->csw), i->cond);
        switch (i->vop) {
        case V_NOP: break; case V_MOV: v = s[0]; break; case V_MUL: v = _mm_mul_ps(s[0], s[1]); break; case V_ADD: v = _mm_add_ps(s[0], s[2]); break; case V_MAD: v = _mm_add_ps(_mm_mul_ps(s[0], s[1]), s[2]); break;
        case V_DP3: v = hsum4(_mm_blend_ps(_mm_mul_ps(s[0], s[1]), zero, 8)); break; case V_DPH: v = hsum4(_mm_blend_ps(_mm_mul_ps(s[0], s[1]), s[1], 8)); break; case V_DP4: v = hsum4(_mm_mul_ps(s[0], s[1])); break;
        case V_DST: { __m128 m = _mm_mul_ps(s[0], s[1]); v = _mm_blend_ps(_mm_blend_ps(_mm_blend_ps(one, m, 2), s[0], 4), s[1], 8); break; }
        case V_MIN: v = _mm_min_ps(s[0], s[1]); break; case V_MAX: v = _mm_max_ps(s[0], s[1]); break; case V_SLT: v = _mm_and_ps(_mm_cmplt_ps(s[0], s[1]), one); break; case V_SGE: v = _mm_and_ps(_mm_cmpge_ps(s[0], s[1]), one); break;
        case V_ARL: case V_FLR: v = _mm_floor_ps(s[0]); break; case V_FRC: v = _mm_sub_ps(s[0], _mm_floor_ps(s[0])); break; case V_SEQ: v = _mm_and_ps(_mm_cmpeq_ps(s[0], s[1]), one); break; case V_SFL: break;
        case V_SGT: v = _mm_and_ps(_mm_cmpgt_ps(s[0], s[1]), one); break; case V_SLE: v = _mm_and_ps(_mm_cmple_ps(s[0], s[1]), one); break; case V_SNE: v = _mm_and_ps(_mm_cmpneq_ps(s[0], s[1]), one); break; case V_STR: v = one; break;
        case V_SSG: v = _mm_sub_ps(_mm_and_ps(_mm_cmpgt_ps(s[0], zero), one), _mm_and_ps(_mm_cmplt_ps(s[0], zero), one)); break;
        case V_TXL: { float u[4]; _mm_storeu_ps(u, s[0]); const VTex *t = &vt[i->tex]; int q = (int)floorf(u[0] * t->w); if (t->base && q >= 0 && q < t->w) { const u8 *b = t->base + 16 * q; v = _mm_setr_ps(asf(be32(b)), asf(be32(b + 4)), asf(be32(b + 8)), asf(be32(b + 12))); } break; }
        default: break; }
        int jump = -1;
        if (i->sop) { __m128 y = s[2]; float f = s0(y); switch (i->sop) {
            case S_MOV: x = y; break; case S_RCP: x = _mm_set1_ps(1.f / f); break; case S_RCC: { float g = 1.f / f, q = fabsf(g); q = q < 5.42101e-20f ? 5.42101e-20f : q > 1.884467e19f ? 1.884467e19f : q; x = _mm_set1_ps(g < 0 ? -q : q); break; }
            case S_RSQ: x = _mm_set1_ps(1.f / sqrtf(fabsf(f))); break; case S_LG2: x = _mm_set1_ps(log2f(fabsf(f))); break; case S_EX2: x = _mm_set1_ps(exp2f(f)); break; case S_SIN: x = _mm_set1_ps(sinf(f)); break; case S_COS: x = _mm_set1_ps(cosf(f)); break;
            case S_EXP: { float g = floorf(f); x = _mm_setr_ps(exp2f(g), f - g, exp2f(f), 1); break; } case S_LOG: { float g = log2f(fabsf(f)), h = floorf(g); x = _mm_setr_ps(h, exp2f(g - h), g, 1); break; }
            case S_LIT: { float q[4]; _mm_storeu_ps(q, y); float pw = q[3] < -127.9961f ? -127.9961f : q[3] > 127.9961f ? 127.9961f : q[3]; float d = q[0] > 0 ? q[0] : 0, sp_ = q[0] > 0 ? exp2f(pw * log2f(q[1] > 0 ? q[1] : 1e-30f)) : 0; x = _mm_setr_ps(1, d, sp_, 1); break; }
            case S_BRI: case S_BRA: if (_mm_movemask_ps(_mm_permutevar_ps(wm, _mm_setzero_si128())) & 1) jump = i->tgt; break;
            case S_BRB: if ((int)(bits >> i->bidx & 1) == i->btrue) jump = i->tgt; break;
            case S_CAL: case S_CLI: if (_mm_movemask_ps(wm) & 1) { if (sp < 8) stk[sp++] = pc + 1; jump = i->tgt; } break;
            case S_RET: if (_mm_movemask_ps(wm) & 1) jump = sp ? stk[--sp] + p->start : p->start + p->n; break; default: break; } }
        if (i->sat) { v = _mm_min_ps(_mm_max_ps(v, zero), one); x = _mm_min_ps(_mm_max_ps(x, zero), one); }   /* bit 26 holds for both halves */
        __m128 vm = _mm_and_ps(i->vm, wm), sm = _mm_and_ps(i->sm, wm);
        if (i->vop) { if (i->vop == V_ARL) { if (i->vt != 255) { float q[4]; _mm_storeu_ps(q, v); int m = _mm_movemask_ps(vm), j; for (j = 0; j < 4; j++) if (m >> j & 1) A[i->vt & 1][j] = (int)q[j]; } }
            else if (i->vt != 255) T[i->vt] = _mm_blendv_ps(T[i->vt], v, vm);
            if (i->vo != 255 && i->vo < 17) o[i->vo] = _mm_blendv_ps(o[i->vo], v, vm);
            if (i->ccw) CC[i->cr] = _mm_blendv_ps(CC[i->cr], v, vm); }
        if (i->sop && (i->sop < S_BRA || i->sop > S_RET) && i->sop != S_BRB) { if (i->st != 255) T[i->st] = _mm_blendv_ps(T[i->st], x, sm); if (i->so != 255 && i->so < 17) o[i->so] = _mm_blendv_ps(o[i->so], x, sm); if (i->ccw && !i->vop) CC[i->cr] = _mm_blendv_ps(CC[i->cr], x, sm); }
        if (jump >= 0) { pc = jump - p->start; if (pc < 0) break; } else { if (i->end) break; pc++; }
    }
    return cnt;
}
/* ---- vertex arrays ---- */
typedef struct { const u8 *base; int type, size, stride, freq, mod, on; u32 lim; } VA;
INL __m128 va_get(const VA *a, u32 idx) {
    float v[4] = { 0, 0, 0, 1 }; int k; if (a->freq > 1) idx = a->mod ? idx % a->freq : idx / a->freq; u32 of = idx * a->stride; const u8 *b = a->base + of; if (of + 16 > a->lim) { outside++; return _mm_loadu_ps(v); }
    switch (a->type) {
    case 1: for (k = 0; k < a->size; k++) { float f = (i16_t_(be16(b + 2 * k))) / 32767.f; v[k] = f < -1 ? -1 : f; } break;
    case 2: for (k = 0; k < a->size; k++) v[k] = asf(be32(b + 4 * k)); break;
    case 3: for (k = 0; k < a->size; k++) v[k] = h2f(be16(b + 2 * k)); break;
    case 4: for (k = 0; k < a->size; k++) v[k] = b[k] / 255.f; break;
    case 5: for (k = 0; k < a->size; k++) v[k] = i16_t_(be16(b + 2 * k)); break;
    case 6: { u32 w = be32(b); int x = (i32)(w << 21) >> 21, y = (i32)(w << 10) >> 21, z = (i32)w >> 22; v[0] = x / 1023.f; v[1] = y / 1023.f; v[2] = z / 511.f; for (k = 0; k < 3; k++) if (v[k] < -1) v[k] = -1; break; }
    case 7: for (k = 0; k < a->size; k++) v[k] = b[k]; break; }
    return _mm_loadu_ps(v);
}
#endif
