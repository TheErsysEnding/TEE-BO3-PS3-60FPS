typedef unsigned int u32; typedef struct { u32 calls[2], bad[2], ex[4], rnd[4]; } st;
#define S ((st *)WORK)
u32 n_ball(const float *c, float r, const float *p, int n), o_ball(const float *c, float r, const float *p, int n), n_box(const float *lo, const float *hi, const float *p, int n), o_box(const float *lo, const float *hi, const float *p, int n);
u32 t_ball(const float *c, float r, const float *p, int n) { u32 a = o_ball(c, r, p, n), b = n_ball(c, r, p, n); S->calls[0]++; if (a != b) { S->bad[0]++; S->ex[0] = n; S->ex[1] = a; } return a; }
u32 t_box(const float *lo, const float *hi, const float *p, int n) { u32 a = o_box(lo, hi, p, n), b = n_box(lo, hi, p, n); S->calls[1]++; if (a != b) { S->bad[1]++; S->ex[2] = n; S->ex[3] = a; } return a; }
static float rf(u32 *s) { union { u32 i; float f; } u; *s = *s * 1664525u + 1013904223u; u.i = 0x3f800000u | *s >> 9; { volatile u32 th = 0x3fc00000u; return u.f - *(volatile float *)&th; } }      /* -0.5 .. 0.5 */
void t_rnd(u32 seed, u32 count)          /* made-up planes, 1 to 12 of them, so that the short and the uneven numbers are tested too */
{
    float buf[96]; u32 i, k, n;
    for (i = 0; i < count; i++) {
        float *p = buf + (seed >> 7 & 3), *c = buf + 70 + (seed >> 11 & 3), *d = c + 3 + (seed >> 13 & 1); n = 1 + (seed >> 17) % 12;
        for (k = 0; k < n; k++) { p[5 * k] = rf(&seed); p[5 * k + 1] = rf(&seed); p[5 * k + 2] = rf(&seed); p[5 * k + 3] = rf(&seed) + rf(&seed) * rf(&seed); if ((seed >> 20 & 7) == 0) p[5 * k + (seed >> 23 & 1)] = c[0] - c[0]; }
        for (k = 0; k < 3; k++) { c[k] = rf(&seed); d[k] = c[k] + rf(&seed); }
        S->rnd[0]++; if (o_ball(c, d[0], p, n) != n_ball(c, d[0], p, n)) S->rnd[1]++; if (o_box(c, d, p, n) != n_box(c, d, p, n)) S->rnd[2]++; S->rnd[3] += o_box(c, d, p, n);
    }
}
