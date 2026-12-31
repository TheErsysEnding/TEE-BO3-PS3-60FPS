/* cloud.c: particle clouds (rain, snow, dust: function 3df310) only where the camera looks.
 * A cloud is 1024 drops in a big box around the camera and the game always hands all of them to the chip, although 9 of 10 lie beside the picture.
 * The game makes the places of the drops itself when it starts (3e4e88): one drop in every cell of a grid of 8 x 8 x 16 cells, the numbers shuffled with a shift register.
 * cld_setup makes a second copy of the places in the order of the cells (once, 6144 bytes); the game's own buffer stays as it is.
 * cld_list calculates for each of the 32 columns (1 x 2 cells wide, 16 high) which cells can touch the picture: a cut of half spaces, so always ONE piece of the column = one command word
 * of the game's own fixed index list.  Same drops, same corners, same program, so every pixel stays the same.
 * Everything unknown (other number of drops, other buffer, other vertex program, no room for the commands) is left to the game. */
#include <altivec.h>
typedef unsigned int u32; typedef unsigned char u8; typedef short s16;
#ifndef CLW
#define CLW 0x2c9ed00
#endif
#define WK ((volatile u32 *)((CLW + 15) & ~15))
/* work memory (208 bytes): 0 switch (1 = off), 1 place of the game's buffer for the chip (0 = no copy), 2 place of the copy, 3 -, 4 clouds, 5 command words, 6 clouds left to the game, 7 programs looked at,
 * 8..11 four sums of drops, 16..47 four vertex programs: check sum (4 words), address, known, -, - */
#define V(x) ((vector unsigned int)(x))
#define F(x) ((vector float)(x))

/* buf = buffer of the game (4 picture corners, 2048 places of 3 numbers with 16 bit), dst = room for 6144 bytes, both as the processor sees them */
void cld_setup(u32 buf, u32 dst) {
    volatile u32 *W = WK; const s16 *s = (const s16 *)(buf + 16); s16 *d = (s16 *)dst; u32 i, a = 0, r = 511, bad = buf & 15; W[1] = 0;
    for (i = 0; i < 1024; i++) {
        u32 x = i >> 7, y = i >> 4 & 7, z = i & 15; const s16 *p = s + 3 * a; s16 *q = d + 3 * (x << 7 | y >> 1 << 5 | z << 1 | (y & 1));
        q[0] = p[0]; q[1] = p[1]; q[2] = p[2];
        bad |= (u32)(p[0] + 32770 - (int)(x << 13)) > 8196 | (u32)(p[1] + 32770 - (int)(y << 13)) > 8196 | (u32)(p[2] + 32770 - (int)(z << 12)) > 4100;         /* every drop has to lie in its cell */
        r = r >> 1 ^ (-(r & 1) & 576); a = r;
    }
    W[2] = (dst & 0x7fffffff) - 0x30000000 | 0x80000000; __asm__ volatile("sync"); if (!bad) W[1] = (buf + 16 & 0x7fffffff) - 0x30000000 | 0x80000000;
}

/* Does the vertex program calculate nothing else than: corner = matrix * place + (picture corner - 0.5) * size along the axes of the camera?  It may only read the constants for that
 * (372..379 camera and world, 388 size, 396..403 place in the rain map, axes) and own numbers up to 1; no jumps, no texture, no table; 0 = no */
static int known(const u32 *p) {
    int i, k, n = 0, lo = 0, hi = 0, c; u32 w;
    for (i = 0; i < 1200 && p[i] != 0x20000; i += 1 + c) {                                   /* own numbers of the program */
        w = p[i]; c = w >> 18 & 0x7ff; if (w & 3 || (w >> 29 & 3) == 1 || !c) return 0;
        if ((w & 0xfffc) == 0x1efc) {
            if (hi) return 0;
            lo = p[i + 1]; hi = lo + (c + 2 >> 2); if (lo < 404 && hi > 372) return 0;
            for (k = 2; k <= c; k++) if ((p[i + k] & 0x7fffffff) > 0x3f800000) return 0;
        } else if ((w & 0xfffc) == 0x1ff0 && p[i + 1] != 0x101) return 0;                      /* inputs: place and picture corner */
    }
    if (i >= 1200) return 0;
    for (i = 0; p[i] != 0x20000; i += 1 + c) {
        w = p[i]; c = w >> 18 & 0x7ff; k = w & 0xfffc; if (k < 0xb80 || k >= 0xc00) continue;
        if (c & 3) return 0;
        for (k = 1; k < c; k += 4, n++) {
            u32 b = p[i + k + 1], d = p[i + k + 2], e = p[i + k + 3]; int q = b >> 12 & 0x3ff, vo = b >> 22 & 31, so = b >> 27;
            if (vo > 12 || so >= 8 && so != 13 && so != 14 || e & 2) return 0;
            if ((d >> 23 & 3) == 3 || (d >> 6 & 3) == 3 || (e >> 21 & 3) == 3) if (!(q >= 372 && q <= 379 || q == 388 || q >= 396 && q <= 403 || q >= lo && q < hi)) return 0;
        }
    }
    return n > 8;
}

