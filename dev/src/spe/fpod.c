/* fpow.c - third version of the shortening for the SPE: the same result as fpov.c (constant folding, simpler instructions, dead code), but nearly without branches.
   Forwards every register component is either a number or UNKNOWN (all bits set, no result can have that pattern).
   Backwards "needed" is kept per full register as eight halfword masks: H(2n).xyzw, H(2n+1).xyzw; R(n).x covers the first two of them and so on.
   Component sets: x 8, y 4, z 2, w 1 (order of the gather instruction). In doubt the program stays as it is (result 0). */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef vector unsigned int vu; typedef vector float vf; typedef vector unsigned char vb; typedef vector signed int vi; typedef vector unsigned short vh;
#define NMAX 200
#define E0(v) spu_extract(v, 0)
#define E1(v) spu_extract(v, 1)
#define E2(v) spu_extract(v, 2)
#define E3(v) spu_extract(v, 3)
#define GAT(m) E0(spu_gather(m))
#define MSK(n) spu_maskw(n)
#define likely(x) __builtin_expect(!!(x), 1)
#define unlikely(x) __builtin_expect(!!(x), 0)
#define AT(t, off, ty) (*(ty *)((char *)(t) + (off)))     /* table entry by byte offset */
#define SW(v, p) spu_shuffle(v, v, (vb)(p))
/* kinds; up to K_MAD the common way: a * b + c */
enum { K_MOV, K_MUL, K_ADD, K_MAD, K_CMP, K_DIV, K_OTH, K_DP, K_SC, K_FR, K_FEN, K_KIL, K_NO };
#define CW 0xf00                                          /* operand is read component by component */
#define T(k, a, b, c) { 0x80000000u | k, a, b, c }
#define NO T(K_NO, 0, 0, 0)
static const vu OT[64] = {
    T(K_FEN, 0, 0, 0), T(K_MOV, CW, 0, 0), T(K_MUL, CW, CW, 0), T(K_ADD, CW, CW, 0), T(K_MAD, CW, CW, CW), T(K_DP, 14, 14, 0), T(K_DP, 15, 15, 0), NO,
    T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0),
    T(K_FR, CW, 0, 0), T(K_FR, CW, 0, 0), T(K_KIL, 0, 0, 0), NO, NO, T(K_OTH, CW, 0, 0), T(K_OTH, CW, 0, 0), T(K_OTH, 14, 0, 0),
    T(K_OTH, 15, 0, 0), NO, T(K_SC, 8, 0, 0), T(K_SC, 8, 0, 0), T(K_OTH, 8, 0, 0), T(K_OTH, 8, 0, 0), NO, NO,
    NO, NO, T(K_OTH, 8, 0, 0), T(K_OTH, 8, 0, 0), NO, NO, NO, NO, NO, NO, NO, NO, NO, NO, NO, T(K_OTH, 14, 8, 0),
    NO, T(K_OTH, 14, 8, 0), NO, NO, NO, NO, NO, NO,
    T(K_DP, 12, 12, 0), T(K_OTH, 14, 0, 0), T(K_DIV, CW, 8, 0), T(K_DIV, CW, 8, 0), NO, T(K_FEN, 0, 0, 0), T(K_FEN, 0, 0, 0), NO };
#define F4 { ~0u, ~0u, ~0u, ~0u }
#define O4 { 0, 0, 0, 0 }
static const vu AM[4][4] = { { F4, O4, F4, O4 }, { O4, O4, F4, O4 }, { F4, F4, O4, O4 }, { O4, O4, O4, O4 } };      /* MOV MUL ADD MAD: b := 1, c := second operand, c := 0 */
#define W4(x, y, z, w) { -(x), -(y), -(z), -(w) }
static const vu WM[16] = { W4(0u, 0u, 0u, 0u), W4(1u, 0u, 0u, 0u), W4(0u, 1u, 0u, 0u), W4(1u, 1u, 0u, 0u), W4(0u, 0u, 1u, 0u), W4(1u, 0u, 1u, 0u), W4(0u, 1u, 1u, 0u), W4(1u, 1u, 1u, 0u),
    W4(0u, 0u, 0u, 1u), W4(1u, 0u, 0u, 1u), W4(0u, 1u, 0u, 1u), W4(1u, 1u, 0u, 1u), W4(0u, 0u, 1u, 1u), W4(1u, 0u, 1u, 1u), W4(0u, 1u, 1u, 1u), W4(1u, 1u, 1u, 1u) };                /* write mask of the instruction (x = 1) as words */
