/* cloud.c: particle clouds (rain, snow, dust: function 3df310) only where the camera looks.
 * A cloud is 1024 drops in a box around the camera; the game hands all of them to the chip.  This part looks which drops can touch the picture and writes an index list with only these,
 * in the same order and with the same corner numbers, so the picture stays the same bit for bit.
 * The list lies at the end of the effect index memory of this picture (chip memory, 30720 numbers, three sets that the game itself changes with every picture; the sprites fill it from the front).
 * Anything unknown (another vertex program, another buffer, no room) is left to the game: return -1. */
#include <altivec.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned long long u64;
#define P(a) ((u32 *)(a))
#ifndef CLW
#define CLW 0x2c9e280
#endif
#define ROOM 12288                                     /* numbers at the end of the list memory that are ours */
#define RESERVE 4096                                   /* and this much stays free behind the numbers of the game */
/* work memory: 0 switch (1 = off), 4 list memory of this picture, 8 numbers used, 12 pictures, 16 clouds, 20 drops in, 24 drops drawn, 28 clouds left to the game, 32 vertex program, 36 its check sum, 40 known, 44 largest number of our numbers in a picture */
/* does the vertex program do nothing else than: corner = matrix * drop + (picture corner - 0.5) * size along the axes of the camera?  It may only read the constants for that
 * (372..379 view and world, 388 size, 396..403 place in the rain map and axes) and own numbers that are not larger than 1; 0 = no */
static int known(const u32 *p) {
    int n = 0, own = 0, i, k; u32 w;
    for (i = 0; i < 1200;) {
        w = p[i]; int c = w >> 18 & 0x7ff, m = w & 0xfffc;
        if (w == 0x20000) return n > 8 && own < 2;
        if (w & 3 || (w >> 29 & 3) == 1) return 0;
        if (m >= 0xb80 && m < 0xc00) {
            if (c & 3) return 0;
            for (k = 1; k < c; k += 4, n++) {
                u32 a = p[i + 1 + k - 1 + 1], q = a >> 12 & 0x3ff, vo = a >> 22 & 31, so = a >> 27 & 31;                   /* second word of the instruction: operations and number of the constant */
                if (so >= 8 && so != 13 && so != 14) return 0;                                                            /* jumps, texture reads */
                if (vo || so) if (q && !(q >= 372 && q <= 379) && q != 388 && !(q >= 396 && q <= 403) && q != 467) return 0;
            }
        } else if (m == 0x1efc) {
            if (p[i + 1] != 467) return 0;
            for (k = 2; k <= c; k++) if ((p[i + 1 + k - 1] & 0x7fffffff) > 0x3f800000) return 0;
            own++;
        } else if (m == 0x1ff0) { if (p[i + 1] != 0x101) return 0; }
        i += 1 + c;
    }
    return 0;
}