/* cs command state, st streams of the draw, ar numbers of the draw (triangles, first number, kind), ss source state.  1 = done, 0 = the game has to draw */
int cld_list(const u32 *cs, const u32 *st, const u32 *ar, const u32 *ss) {
    volatile u32 *W = WK; u32 *cx = (u32 *)st[0], *o = (u32 *)cx[2], *h, k, vo;
    if (W[0] & 1 || ar[0] != 2048 || ar[1] || ar[2] != 5 || !W[1] || st[4] != W[1] || ss[7212 / 4] || (u32)(o + 56) > cx[1]) goto game;
    vo = ((const u32 *)cs[1160 / 4])[2];
    {   /* the vertex program: known by its place and a check sum over the first 128 bytes, looked at only once */
        const vector unsigned int *p = (const vector unsigned int *)(0x30000000 + vo); vector unsigned int s, five = vec_splat_u32(5); volatile u32 *e = W + 16 + 8 * ((vo >> 4 ^ vo >> 7) & 3);
        s = vec_ld(0, p); s = vec_add(vec_rl(s, five), vec_ld(16, p)); s = vec_add(vec_rl(s, five), vec_ld(32, p)); s = vec_add(vec_rl(s, five), vec_ld(48, p));
        s = vec_add(vec_rl(s, five), vec_ld(64, p)); s = vec_add(vec_rl(s, five), vec_ld(80, p)); s = vec_add(vec_rl(s, five), vec_ld(96, p)); s = vec_add(vec_rl(s, five), vec_ld(112, p));
        if (e[4] != vo || vec_any_ne(s, vec_ld(0, (vector unsigned int *)e))) { vec_st(s, 0, (vector unsigned int *)e); e[4] = vo; e[5] = known((const u32 *)(0x30000000 + vo)); W[7]++; }
        if (!e[5]) goto game;
    }
    {
        const vector float *w = (const vector float *)ss, *vv = (const vector float *)(ss + 6384 / 4), *T; const vector float eye = *(const vector float *)(ss + 7184 / 4), si = *(const vector float *)(ss + 3072 / 4);
        __asm__("lis %0,cld_tab@ha; addi %0,%0,cld_tab@l" : "=b"(T));
        const vector float z = F(vec_splat_u32(0)), V0 = vv[0], V1 = vv[1], V2 = vv[2], V3 = vv[3]; const vector unsigned char xy = (vector unsigned char)T[0]; const vector float sg = T[1], c1 = T[2], c2 = T[3], seq = T[4], lim = T[5];
#define ROW(r, add) vec_madd(vec_splat(r, 0), V0, vec_madd(vec_splat(r, 1), V1, vec_madd(vec_splat(r, 2), V2, add)))
        vector float X = ROW(w[0], z), Y = ROW(w[1], z), Z = ROW(w[2], z), O, e3 = vec_add(w[3], eye), a, m, K, g, q, U, Vv; vector unsigned int pos; O = ROW(e3, V3);      /* clip space of the axes of the box and of its middle */
#define PL(r) vec_add(vec_splat(r, 3), F(vec_xor(V(vec_perm(r, r, xy)), V(sg))))
        X = PL(X); Y = PL(Y); Z = PL(Z); O = PL(O);                                              /* w + x, w - x, w + y, w - y: inside of the picture when all four are >= 0 */
        a = vec_add(vec_add(vec_abs(V0), vec_abs(V1)), vec_abs(V2)); a = vec_add(vec_perm(a, a, xy), vec_splat(a, 3));      /* how far one unit can move them */
        m = vec_abs(si); m = vec_add(m, vec_sld(m, m, 8)); m = vec_add(m, vec_sld(m, m, 4));          /* reach of a corner: half of the sum of the four sizes; 2 units more for all errors of rounding */
        K = vec_madd(a, vec_madd(m, vec_splat(c1, 0), z), vec_add(O, vec_splat(c1, 1)));
        K = vec_madd(vec_abs(X), vec_splat(c1, 2), K); K = vec_madd(vec_abs(Y), vec_splat(c1, 3), K); K = vec_madd(vec_abs(Z), vec_splat(c2, 3), K);             /* half a block */
        K = vec_madd(X, vec_splat(c2, 0), K); K = vec_madd(Y, vec_splat(c2, 1), K); K = vec_madd(Z, vec_splat(c2, 2), K);                                    /* middle of the first block */
        /* K + X/4 a + Y/2 b + Z/8 c >= 0 gives a limit for c in every column (a, b) */
        g = vec_madd(Z, vec_splat(c1, 2), z); g = vec_sel(g, vec_splat(lim, 3), vec_cmpgt(vec_splat(lim, 3), vec_abs(g))); q = vec_re(g); q = vec_madd(vec_nmsub(g, q, vec_ctf(vec_splat_u32(1), 0)), q, q); q = F(vec_xor(V(q), vec_sl(vec_splat_u32(-1), vec_splat_u32(-1))));
        pos = V(vec_cmpgt(g, z)); K = vec_madd(K, q, z); U = vec_madd(vec_madd(X, vec_splat(c1, 3), z), q, z); Vv = vec_madd(vec_madd(Y, vec_splat(c1, 0), z), q, z);
#define COL(j) vector unsigned int m##j = vec_splat(pos, j); vector float t##j = vec_madd(vec_splat(Vv, j), seq, vec_splat(K, j)), L##j = vec_sel(vec_splat(lim, 0), t##j, m##j), H##j = vec_sel(t##j, vec_splat(lim, 1), m##j), l##j = F(vec_and(V(vec_splat(U, j)), m##j)), h##j = F(vec_andc(V(vec_splat(U, j)), m##j));
        COL(0) COL(1) COL(2) COL(3)
        vector unsigned int out[16]; const vector float top = vec_splat(lim, 2); vector signed int base = ((const vector signed int *)T)[6], one = vec_splat_s32(-1), sum = vec_splat_s32(0); const vector unsigned int s26 = vec_splat_u32(-6), s2 = vec_splat_u32(2), four = vec_splat_u32(4); const vector signed int next = ((const vector signed int *)T)[7];
        for (k = 0; k < 8; k++) {
            vector float lo = vec_max(vec_max(vec_max(L0, L1), vec_max(L2, L3)), z), hi = vec_min(vec_min(vec_min(H0, H1), vec_min(H2, H3)), top); vector signed int il = vec_cts(vec_ceil(lo), 0), ih = vec_cts(vec_floor(hi), 0), n, n3, i3; vector unsigned int act;
            L0 = vec_add(L0, l0); L1 = vec_add(L1, l1); L2 = vec_add(L2, l2); L3 = vec_add(L3, l3); H0 = vec_add(H0, h0); H1 = vec_add(H1, h1); H2 = vec_add(H2, h2); H3 = vec_add(H3, h3);
            n = vec_sub(vec_sub(ih, il), one); act = V(vec_cmpgt(n, vec_splat_s32(0))); n3 = vec_add(n, vec_add(n, n)); i3 = vec_add(il, vec_add(il, il)); sum = vec_add(sum, (vector signed int)vec_and(V(n), act));
            out[2 * k] = V(vec_add(vec_add(vec_sl(n3, s26), vec_sl(i3, s2)), base)); out[2 * k + 1] = vec_and(act, four); base = vec_add(base, next);      /* (12 n - 1) << 24 | 192 column + 12 first cell */
        }
        const vector unsigned int *C = (const vector unsigned int *)T + 8;
        h = o; o[0] = 0x41680; o[1] = W[2]; o[2] = 0x41714; o[3] = 0; o[4] = 0x8181c; o[5] = st[1] & 0x7fffffff; o[6] = st[1] >> 31 | 16; o[7] = 0x41808; o[8] = 5; o += 10; (void)C;
        { const u32 *p = (const u32 *)out; for (k = 0; k < 8; k++, p += 8) { *o = p[0]; o = (u32 *)((u32)o + p[4]); *o = p[1]; o = (u32 *)((u32)o + p[5]); *o = p[2]; o = (u32 *)((u32)o + p[6]); *o = p[3]; o = (u32 *)((u32)o + p[7]); } }
        k = o - h - 10; W[4]++; W[5] += k; vec_st(vec_add(vec_ld(32, (vector signed int *)W), sum), 32, (vector signed int *)W);
        if (k) { h[9] = 0x40001824 | k << 18; o[0] = 0x41808; o[1] = 0; o[2] = 0x41680; o[3] = st[4]; cx[2] = (u32)(o + 4); }
        return 1;
    }
game:
    W[6]++; return 0;
}
