/* cold.c: the rest of the new light code (compiled with -Os) */
#include "common.h"
NI SEC("low1") u32 place(u32 ea)
{
    u32 t = ea & ~127u, i = P1(ea), j = P2(ea);
    if (TAGS[j] == t) return j;
    if (TAGS[i]) { if (!TAGS[j]) i = j; else { settle(); if (ST->turn ^= 1) i = j; } }      /* never into a place whose transfer still runs */
    start(t, i); return i | 0x80000000;
}
NI SEC("low1") u8 *miss(u32 ea) { u32 i = place(ea); if (i >> 31) settle(); return LINES + (i & 511) * 128 + (ea & 127); }
NI SEC("low1") u8 *two(u32 ea)
{
    vu *a = (vu *)((u32)at(ea) & ~127u), *d = SPAN; int i;
    for (i = 0; i < 8; i++) d[i] = a[i];
    a = (vu *)at((ea & ~127u) + 128); for (i = 0; i < 8; i++) d[8 + i] = a[i];
    return (u8 *)SPAN + (ea & 127);
}
/* start a line without waiting; settle() before the next at() */
NI SEC("low1") void pre(u32 ea) { if (TAGS[P1(ea)] != (ea & ~127u)) place(ea); }
NI SEC("low1") u32 rd32(u32 ea) { return *(u32 *)at(ea); }
NI SEC("c") u32 rd8(u32 ea) { return *at(ea); }
NI SEC("low1") u8 *spanf(u32 ea, u32 n) { return span(ea, n); }
NI SEC("low1") vf ld4f(u32 ea) { return ld4(ea); }
/* first use in a job: nothing of the last job counts any more */
NI SEC("a") void begin(void)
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
    cell = walk(W, px, py, pz);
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
IN vu corner(u32 e, u32 h, u32 k)                   /* addresses of the two entries at height k and k + 1 of a column with h entries, or 0; for both columns */
{
    vu hh = spu_splats(h), kk = spu_add(spu_splats(k), ((vu){0, 1, 0, 1}));
    return spu_and(spu_add(spu_splats(e), ((vu){0, 4, 0, 4})), spu_cmpgt(hh, kk));
}
#define LEFT ((vu){~0u, ~0u, 0, 0})
#define RIGHT ((vu){0, 0, ~0u, ~0u})
SEC("b") NI vu n_rows(const u32 *H, const u32 *v, u32 *def)
{
    const u16 *hh = (const u16 *)H; u32 ca = PW(20), ra = PW(24), lo = hh[2 + ca], hi = hh[5 + ca], c = v[ca] - lo, r, row, lo2, n2, a, z0, b, nz, size, base, p, w, base4 = PW(44), h, k; vu out = V(0u);
    if (!(hi - lo + 1 > c)) return out;
    r = rd16(PW(28) + 2 * c); if (r == 0xffff) return out;
    row = PW(36) + 4 * r; { vu q = (vu)ldu(spanf(row, 12)); u32 w0 = spu_extract(q, 0), w1 = spu_extract(q, 1); lo2 = w0 >> 16; n2 = w0 & 0xffff; z0 = w1 >> 16; nz = w1 & 0xffff; base = spu_extract(q, 2); }
    a = v[ra] - lo2; if (a + 1 > n2) return out;
    b = v[2] - z0; if (b + 1 > nz) { if (z0 > v[2]) *def = 0; return out; }
    size = nz > 255 ? 4 : 3; p = row + 12; w = win(p, size);
#define ZLO(w) (nz > 255 ? ((w) >> 8 & 255) + (((w) & 255) << 8) : (w) >> 8 & 255)
#define CNT(w) ((w) >> 24)
#define HIG(w) ((w) >> 16 & 255)
    if (a == ~0u) { u32 z = ZLO(w); if (z > b) *def = 0; k = b - z; return spu_and(corner(4 * (base + k) + base4, HIG(w), k), RIGHT); }
    while (!(CNT(w) > a)) { a -= CNT(w); base += CNT(w) * HIG(w); p += HIG(w) ? size : 2; w = win(p, size); }
    h = HIG(w);
    if (h) {
        u32 z = ZLO(w), e; if (z > b) *def = 0;
        k = b - z; e = 4 * (base + k + a * h) + base4; out = spu_and(corner(e, h, k), LEFT);
        if (CNT(w) > a + 1) return spu_or(out, spu_and(corner(e + 4 * h, h, k), RIGHT));
    } else {
        if ((w & 255) && (w & 255) > b) *def = 0;   /* the two bytes behind it are never read by the program: always 0 */
        if (CNT(w) > a + 1) return out;
    }
    if (v[ra] + 1 == lo2 + n2) return out;
    base += CNT(w) * h; p += h ? size : 2; w = win(p, size); k = b - ZLO(w);                /* the next column is in the next run */
    return spu_or(out, spu_and(corner(4 * (base + k) + base4, HIG(w), k), RIGHT));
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
    def[0] = 1; *(vu *)E = n_rows(H, v, def); v[ca]++; *(vu *)(E + 4) = n_rows(H, v, def);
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
