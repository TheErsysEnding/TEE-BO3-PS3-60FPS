/* fpov.c - the fast version of fpo.c for the SPE: constant folding, simpler instructions and dead code of a pixel program with known constants, four components at once.
   Left out against fpo.c because they gain next to nothing: following copies, packing the numbers of several operands into one constant.
   Component sets are kept in the order of the gather instruction: x 8, y 4, z 2, w 1. In doubt the program stays as it is (result 0). */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef vector unsigned int vu; typedef vector float vf; typedef vector unsigned char vb; typedef vector signed int vi;
#define NMAX 200
#define E0(v) spu_extract(v, 0)
#define E1(v) spu_extract(v, 1)
#define E2(v) spu_extract(v, 2)
#define E3(v) spu_extract(v, 3)
#define PR(x) spu_promote((u32)(x), 0)
#define GAT(m) E0(spu_gather(m))
#define MSK(n) spu_maskw(n)
#define likely(x) __builtin_expect(!!(x), 1)
#define unlikely(x) __builtin_expect(!!(x), 0)
enum { K_NO, K_FEN, K_KIL, K_MOV, K_MUL, K_ADD, K_MAD, K_CMP, K_OTH, K_DP, K_SC, K_DIV, K_FR };
#define CW 0xf00                                          /* operand is read component by component */
#define T(k, a, b, c) { k, a, b, c }
static const vu OT[64] = {
    T(K_FEN, 0, 0, 0), T(K_MOV, CW, 0, 0), T(K_MUL, CW, CW, 0), T(K_ADD, CW, CW, 0), T(K_MAD, CW, CW, CW), T(K_DP, 14, 14, 0), T(K_DP, 15, 15, 0), T(0, 0, 0, 0),
    T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0), T(K_CMP, CW, CW, 0),
    T(K_FR, CW, 0, 0), T(K_FR, CW, 0, 0), T(K_KIL, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(K_OTH, CW, 0, 0), T(K_OTH, CW, 0, 0), T(K_OTH, 14, 0, 0),
    T(K_OTH, 15, 0, 0), T(0, 0, 0, 0), T(K_SC, 8, 0, 0), T(K_SC, 8, 0, 0), T(K_OTH, 8, 0, 0), T(K_OTH, 8, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0),
    T(0, 0, 0, 0), T(0, 0, 0, 0), T(K_OTH, 8, 0, 0), T(K_OTH, 8, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0),
    T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(K_OTH, 14, 8, 0),
    T(0, 0, 0, 0), T(K_OTH, 14, 8, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0), T(0, 0, 0, 0),
    T(K_DP, 12, 12, 0), T(K_OTH, 14, 0, 0), T(K_DIV, CW, 8, 0), T(K_DIV, CW, 8, 0), T(0, 0, 0, 0), T(K_FEN, 0, 0, 0), T(K_FEN, 0, 0, 0), T(0, 0, 0, 0) };
