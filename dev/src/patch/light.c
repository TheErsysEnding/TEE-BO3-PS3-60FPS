/* Quicker lighting of the figures, same result as the original (3d2c68): the light of up to 8 points of the light grid (9 coefficients per colour) is looked at from 56 fixed
 * directions, added up and packed into a small texture. The original calculates the products of the directions again for every point and one direction after the other;
 * here they are in a table (made at the first call) and all directions of one colour are calculated together. No data outside the code apart from the table. */
#include <altivec.h>
typedef unsigned int u32; typedef unsigned short u16; typedef vector float vf; typedef vector unsigned int vu; typedef vector signed int vi; typedef vector unsigned short vh; typedef vector unsigned char vb;
#define DIRS ((const float *)0x1997110)                  /* 56 directions, calculated by the game at its start */
typedef struct { u32 ready, pad[3]; vf b[8][14]; } tab;
#define TAB ((tab *)LTAB)
void o_light(const u32 *, const u16 *, const float *, u32, const float *, float, u32 *, float *);      /* parts of the original */
void o_sh(const float *, float *); void o_lamps(float *, const float *); void o_pack(const float *, u32 *);
#define MUL(a, b) vec_madd(a, b, mz)
void sh_add(const u16 *const *p, const float *s, u32 n, vf *acc, vf *sum, const vf *t);                 /* light_k.S */

static int table(tab *t)
{
    float x[4] __attribute__((aligned(16))), y[4] __attribute__((aligned(16))), z[4] __attribute__((aligned(16))); u32 g, i; const float *d = DIRS; vf mz = (vf)vec_splat_u32(-1), one, three; mz = (vf)vec_sl((vu)mz, (vu)mz);
    if (*(const u32 *)d == 0) return 0;                  /* not calculated yet */
    one = vec_ctf(vec_splat_s32(1), 0); three = vec_ctf(vec_splat_s32(3), 0);
    for (g = 0; g < 14; g++) {
        vf X, Y, Z; for (i = 0; i < 4; i++, d += 3) { x[i] = d[0]; y[i] = d[1]; z[i] = d[2]; }
        X = vec_ld(0, x); Y = vec_ld(0, y); Z = vec_ld(0, z);
        t->b[0][g] = X; t->b[1][g] = Y; t->b[2][g] = Z; t->b[3][g] = MUL(X, Z); t->b[4][g] = MUL(Z, Y); t->b[5][g] = MUL(Y, X);
        t->b[6][g] = vec_sub(MUL(three, MUL(Z, Z)), one); t->b[7][g] = vec_sub(MUL(X, X), MUL(Y, Y));
    }
    __asm__ volatile("lwsync" : : : "memory"); t->ready = 1; return 1;
}

static __inline__ vu pack4(vf a, vf b, vf c, vf d, vf mz, vf top, vf k, vf k255, vf half, vf tiny)      /* 4 colours: root(min(x, 32) / 32) * 255 */
{
#define ROOT(a) { vf t = vec_max(MUL(vec_min(a, top), k), tiny), y = vec_rsqrte(t), g = MUL(t, y), h = MUL(y, half), r = vec_nmsub(g, h, half); g = vec_madd(g, r, g); h = vec_madd(h, r, h); r = vec_nmsub(g, g, t); a = MUL(vec_madd(r, h, g), k255); }
    vb p; ROOT(a) ROOT(b) ROOT(c) ROOT(d)
    p = vec_pack(vec_pack(vec_ctu(a, 0), vec_ctu(b, 0)), vec_pack(vec_ctu(c, 0), vec_ctu(d, 0)));
    return vec_or(vec_rl((vu)p, (vu)vec_splat_s32(-8)), vec_sl((vu)vec_splat_s32(-1), (vu)vec_splat_s32(-8)));
}
static void pack(const vf *c, vu *out)                   /* 56 colours -> 4 x 4 x 4 points in the order of the graphics chip, the 8 inner ones stay 0 */
{
    vf mz = (vf)vec_splat_u32(-1), top, k, k255, half, tiny; vu q[14], z = vec_splat_u32(0), on = (vu)vec_splat_s32(-1), m0, m3, v5, v6, v9, v10; u32 i; mz = (vf)vec_sl((vu)mz, (vu)mz);
    k = vec_ld(0, (const float *)0x983f90); top = vec_splat(k, 2); k = vec_splat(k, 3); k255 = vec_splat(vec_ld(0, (const float *)0x983fa0), 0); half = vec_ctf(vec_splat_s32(1), 1); tiny = (vf)vec_sl(vec_splat_u32(1), (vu)vec_splat_s32(-9));
    for (i = 0; i < 14; i++, c += 4) q[i] = pack4(c[0], c[1], c[2], c[3], mz, top, k, k255, half, tiny);
    m0 = vec_sld(on, z, 12); m3 = vec_sld(z, on, 4);
#define OUTER(v, q) v = vec_or(vec_and(q, m0), vec_and(vec_sld(z, q, 8), m3))
#define OUTER2(v, q) v = vec_or(vec_and(vec_sld(q, z, 8), m0), vec_and(q, m3))
#define HI(a, b) vec_sld(vec_sld(a, a, 8), b, 8)
#define LO(a, b) vec_sld(a, vec_sld(b, b, 8), 8)
    OUTER(v5, q[5]); OUTER2(v6, q[5]); OUTER(v9, q[8]); OUTER2(v10, q[8]);
    out[0] = HI(q[0], q[1]); out[1] = HI(q[4], v5); out[2] = LO(q[0], q[1]); out[3] = LO(q[4], v5); out[4] = HI(q[2], q[3]); out[5] = HI(v6, q[6]); out[6] = LO(q[2], q[3]); out[7] = LO(v6, q[6]);
    out[8] = HI(q[7], v9); out[9] = HI(q[10], q[11]); out[10] = LO(q[7], v9); out[11] = LO(q[10], q[11]); out[12] = HI(v10, q[9]); out[13] = HI(q[12], q[13]); out[14] = LO(v10, q[9]); out[15] = LO(q[12], q[13]);
}