#define Z4(a, b, c, d) { (a) << 9, 0, 0, 0 }, { (b) << 9, 0, 0, 0 }, { (c) << 9, 0, 0, 0 }, { (d) << 9, 0, 0, 0 }
static const vu REV[16] = { Z4(0, 8, 4, 12), Z4(2, 10, 6, 14), Z4(1, 9, 5, 13), Z4(3, 11, 7, 15) };                  /* x 8 .. w 1 -> bits 9 .. 12 of the instruction */
#define V4(x) { x, x, x, x }
static const vf SCL[8] = { V4(1.f), V4(2.f), V4(4.f), V4(8.f), V4(1.f), V4(.5f), V4(.25f), V4(.125f) }, LIM[2] = { V4(1e30f), V4(65000.f) };
static const vu RND[2] = { V4(0), V4(0x1000) }, RNA[2] = { V4(~0u), V4(0xffffe000) };
/* halfword masks of the full register <-> word masks of the four components; class 0: R, 1: H even, 2: H odd */
#define X 128
static const vb L2W[3] = { { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 }, { 0, 1, 0, 1, 2, 3, 2, 3, 4, 5, 4, 5, 6, 7, 6, 7 }, { 8, 9, 8, 9, 10, 11, 10, 11, 12, 13, 12, 13, 14, 15, 14, 15 } },
    W2L[3] = { { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 }, { 0, 1, 4, 5, 8, 9, 12, 13, X, X, X, X, X, X, X, X }, { X, X, X, X, X, X, X, X, 0, 1, 4, 5, 8, 9, 12, 13 } };