#define Z4(a, b, c, d) { a, 0, 0, 0 }, { b, 0, 0, 0 }, { c, 0, 0, 0 }, { d, 0, 0, 0 }
static const vu REV[16] = { Z4(0, 8, 4, 12), Z4(2, 10, 6, 14), Z4(1, 9, 5, 13), Z4(3, 11, 7, 15) };          /* x 1 .. w 8  <->  x 8 .. w 1 */
static const vu H2R[16] = { Z4(0, 4, 4, 4), Z4(8, 12, 12, 12), Z4(8, 12, 12, 12), Z4(8, 12, 12, 12) }, R2H[4] = { Z4(0, 3, 12, 15) }, FULL[16] = { Z4(0, 0, 0, 1), Z4(0, 0, 0, 1), Z4(0, 0, 0, 1), Z4(2, 2, 2, 3) };
static const vf SCL[8] = { { 1, 1, 1, 1 }, { 2, 2, 2, 2 }, { 4, 4, 4, 4 }, { 8, 8, 8, 8 }, { 1, 1, 1, 1 }, { .5f, .5f, .5f, .5f }, { .25f, .25f, .25f, .25f }, { .125f, .125f, .125f, .125f } };
typedef struct { vu w, c; vf sv[3], rv; vu a, k; } FI;    /* a: kind, mask, condition always true, 1 constant in use | 2 alive; k: known components of the operands and of the result */
static vu PAT[256]; static vf RV[130]; static vu RK[130], LN[130]; static FI P[NMAX]; static u32 ready __attribute__((section(".data"))) = 1;
static void init(void) { int i; for (i = 0; i < 256; i++) { vu v = spu_and(spu_rlmask(spu_splats((u32)i), ((vi){ 0, -2, -4, -6 })), 3); v = spu_or(spu_sl(v, 2), spu_sl(v, 10)); PAT[i] = spu_add(spu_or(v, spu_sl(v, 16)), 0x00010203); } ready = 0x5a5a; }
static inline vf rcp(vf x) { vf y = spu_re(x); return spu_madd(spu_nmsub(x, y, spu_splats(1.f)), y, y); }
static inline vf rsq(vf x) { vf y = spu_rsqrte(x), h = spu_splats(.5f); return spu_madd(spu_mul(h, y), spu_nmsub(spu_mul(x, y), y, spu_splats(1.f)), y); }
static inline vf fabsv(vf x) { return (vf)spu_and((vu)x, 0x7fffffff); }
static inline vf flr(vf x) { vf f = spu_convtf(spu_convts(x, 0), 0); return spu_sub(f, (vf)spu_and(spu_cmpgt(f, x), (vu)spu_splats(1.f))); }
#define SW(v, p) spu_shuffle(v, v, (vb)(p))
static const vb XXYY = { 0, 1, 2, 3, 0, 1, 2, 3, 4, 5, 6, 7, 4, 5, 6, 7 }, ZZWW = { 8, 9, 10, 11, 8, 9, 10, 11, 12, 13, 14, 15, 12, 13, 14, 15 }, LO = { 0, 1, 2, 3, 8, 9, 10, 11, 128, 128, 128, 128, 128, 128, 128, 128 }, HI = { 128, 128, 128, 128, 128, 128, 128, 128, 0, 1, 2, 3, 8, 9, 10, 11 };
static inline u32 comps(vu pat, u32 use) {                /* components read by the positions use */
    vi s = (vi)spu_and(spu_rlmask(pat, -2), 3); return E0(spu_orx(spu_rlmask(spu_and(MSK(use), 8), spu_sub(0, s)))); }
