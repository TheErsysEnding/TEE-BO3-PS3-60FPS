/* piece.c: own code for the drawing job r_draw_lit (SPE), loaded behind the program of the job (local store 34000) when the first particle cloud or the first effect surface of a job comes.
 * 1. Particle clouds (rain, snow, dust): a cloud is 1024 drops in a big box around the camera, the game always hands all of them to the chip, although 9 of 10 lie beside the picture.
 *    One drop lies in every cell of a grid of 8 x 8 x 16 cells; cloud.c (main processor) makes a second copy of the places in the order of the cells.  list() calculates for each of the 32 columns
 *    (1 x 2 cells wide, 16 high) which cells can touch the picture: a cut of half spaces, so always ONE piece of the column = one command word of the game's own index list.
 *    Same drops, same corners, same program, so every pixel stays the same.  Everything unknown is left to the game.
 * 2. Marks per draw for the effect programs: the job fx_draw writes a byte into every record of a surface (+15); marks() writes the numbers that belong to it into constant 0 of this draw. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned char u8; typedef vec_float4 F; typedef vec_uint4 U; typedef vec_int4 I; typedef vec_uchar16 B;
/* functions of the job (places in glue.s) */
u8 *get(u32 ea, u32 size, void *buffer, u32 room);                              /* blocking read, returns buffer + (ea & 127) */
void prep(u32 *cs);                                                             /* writes the changed constants and the pixel program */
void draw(u32 *cs, u32 *st, u32 *ar);                                           /* one draw with indices */
extern const u32 head[4];                                                       /* 1: work memory of the main processor: 0 switches (1 no list, 2 no marks, 4 no clouds at all, only for measurements), 1 place of the game's buffer for the chip (0 = no copy), 2 place of the copy */
extern u8 buf[];                                                                /* 2304 bytes behind the piece, at a multiple of 128 */
static struct { u32 have, sw, game, copy, ent, ok, z, ours, name, w, lim; } W __attribute__((aligned(16)));     /* starts with zeros every time the piece is loaded */

static void words(void) { if (!W.have) { const u32 *p = (const u32 *)get(head[1], 16, buf, 256); W.sw = p[0]; W.game = p[1]; W.copy = p[2]; W.lim = p[3]; W.have = 1; } }

/* Does the vertex program calculate nothing else than: corner = matrix * place + (picture corner - 0.5) * size along the axes of the camera?  It may only read the constants for that
 * (372..379 camera and world, 388 size, 396..403 place in the rain map, axes) and own numbers up to 1; no jumps, no texture, no table; 0 = no */
#define END 500
static int known(const u32 *p) {
    int i, k, n = 0, lo = 0, hi = 0, c; u32 w;
    for (i = 0; i < END && p[i] != 0x20000; i += 1 + c) {                                    /* own numbers of the program */
        w = p[i]; c = w >> 18 & 0x7ff; if (w & 3 || (w >> 29 & 3) == 1 || !c || i + c >= END) return 0;
        if ((w & 0xfffc) == 0x1efc) {
            if (hi) return 0;
            lo = p[i + 1]; hi = lo + ((c + 2) >> 2); if (lo < 404 && hi > 372) return 0;
            for (k = 2; k <= c; k++) if ((p[i + k] & 0x7fffffff) > 0x3f800000) return 0;
        } else if ((w & 0xfffc) == 0x1ff0 && p[i + 1] != 0x101) return 0;                      /* inputs: place and picture corner */
    }
    if (i >= END) return 0;
    for (i = 0; p[i] != 0x20000; i += 1 + c) {
        w = p[i]; c = w >> 18 & 0x7ff; k = w & 0xfffc; if (k < 0xb80 || k >= 0xc00) continue;
        if (c & 3) return 0;
        for (k = 1; k < c; k += 4, n++) {
            u32 b = p[i + k + 1], d = p[i + k + 2], e = p[i + k + 3]; int q = b >> 12 & 0x3ff, vo = b >> 22 & 31, so = b >> 27;
            if (vo > 12 || (so >= 8 && so != 13 && so != 14) || e & 2) return 0;
            if ((d >> 23 & 3) == 3 || (d >> 6 & 3) == 3 || (e >> 21 & 3) == 3) if (!((q >= 372 && q <= 379) || q == 388 || (q >= 396 && q <= 403) || (q >= lo && q < hi))) return 0;
        }
    }
    return n > 8;
}