/* writing one kind of register makes the other kind unknown: R -> H even, H odd; H -> R (x from xy, y from zw) */
static const vb OV1[3] = { { 0, 1, 2, 3, 0, 1, 2, 3, 4, 5, 6, 7, 4, 5, 6, 7 }, { 0, 1, 2, 3, 8, 9, 10, 11, X, X, X, X, X, X, X, X }, { X, X, X, X, X, X, X, X, 0, 1, 2, 3, 8, 9, 10, 11 } }, OV2 = { 8, 9, 10, 11, 8, 9, 10, 11, 12, 13, 14, 15, 12, 13, 14, 15 };
static const vu OVH[3] = { O4, F4, F4 };
typedef struct { vu w, c; vf v0, v1, v2, r; vu a, pad; } FI;                 /* a: kind (forwards), condition always true, 0, 1 constant in use | 2 alive */
static vu PAT[256]; static vf RV[194]; static vu LV[65]; static FI P[NMAX + 1]; static u32 ready;
static void init(void) { int i; vu a = { 0, 1, 2, 3 }; const vu st = spu_splats(4u); for (i = 0; i < 256; i += 4) { int k; for (k = 0; k < 4; k++) { vu n = spu_splats((u32)(i + k)), v = spu_and(spu_rlmask(n, ((vi){ 0, -2, -4, -6 })), 3); v = spu_or(spu_sl(v, 2), spu_sl(v, 10)); PAT[i + k] = spu_add(spu_or(v, spu_sl(v, 16)), 0x00010203); } } (void)a; (void)st; ready = 0x5a5a; }
static inline vf rcp(vf x) { vf y = spu_re(x); return spu_madd(spu_nmsub(x, y, spu_splats(1.f)), y, y); }
static inline vf rsq(vf x) { vf y = spu_rsqrte(x), h = spu_splats(.5f); return spu_madd(spu_mul(h, y), spu_nmsub(spu_mul(x, y), y, spu_splats(1.f)), y); }
static inline vf fabsv(vf x) { return (vf)spu_and((vu)x, 0x7fffffff); }
static inline vf flr(vf x) { vf f = spu_convtf(spu_convts(x, 0), 0); return spu_sub(f, (vf)spu_and(spu_cmpgt(f, x), (vu)spu_splats(1.f))); }
static const vu C8421 = { 8, 4, 2, 1 };
/* components read through the pattern p by the positions u (word masks) */
static inline vu rd(vu p, vu u) { return spu_maskw(E0(spu_orx(spu_and(SW(C8421, p), u)))); }
int fpo(vu *prog, int nq, u32 ct, int *regs) {
    const vu ones = spu_splats(~0u), zero = spu_splats(0u), sign = spu_splats(0x80000000u); const vf one = spu_splats(1.f), fz = spu_splats(0.f); int o = 0, j; vu BAD = zero, CCK = zero; vf CCV = fz; FI *f = P; vu *q = prog, *end = prog + nq;
    if (unlikely(ready != 0x5a5a)) init();
    for (j = 0; j < 192; j += 8) { vu *t = (vu *)RV + j; t[0] = t[1] = t[2] = t[3] = t[4] = t[5] = t[6] = t[7] = ones; }
    for (j = 0; j < 64; j += 8) { vu *t = LV + j; t[0] = t[1] = t[2] = t[3] = t[4] = t[5] = t[6] = t[7] = zero; }
    LV[64] = zero; ((vu *)RV)[192] = ones; ((vu *)RV)[193] = ones;             /* 192: numbers of the instruction, 193: inputs and missing operands (never known) */
    /* ---- forwards: what is known? */
    for (;;) {
        vu w = spu_rl(q[0], 16), nx = spu_rl(q[1], 16); u32 d = E0(w), w1 = E1(w), w2 = E2(w); vu ot = OT[d >> 24 & 63]; u32 kd = E0(ot) & 15;
        if (unlikely(q >= end || f >= P + NMAX)) { *(vu *)0x2ed70 = spu_splats(0x10000u + (u32)(f - P)); return 0; }
        vu act = (vu)spu_cmpgt((vi)ot, 0), ty = spu_and(w, 3), isc = spu_and(spu_cmpeq(ty, 2), act), isi = spu_and(spu_cmpeq(ty, 1), act), ix = spu_and(spu_rlmask(w, -2), 127), px = spu_and(spu_rlmask(w, -5), 0xff0);
        u32 hasc = E0(spu_orx(isc)) & 1; vu mm = WM[d >> 9 & 15];
        BAD = spu_or(BAD, spu_or(spu_and(w, ((vu){ 0, 0xc0000000, 0x80000000, 0 })), spu_and(spu_cmpeq(ty, 3), act)));
        ix = spu_sl(spu_sel(spu_sel(ix, spu_splats(192u), isc), spu_splats(193u), spu_orc(isi, act)), 4); f->w = w; f->c = nx; RV[192] = (vf)spu_or(nx, zero); q += 1 + hasc;
        vu p0 = AT(PAT, E1(px), vu), p1 = AT(PAT, E2(px), vu), p2 = AT(PAT, E3(px), vu);
        vf v0 = AT(RV, E1(ix), vf), v1 = AT(RV, E2(ix), vf), v2 = AT(RV, E3(ix), vf); v0 = SW(v0, p0); v1 = SW(v1, p1); v2 = SW(v2, p2);
        vu u0 = spu_cmpeq((vu)v0, ones), u1 = spu_cmpeq((vu)v1, ones), u2 = spu_cmpeq((vu)v2, ones), sg = spu_and(spu_sl(w, 14), sign), ab = spu_and(spu_sl(w, ((vu){ 0, 2, 13, 13 })), sign);
#define S1 ((vu)spu_splats(0x04050607u))
#define S2 ((vu)spu_splats(0x08090a0bu))
#define S3 ((vu)spu_splats(0x0c0d0e0fu))
        v0 = (vf)spu_or(spu_xor(spu_andc((vu)v0, SW(ab, S1)), SW(sg, S1)), u0); v1 = (vf)spu_or(spu_xor(spu_andc((vu)v1, SW(ab, S2)), SW(sg, S2)), u1); v2 = (vf)spu_or(spu_xor(spu_andc((vu)v2, SW(ab, S3)), SW(sg, S3)), u2);
        u32 cond = w1 & 7 << 18, ck = 1; vf r; vu u; f->v0 = v0; f->v1 = v1; f->v2 = v2;
        if (unlikely(cond != 7 << 18)) {                  /* condition known? */
            vu p = PAT[w1 >> 21 & 255], kk = SW(CCK, p); vf cv = SW(CCV, p); cond >>= 18; vu t = spu_or(spu_or(spu_and(spu_cmpgt(fz, cv), spu_splats(-(cond & 1))), spu_and(spu_cmpeq(cv, fz), spu_splats(-(cond >> 1 & 1)))), spu_and(spu_cmpgt(cv, fz), spu_splats(-(cond >> 2 & 1)))), no = spu_andc(kk, t);
            if (kd == K_KIL) mm = ones;
            mm = spu_andc(mm, no); ck = GAT(spu_andc(mm, spu_and(kk, t))) == 0; }
        if (likely(kd <= K_MAD)) {                        /* a * b + c */
            const vu *A = AM[kd]; vf b = spu_sel(v1, one, A[0]), c = (vf)spu_andc((vu)spu_sel(v2, v1, A[1]), A[2]); vu ub = spu_andc(u1, A[0]), uc = spu_andc(spu_sel(u2, u1, A[1]), A[2]), un = spu_or(u0, ub);
            vf pr = (vf)spu_andc((vu)spu_mul(v0, b), un); un = spu_andc(spu_andc(un, spu_cmpeq(v0, fz)), spu_cmpeq(b, fz)); r = spu_add(pr, c); u = spu_or(un, uc); }
        else if (kd == K_CMP) {
            u32 op = d >> 24 & 63; vu g = spu_cmpgt(v0, v1), l = spu_cmpgt(v1, v0), t; u = spu_or(u0, u1);
            if (op == 9) r = spu_sel(v1, v0, g); else if (op == 8) r = spu_sel(v0, v1, g); else { t = op == 10 ? l : op == 11 ? spu_nor(l, l) : op == 12 ? spu_nor(g, g) : op == 13 ? g : op == 14 ? spu_or(l, g) : spu_nor(l, g); r = (vf)spu_and(t, (vu)one); } }
        else if (kd == K_OTH) { r = fz; u = ones; }
        else if (kd == K_DIV) { vf b = spu_splats(E0(v1)), a = fabsv(b); u32 op = d >> 24 & 63; vu ok = spu_andc(spu_cmpgt(a, spu_splats(1e-18f)), spu_splats(E0(u1))); u = spu_orc(u0, ok); r = spu_mul(v0, op == 58 ? rcp(b) : rsq(a)); }
        else if (kd == K_DP) { u32 N = E1(ot); vu bad = spu_andc(spu_andc(spu_or(u0, u1), spu_cmpeq(v0, fz)), spu_cmpeq(v1, fz)); vf s = (vf)spu_and(spu_andc((vu)spu_mul(v0, v1), spu_or(u0, u1)), MSK(N)); s = spu_add(s, spu_rlqwbyte(s, 8)); s = spu_add(s, spu_rlqwbyte(s, 4)); r = spu_splats(E0(s)); u = GAT(bad) & N ? ones : zero; }
        else if (kd == K_SC) { vf b = spu_splats(E0(v0)), a = fabsv(b); u32 op = d >> 24 & 63; u = spu_orc(spu_splats(E0(u0)), spu_cmpgt(a, spu_splats(1e-18f))); r = op == 26 ? rcp(b) : rsq(a); }
        else if (kd == K_FR) { r = flr(v0); if ((d >> 24 & 63) == 16) r = spu_sub(v0, r); u = spu_orc(u0, spu_cmpgt(spu_splats(1e6f), fabsv(v0))); }
        else if (kd == K_FEN) { f->a = (vu){ K_FEN, 1, 0, d >> 24 & 63 ? 2 : 0 }; f++; if (d & 1) break; continue; }
        else if (kd == K_KIL) { f->r = (vf)mm; f->a = (vu){ K_KIL, 0, 0, 0 }; f++; if (d & 1) break; continue; }
        else { *(vu *)0x2ed70 = (vu){ 0x20000u + (u32)(f - P), d, kd, (u32)(q - prog) }; return 0; }
        u32 pc = d >> 22 & 3, h = d >> 7 & 1, lo = h | (pc == 1), x = d >> 1 & 127, cl = x < 64 ? 0 : 1 + (x & 1);
        r = spu_mul(r, SCL[w2 >> 28 & 7]); u = spu_orc(u, spu_cmpgt(LIM[h], fabsv(r)));
        if (unlikely(pc == 2)) { r = spu_sel(r, spu_splats(2.f), spu_cmpgt(r, spu_splats(2.f))); r = spu_sel(r, spu_splats(-2.f), spu_cmpgt(spu_splats(-2.f), r)); r = spu_mul(flr(spu_madd(r, spu_splats(1024.f), spu_splats(.5f))), spu_splats(1.f / 1024.f)); }
        r = (vf)spu_and(spu_add((vu)r, RND[lo]), RNA[lo]);
        { vf s = spu_and(r, (vf)spu_cmpgt(r, fz)); s = spu_sel(s, one, spu_cmpgt(s, one)); r = spu_sel(r, s, (vu)spu_rlmaska((vi)spu_splats(d), -31)); }
        r = (vf)spu_or((vu)r, u); f->r = r; f->a = (vu){ kd, ck, 0, 0 }; f++;
        if (likely(!(d >> 30 & 1))) {
            vf ov = RV[x]; vf nr = ck ? r : (vf)spu_orc((vu)r, spu_cmpeq((vu)ov, (vu)r)); u32 i1 = cl ? (x & 63) >> 1 : 64 + 2 * x, i2 = cl ? 190 : 65 + 2 * x; vu t = spu_or(mm, spu_and(spu_rlqwbyte(mm, 4), OVH[cl])); vu *R0 = (vu *)RV;
            RV[x] = spu_sel(ov, nr, mm); R0[i1] = spu_or(R0[i1], spu_shuffle(t, t, OV1[cl])); R0[i2] = spu_or(R0[i2], spu_shuffle(mm, mm, OV2)); }
        if (unlikely(d >> 8 & 1)) { vu k = spu_nor(spu_cmpeq((vu)r, ones), zero), kc = ck ? k : spu_and(spu_and(k, CCK), spu_cmpeq(CCV, r)); CCV = spu_sel(CCV, r, mm); CCK = spu_sel(CCK, kc, mm); }
        if (d & 1) break;
    }
    if (unlikely(E0(spu_orx(BAD)))) { *(vu *)0x2ed70 = BAD; return 0; }
    /* ---- backwards: what is needed? */
    { u32 a = ct & 0x40 ? 0 : 1; LV[0] = (vu)spu_shuffle(ones, ones, W2L[a]); if (ct & 14) LV[1] = spu_or(LV[1], ((vu){ 0, 0, ~0u, 0 })); }
    vu lcc = zero, RM = spu_splats(0u); FI *last = 0, *e = f;
    while (f > P) {
        f--; vu a = f->a, w = f->w; u32 kd = E0(a), ck = E1(a), d = E0(w), w1 = E1(w);
        if (unlikely(kd >= K_FEN)) {
            if (kd == K_FEN) { if (!last) f->a = zero; continue; }
            vu mm = (vu)f->r; if (GAT(mm)) { f->a = (vu){ K_KIL, 0, 0, 2 }; if (!last) last = f; if ((w1 >> 18 & 7) != 7) lcc = spu_or(lcc, rd(PAT[w1 >> 21 & 255], ones)); }
            continue; }
        u32 x = d >> 1 & 127, nod = d >> 30 & 1, cl = x < 64 ? 0 : 1 + (x & 1), rn = nod ? 64 : cl ? (x & 63) >> 1 : x; vu mm = WM[d >> 9 & 15], lv = LV[rn], need = spu_and((vu)spu_cmpgt(spu_shuffle(lv, lv, L2W[cl]), 0), mm);
        if (unlikely(d >> 8 & 1)) { vu nc = spu_and(lcc, mm); if (!GAT(need) && !nod) { if (GAT(nc)) { d = (d & ~0xfeu) | 1u << 30 | 0xfe; nod = 1; rn = 64; } } if (!GAT(nc)) d &= ~0x100u; else if (ck) lcc = spu_andc(lcc, spu_or(need, nc)); need = spu_or(need, nc); }
        u32 m = GAT(need); if (!m) { f->a = zero; continue; }
        u32 op = d >> 24 & 63, w2 = E2(w), w3 = E3(w), o0 = (w1 & 0x3ffff) | (w1 >> 29 & 1) << 18, o1 = w2 & 0x7ffff, o2 = w3 & 0x7ffff; vf v0 = f->v0, v1 = f->v1, v2 = f->v2; vu c = f->c;
        if (unlikely(!GAT(spu_and(spu_cmpeq((vu)f->r, ones), need)))) { op = 1; d &= ~(1u << 31 | 3u << 22); w2 = 0; o0 = 2 | 0xe4 << 9; c = (vu)f->r; v0 = (vf)ones; }
        else if (likely(kd <= K_MAD) && kd) {             /* simpler instruction */
            u32 z0 = GAT(spu_andc(need, spu_cmpeq(v0, fz))), z1 = GAT(spu_andc(need, spu_cmpeq(v1, fz))), n0 = GAT(spu_andc(need, spu_cmpeq(v0, one))), n1 = GAT(spu_andc(need, spu_cmpeq(v1, one)));      /* 0: all needed components are 0 (1) */
            if (kd == K_MAD) {
                u32 z2 = GAT(spu_andc(need, spu_cmpeq(v2, fz)));
                if (!(z0 & z1)) { op = 1; o0 = o2; v0 = v2; }
                else if (!n0) { op = 3; o0 = o1; v0 = v1; o1 = o2; v1 = v2; z0 = z1; z1 = z2; }
                else if (!n1) { op = 3; o1 = o2; v1 = v2; z1 = z2; }
                else if (!z2) op = 2; }
            if (op == 2) { if (!n0) { op = 1; o0 = o1; v0 = v1; } else if (!n1) op = 1; }
            else if (op == 3) { if (!z0) { op = 1; o0 = o1; v0 = v1; } else if (!z1) op = 1; } }
        if (op == 1 && (o0 & 0x601ff) == x << 2 && !(d & 0xc0c00100u) && !(w2 >> 28 & 7) && !GAT(spu_andc(need, spu_cmpeq(PAT[o0 >> 9 & 255], PAT[0xe4])))) { f->a = zero; continue; }       /* onto itself: nothing happens */
        d = (d & ~0x1e00u) | E0(REV[m]);
        if (likely(ck)) { LV[rn] = spu_andc(lv, (vu)spu_shuffle(need, need, W2L[cl])); w1 = (w1 & ~0x1ffc0000u) | 7u << 18 | 0xe4u << 21; }
        else lcc = spu_or(lcc, rd(PAT[w1 >> 21 & 255], need));
        /* operands: one with a known number may become the constant if the instruction has none of its own */
        vu use = spu_or(spu_and(spu_rlmask(OT[op], -8), spu_splats(m)), spu_and(OT[op], 15)), U0 = MSK(E1(use)), U1 = MSK(E2(use)), U2 = MSK(E3(use)), vo = (vu){ rn, o0, o1, o2 }, us = spu_cmpgt(spu_and(use, ((vu){ 0, ~0u, ~0u, ~0u })), 0), ty = spu_and(vo, 3), isc = spu_and(spu_cmpeq(ty, 2), us), ist = spu_and(spu_cmpeq(ty, 0), us);
        u32 hc = GAT(isc); vu un = spu_gather(spu_and(spu_cmpeq((vu)v0, ones), U0)); u32 k0 = E0(un), k1 = GAT(spu_and(spu_cmpeq((vu)v1, ones), U1)), k2 = GAT(spu_and(spu_cmpeq((vu)v2, ones), U2)), tm = GAT(ist);
        u32 tk = (k0 ? 0 : 4) | (k1 ? 0 : 2) | (k2 ? 0 : 1); tk &= tm;
        if (unlikely(tk && !hc)) {
            if (tk & 4) { c = (vu)v0; o0 = 2 | 0xe4 << 9; tm &= ~4u; } else if (tk & 2) { c = (vu)v1; o1 = 2 | 0xe4 << 9; tm &= ~2u; } else { c = (vu)v2; o2 = 2 | 0xe4 << 9; tm &= ~1u; }
            hc = 1; vo = (vu){ rn, o0, o1, o2 }; }
        /* registers read */
        vu tv = MSK(tm), yy = spu_and(spu_rlmask(vo, -2), 127), hh = spu_cmpgt(yy, 63), rr = spu_sel(yy, spu_rlmask(spu_and(yy, 63), -1), hh), cc = spu_and(hh, spu_add(spu_and(yy, 1), 1)); rr = spu_sel(((vu){ rn, 64, 64, 64 }), rr, spu_and(tv, ((vu){ 0, ~0u, ~0u, ~0u })));
        vu pp = spu_and(spu_rlmask(vo, -5), 0xff0), q0 = rd(AT(PAT, E1(pp), vu), U0), q1 = rd(AT(PAT, E2(pp), vu), U1), q2 = rd(AT(PAT, E3(pp), vu), U2); rr = spu_sl(rr, 4); cc = spu_sl(cc, 4);
        q0 = spu_shuffle(q0, q0, AT(W2L, E1(cc), vb)); q1 = spu_shuffle(q1, q1, AT(W2L, E2(cc), vb)); q2 = spu_shuffle(q2, q2, AT(W2L, E3(cc), vb));
        AT(LV, E1(rr), vu) = spu_or(AT(LV, E1(rr), vu), q0); AT(LV, E2(rr), vu) = spu_or(AT(LV, E2(rr), vu), q1); AT(LV, E3(rr), vu) = spu_or(AT(LV, E3(rr), vu), q2); LV[64] = zero;
        rr = spu_andc(rr, spu_cmpeq(rr, 64 << 4)); RM = spu_sel(RM, rr, spu_cmpgt(rr, RM)); if (!last) last = f;
        d = (d & ~(63u << 24)) | op << 24; w1 = (w1 & 0xdffc0000) | (o0 & 0x3ffff) | (o0 >> 18 & 1) << 29; w2 = (w2 & 0x70000000) | (E2(use) ? o1 : 0); w3 = (w3 & 0xfff80000) | (E3(use) ? o2 : 0);
        f->w = (vu){ d, w1, w2, w3 }; f->c = c; f->a = (vu){ kd, ck, 0, 2 | (hc != 0) };
    }
    (void)e; if (!last) { *(vu *)0x2ed70 = spu_splats(0x40000u); return 0; }
    for (f = P, o = 0; f <= last; f++) {                  /* ---- write it down */
        u32 s = E3(f->a); if (!(s & 2)) continue;
        vu w = spu_andc(f->w, ((vu){ 1, 0, 0, 0 })); if (f == last) w = spu_or(w, ((vu){ 1, 0, 0, 0 }));
        prog[o++] = spu_rl(w, 16); if (s & 1) prog[o++] = spu_rl(f->c, 16); }
    { u32 a = E0(RM), b = E1(RM), c = E2(RM), d = E3(RM); a = a > b ? a : b; c = c > d ? c : d; a = a > c ? a : c; *regs = (a >> 4) + 1; }
    return o;
}