/* prog: nq units of 16 bytes, is overwritten with the shorter program; result: new length, 0 = unchanged */
int fpo(vu *prog, int nq, u32 ct, int *regs) {
    int n = 0, o = 0, j; vu CCK = spu_splats(0u); vf CCV = spu_splats(0.f); const vu ones = spu_splats(~0u), zero = spu_splats(0u); const vf one = spu_splats(1.f), fz = spu_splats(0.f); u32 bad = 0;
    if (unlikely(ready != 0x5a5a)) init();
    for (j = 0; j < 130; j += 2) RK[j] = RK[j + 1] = LN[j] = LN[j + 1] = zero;
    RK[126] = ones;                                       /* 126: numbers of the instruction, 127: inputs (never known); H62 and H63 are therefore not allowed */
    for (;;) {                                            /* ---- forwards: what is known? */
        if (unlikely(o >= nq || n >= NMAX)) return 0;
        FI *f = &P[n++]; vu w = spu_rl(prog[o++], 16); u32 d = E0(w), w1 = E1(w), op = d >> 24 & 63; vu ot = OT[op]; u32 kd = E0(ot); f->w = w;
        vu act = spu_cmpgt(ot, 0), ty = spu_and(w, 3), isc = spu_and(spu_cmpeq(ty, 2), act), isi = spu_and(spu_cmpeq(ty, 1), act), ix = spu_and(spu_rlmask(w, -2), 127); u32 hasc = GAT(isc) & 7;
        bad |= (kd == K_NO) | E2(w) >> 31 | w1 >> 30 | (GAT(spu_and(spu_cmpeq(ty, 3), act)) & 7) | (GAT(spu_and(spu_and(spu_cmpgt(ix, 31), spu_andc(act, spu_or(isc, isi))), spu_or(spu_cmpgt((vu)spu_splats(64u), ix), spu_cmpgt(ix, 125)))) & 7);
        if (unlikely(bad)) return 0;
        if (kd == K_FEN) { f->a = (vu){ K_FEN, 0, 1, op ? 2 : 0 }; if (d & 1) break; continue; }
        if (hasc) { if (unlikely(o >= nq)) return 0; vu c = spu_rl(prog[o++], 16); f->c = c; RV[126] = (vf)c; }
        u32 m = E0(REV[d >> 9 & 15]), cond = w1 >> 18 & 7, ck = 1; vu mm = MSK(m);
        if (cond != 7) {                                  /* condition known? */
            vu p = PAT[w1 >> 21 & 255], kk = SW(CCK, p); vf cv = SW(CCV, p); vu t = spu_or(spu_or(spu_and(spu_cmpgt(fz, cv), spu_splats(-(cond & 1))), spu_and(spu_cmpeq(cv, fz), spu_splats(-(cond >> 1 & 1)))), spu_and(spu_cmpgt(cv, fz), spu_splats(-(cond >> 2 & 1)))), no = spu_andc(kk, t);
            if (kd == K_KIL) mm = ones;
            mm = spu_andc(mm, no); m = GAT(mm); ck = GAT(spu_andc(mm, spu_and(kk, t))) == 0; }
        if (kd == K_KIL) { f->a = (vu){ K_KIL, m, 0, 0 }; if (d & 1) break; continue; }
        ix = spu_sel(spu_sel(ix, spu_splats(126u), isc), spu_splats(127u), isi);
        vu sg = spu_and(spu_sl(w, 14), 0x80000000), ab = spu_and(spu_sl(w, ((vu){ 0, 2, 13, 13 })), 0x80000000);
        vu p0 = PAT[w1 >> 9 & 255], p1 = PAT[E2(w) >> 9 & 255], p2 = PAT[E3(w) >> 9 & 255]; u32 i0 = E1(ix), i1 = E2(ix), i2 = E3(ix);
#define OPD(N, i, p, e) vf v##N = SW(RV[i], p); vu k##N = spu_and(SW(RK[i], p), spu_splats(spu_extract(act, e))); v##N = (vf)spu_xor(spu_andc((vu)v##N, spu_splats(spu_extract(ab, e))), spu_splats(spu_extract(sg, e)));
        OPD(0, i0, p0, 1) OPD(1, i1, p1, 2) OPD(2, i2, p2, 3)
        vf r = fz; vu k = zero; u32 any = GAT(spu_or(spu_or(k0, k1), k2)), sc = E2(w) >> 28 & 7;
        if (any) {
            vu z0 = spu_and(k0, spu_cmpeq(v0, fz)), z1 = spu_and(k1, spu_cmpeq(v1, fz)), k01 = spu_and(k0, k1), kz = spu_or(k01, spu_or(z0, z1)); vf pr = (vf)spu_and((vu)spu_mul(v0, v1), k01);
            switch (kd) {
            case K_MOV: r = v0; k = k0; break;
            case K_MUL: r = pr; k = kz; break;
            case K_ADD: r = spu_add(v0, v1); k = k01; break;
            case K_MAD: r = spu_add(pr, v2); k = spu_and(kz, k2); break;
            case K_CMP: { vu g = spu_cmpgt(v0, v1), l = spu_cmpgt(v1, v0), t; k = k01; if (op == 8) r = spu_sel(v0, v1, g); else if (op == 9) r = spu_sel(v1, v0, g); else { t = op == 10 ? l : op == 11 ? spu_nor(l, l) : op == 12 ? spu_nor(g, g) : op == 13 ? g : op == 14 ? spu_or(l, g) : spu_nor(l, g); r = (vf)spu_and(t, (vu)one); } break; }
            case K_DP: { u32 N = E1(ot); if ((GAT(kz) & N) == N) { vf s = (vf)spu_and((vu)pr, MSK(N)); s = spu_add(s, spu_rlqwbyte(s, 8)); s = spu_add(s, spu_rlqwbyte(s, 4)); r = spu_splats(E0(s)); k = ones; } break; }
            case K_SC: { vf a = fabsv(spu_splats(E0(v0))); if (E0(k0) && E0(spu_cmpgt(a, spu_splats(1e-18f)))) { r = op == 26 ? rcp(spu_splats(E0(v0))) : rsq(a); k = ones; } break; }
            case K_DIV: { vf b = spu_splats(E0(v1)), a = fabsv(b); if (E0(k1) && E0(spu_cmpgt(a, spu_splats(1e-18f)))) { r = spu_mul(v0, op == 58 ? rcp(b) : rsq(a)); k = k0; } break; }
            case K_FR: { vu s = spu_cmpgt(spu_splats(1e6f), fabsv(v0)); r = flr(v0); if (op == 16) r = spu_sub(v0, r); k = spu_and(k0, s); break; } }
            if (GAT(k)) { u32 pc = d >> 22 & 3, h = d >> 7 & 1;
                r = spu_mul(r, SCL[sc]); k = spu_and(k, spu_cmpgt(spu_splats(h ? 65000.f : 1e30f), fabsv(r)));
                if (pc == 2) { r = spu_sel(r, spu_splats(2.f), spu_cmpgt(r, spu_splats(2.f))); r = spu_sel(r, spu_splats(-2.f), spu_cmpgt(spu_splats(-2.f), r)); r = spu_mul(flr(spu_madd(r, spu_splats(1024.f), spu_splats(.5f))), spu_splats(1.f / 1024.f)); }
                if (h | (pc == 1)) r = (vf)spu_and(spu_add((vu)r, 0x1000), 0xffffe000);
                if (d >> 31) { r = spu_and(r, (vf)spu_cmpgt(r, fz)); r = spu_sel(r, one, spu_cmpgt(r, one)); } } }
        f->sv[0] = v0; f->sv[1] = v1; f->sv[2] = v2; f->rv = r; k = spu_and(k, mm); f->a = (vu){ kd, m, ck, 0 }; f->k = (vu){ GAT(k0), GAT(k1), GAT(k2), GAT(k) };
        /* conditional: stays known only if both numbers are the same */
        if (!(d >> 30 & 1)) { u32 x = d >> 1 & 127, q = x & 63; if (unlikely((x < 64 && x > 31) || x > 125)) return 0;
            vf ov = RV[x]; vu ok = RK[x]; if (!ck) k = spu_and(spu_and(k, ok), spu_cmpeq(ov, r));
            RV[x] = spu_sel(ov, r, mm); RK[x] = spu_sel(ok, k, mm);
            if (x < 64) { RK[64 + 2 * x] = spu_andc(RK[64 + 2 * x], SW(mm, XXYY)); if (2 * x + 65 < 126) RK[65 + 2 * x] = spu_andc(RK[65 + 2 * x], SW(mm, ZZWW)); }
            else { vu t = spu_or(mm, spu_rlqwbyte(mm, 4)); RK[q >> 1] = spu_andc(RK[q >> 1], SW(t, q & 1 ? HI : LO)); } }
        if (d >> 8 & 1) { vu kc = ck ? k : spu_and(spu_and(k, CCK), spu_cmpeq(CCV, r)); CCV = spu_sel(CCV, r, mm); CCK = spu_sel(CCK, kc, mm); }
        if (d & 1) break;
    }
    /* ---- backwards: what is needed? */
    LN[ct & 0x40 ? 0 : 64] = PR(15); if (ct & 14) LN[1] = PR(2);
    u32 lcc = 0, R = 1; int last = -1;
    for (j = n - 1; j >= 0; j--) {
        FI *f = &P[j]; vu a = f->a, w = f->w; u32 kd = E0(a), m = E1(a), ck = E2(a), d = E0(w), w1 = E1(w);
        if (kd == K_FEN) { if (last < 0) f->a = zero; continue; }
        if (kd == K_KIL) { if (m) { f->a = (vu){ K_KIL, m, 0, 2 }; if (last < 0) last = j; if ((w1 >> 18 & 7) != 7) lcc |= comps(PAT[w1 >> 21 & 255], 15); } continue; }
        u32 x = d >> 1 & 127, q = x & 63, nod = d >> 30 & 1, cc = d >> 8 & 1, need = 0, nc = cc ? lcc & m : 0;
        if (!nod) { if (x < 64) need = E0(LN[x]) | E0(H2R[E0(LN[64 + 2 * x])]) | E0(H2R[E0(LN[65 + 2 * x])]) >> 2; else need = E0(LN[x]) | E0(R2H[E0(LN[q >> 1]) >> (q & 1 ? 0 : 2) & 3]); need &= m; }
        if (!(need | nc)) continue;
        if (!nc) d &= ~0x100u; if (!need && !nod) { d = (d & ~0xfeu) | 1u << 30 | 0xfe; nod = 1; }
        m = need | nc; d = (d & ~0x1e00u) | E0(REV[m]) << 9;
        vu kn = f->k; u32 op = d >> 24 & 63, w2 = E2(w), w3 = E3(w), o0 = (w1 & 0x3ffff) | (w1 >> 29 & 1) << 18, o1 = w2 & 0x7ffff, o2 = w3 & 0x7ffff, kr = E3(kn), k0 = E0(kn), k1 = E1(kn), k2 = E2(kn); vf s0 = f->sv[0], s1 = f->sv[1], s2 = f->sv[2]; vu c = f->c;
        if ((kr & m) == m) { op = 1; d &= ~(1u << 31 | 3u << 22); w2 = 0; o0 = 2 | 0xe4 << 9; c = (vu)f->rv; k0 = 0; }
        else if (kd >= K_MUL && kd <= K_MAD) {            /* simpler instruction */
            vu e0 = MSK(k0), e1 = MSK(k1), e2 = MSK(k2); u32 z0 = GAT(spu_and(e0, spu_cmpeq(s0, fz))), z1 = GAT(spu_and(e1, spu_cmpeq(s1, fz))), z2 = GAT(spu_and(e2, spu_cmpeq(s2, fz))), n0 = GAT(spu_and(e0, spu_cmpeq(s0, one))), n1 = GAT(spu_and(e1, spu_cmpeq(s1, one)));
            if (op == 4) {
                if (!(m & ~(z0 | z1))) { op = 1; o0 = o2; k0 = k2; s0 = s2; }
                else if (!(m & ~n0)) { op = 3; o0 = o1; k0 = k1; s0 = s1; o1 = o2; k1 = k2; s1 = s2; z0 = z1; z1 = z2; }
                else if (!(m & ~n1)) { op = 3; o1 = o2; k1 = k2; s1 = s2; z1 = z2; }
                else if (!(m & ~z2)) op = 2; }
            if (op == 2) { if (!(m & ~n0)) { op = 1; o0 = o1; k0 = k1; s0 = s1; } else if (!(m & ~n1)) op = 1; }
            else if (op == 3) { if (!(m & ~z0)) { op = 1; o0 = o1; k0 = k1; s0 = s1; } else if (!(m & ~z1)) op = 1; } }
        if (op == 1 && (o0 & 0x601ff) == x << 2 && !(d & 0xc0c00100u) && !(w2 >> 28 & 7) && !(m & ~GAT(spu_cmpeq(PAT[o0 >> 9 & 255], PAT[0xe4])))) { f->a = (vu){ kd, m, ck, 0 }; continue; }       /* onto itself: nothing happens */
        if (!nod) { u32 h = x < 64 ? x : q >> 1; if (h + 1 > R) R = h + 1; }
        if (ck) {
            if (!nod) { if (x < 64) { LN[x] = spu_andc(LN[x], PR(m)); LN[64 + 2 * x] = spu_andc(LN[64 + 2 * x], R2H[m >> 2]); LN[65 + 2 * x] = spu_andc(LN[65 + 2 * x], R2H[m & 3]); } else { LN[x] = spu_andc(LN[x], PR(m)); LN[q >> 1] = spu_andc(LN[q >> 1], PR(E0(FULL[m]) << (q & 1 ? 0 : 2))); } }
            if (nc) lcc &= ~m;
            w1 = (w1 & ~0x1ffc0000u) | 7u << 18 | 0xe4u << 21; }
        else lcc |= comps(PAT[w1 >> 21 & 255], m);
        /* operands: one with a known number may become the constant if the instruction has none of its own */
        vu use = spu_or(spu_and(spu_rlmask(OT[op], -8), spu_splats(m)), spu_and(OT[op], 15)); u32 u0 = E1(use), u1 = E2(use), u2 = E3(use), hc = (u0 && (o0 & 3) == 2) | (u1 && (o1 & 3) == 2) | (u2 && (o2 & 3) == 2);
#define TAKE(o, u, k, s) if (!hc && u && (o & 3) == 0 && !(u & ~k)) { c = (vu)s; o = 2 | 0xe4 << 9; hc = 1; }
        if (!hc) { TAKE(o0, u0, k0, s0) TAKE(o1, u1, k1, s1) TAKE(o2, u2, k2, s2) }
#define LIVE(o, u) if (u && (o & 3) == 0) { u32 y = o >> 2 & 127, h = y < 64 ? y : (y & 63) >> 1; LN[y] = spu_or(LN[y], PR(comps(PAT[o >> 9 & 255], u))); if (h + 1 > R) R = h + 1; }
        LIVE(o0, u0) LIVE(o1, u1) LIVE(o2, u2)
        if (last < 0) last = j;
        d = (d & ~(63u << 24)) | op << 24; w1 = (w1 & 0xdffc0000) | (o0 & 0x3ffff) | (o0 >> 18 & 1) << 29; w2 = (w2 & 0x70000000) | (u1 ? o1 : 0); w3 = (w3 & 0xfff80000) | (u2 ? o2 : 0);
        f->w = (vu){ d, w1, w2, w3 }; f->c = c; f->a = (vu){ kd, m, ck, 2 | hc };
    }
    if (last < 0) return 0;
    for (o = j = 0; j <= last; j++) {                     /* ---- write it down */
        FI *f = &P[j]; u32 e = E3(f->a); if (!(e & 2)) continue;
        vu w = spu_andc(f->w, ((vu){ 1, 0, 0, 0 })); if (j == last) w = spu_or(w, ((vu){ 1, 0, 0, 0 }));
        prog[o++] = spu_rl(w, 16); if (e & 1) prog[o++] = spu_rl(f->c, 16); }
    *regs = R; return o;
}
