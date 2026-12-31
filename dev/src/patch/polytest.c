/* calculates with the original and the new function and compares; the game goes on with the original's answer */
typedef unsigned int u32; typedef unsigned char u8; typedef struct { u32 calls[2], bad[2], ex[4], planes[16], corners[16], cut[16], kind[3], none; } st;
#define S ((st *)WORK)
u32 n_cull(const u8 *w, const float *p, int n), o_cull(const u8 *w, const float *p, int n); float *n_cut(float *a, int *n, const float *p, float *o), *o_cut(float *a, int *n, const float *p, float *o);
#define CAP(x) ((u32)(x) > 15 ? 15 : (x))
u32 t_cull(const u8 *w, const float *p, int n)
{
    u32 a = o_cull(w, p, n), b = n_cull(w, p, n); S->calls[0]++; S->planes[CAP(n)]++; S->corners[CAP(w[40])]++; S->none += a;
    if (a != b) { S->bad[0]++; S->ex[0] = n; S->ex[1] = a; } return a;
}
float *t_cut(float *a, int *n, const float *p, float *o)
{
    u32 x[400]; int k = *n, m = k, i, bad = 0; float *r, *q; S->calls[1]++; S->cut[CAP(k)]++;
    r = n_cut(a, &m, p, (float *)x); q = o_cut(a, n, p, o); S->kind[!q ? 0 : q == a ? 1 : 2]++;
    if (m != *n || (!r) != (!q) || (r == a) != (q == a)) bad = 1; else if (q == o) for (i = 0; i < 3 * m; i++) if (x[i] != ((u32 *)o)[i]) bad = 1;
    if (bad) { S->bad[1]++; S->ex[2] = k; S->ex[3] = *n; } return q;
}
