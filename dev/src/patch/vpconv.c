/* Faster figures: rewrites the vertex programs of the figures while a map is loaded.
 * The original reads the bone matrices for every vertex from a texture (15 reads). The new program is shorter and knows both ways:
 * branch bit 1 set = matrices in the vertex constants 0..., otherwise from the texture as before.
 * Works inside the memory of the program, needs no global data. Part of the BO3 PS3 60 FPS patcher. */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
#define HEAD 99                                          /* instructions of the bone part in the original */
#define NEWH 47                                          /* and in the new program (vptpl.h) */
#define INS(i) (B + 4 + 4 * (i) + ((i) >> 3))            /* instruction i: every 8 of them have a header word */
#define ONE_1024 0x3a800000u
#define TWO_1024 0x3b000000u

static u32 src(const u32 *w, u32 k) { return k == 0 ? (w[1] & 0xff) << 9 | w[2] >> 23 : k == 1 ? w[2] >> 6 & 0x1ffff : (w[2] & 63) << 11 | w[3] >> 21; }
static u32 isjump(u32 so) { return (so >= 8 && so <= 11) || so == 17 || so == 18; }
static u32 target(const u32 *w) { return (w[2] & 63) << 3 | w[3] >> 29; }
/* place of constant c in the block, 0 = not set there */
static u32 *cst(u32 *B, u32 t, u32 nw, u32 c)
{
    while (t < nw && B[t] != 0x20000) {
        u32 n = B[t] >> 18 & 0x7ff;
        if ((B[t] & 0x3ffff) == 0x1efc && n > 4 && c >= B[t + 1] && (c - B[t + 1]) * 4 + 4 < n) return B + t + 2 + (c - B[t + 1]) * 4;
        t += 1 + n;
    }
    return 0;
}
/* 0 = no figure program, 1 = rewritten, 2 = unknown: nothing changed, the figures have to stay with the texture */
int vp_convert(u32 *B, u32 nw, const u32 *tpl, const u32 *known)
{
    u32 n = 0, i, k, t, t2, nw2, h = 0x811c9dc5u, txl = 0, bad = 0, ids = 0, cb, scale, off, new1, live0, live1, use0 = 0, use1 = 0; u8 id[64]; u32 M[8], OV[4], IX[5], POS[4], *p, *w;
    if (nw < 12 || nw > 4000 || B[0] != 0x00081e9cu || B[1] || B[2] || B[nw - 1] != 0x20000) return 2;
    for (t = 3; t < nw && (B[t] & 0x3ffff) == 0xb80; t += 1 + (B[t] >> 18)) { k = B[t] >> 18; if ((n & 7) || (k & 3) || !k || k > 32) return 2; n += k >> 2; }
    if (t >= nw) return 2;
    for (i = 0; i < n; i++) {                            /* nobody else may use what the new way needs */
        w = INS(i); k = w[1] >> 27; if (w[1] >> 22 & 31) { if ((w[1] >> 22 & 31) == 25) { txl++; if (i >= HEAD) bad = 1; } }
        if ((k == 17 || k == 18) && (w[3] >> 23 & 31) == 1) bad = 1;
        for (k = 0; k < 3; k++) if ((src(w, k) & 3) == 3 && ((w[1] >> 12 & 1023) < 368 || w[3] & 2)) bad = 1;
    }
    if (bad) return 2;
    if (!txl) return 0;
    if (txl != 15 || n <= HEAD) return 2;
    /* is it one of the known bone parts? registers are numbered in the order they appear, constants count with their values */
    for (i = 0; i < 64; i++) id[i] = 0xff;
    #define ID(r) ({ u32 r_ = (r); if (id[r_] == 0xff) id[r_] = ids++; if (r_ < 32) use0 |= 1u << r_; else use1 |= 1u << (r_ - 32); (u32)id[r_]; })
    for (i = 0; i < HEAD; i++) {
        u32 s[3], e[4], q, own = 0; w = INS(i); p = cst(B, t, nw, w[1] >> 12 & 1023);
        for (k = 0; k < 3; k++) {
            s[k] = src(w, k); if ((s[k] & 3) == 1) s[k] = (s[k] & ~0xfcu) | ID(s[k] >> 2 & 63) << 2;
            if ((s[k] & 3) == 3 && p) { for (q = 0; q < 4; q++) h = (h ^ p[s[k] >> (14 - 2 * q) & 3]) * 0x01000193u; s[k] &= ~0xff00u; own = 1023u << 12; }
        }
        e[0] = w[0]; e[3] = w[3] & 0x1fffff; if ((w[0] >> 15 & 63) != 63 && (w[1] >> 22 & 31) != 13) e[0] = (e[0] & ~(63u << 15)) | ID(w[0] >> 15 & 63) << 15;
        if ((w[3] >> 7 & 63) != 63) e[3] = (e[3] & ~(63u << 7)) | ID(w[3] >> 7 & 63) << 7;
        e[1] = (w[1] & ~(0xffu | own)) | s[0] >> 9; e[2] = s[0] << 23 | s[1] << 6 | s[2] >> 11; e[3] |= s[2] << 21;
        for (k = 0; k < 4; k++) h = (h ^ e[k]) * 0x01000193u;
    }
    for (k = 0; known[k] != h; k++) if (!known[k]) return 2;
    /* its constants */
    OV[0] = src(INS(3), 1); OV[2] = src(INS(3), 2); IX[0] = IX[2] = INS(3)[1] >> 12 & 1023; OV[1] = src(INS(14), 0); IX[1] = INS(14)[1] >> 12 & 1023; OV[3] = src(INS(0), 0); IX[3] = INS(0)[1] >> 12 & 1023; cb = IX[4] = INS(5)[1] >> 12 & 1023;
    for (k = 0; k < 4; k++) { p = cst(B, t, nw, IX[k]); if (!p || p[OV[k] >> 14 & 3] != (k == 0 ? 0x40400000u : k == 1 ? 0x3f800000u : k == 2 ? 0x3f000000u : 0)) return 2; }
    p = cst(B, t, nw, cb); if (!p || p[1] != 0x3fc00000u || p[2] != 0x40200000u) return 2;
    if (p[0] == ONE_1024) { new1 = 0; scale = 3; off = 3 | 1 << 14 | 0 << 12 | 2 << 10 | 2 << 8; }
    else if (!p[0]) { new1 = ONE_1024; scale = 3 | 0x5500; off = 3 | 0 << 14 | 1 << 12 | 2 << 10 | 2 << 8; }
    else return 2;
    /* registers: rows of the matrix, position, four free ones */
    M[0] = INS(96)[0] >> 15 & 63; M[1] = INS(97)[0] >> 15 & 63; M[2] = INS(98)[0] >> 15 & 63; M[3] = INS(13)[0] >> 15 & 63; live0 = live1 = 0;
    for (k = 0; k < 4; k++) { if (M[k] > 47) return 2; if (M[k] < 32) live0 |= 1u << M[k]; else live1 |= 1u << (M[k] - 32); }
    for (i = 0, k = 4; i < 48 && k < 8; i++) if ((i < 32 ? (use0 & ~live0) >> i : (use1 & ~live1) >> (i - 32)) & 1) M[k++] = i;
    if (k < 8) return 2;
    /* the rest of the program: may only read what the new bone part leaves behind */
    for (i = HEAD; i < n; i++) {
        w = INS(i); if (isjump(w[1] >> 27) && target(w) < HEAD) return 2;
        for (k = 0; k < 3; k++) {
            u32 s = src(w, k), r = s >> 2 & 63;
            if ((s & 3) == 1 && !((r < 32 ? live0 >> r : live1 >> (r - 32)) & 1)) return 2;
            if ((s & 3) == 3 && (w[1] >> 12 & 1023) == cb) { u32 q; for (q = 8; q < 16; q += 2) if ((s >> q & 3) == 1 || (s >> q & 3) == 2) return 2; }
        }
        k = w[0] >> 15 & 63; if (k < 32) live0 |= 1u << k; else if (k < 63) live1 |= 1u << (k - 32);
        k = w[3] >> 7 & 63; if (k < 32) live0 |= 1u << k; else if (k < 63) live1 |= 1u << (k - 32);
    }
    /* from here on it is changed */
    for (k = 0; k < 4; k++) POS[k] = INS(13)[k];
    for (i = 0; i < NEWH - 1; i++) {
        const u32 *T = tpl + 4 * i; u32 d0 = T[0], d1 = T[1], s[3], c = d1 >> 12 & 1023; w = INS(i);
        k = d0 >> 15 & 63; if (k >= 50 && k < 58) d0 = (d0 & ~(63u << 15)) | M[k - 50] << 15;
        for (k = 0; k < 3; k++) {
            u32 r; s[k] = src(T, k); r = s[k] >> 2 & 63;
            if ((s[k] & 3) == 1 && r >= 50) s[k] = (s[k] & ~0xfcu) | M[r - 50] << 2;
            else if ((s[k] & 3) == 3 && c >= 500) s[k] = c < 504 ? OV[c - 500] : k == 1 ? scale : off;
        }
        if (c >= 500) d1 = (d1 & ~(1023u << 12)) | IX[c - 500] << 12;
        w[0] = d0; w[1] = (d1 & ~0xffu) | s[0] >> 9; w[2] = s[0] << 23 | s[1] << 6 | s[2] >> 11; w[3] = (T[3] & 0x1fffff) | s[2] << 21;
    }
    w = INS(NEWH - 1); for (k = 0; k < 4; k++) w[k] = POS[k];
    for (i = HEAD; i < n; i++) {
        u32 *d = INS(i - (HEAD - NEWH)); w = INS(i); for (k = 0; k < 4; k++) d[k] = w[k];
        if (isjump(d[1] >> 27)) { k = target(d) - (HEAD - NEWH); d[2] = (d[2] & ~63u) | k >> 3; d[3] = (d[3] & 0x1fffffff) | k << 29; }
    }
    n -= HEAD - NEWH; t2 = 3 + 4 * n + ((n + 7) >> 3); nw2 = nw - (t - t2);
    for (i = 0; i < n; i += 8) B[3 + 33 * (i >> 3)] = (n - i < 8 ? n - i : 8) << 20 | 0xb80;
    for (i = t; i < nw; i++) B[t2 + i - t] = B[i];
    for (i = nw2; i < nw - 1; i++) B[i] = 0;              /* behind the return only empty commands and a second return */
    p = cst(B, t2, nw2, cb); p[1] = new1; p[2] = TWO_1024;
    return 1;
}
/* called with a freshly loaded vertex program { name, program, place for the graphics chip, sizes }; st = 4 words of statistics */
void vp_loaded(u32 *vs, const u32 *tpl, const u32 *known, u32 *st, u32 *limit, u32 *limit2)
{
    u8 *P = (u8 *)vs[1]; int r;
    if (!P || *P != 15) return;
    r = vp_convert((u32 *)(P + *(u16 *)(P + 8)), *(u16 *)(P + 10), tpl, known); st[r]++;
    if (r == 2 && !st[3]) st[3] = (u32)P;
    if (st[2]) *limit = *limit2 = 0x379a80;               /* just below the bone commands: the drawing jobs see another value and take the texture */
}