/* in: cs command state, st streams of the draw, ar numbers of the draw (triangles, first number, kind), ss source state; out: 4 words (triangles, first number, kind, address of the list for the chip).  returns number of drops, 0 = nothing to draw, -1 = as the game does it */
int cld_list(const u32 *cs, const u32 *st, const u32 *ar, const u32 *ss, u32 *out) {
    volatile u32 *W = (volatile u32 *)P(CLW);
    u32 n = ar[0] >> 1, first = ar[1] / 6, i, k;
    if (W[0] & 1) return -1;
    u32 fe = ss[6248 / 4]; const u32 *ib = P(*P(fe + 0xca210)); u32 pos = 0x30000000 + (st[4] & 0x7fffffff);
    if (n - 1 >= 1024 || ar[0] != 2 * n || ar[1] != 6 * first || first & 7 || ar[2] != 5 || first + n > 2048 || (int)st[4] >= 0 || pos & 15 || ss[7212 / 4]) goto game;
    const u32 *ix = P(0x30000000 + (st[1] & 0x7fffffff));
    if ((int)st[1] >= 0 || ix[0] != 1 || ix[1] != 0x20002 || ix[2] != 0x10003) goto game;                                 /* the fixed list of the game: 0 1 2 2 1 3 */
    if (ib[2] != 30720 || ib[1] > 30720 - ROOM - RESERVE || ib[4] >> 28 != 0xc || ib[4] & 127) goto game;
    /* the vertex program of this draw */
    const u32 *vp = P(0x30000000 + *P(cs[1160 / 4] + 8)); u32 s = 0;
    for (k = 0; k < 32; k++) s = (s << 1 | s >> 31) + vp[k];
    if (W[8] != (u32)vp || W[9] != s) { W[8] = (u32)vp; W[9] = s; W[10] = known(vp); }
    if (!W[10]) goto game;
    if (W[1] != (u32)ib) { W[1] = (u32)ib; W[2] = 0; W[3]++; }
    if (W[2] + 6 * n + 64 > ROOM) goto game;
    {
        const vector float *w = (const vector float *)ss, *vv = (const vector float *)(ss + 6384 / 4), *eye = (const vector float *)(ss + 7184 / 4), *si = (const vector float *)(ss + 3072 / 4);
        vector float z = (vector float)vec_splat_u32(0), V0 = vv[0], V1 = vv[1], V2 = vv[2], C[4], a, m, S, f; vector signed int K[4];
        vector unsigned char yy; vector float sg;
        { union { u32 u[4]; vector unsigned char v; } u; u.u[0] = u.u[1] = 0x00010203; u.u[2] = u.u[3] = 0x04050607; yy = u.v; }      /* x x y y */
        { union { u32 u[4]; vector float v; } u; u.u[0] = u.u[2] = 0; u.u[1] = u.u[3] = 0x80000000; sg = u.v; }                       /* + - + - */
        for (i = 0; i < 4; i++) {                                                                                                 /* clip space of the three axes of the box and of its middle */
            vector float r = w[i]; if (i == 3) r = vec_add(r, eye[0]);
            C[i] = vec_madd(vec_splat(r, 0), V0, vec_madd(vec_splat(r, 1), V1, vec_madd(vec_splat(r, 2), V2, i == 3 ? vv[3] : z)));
        }
        a = vec_add(vec_add(vec_abs(V0), vec_abs(V1)), vec_abs(V2));                                                              /* at least the length of the columns: how far one unit moves x and y */
        m = vec_abs(si[0]); m = vec_add(m, vec_sld(m, m, 8)); m = vec_add(m, vec_sld(m, m, 4)); m = vec_madd(vec_perm(a, a, yy), m, vec_ctf(vec_splat_s32(2), 0));      /* reach of a corner: sum of all four numbers, twice the true one, + 2 units */
        for (i = 0; i < 4; i++) C[i] = vec_add(vec_splat(C[i], 3), vec_xor(vec_perm(C[i], C[i], yy), sg));                          /* w + x, w - x, w + y, w - y */
        C[3] = vec_add(C[3], m);
        S = vec_add(vec_add(vec_abs(C[0]), vec_abs(C[1])), vec_add(vec_abs(C[2]), vec_abs(C[3]))); f = vec_madd(vec_re(S), vec_ctf((vector signed int)vec_sl(vec_splat_u32(15), vec_splat_u32(11)), 0), z);      /* every plane its own scale (30720): the sum fits into 16 bit */
        for (i = 0; i < 4; i++) K[i] = vec_cts(vec_madd(C[i], f, z), 0);
        K[3] = vec_add(K[3], vec_splat_s32(8));                                                                                   /* all errors of rounding together are below 8 steps */
#define SP(i, j) vec_splat((vector signed short)K[i], 2 * (j) + 1)
        vector signed short a0 = SP(0, 0), a1 = SP(1, 0), a2 = SP(2, 0), a3 = SP(3, 0), b0 = SP(0, 1), b1 = SP(1, 1), b2 = SP(2, 1), b3 = SP(3, 1);
        vector signed short c0 = SP(0, 2), c1 = SP(1, 2), c2 = SP(2, 2), c3 = SP(3, 2), d0 = SP(0, 3), d1 = SP(1, 3), d2 = SP(2, 3), d3 = SP(3, 3);
        const vector unsigned char *T;                                                                                            /* table in cloud.S */
        __asm__("lis %0,cld_tab@ha; addi %0,%0,cld_tab@l" : "=b"(T));
        vector unsigned char x1 = T[0], x2 = T[1], y1 = T[2], y2 = T[3], z1 = T[4], z2 = T[5];
        u64 bits[128 + 2] __attribute__((aligned(16))); u32 g = (n + 15) >> 4;
        const vector signed short *p = (const vector signed short *)P(pos + 6 * first); vector signed char *o = (vector signed char *)bits;
        for (k = 0; k < g; k++, p += 6) {                                                                                         /* 16 drops = 96 bytes */
            __asm__ volatile("dcbt 0,%0" : : "b"((const char *)p + 384));
            vector signed short A = p[0], B = p[1], D = p[2], E = p[3], F = p[4], G = p[5], x, y, q, X, Y, Q, t0, t1, t2, t3, r0, r1, r2, r3;
            x = vec_perm(vec_perm(A, B, x1), D, x2); X = vec_perm(vec_perm(E, F, x1), G, x2);
            y = vec_perm(vec_perm(A, B, y1), D, y2); Y = vec_perm(vec_perm(E, F, y1), G, y2);
            q = vec_perm(vec_perm(A, B, z1), D, z2); Q = vec_perm(vec_perm(E, F, z1), G, z2);
            t0 = vec_madds(q, a2, a3); t1 = vec_madds(q, b2, b3); t2 = vec_madds(q, c2, c3); t3 = vec_madds(q, d2, d3); r0 = vec_madds(Q, a2, a3); r1 = vec_madds(Q, b2, b3); r2 = vec_madds(Q, c2, c3); r3 = vec_madds(Q, d2, d3);
            t0 = vec_madds(y, a1, t0); t1 = vec_madds(y, b1, t1); t2 = vec_madds(y, c1, t2); t3 = vec_madds(y, d1, t3); r0 = vec_madds(Y, a1, r0); r1 = vec_madds(Y, b1, r1); r2 = vec_madds(Y, c1, r2); r3 = vec_madds(Y, d1, r3);
            t0 = vec_madds(x, a0, t0); t1 = vec_madds(x, b0, t1); t2 = vec_madds(x, c0, t2); t3 = vec_madds(x, d0, t3); r0 = vec_madds(X, a0, r0); r1 = vec_madds(X, b0, r1); r2 = vec_madds(X, c0, r2); r3 = vec_madds(X, d0, r3);
            o[k] = vec_packs(vec_or(vec_or(t0, t1), vec_or(t2, t3)), vec_or(vec_or(r0, r1), vec_or(r2, r3)));                      /* negative = outside of one of the four planes */
        }
        /* write the numbers of the drops that are left, 48 bytes for 4 drops */
        u32 L[48 + 4] __attribute__((aligned(16))), *l = L, cnt = 0, base = first * 4, e = (n + 7) >> 3; vector unsigned char *to = (vector unsigned char *)P(ib[4] + 2 * (30720 - ROOM + W[2]));
        for (k = 0; k < e; k++, base += 32) {
            u64 b = ~bits[k] & 0x8080808080808080ull;
            if (k == e - 1 && n & 7) b &= ~0ull << (64 - 8 * (n & 7));
            while (b) {
                u32 j, c; __asm__("cntlzd %0,%1" : "=r"(j) : "r"(b)); b ^= 0x8000000000000000ull >> j; c = base + (j >> 1); c |= c << 16; l[0] = c + 1; l[1] = c + 0x20002; l[2] = c + 0x10003; l += 3; cnt++;
                if (l == L + 48) { const vector unsigned char *q = (const vector unsigned char *)L; for (j = 0; j < 12; j++) to[j] = q[j]; to += 12; l = L; }
            }
        }
        { const vector unsigned char *q = (const vector unsigned char *)L; for (i = 0; i < (u32)(l - L); i += 4) *to++ = *q++; }
        __asm__ volatile("sync");
        W[4]++; W[5] += n; W[6] += cnt; out[0] = 2 * cnt; out[1] = 0; out[2] = 5; out[3] = ib[3] + 2 * (30720 - ROOM + W[2]);
        W[2] += (6 * cnt + 63) & ~63; if (W[2] > W[11]) W[11] = W[2];
        return cnt;
    }
game:
    W[7]++; return -1;
}