#define SPL(v, i) spu_shuffle(v, v, (B)spu_splats(0x00010203u + 0x04040404u * (i)))
#define ABS(v) ((F)spu_and((U)(v), spu_splats(0x7fffffffu)))
#define C4(a, b, c, d) ((F){a, b, c, d})
#define K1(a) spu_splats((float)(a))
#define ROW(r, add) spu_madd(SPL(r, 0), V0, spu_madd(SPL(r, 1), V1, spu_madd(SPL(r, 2), V2, add)))
#define PL(r) spu_add(SPL(r, 3), (F)spu_xor((U)spu_shuffle(r, r, xy), sg))
#define MAX(a, b) spu_sel(b, a, spu_cmpgt(a, b))
#define MIN(a, b) spu_sel(a, b, spu_cmpgt(a, b))

/* cs command state, st streams of the draw, ar numbers of the draw (triangles, first number, kind), ss source state.  1 = done, 0 = the game has to draw */
static int list(u32 *cs, u32 *st, const u32 *ar, const u8 *ss) {
    u32 *cx = (u32 *)st[0], *o, *h, k, ent; words(); if (W.sw & 4) return 1;                      /* measurement only: no cloud at all */
    if (W.sw & 1 || ar[0] != 2048 || ar[1] || !W.game || st[4] != W.game || *(const u32 *)(ss + 7212)) return 0;
    ent = cs[1168 / 4];
    if (ent != W.ent) { u32 vo = ((const u32 *)get(ent, 16, buf, 256))[2]; W.ok = known((const u32 *)get(0x30000000 + vo, 2048, buf, 2304)); W.ent = ent; }
    if (!W.ok) return 0;
    {
        const F *w = (const F *)ss, *vv = (const F *)(ss + 6384); const F eye = *(const F *)(ss + 7184), si = *(const F *)(ss + 3072), z = K1(0), V0 = vv[0], V1 = vv[1], V2 = vv[2], V3 = vv[3], lim0 = K1(-1e6f), lim1 = K1(1e6f), seq = C4(0, 1, 2, 3);
        const B xy = (B){0, 1, 2, 3, 0, 1, 2, 3, 4, 5, 6, 7, 4, 5, 6, 7}; const U sg = (U){0, 0x80000000, 0, 0x80000000};       /* x x y y, + - + - */
        F X = ROW(w[0], z), Y = ROW(w[1], z), Z = ROW(w[2], z), e3 = spu_add(w[3], eye), O = ROW(e3, V3), a, m, K, g, q, Uu, Vv; U pos, small;                /* clip space of the axes of the box and of its middle */
        X = PL(X); Y = PL(Y); Z = PL(Z); O = PL(O);                                              /* w + x, w - x, w + y, w - y: inside of the picture when all four are >= 0 */
        a = spu_add(spu_add(ABS(V0), ABS(V1)), ABS(V2)); a = spu_add(spu_shuffle(a, a, xy), SPL(a, 3));                      /* how far one unit can move them */
        m = ABS(si); m = spu_add(m, spu_rlqwbyte(m, 8)); m = spu_add(m, spu_rlqwbyte(m, 4));          /* reach of a corner: half of the sum of the four sizes; 2 units more for all errors of rounding */
        K = spu_madd(a, spu_mul(m, K1(0.5f)), spu_add(O, K1(2.0f)));
        K = spu_madd(ABS(X), K1(0.125f), K); K = spu_madd(ABS(Y), K1(0.25f), K); K = spu_madd(ABS(Z), K1(0.0625f), K);             /* half a block */
        K = spu_madd(X, K1(-0.875f), K); K = spu_madd(Y, K1(-0.75f), K); K = spu_madd(Z, K1(-0.9375f), K);                         /* middle of the first block */
        /* K + X/4 a + Y/2 b + Z/8 c >= 0 gives a limit for c in every column (a, b) */
        g = spu_mul(Z, K1(0.125f)); small = spu_cmpgt(K1(0.01f), ABS(g)); g = spu_sel(g, K1(0.01f), small); q = spu_re(g); q = spu_madd(spu_nmsub(g, q, K1(1)), q, q); q = (F)spu_xor((U)q, spu_splats(0x80000000u));
        pos = spu_cmpgt(g, z); K = spu_mul(K, q); Uu = spu_mul(spu_mul(X, K1(0.25f)), q); Vv = spu_mul(spu_mul(Y, K1(0.5f)), q);
#define COL(j) U m##j = (U)SPL((F)pos, j); F t##j = spu_madd(SPL(Vv, j), seq, SPL(K, j)), L##j = spu_sel(lim0, t##j, m##j), H##j = spu_sel(t##j, lim1, m##j), l##j = (F)spu_and((U)SPL(Uu, j), m##j), h##j = (F)spu_andc((U)SPL(Uu, j), m##j);
        COL(0) COL(1) COL(2) COL(3)
        U out[8], act[8]; I base = (I){0xff000000, 0xff0000c0, 0xff000180, 0xff000240};         /* 192 numbers per column, minus 1 in the top byte */
        for (k = 0; k < 8; k++) {
            F p0 = MAX(L0, L1), p1 = MAX(L2, L3), lo = MAX(p0, p1), q0 = MIN(H0, H1), q1 = MIN(H2, H3), hi = MIN(q0, q1); I il, ih, n, n3, i3; U ac;
            lo = MAX(lo, z); lo = MIN(lo, K1(17)); hi = MIN(hi, K1(15)); hi = MAX(hi, K1(-2));
            il = spu_convts(lo, 0); il = spu_sub(il, (I)spu_cmpgt(lo, spu_convtf(il, 0)));             /* the next whole number up */
            ih = spu_convts(hi, 0); ih = spu_add(ih, (I)spu_cmpgt(spu_convtf(ih, 0), hi));             /* and down */
            L0 = spu_add(L0, l0); L1 = spu_add(L1, l1); L2 = spu_add(L2, l2); L3 = spu_add(L3, l3); H0 = spu_add(H0, h0); H1 = spu_add(H1, h1); H2 = spu_add(H2, h2); H3 = spu_add(H3, h3);
            n = spu_add(spu_sub(ih, il), 1); ac = spu_cmpgt(n, 0); n3 = spu_add(n, spu_add(n, n)); i3 = spu_add(il, spu_add(il, il));
            out[k] = (U)spu_add(spu_add(spu_sl(n3, 26), spu_sl(i3, 2)), base); act[k] = spu_and(ac, 4); base = spu_add(base, 768);      /* (12 n - 1) << 24 | 192 column + 12 first cell */
        }
        if (cx[2] + 56 * 4 > cx[1] && ((int (*)(u32 *, u32))cx[3])(cx, 56)) return 1;              /* a new piece of command memory, as the game's function does it: no memory = no draw */
        h = o = (u32 *)cx[2]; o[0] = 0x41680; o[1] = W.copy; o[2] = 0x41714; o[3] = 0; o[4] = 0x8181c; o[5] = st[1] & 0x7fffffff; o[6] = st[1] >> 31 | 16; o[7] = 0x41808; o[8] = 5; o += 10;
        { const u32 *p = (const u32 *)out, *s = (const u32 *)act; for (k = 0; k < 32; k += 2) { *o = p[k]; o = (u32 *)((u32)o + s[k]); *o = p[k + 1]; o = (u32 *)((u32)o + s[k + 1]); } }
        k = o - h - 10; if (k) { h[9] = 0x40001824 | k << 18; o[0] = 0x41808; o[1] = 0; o[2] = 0x41680; o[3] = st[4]; cx[2] = (u32)(o + 4); }
        return 1;
    }
}
/* in place of 17ed4..17f0c: n = number of drops, first = first drop */
void cloud(u32 *cs, u32 *st, u32 *ar, const u8 *ss, u32 n, u32 first) { ar[0] = 2 * (n & 0xffff); ar[1] = 6 * first; prep(cs); if (!list(cs, st, ar, ss)) draw(cs, st, ar); }

