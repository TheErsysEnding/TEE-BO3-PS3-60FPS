/* hot.c: the parts that run most of the time (compiled with -O2) */
#include "common.h"
/* ---- cell of a point: way through the tree of the map (old: 4b40) */
SEC("b") u32 walk(u32 W, vf px, vf py, vf pz)
{
    u32 node = rd32(W + 380), planes; s32 c1 = rd32(W + 372) + 1; planes = rd32(W + 376);
    for (;;) {
        u32 nr = rd16(node); s32 d = nr - c1; vf q, t;
        if (d < 0) return nr - 1;
        q = ld4(planes + 20 * d);
        t = FM(py, spu_rlqwbyte(q, 4)); t = FMA(px, q, t); t = FMA(pz, spu_rlqwbyte(q, 8), t); t = FS(t, spu_rlqwbyte(q, 12));
        if (spu_extract(spu_cmpgt(t, V(0.0f)), 0)) node += 4; else node += 2 * rd16(node + 2);
    }
}
/* ---- 56 colours -> 64 pixels -> graphics memory (old: 7698) */
static const signed char ORD[64] __attribute__((aligned(16))) = { 0,1,4,5,16,17,20,-1, 2,3,6,7,18,19,-1,21, 8,9,12,13,22,-1,24,25, 10,11,14,15,-1,23,26,27, 28,29,32,-1,40,41,44,45, 30,31,-1,33,42,43,46,47, 34,-1,36,37,48,49,52,53, -1,35,38,39,50,51,54,55 };
IN vu byte4(vf v)
{
    vf lim = V(32.0f), x = spu_sel(v, lim, spu_cmpgt(v, lim)), y = FM(x, V(0.03125f)), e = spu_rsqrte(y), s = FM(e, y), r = FNMS(e, s, FBITS(0x3f800001)), z = FMA(r, FM(s, V(0.5f)), s);
    return spu_and(spu_convtu(FM(z, V(255.0f)), 0), 255);
}
SEC("b") NI void n_paint(u32 tex)
{
    vf *A = ACC; vu *P = PIX, *T; int g, i; vu z; u32 *W = (u32 *)PIX; u32 rg = ST->ring;
    for (g = 0; g < 14; g++) P[g] = spu_or(spu_or(spu_sl(byte4(A[g]), 16), spu_sl(byte4(A[14 + g]), 8)), spu_or(byte4(A[28 + g]), V(0xff000000u)));
    z = byte4(V(0.0f)); P[14] = spu_or(spu_or(spu_sl(z, 16), spu_sl(z, 8)), z);
    T = TEX + 16 * (rg & 3); ST->ring = rg + 1; if (rg > 3) { spu_writech(MFC_WrTagMask, 1 << (TP + (rg & 3))); spu_writech(MFC_WrTagUpdate, 2); spu_readch(MFC_RdTagStat); }
    for (i = 0; i < 64; i += 4) {
        int a = ORD[i], b = ORD[i + 1], c = ORD[i + 2], d = ORD[i + 3];
        vu q = spu_promote(W[a < 0 ? 56 : a], 0); q = spu_insert(W[b < 0 ? 56 : b], q, 1); q = spu_insert(W[c < 0 ? 56 : c], q, 2); q = spu_insert(W[d < 0 ? 56 : d], q, 3); T[i >> 2] = q;
    }
    spu_writech(MFC_LSA, (u32)T); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, tex); spu_writech(MFC_Size, 256); spu_writech(MFC_TagID, TP + (rg & 3)); spu_writech(MFC_Cmd, 0x20);
}
/* ---- one colour of the light grid (54 bytes = 9 x 3 numbers) for all 56 directions, times scale, added to what is there (old: 74b0 and the loop 8d00) */
SEC("b") NI void n_eval(u32 ea, vf *coef, vf scale, int add)
{
    const u8 *s = spanf(ea, 54); vf c[9], *A = ACC, *B = BASIS; int k, g; vf zero = V(0.0f);
    vf r0, r1, r2, r3, r4, r5, r6, r7, r8, g0, g1, g2, g3, g4, g5, g6, g7, g8, b0, b1, b2, b3, b4, b5, b6, b7, b8; vu keep = add ? V(~0u) : V(0u);
    for (k = 0; k < 9; k++, s += 6) {
        vu q = ldu(s); vf x;
        q = spu_shuffle(q, q, ((vb){128,128,0,1,128,128,2,3,128,128,4,5,128,128,128,128}));
        x = FM(spu_convtf(q, 0), FBITS(0x37800080)); x = FMA(x, V(32.0f), V(-16.0f)); x = (vf)spu_and((vu)x, ((vu){~0u, ~0u, ~0u, 0})); x = FM(scale, x); c[k] = x;
        coef[k] = add ? FA(coef[k], x) : x;
    }
#define SP(i) r##i = V(spu_extract(c[i], 0)); g##i = V(spu_extract(c[i], 1)); b##i = V(spu_extract(c[i], 2));
    SP(0) SP(1) SP(2) SP(3) SP(4) SP(5) SP(6) SP(7) SP(8)
    for (g = 0; g < 14; g += 2, A += 2, B += 16) {
        vf u0, u1, u2, w0, w1, w2;
#define ST1(i, j) u0 = FMA(r##i, B[j], u0); u1 = FMA(g##i, B[j], u1); u2 = FMA(b##i, B[j], u2); w0 = FMA(r##i, B[8 + j], w0); w1 = FMA(g##i, B[8 + j], w1); w2 = FMA(b##i, B[8 + j], w2);
        u0 = w0 = r0; u1 = w1 = g0; u2 = w2 = b0;
        ST1(1, 0) ST1(2, 1) ST1(3, 2) ST1(4, 3) ST1(5, 4) ST1(6, 5) ST1(7, 6) ST1(8, 7)
#define PUT(i, v) v = spu_sel(v, zero, spu_cmpgt(zero, v)); A[i] = spu_sel(v, FA(A[i], v), keep);
        PUT(0, u0) PUT(1, w0) PUT(14, u1) PUT(15, w1) PUT(28, u2) PUT(29, w2)
    }
}
