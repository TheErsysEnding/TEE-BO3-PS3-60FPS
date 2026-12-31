/* ents.c: new light calculation of the SPE program r_sceneents_model (one new light set for every moving model, 0.115 ms each in the old program).
   The same numbers in the same order as before, bit by bit; what is new:
   - static world data (tree of the map, probes, light grid) is read in lines of 128 bytes that stay in the local store until the job ends
   - the 56 directions are calculated four at a time, their products once per job
   - the 64 pixels are made four at a time
   Local store: 15ba0..15bff state (the start code of the program clears 15800..15cff at the start of EVERY job), 1f000..30fff tables and lines. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef int s32;
typedef vector float vf; typedef vector unsigned int vu; typedef vector signed int vi; typedef vector unsigned char vb; typedef vector unsigned short vh;
struct state { u32 init, novol, old3, ring, turn; };
#define ST ((volatile struct state *)0x15ba0)
#define GLOB (*(u8 **)0x15c50)
#define DIRS ((float *)0x15810)                     /* 56 directions, 12 bytes each, made by the old code at 6008 */
#define BASIS ((vf *)0x1f000)                       /* 14 x 8 vectors */
#define TAGS ((u32 *)0x1f800)                       /* 512 addresses of the lines */
#define LINES ((u8 *)0x20000)                       /* 512 lines */
#define ACC ((vf *)0x30100)                         /* 3 x 14 vectors: red, green, blue */
#define AOS ((vf *)0x30400)                         /* 56 vectors, the form the old functions use */
#define PIX ((vu *)0x30800)                         /* 14 vectors of pixels and the pixel of the empty places */
#define TEX ((vu *)0x30c00)                         /* 4 x 256 bytes on their way to the graphics memory */
#define TL 5                                        /* tag of the lines */
#define TP 6                                        /* 6..9 tags of the four pixel buffers */
#define SEC(x) __attribute__((section(".text." x)))
#define NI __attribute__((noinline))
#define IN static inline __attribute__((always_inline))
/* old functions that stay */
extern void old_consts(const float *coefs, float *blk);                          /* 7ef0 */
extern void old_lights(vf *vals, const float *pos);                              /* 6188 */
extern void old_default(u32 tex, float *inten, float *blk);                      /* 7dc0 */
extern u32 old_box(const float *pos, const float *lo, const float *hi);          /* 6690 */
extern void old_eval168(const u8 *src, vf *vals, vf scale);                      /* 67e0 */
/* one instruction each, so that the compiler can not melt them into others */
IN vf FM(vf a, vf b) { vf r; asm("fm %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
IN vf FA(vf a, vf b) { vf r; asm("fa %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
IN vf FS(vf a, vf b) { vf r; asm("fs %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
#define FMA(a, b, c) spu_madd(a, b, c)
#define FMS(a, b, c) spu_msub(a, b, c)
#define FNMS(a, b, c) spu_nmsub(a, b, c)             /* c - a * b */
#define V(x) spu_splats(x)
#define FBITS(x) ((vf)spu_splats((u32)(x)))
IN vf RECIP(vf x, vf num) { vf e = spu_re(x), t = FM(num, e); return FMA(FNMS(t, x, num), e, t); }   /* num / x like the compiler of the game does it */

/* ---- lines: 512 places of 128 bytes; a line stands in its first place or, when that one is taken, in its second place */
#define SPAN ((vu *)0x31000)                        /* 256 bytes: a piece that lies in two lines */
#define P1(ea) ((ea) >> 7 & 511)
#define P2(ea) (((ea) >> 7) + 171 + ((ea) >> 16) * 37 & 511)
IN void start(u32 t, u32 i)
{
    spu_writech(MFC_LSA, (u32)LINES + i * 128); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, t); spu_writech(MFC_Size, 128); spu_writech(MFC_TagID, TL); spu_writech(MFC_Cmd, 0x40); TAGS[i] = t;
}
IN void settle(void) { spu_writech(MFC_WrTagMask, 1 << TL); spu_writech(MFC_WrTagUpdate, 2); spu_readch(MFC_RdTagStat); }
/* place of a line that is not in its first place; loads it when it is in none; bit 31 = the transfer still runs */
NI SEC("low1") u32 place(u32 ea)
{
    u32 t = ea & ~127u, i = P1(ea), j = P2(ea);
    if (TAGS[j] == t) return j;
    if (TAGS[i]) { if (!TAGS[j] || (ST->turn ^= 1)) i = j; }
    start(t, i); return i | 0x80000000;
}
NI SEC("low1") u8 *miss(u32 ea) { u32 i = place(ea); if (i >> 31) settle(); return LINES + (i & 511) * 128 + (ea & 127); }
IN u8 *at(u32 ea) { u32 i = P1(ea); if (__builtin_expect(TAGS[i] != (ea & ~127u), 0)) return miss(ea); return LINES + i * 128 + (ea & 127); }
NI SEC("low1") u8 *two(u32 ea)
{
    vu *a = (vu *)((u32)at(ea) & ~127u), *d = SPAN; int i;
    for (i = 0; i < 8; i++) d[i] = a[i];
    a = (vu *)at((ea & ~127u) + 128); for (i = 0; i < 8; i++) d[8 + i] = a[i];
    return (u8 *)SPAN + (ea & 127);
}
IN u8 *span(u32 ea, u32 n) { if (__builtin_expect((ea & 127) + n > 128, 0)) return two(ea); return at(ea); }
/* start a line without waiting; settle() before the next at() */
NI SEC("low1") void pre(u32 ea) { if (TAGS[P1(ea)] != (ea & ~127u)) place(ea); }
NI SEC("low1") u32 rd32(u32 ea) { return *(u32 *)at(ea); }
NI SEC("low1") u32 rd8(u32 ea) { return *at(ea); }
IN u32 rd16(u32 ea) { return *(u16 *)at(ea); }
NI SEC("low1") u8 *spanf(u32 ea, u32 n) { return span(ea, n); }
IN vu ldu(const u8 *a)                              /* 16 bytes from any local address */
{
    vu p = *(vu *)((u32)a & ~15u), q = *(vu *)((u32)(a + 15) & ~15u); u32 s = (u32)a & 15;
    return spu_or(spu_slqwbyte(p, s), spu_rlmaskqwbyte(q, (s32)s - 16));
}
IN vf ld4(u32 ea) { return (vf)ldu(span(ea, 16)); }
NI SEC("low1") vf ld4f(u32 ea) { return ld4(ea); }
/* first use in a job: nothing of the last job counts any more */
NI SEC("low1") void begin(void)
{
    vu *t = (vu *)TAGS; int i, g; vf one = V(1.0f), three = V(3.0f); vf *b = BASIS; const float *d = DIRS;
    for (i = 0; i < 128; i += 4) { t[i] = V(0u); t[i + 1] = V(0u); t[i + 2] = V(0u); t[i + 3] = V(0u); }
    for (g = 0; g < 14; g++, b += 8, d += 12) {
        vf X = V(d[0]), Y = V(d[1]), Z = V(d[2]);
        for (i = 1; i < 4; i++) { X = spu_insert(d[3 * i], X, i); Y = spu_insert(d[3 * i + 1], Y, i); Z = spu_insert(d[3 * i + 2], Z, i); }
        b[0] = X; b[1] = Y; b[2] = Z; b[3] = FM(X, Z); b[4] = FM(Z, Y); b[5] = FM(Y, X); b[6] = FMS(FM(Z, Z), three, one); b[7] = FMS(X, X, FM(Y, Y));
    }
    ST->init = 1;
}
IN vf dist2(vf px, vf py, vf pz, u32 ea)
{
    vf q = ld4f(ea), x = FS(px, q), y = FS(py, spu_rlqwbyte(q, 4)), z = FS(pz, spu_rlqwbyte(q, 8)), t = FM(y, y); t = FMA(x, x, t); return FMA(z, z, t);
}
/* ---- number of the reflection probe for a point (old: 4c68 with 4b40) */
SEC("a") u32 n_probe(const float *pos)
{
    u32 g = (u32)GLOB, P, W, base, n, i, cell, r = 0; vf px, py, pz, best = FBITS(0x7fffffff), one = V(1.0f);
    if (!ST->init) begin();
    px = V(pos[0]); py = V(pos[1]); pz = V(pos[2]);
    P = *(u32 *)(g + 180); W = *(u32 *)(g + 208); base = rd32(P + 4); n = rd32(P);
    if (!ST->novol) {
        u32 any = 0;
        for (i = 128; i < 80 * n; i += 128) pre(base + i);
        settle();
        for (i = 1; i < n; i++) {
            u32 pr = base + 80 * i, nv = rd32(pr + 72), v, k;
            if (!nv) continue;
            any = 1; v = rd32(pr + 64);
            for (k = 0; k < nv; k++) {
                u32 pl = v + 96 * k, j;
                for (j = 0; j < 6; j++, pl += 16) {
                    vf q = ld4f(pl), t = FM(q, px), u;
                    t = FMA(spu_rlqwbyte(q, 4), py, t); u = FM(spu_rlqwbyte(q, 8), pz); t = FA(t, spu_rlqwbyte(q, 12)); t = FA(u, t);
                    if (spu_extract(spu_cmpgt(one, t), 0)) break;
                }
                if (j == 6) return i;
            }
        }
        if (!any) ST->novol = 1;
    }
    {   /* cell of the point */
        u32 node = rd32(W + 380), planes; s32 c1 = rd32(W + 372) + 1; planes = rd32(W + 376);
        for (;;) {
            u32 nr = rd16(node); s32 d = nr - c1; vf q, t; 
            if (d < 0) { cell = nr - 1; break; }
            q = ld4(planes + 20 * d);
            t = FM(py, spu_rlqwbyte(q, 4)); t = FMA(px, q, t); t = FMA(pz, spu_rlqwbyte(q, 8), t); t = FS(t, spu_rlqwbyte(q, 12));
            if (spu_extract(spu_cmpgt(t, V(0.0f)), 0)) node += 4; else node += 2 * rd16(node + 2);
        }
    }
    {   /* the nearest probe of the cell, or of all that have no volumes */
        u32 m, k, x4 = 0;
        if (cell == ~0u) { k = 1; m = n < 256 ? n : 256; } else { u32 c = rd32(W + 392) + 48 * cell; x4 = rd32(c + 44); m = rd8(c + 40); k = 0; }
        for (; k < m; k++) {
            u32 b = k; vf t; vu c2;
            if (x4) b = rd8(x4 + k); else if (rd32(base + 80 * k + 72)) continue;
            t = dist2(px, py, pz, base + 80 * b); c2 = spu_cmpgt(best, t); best = spu_sel(best, t, c2); if (spu_extract(c2, 0)) r = b;
        }
    }
    return r;
}
/* ---- the four corners of one row of the light grid (old: 68f0) */
#define PW(x) (H[(x) >> 2])
IN u32 win(u32 ea, u32 size)                        /* 3 or 4 bytes of a run; byte 3 keeps the value of the last read with 4 bytes, like the old buffer at 15b00 */
{
    u32 w = spu_extract(ldu(spanf(ea, size)), 0);
    if (size == 4) ST->old3 = w & 255; else w = (w & ~255u) | ST->old3;
    return w;
}
SEC("b") NI void n_rows(const u32 *H, const u32 *v, u32 *out, u32 *def)
{
    const u16 *hh = (const u16 *)H; u32 ca = PW(20), ra = PW(24), lo = hh[2 + ca], hi = hh[5 + ca], c = v[ca] - lo, r, row, lo2, n2, a, z0, b, nz, size, base, p, w, base4, u;
    out[0] = out[1] = out[2] = out[3] = 0;
    if (!(hi - lo + 1 > c)) return;
    r = rd16(PW(28) + 2 * c); if (r == 0xffff) return;
    row = PW(36) + 4 * r; { u8 *q = spanf(row, 12); u32 w0 = *(u32 *)q, w1 = *(u32 *)(q + 4); lo2 = w0 >> 16; n2 = w0 & 0xffff; z0 = w1 >> 16; nz = w1 & 0xffff; base = *(u32 *)(q + 8); }
    a = v[ra] - lo2; if (a + 1 > n2) return;
    b = v[2] - z0; if (b + 1 > nz) { if (z0 > v[2]) *def = 0; return; }
    size = nz > 255 ? 4 : 3; p = row + 12; w = win(p, size); base4 = PW(44);
#define ZLO(w) (nz > 255 ? ((w) >> 8 & 255) + (((w) & 255) << 8) : (w) >> 8 & 255)
#define CNT(w) ((w) >> 24)
#define HIG(w) ((w) >> 16 & 255)
    if (a == ~0u) {
        u32 z = ZLO(w), k = b - z, e = 4 * (base + k) + base4;
        if (HIG(w) > k) out[2] = e;
        if (HIG(w) > k + 1) out[3] = e + 4;
        if (z > b) *def = 0;
        return;
    }
    while (!(CNT(w) > a)) { a -= CNT(w); base += CNT(w) * HIG(w); p += HIG(w) ? size : 2; w = win(p, size); }
    if (HIG(w)) {
        u32 z = ZLO(w), k = b - z, h = HIG(w), e; if (z > b) *def = 0;
        u = base + k + a * h; e = 4 * u + base4;
        if (h > k) out[0] = e;
        if (h > k + 1) out[1] = e + 4;
        if (CNT(w) > a + 1) { e += 4 * h; if (h > k) out[2] = e; if (h > k + 1) out[3] = e + 4; return; }
    } else {
        if ((w & 255) && (w & 255) > b) *def = 0;   /* the two bytes behind it are never read by the program: always 0 */
        if (CNT(w) > a + 1) return;
    }
    if (v[ra] + 1 == lo2 + n2) return;
    {   /* the next column is in the next run */
        u32 h, k, e; base += CNT(w) * HIG(w); p += HIG(w) ? size : 2; w = win(p, size); h = HIG(w); k = b - ZLO(w); e = 4 * (base + k) + base4;
        if (h > k) out[2] = e;
        if (h > k + 1) out[3] = e + 4;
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
NI SEC("c") void fromaos(int add, const vf *s)
{
    int g; vf *A = ACC;
    for (g = 0; g < 14; g++, s += 4) {
        vb s0 = (vb){0,1,2,3,16,17,18,19,4,5,6,7,20,21,22,23}, s1 = (vb){8,9,10,11,24,25,26,27,12,13,14,15,28,29,30,31}, h = (vb){0,1,2,3,4,5,6,7,16,17,18,19,20,21,22,23}, l = (vb){8,9,10,11,12,13,14,15,24,25,26,27,28,29,30,31};
        vf a = spu_shuffle(s[0], s[1], s0), b = spu_shuffle(s[2], s[3], s0), c = spu_shuffle(s[0], s[1], s1), d = spu_shuffle(s[2], s[3], s1);
        vf r = spu_shuffle(a, b, h), gr = spu_shuffle(a, b, l), bl = spu_shuffle(c, d, h);
        if (add) { r = FA(A[g], r); gr = FA(A[14 + g], gr); bl = FA(A[28 + g], bl); }
        A[g] = r; A[14 + g] = gr; A[28 + g] = bl;
    }
}
SEC("c") void n_pixels(const vf *vals, u32 tex) { if (!ST->init) begin(); fromaos(0, vals); n_paint(tex); }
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
/* ---- light set of n colours (old: 8168 and the second half of 82b8) */
SEC("c") NI void n_finish(const u32 *H, const u16 *idx, const vf *scale, u32 n, const float *pos, u32 tex, float *blk)
{
    vf coef[9] __attribute__((aligned(16))); u32 k; int i;
    if (PW(56)) {
        float pk[28] __attribute__((aligned(16)));
        for (k = 0; k < n; k++) n_eval(PW(60) + 54 * idx[k], coef, scale[k], k);
        for (i = 0; i < 9; i++) { pk[3 * i] = spu_extract(coef[i], 0); pk[3 * i + 1] = spu_extract(coef[i], 1); pk[3 * i + 2] = spu_extract(coef[i], 2); }
        old_consts(pk, blk);
    } else {
        for (k = 0; k < n; k++) {                   /* the other form of the colours: 168 bytes */
            u32 ea = PW(52) + 168 * idx[k]; vu t[12]; u8 *a = spanf(ea, 84), *b;
            for (i = 0; i < 6; i++) t[i] = ldu(a + 16 * i);
            b = spanf(ea + 84, 84); for (i = 0; i < 84; i++) ((u8 *)t)[84 + i] = b[i];
            old_eval168((u8 *)t, AOS, scale[k]); fromaos(k, AOS);
        }
        for (i = 0; i < 12; i++) blk[i] = 0;
    }
    if (GLOB[476] && pos) {                         /* extra lights: the old function on the old form */
        for (i = 0; i < 56; i++) { vf q = V(0.0f); q = spu_insert(((float *)ACC)[i], q, 0); q = spu_insert(((float *)ACC)[56 + i], q, 1); q = spu_insert(((float *)ACC)[112 + i], q, 2); AOS[i] = q; }
        old_lights(AOS, pos); fromaos(0, AOS);
    }
    n_paint(tex);
}
IN vf floor4(vf x)                                  /* old: 7458 */
{
    vi i = spu_convts(x, 0); vu in = spu_cmpabsgt(FBITS(0x4b000000), x); vf f = spu_convtf(i, 0), f1 = spu_convtf(spu_add(i, -1), 0), r = spu_sel(x, f, in);
    return spu_sel(r, spu_sel(x, f1, in), spu_cmpgt(r, x));
}
/* ---- light set of a point (old: 82b8) */
SEC("c") u32 n_grid(u32 hdr, const float *pos, u32 tex, float *inten, float *blk, u32 r8, u32 flag)
{
    u32 H[20] __attribute__((aligned(16))), v[4] __attribute__((aligned(16))), E[8] __attribute__((aligned(16))), def[4], C[8]; vf w[8], sum[8]; u16 idx[8] __attribute__((aligned(16)));
    u32 i, n = 0, have = 0, best = 0, light, ra, ca; vf bw = V(0.0f), s81 = V(0.0f), s82 = V(0.0f), s84 = V(0.0f);
    const float *lp = (flag & 255) ? pos : 0;
    if (!ST->init) begin();
    { u8 *h = spanf(hdr, 72); for (i = 0; i < 5; i++) ((vu *)H)[i] = ldu(h + 16 * i); }
    ra = PW(24); ca = PW(20);
    {
        vf P = V(pos[0]), K = V(131072.0f), one = V(1.0f), F, a, b, z, na, nb, nz, t; vi I;
        P = spu_insert(pos[1], P, 1); P = spu_insert(pos[2], P, 2); P = spu_insert(0.0f, P, 3);
        I = spu_rlmaska(spu_add(spu_convts(floor4(P), 0), 0x20000), -6); *(vi *)v = I;
        F = FMS(FA(P, K), V(0.015625f), spu_convtf((vu)I, 0));
        a = spu_rlqwbyte(F, 4 * ra); b = spu_rlqwbyte(F, 4 * ca); z = spu_rlqwbyte(F, 8); na = FS(one, a); nb = FS(one, b); nz = FS(one, z);
        t = FM(na, nz); w[0] = FM(t, nb); w[4] = FM(t, b); t = FM(na, z); w[1] = FM(t, nb); w[5] = FM(t, b); t = FM(a, nz); w[2] = FM(t, nb); w[6] = FM(t, b); t = FM(a, z); w[3] = FM(t, nb); w[7] = FM(t, b);
    }
    def[0] = 1; n_rows(H, v, E, def); v[ca]++; n_rows(H, v, E + 4, def);
    for (i = 0; i < 8; i++) if (E[i]) pre(E[i]);
    settle();
    for (i = 0; i < 8; i++) {
        u32 e = E[i], c, l; C[i] = 0;
        if (!e) continue;
        if (spu_extract(spu_cmpgt(FBITS(0x3a83126e), w[i]), 0)) { E[i] = 0; continue; }
        C[i] = c = rd32(e); l = c >> 8 & 255;
        if (have) {
            if (best != 0) { if (l == 0) continue; if (best != 255) { if (l == 255) continue; if (!spu_extract(spu_cmpgt(w[i], bw), 0)) continue; } }
        }
        have = 1; best = l; bw = w[i];
    }
    light = best != 255 ? best : H[0] & 255;
    for (i = 0; i < 8; i++) {
        u32 c = C[i], l, j, col; 
        if (!E[i]) continue;
        l = c >> 8 & 255; col = c >> 16;
        if (l == light || (l == 255 && light == H[0])) { s81 = FMA(spu_convtf(V(c & 255), 0), w[i], s81); s82 = FA(s82, w[i]); }
        s84 = FA(s84, w[i]);
        for (j = 0; j < n; j++) if (idx[j] == col) break;
        if (j < n) sum[j] = FA(sum[j], w[i]); else { idx[n] = col; sum[n] = w[i]; n++; }
    }
    if (!n) {
        u32 j, d = def[0];
        if (!(PW(48) > d || PW(56) > d)) { old_default(tex, inten, blk); return 0; }
        inten[0] = 1.0f; light = H[0];
        for (j = 0; j < PW(64); j++) {
            u32 t[12] __attribute__((aligned(16))); u8 *q = spanf(PW(68) + 40 * j, 40);
            ((vu *)t)[0] = ldu(q); ((vu *)t)[1] = ldu(q + 16); t[8] = *(u32 *)(q + 32); t[9] = *(u32 *)(q + 36);
            if (old_box(pos, (float *)t, (float *)t + 3)) { d = t[9] >> 16; inten[0] = spu_extract(FM(spu_convtf((vi)V(t[9] & 255), 0), FBITS(0x3b808080)), 0); light = t[9] >> 8 & 255; break; }
        }
        idx[0] = d; sum[0] = V(1.0f); n_finish(H, idx, sum, 1, lp, tex, blk); return light & 255;
    }
    inten[0] = spu_extract(RECIP(FM(s82, V(255.0f)), s81), 0);
    if (n == 1) sum[0] = V(1.0f);
    else {
        vf inv = V(spu_extract(RECIP(s84, V(1.0f)), 0));
        for (i = 0; i < n; i++) sum[i] = V(spu_extract(FM(inv, sum[i]), 0));
        if (PW(56)) { for (i = 0; i < n; i++) { u32 e = PW(60) + 54 * idx[i]; pre(e); pre(e + 53); } settle(); }
    }
    n_finish(H, idx, sum, n, lp, tex, blk);
    return light;
}