/* rec = record of the surface.  set = 1: a new draw begins, its numbers are written into constant 0 (0: may this surface continue the draw?  1 = yes).
 * Byte 15: 10 = animated picture, 2 = two pictures blended, 4 = played backwards, 20 = nobody asks for a soft edge, 0 = unknown.  Only materials whose number w is 1 (all programs of the kind effect_simple and blended with
 * the source alpha, written by fxp) or 2 (post/nd: the same and never in the depth range of the weapon): z 1 = one picture is enough, w -1 = no soft edge. */
int marks(u32 *cs, const u8 *rec, int set) {
    u32 f = rec[15], z, w, *v = cs + 1296 / 4;
    if (set) {
        const u32 *m = (const u32 *)cs[352 / 4];
        if (m[0] != W.name) {                                                    /* another material than at the last draw (word 0 = place of its name) */
            const u32 *c = (const u32 *)m[8]; int n = m[5] >> 4 & 63; words(); W.name = m[0]; W.ours = 0;
            if (!(W.sw & 2)) for (; n > 0; n--, c += 8) if (c[0] == 0x5daffd11) { W.w = c[7]; W.ours = W.w == 0x3f800000 || W.w == 0x40000000; W.z = c[6]; break; }
        }
    }
    if (!W.ours) return 1;
    z = (f & 0x16) == 0x10 ? 0x3f800000 : W.z; w = f & 0x20 ? 0xbf800000 : W.w;
    if (v[2] == z && v[3] == w) return 1;
    if (set) { v[2] = z; v[3] = w; cs[1264 / 4] |= 0x80000000; ((u8 *)cs)[1234] = 1; }
    return 0;
}

