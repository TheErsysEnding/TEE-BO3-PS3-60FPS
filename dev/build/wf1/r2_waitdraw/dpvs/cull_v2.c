/* cull.c - new culling for the SPE job r_dpvs_static (which static models and world surfaces does this camera see).
 * Takes the place of the functions 4310..5697 of the job program; entry = cull_cell, called instead of 5458 (two calls).
 * Same tree, same planes, same order of the arithmetic inside every single test, so every test has the same answer; what is new:
 * four planes / occluders / objects are tested at once, the bounds of the objects come with transfer lists of 32 instead of one transfer each,
 * and what is still open below a node is a mask instead of a copied list.  All addresses here are local store, ea = main memory. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
typedef vector float vf; typedef vector unsigned int vu; typedef vector unsigned char vb; typedef vector unsigned short vh;
#define AT(t, a) (*(t *)(a))
#define WORLD AT(u32, 0x26290)                  /* copy of the culling block of the world: +80 sorted surfaces (u16), +84 models (52 bytes each, bounds first), +88 surfaces (96 bytes each, bounds at +68) */
#define OCCN AT(u32, 0x262b0)                   /* number of occluders */
#define OCCP AT(u32, 0x262c0)                   /* their five planes each (80 bytes): what lies completely inside is hidden */
#define NODES 0xb400                            /* room for the nodes of the tree, 1 KB more than needed is fetched, like the old code did */
#define INDEX 0x1b400                           /* room for the numbers of the objects of a leaf */
#define INDEXN 32912
#define getu(ea, n, ls, max) (((u32 (*)(u32, u32, u32, u32))0x6fd0)(ea, n, ls, max))      /* get from any address and wait, answer = where the first byte is */
#define getw(ls, ea, n) (((void (*)(u32, u32, u32))0x6480)(ls, ea, n))                    /* get and wait */
#define NB 32                                   /* objects of one transfer list */
#define TAG 4
#define NI static __attribute__((noinline))

typedef struct { float mn[3], mx[3]; u16 nchild, nsurf, surf0, nmodel; u32 models, child; } node;      /* 40 bytes */
typedef struct { vf x, y, z, w; vu mx, my, mz; } pl4;                                                   /* four planes, mx: here the far corner is the upper end */
typedef struct {
    pl4 pl[4], oc[18][5];
    int npg, nog;                               /* groups of planes, of occluders (even number) */
    u32 d, end;                                 /* node buffer: address in main memory minus address here, end of what is loaded */
    vu at[2][NB / 4], list[2][NB / 2]; vu buf[2][NB * 3];
} ctx;

static inline vu lu(u32 p) { return spu_or(spu_slqwbyte(AT(vu, p), p & 15), spu_rlmaskqwbyte(AT(vu, p + 16), (int)(p & 15) - 16)); }      /* 16 bytes from any address */
#define ANY(m) spu_extract(spu_orx((vu)(m)), 0)
#define BITS4(m) spu_extract(spu_gather((vu)(m)), 0)
#define SPL(v, i) spu_shuffle(v, v, (vb)spu_splats(0x00010203u + 0x04040404u * (i)))
static const vb S0 = {0,1,2,3,16,17,18,19,4,5,6,7,20,21,22,23}, S1 = {8,9,10,11,24,25,26,27,12,13,14,15,28,29,30,31};
/* far - or near - distance like the old code: (y*Y [+] x*X) + (w*1 [+] z*Z) for the planes of the view, ((y*Y [+] x*X) + z*Z) - w for the occluders */
#define DV(q, X, Y, Z) spu_add(spu_madd((q).y, Y, spu_mul((q).x, X)), spu_madd((q).w, one, spu_mul((q).z, Z)))
#define DO(q, X, Y, Z) spu_sub(spu_add(spu_madd((q).y, Y, spu_mul((q).x, X)), spu_mul((q).z, Z)), (q).w)

NI void rows(u32 p, u32 step, vu *o)            /* four vectors with this distance: first all x, then all y .. */
{
    vu a = lu(p), b = lu(p + step), c = lu(p + 2 * step), d = lu(p + 3 * step), t0 = spu_shuffle(a, c, S0), t1 = spu_shuffle(b, d, S0), t2 = spu_shuffle(a, c, S1), t3 = spu_shuffle(b, d, S1);
    o[0] = spu_shuffle(t0, t1, S0); o[1] = spu_shuffle(t0, t1, S1); o[2] = spu_shuffle(t2, t3, S0); o[3] = spu_shuffle(t2, t3, S1);
}