static void light_new(const u32 *grid, const u16 *idx, const float *w, u32 n, const float *lamps, float scale, u32 *out, float *shout)
{
    vf acc[3][14], S[7], col[56], z = (vf)vec_splat_u32(0); float s[8]; const u16 *p[8]; u32 i;
    for (i = 0; i < n; i++) { p[i] = (const u16 *)(grid[15] + 54 * idx[i]); s[i] = w[i] * scale; }
    for (i = 0; i < 42; i++) acc[0][i] = z;
    for (i = 0; i < 7; i++) S[i] = z;
    sh_add(p, s, n, acc[0], S, TAB->b[0]);
    for (i = 0; i < 14; i++) {
        vf r = acc[0][i], g = acc[1][i], b = acc[2][i], a0 = vec_mergeh(r, b), a1 = vec_mergel(r, b), a2 = vec_mergeh(g, z), a3 = vec_mergel(g, z);
        col[4 * i] = vec_mergeh(a0, a2); col[4 * i + 1] = vec_mergel(a0, a2); col[4 * i + 2] = vec_mergeh(a1, a3); col[4 * i + 3] = vec_mergel(a1, a3);
    }
    o_sh((const float *)S, shout); o_lamps((float *)col, lamps);
    if ((u32)out & 15) o_pack((const float *)col, out); else pack(col, (vu *)out);
}

#ifdef TEST
typedef struct { u32 calls, other, bad, maxd, shbad, align, n[9], ex[4]; } lst;
#define LS ((lst *)LSTAT)
static u32 bits(float x) { volatile float v = x; return *(volatile u32 *)&v; }
#endif
void light(const u32 *grid, const u16 *idx, const float *w, u32 n, const float *lamps, float scale, u32 *out, float *shout)
{
    if (!grid[14] || n - 1 > 7 || (!TAB->ready && !table(TAB))) { o_light(grid, idx, w, n, lamps, scale, out, shout); return; }
#ifdef TEST
    { u32 o[64] __attribute__((aligned(16))), i, k; float sh[12] __attribute__((aligned(16))); lst *s = LS; light_new(grid, idx, w, n, lamps, scale, o, sh); o_light(grid, idx, w, n, lamps, scale, out, shout); s->calls++; s->n[n]++; if ((u32)out & 15) s->align++;
      for (i = 0; i < 64; i++) if (o[i] != out[i]) { s->bad++; s->ex[0] = i; s->ex[1] = o[i]; s->ex[2] = out[i]; for (k = 0; k < 32; k += 8) { int d = (int)(o[i] >> k & 255) - (int)(out[i] >> k & 255); if (d < 0) d = -d; if (d > (int)s->maxd) s->maxd = d; } }
      for (i = 0; i < 12; i++) if (bits(sh[i]) != bits(shout[i])) s->shbad++; }
#else
    light_new(grid, idx, w, n, lamps, scale, out, shout);
#endif
}