/* TEST ONLY (measures whether the depth bounds test of the chip saves pixels): in place of the call of the drawing function in the function of the sprites (17498, 177d0).
 * Switches of the work word 0: 10 hex = nothing of the sprites is drawn (bounds that no pixel fulfils), 20 = bounds that every pixel fulfils (price of the test itself),
 * 40 = a draw with a soft edge becomes two: stored depth above the limit (near) as before, below it (far, work word 3) without the soft edge.  The limit is one fixed number, so the picture may be wrong: only for times. */
static int bounds(u32 *cx, u32 on, u32 lo, u32 hi) {
    u32 *o; if (cx[2] + 20 > cx[1] && ((int (*)(u32 *, u32))cx[3])(cx, 5)) return 0;
    o = (u32 *)cx[2]; o[0] = 0x80384; o[1] = lo; o[2] = hi; o[3] = 0x40380; o[4] = on; cx[2] += 20; return 1;
}
static void set_w(u32 *cs, u32 w) { cs[1296 / 4 + 3] = w; cs[1264 / 4] |= 0x80000000; ((u8 *)cs)[1234] = 1; }
void sdraw(u32 *cs, u32 *st, u32 *ar) {
    u32 *cx = (u32 *)st[0], w = cs[1296 / 4 + 3], a[4] __attribute__((aligned(16))); words();
    a[0] = ar[0]; a[1] = ar[1]; a[2] = ar[2]; a[3] = ar[3];
    if (W.sw & 0x30) { bounds(cx, 1, W.sw & 0x10 ? 0x3f7ff900 : 0, W.sw & 0x10 ? 0x3f7ff900 : 0x3f800000); draw(cs, st, ar); bounds(cx, 0, 0, 0x3f800000); return; }
    if (!(W.sw & 0x40) || !W.ours || w == 0xbf800000) { draw(cs, st, ar); return; }
    bounds(cx, 1, W.lim + 0x80, 0x3f800000); draw(cs, st, ar);
    set_w(cs, 0xbf800000); prep(cs); bounds(cx, 1, 0, W.lim); draw(cs, st, a); bounds(cx, 0, 0, 0x3f800000); set_w(cs, w);
}