NI void setbits(const u16 *p, int n, u32 *bits)
{
    for (; n > 0; n--) { u32 i = *p++; bits[i >> 5] |= 0x80000000u >> (i & 31); }
}

/* start the transfer list for n objects; a place of 32 or 48 bytes for each (never more than the record of the object itself) */
NI void fetch(ctx *c, int k, u32 p, int n, u32 base, u32 stride)
{
    vu *a = c->at[k], *l = c->list[k]; u32 s = stride == 52 ? 48 : ((base & 15) + 39) & ~15u; vu ls = spu_add(spu_splats((u32)c->buf[k]), ((vu){0, s, 2 * s, 3 * s})), sz = spu_splats(s), b = spu_splats(base), m = spu_splats(15u); int i;
    static const vb H = {128,128,0,1,128,128,2,3,128,128,4,5,128,128,6,7}, L0 = {0,1,2,3,16,17,18,19,4,5,6,7,20,21,22,23}, L1 = {8,9,10,11,24,25,26,27,12,13,14,15,28,29,30,31};
    for (i = n; i > 0; i -= 4, p += 8, ls = spu_add(ls, spu_splats(4 * s)), l += 2) {
        vu x = lu(p), e = spu_add(b, spu_mulo((vh)spu_shuffle(x, x, H), (vh)spu_splats(stride))), f = spu_andc(e, m);
        l[0] = spu_shuffle(sz, f, L0); l[1] = spu_shuffle(sz, f, L1); *a++ = spu_add(ls, spu_and(e, m)); }
    spu_dsync(); spu_writech(16, (u32)c->buf[k]); spu_writech(17, 0); spu_writech(18, (u32)c->list[k]); spu_writech(19, n * 8); spu_writech(20, TAG + k); spu_writech(21, 0x44);
}

