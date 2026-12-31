/* pb4.c: free chip commands before and behind the full-screen triangle that was just put into the command buffer, and the triangle several times.  Only for measurements (pb4.py). */
typedef unsigned int u32;
/* par: words before, number, words behind, number, how often (0 or 1 = once) */
void pb_rework(u32 *c, u32 *p0, u32 *par)
{
    u32 d[40], *e = (u32 *)c[2], *p = p0, n, i, k = par[4] ? par[4] : 1, *b = (u32 *)(unsigned long)par[0], *a = (u32 *)(unsigned long)par[2];
    if ((!par[1] && !par[3] && k == 1) || e <= p0 || e > p0 + 0x1000) return;
    while (p < e) {                                             /* look for BEGIN */
        u32 h = *p;
        if (h == 0x00041808 && p[1]) break;
        if (h & 0xa0000003) p++; else p += 1 + (h >> 18 & 2047);
    }
    if (p >= e) return;
    n = e - p; if (n > 40 || par[1] > 24 || par[3] > 24 || k > 8) return;
    if (p + k * n + par[1] + par[3] > (u32 *)c[1]) return;
    for (i = 0; i < n; i++) d[i] = p[i];
    for (i = 0; i < par[1]; i++) *p++ = b[i];
    while (k--) for (i = 0; i < n; i++) *p++ = d[i];
    for (i = 0; i < par[3]; i++) *p++ = a[i];
    c[2] = (u32)(unsigned long)p;
}
