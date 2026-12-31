/* pb2.c: draws the full-screen triangle that was just put into the command buffer once more in vertical strips (the same corners, another scissor for every strip)
   and/or with another number of declared registers (method 1d60).  Only for measurements (pb2.py). */
typedef unsigned int u32;
void pb_rework(u32 *c, u32 *p0, u32 *par)
{
    u32 d[40], w = par[0], ct = par[1], wd = par[3], ht = par[4], *e = (u32 *)c[2], *p = p0, n, i, x, k;
    if ((!w && !ct) || e <= p0 || e > p0 + 0x1000) return;
    while (p < e) {                                             /* look for BEGIN */
        u32 h = *p;
        if (h == 0x00041808 && p[1]) break;
        if (h & 0xa0000003) p++; else p += 1 + (h >> 18 & 2047);
    }
    if (p >= e || !wd) return;
    n = e - p; if (n > 40) return;
    if (!w || w >= wd) w = wd;
    k = (wd + w - 1) / w;
    if (p + k * (n + 3) + 7 > (u32 *)c[1]) return;             /* no room: stays one draw */
    for (i = 0; i < n; i++) d[i] = p[i];
    if (ct) { *p++ = 0x00041d60; *p++ = ct; }
    for (x = 0; x < wd; x += w) {
        if (k > 1) { *p++ = 0x000808c0; *p++ = (wd - x < w ? wd - x : w) << 16 | x; *p++ = ht << 16; }
        for (i = 0; i < n; i++) *p++ = d[i];
    }
    if (k > 1) { *p++ = 0x000808c0; *p++ = wd << 16; *p++ = ht << 16; }
    if (ct) { *p++ = 0x00041d60; *p++ = par[2]; }
    c[2] = (u32)p;
}