/* the objects of a leaf: bounds against the planes that are still open (m[0..npg)) and the occluders that can still hide something (m[npg..)) */
NI void leaf(ctx *c, u32 p, int n, u32 base, u32 stride, u32 *bits, const vu *m)
{
    pl4 q[16]; int np = 0, no = 0, i, j, k, g, now = 0, cnt; u32 x;
    struct { vf x, y, z, w; } o[4 * c->nog + 1][5];
    for (g = 0; g < c->npg; g++) for (x = BITS4(m[g]) << 28; x; ) { i = spu_extract(spu_cntlz(spu_promote(x, 0)), 0); x &= ~(0x80000000u >> i); { const vf *s = &c->pl[g].x; vf *d = &q[np++].x; vb e = (vb)spu_splats(0x00010203u + 0x04040404u * i); for (k = 7; k; k--, s++) *d++ = spu_shuffle(*s, *s, e); } }
    for (g = 0; g < c->nog; g++) for (x = BITS4(m[c->npg + g]) << 28; x; ) { i = spu_extract(spu_cntlz(spu_promote(x, 0)), 0); x &= ~(0x80000000u >> i); { const pl4 *s = c->oc[g]; vf *d = &o[no++][0].x; vb e = (vb)spu_splats(0x00010203u + 0x04040404u * i);
        for (k = 5; k; k--, s++, d += 4) { d[0] = spu_shuffle(s->x, s->x, e); d[1] = spu_shuffle(s->y, s->y, e); d[2] = spu_shuffle(s->z, s->z, e); d[3] = spu_shuffle(s->w, s->w, e); } } }
    cnt = n < NB ? n : NB; fetch(c, 0, p, cnt, base, stride);
    for (; n > 0; n -= cnt, p += 2 * cnt, now ^= 1, cnt = n < NB ? n : NB) {
        vf A[NB / 4][6], one = spu_splats(1.0f), zero = spu_splats(0.0f); vu v[NB / 4]; int nv = (cnt + 3) >> 2; const vu *at = c->at[now]; u32 left = 0;
        if (n > cnt) fetch(c, now ^ 1, p + 2 * cnt, n - cnt < NB ? n - cnt : NB, base, stride);
        spu_writech(22, 1 << (TAG + now)); spu_writech(23, 2); spu_readch(24);
        for (i = 0; i < nv; i++) {
            vu a = at[i], r0, r1, r2, r3, t0, t1, t2, t3; u32 a0 = spu_extract(a, 0), a1 = spu_extract(a, 1), a2 = spu_extract(a, 2), a3 = spu_extract(a, 3); vu *o6 = (vu *)A[i];
            r0 = lu(a0); r1 = lu(a1); r2 = lu(a2); r3 = lu(a3); t0 = spu_shuffle(r0, r2, S0); t1 = spu_shuffle(r1, r3, S0); t2 = spu_shuffle(r0, r2, S1); t3 = spu_shuffle(r1, r3, S1);
            o6[0] = spu_shuffle(t0, t1, S0); o6[1] = spu_shuffle(t0, t1, S1); o6[2] = spu_shuffle(t2, t3, S0); o6[3] = spu_shuffle(t2, t3, S1);
            r0 = lu(a0 + 8); r1 = lu(a1 + 8); r2 = lu(a2 + 8); r3 = lu(a3 + 8); t2 = spu_shuffle(r0, r2, S1); t3 = spu_shuffle(r1, r3, S1); o6[4] = spu_shuffle(t2, t3, S0); o6[5] = spu_shuffle(t2, t3, S1); v[i] = spu_splats(~0u); }
#define FAR(i, X, Y, Z, Mx, My, Mz) vf X = spu_sel(A[i][0], A[i][3], Mx), Y = spu_sel(A[i][1], A[i][4], My), Z = spu_sel(A[i][2], A[i][5], Mz)
        for (j = 0; j < np; j++) { const pl4 Q = q[j];
            for (i = 0; i < nv; i += 2) { FAR(i, X, Y, Z, Q.mx, Q.my, Q.mz); FAR(i + 1, X1, Y1, Z1, Q.mx, Q.my, Q.mz); vf d = DV(Q, X, Y, Z), d1 = DV(Q, X1, Y1, Z1); v[i] = spu_and(v[i], spu_cmpgt(d, zero)); v[i + 1] = spu_and(v[i + 1], spu_cmpgt(d1, zero)); } }
        for (j = 0; j < no; j++) for (i = 0; i < nv; i += 2) if (ANY(spu_or(v[i], v[i + 1]))) {
            vu h0 = v[i], h1 = v[i + 1];
            for (k = 0; k < 5; k++) { vf x = o[j][k].x, y = o[j][k].y, z = o[j][k].z; vu mx = spu_cmpgt(x, zero), my = spu_cmpgt(y, zero), mz = spu_cmpgt(z, zero); FAR(i, X, Y, Z, mx, my, mz); FAR(i + 1, X1, Y1, Z1, mx, my, mz);
                vf d = DO(o[j][k], X, Y, Z), d1 = DO(o[j][k], X1, Y1, Z1); h0 = spu_and(h0, spu_cmpgt(zero, d)); h1 = spu_and(h1, spu_cmpgt(zero, d1)); }
            v[i] = spu_andc(v[i], h0); v[i + 1] = spu_andc(v[i + 1], h1); }
        for (i = 0; i < NB / 4; i++) left = left << 4 | (i < nv ? BITS4(v[i]) : 0);
        left &= ~0u << (NB - cnt);
        while (left) { u32 b = spu_extract(spu_cntlz(spu_promote(left, 0)), 0), y; left &= ~(0x80000000u >> b); y = ((const u16 *)p)[b]; bits[y >> 5] |= 0x80000000u >> (y & 31); }
    }
}

NI void visit(ctx *c, const node *n, const vu *up, int occ)
{
    int np = c->npg, no = c->nog, g, k, nch; vu m[np + no]; vf a = (vf)lu((u32)n->mn), b = (vf)lu((u32)n->mn + 8), ax, ay, az, bx, by, bz, one = spu_splats(1.0f), zero = spu_splats(0.0f); vu out = spu_splats(0u), left = out;
    ax = SPL(a, 0); ay = SPL(a, 1); az = SPL(a, 2); bx = SPL(b, 1); by = SPL(b, 2); bz = SPL(b, 3);
#define FARP(q, X, Y, Z) vf X = spu_sel(ax, bx, (q).mx), Y = spu_sel(ay, by, (q).my), Z = spu_sel(az, bz, (q).mz)
#define NEARP(q, X, Y, Z) vf X = spu_sel(bx, ax, (q).mx), Y = spu_sel(by, ay, (q).my), Z = spu_sel(bz, az, (q).mz)
    for (g = 0; g < np; g++) {                  /* planes of the view: the far corner must be in front of all; near corner in front too = nothing below needs this plane */
        const pl4 *q = c->pl + g; vu u = up[g]; FARP(*q, X, Y, Z); NEARP(*q, x, y, z); vf df = DV(*q, X, Y, Z), dn = DV(*q, x, y, z);
        out = spu_or(out, spu_andc(u, spu_cmpgt(df, zero))); m[g] = spu_and(u, spu_cmpgt(zero, dn)); left = spu_or(left, m[g]); }
    if (ANY(out)) return;
    { vu some = spu_splats(0u);
      for (g = 0; g < no; g += 2) {             /* completely inside an occluder = hidden; completely outside = it hides nothing below */
        vu k0 = up[np + g], k1 = up[np + g + 1], i0 = k0, i1 = k1; const pl4 *q = c->oc[g];
        if (occ && ANY(spu_or(k0, k1))) {
            for (k = 0; k < 5; k++, q++) {
                FARP(q[0], X, Y, Z); NEARP(q[0], x, y, z); FARP(q[5], X1, Y1, Z1); NEARP(q[5], x1, y1, z1);
                vf f0 = DO(q[0], X, Y, Z), n0 = DO(q[0], x, y, z), f1 = DO(q[5], X1, Y1, Z1), n1 = DO(q[5], x1, y1, z1);
                i0 = spu_and(i0, spu_cmpgt(zero, f0)); k0 = spu_and(k0, spu_cmpgt(zero, n0)); i1 = spu_and(i1, spu_cmpgt(zero, f1)); k1 = spu_and(k1, spu_cmpgt(zero, n1)); }
            if (ANY(spu_or(i0, i1))) return; }
        m[np + g] = k0; m[np + g + 1] = k1; some = spu_or(some, spu_or(k0, k1)); }
      occ = ANY(some); }
    nch = n->nchild; left = spu_or(left, spu_splats((u32)occ)); k = ANY(left);
    if (!k || !nch) {
        u32 w = WORLD, cnt = n->nmodel, ea = n->models, base = AT(u32, w + 84), st = 52, bits = 0x8600;
        for (g = 0; g < 2; g++) {
            if (cnt) { u32 p = getu(ea, 2 * cnt, INDEX, INDEXN); if (k) leaf(c, p, cnt, base, st, (u32 *)bits, m); else setbits((const u16 *)p, cnt, (u32 *)bits); }
            cnt = n->nsurf; ea = AT(u32, w + 80) + 2 * n->surf0; base = AT(u32, w + 88) + 68; st = 96; bits = 0x8e00; }
        return; }
    { u32 d0 = c->d, e0 = c->end, ch = (u32)n + n->child, e = (ch + 40 * nch + 127) & ~127u, s;
      if (e > e0) { s = (ch & ~127u) - e0; if ((int)s > 0) { c->d = d0 + s; e -= s; ch -= s; } getw(e0, e0 + c->d, e + 1024 - e0); c->end = e + 1024; }
      for (; nch > 0; nch--, ch += 40) visit(c, (const node *)ch, m, occ);
      c->d = d0; c->end = e0; }
}

int cull_cell(const u32 *cell, const u32 *set, int view)       /* set: planes (16 bytes numbers, 3 bytes which end is far), how many; view 0 has the occluders */
{
    ctx C, *c = &C; u32 root = cell[7], s = set[0]; int n = set[1], g, k; vu m[4 + 18]; const vu lane = {0, 1, 2, 3}; pl4 *q = c->pl;
    if (!root) return 0;
    for (g = 0; n > 0; n -= 4, s += 80, q++) { vu e[4]; m[g++] = (vu)spu_cmpgt((vector signed int)spu_splats(n), (vector signed int)lane); rows(s, 20, (vu *)&q->x); rows(s + 16, 20, e);
        q->mx = spu_cmpgt(spu_rlmask(e[0], -24), 0); q->my = spu_xor(spu_cmpeq(spu_and(spu_rlmask(e[0], -16), 255), 4), spu_splats(~0u)); q->mz = spu_xor(spu_cmpeq(spu_and(spu_rlmask(e[0], -8), 255), 8), spu_splats(~0u)); }
    c->npg = g; c->nog = 0;
    if (!view) for (n = OCCN, s = OCCP, q = c->oc[0]; n > 0 || c->nog & 1; n -= 4, s += 320, c->nog++) { m[g++] = (vu)spu_cmpgt((vector signed int)spu_splats(n), (vector signed int)lane);
        for (k = 0; k < 80; k += 16, q++) { vf z = spu_splats(0.0f); rows(s + k, 80, (vu *)&q->x); q->mx = spu_cmpgt(q->x, z); q->my = spu_cmpgt(q->y, z); q->mz = spu_cmpgt(q->z, z); } }
    { u32 a = root & ~127u, ls = root - a + NODES; c->d = a - NODES; c->end = ((ls + 167) & ~127u) + 1024; getw(NODES, a, c->end - NODES); visit(c, (const node *)ls, m, c->nog); }
    return 1;
}
