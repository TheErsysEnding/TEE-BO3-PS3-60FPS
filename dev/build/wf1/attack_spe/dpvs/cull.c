/* cull.c - new culling for the SPE job r_dpvs_static (which static models and world surfaces does this camera see).
 * Entry = cull_cell, called instead of the function 5458 of the old program (two calls); 5458 and what it calls (4310..5697) stay unused in the image.
 * Same tree, same planes, same order of the arithmetic inside every single test, so every test has the same answer (attack_spe: only with KEEP below, the compiler had joined
 * z*Z and the sum into one instruction that rounds in another way; with -DE1=1 the second sum of the old occluder test is asked too); what is new:
 * four planes / occluders / objects are tested at once, the bounds of the objects come with transfer lists of 32 instead of one transfer each,
 * what is still open below a node is a mask instead of a copied list, and the walk through the tree has a stack of its own instead of calling itself.
 * Local store: the code stands in the room of the old functions (4310..5697) and behind the old image (8430..85ff; the copy of the world block that was loaded there goes to WORLDLS);
 * nodes and numbers of a leaf in the same buffers as before, the stack grows down to 30000 at most. No state is kept from job to job (the kernel does not load the program again for the next job of the same kind).
 * All addresses here are local store, ea = main memory. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
typedef vector float vf; typedef vector unsigned int vu; typedef vector signed int vi; typedef vector unsigned char vb; typedef vector unsigned short vh;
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
#ifndef STN
#define STN 800                                 /* room of the walk through the tree (16 bytes each) */
#endif
#define NI static __attribute__((noinline))

typedef struct { float mn[3], mx[3]; u16 nchild, nsurf, surf0, nmodel; u32 models, child; } node;      /* 40 bytes */
typedef struct { vf x, y, z, w; vu mx, my, mz; } pl4;                                                   /* four planes, mx: here the far corner is the upper end */
typedef struct {
    pl4 pl[6], oc[18][5];                       /* room for 24 planes (the old code: 16) and 72 occluders (there: 66) */
    int npg, nog;                               /* groups of planes, of occluders (even number) */
    vu at[2][NB / 4], list[2][NB / 2], buf[2][NB * 3];
} ctx;

static inline vu lu(u32 p) { return spu_or(spu_slqwbyte(AT(vu, p), p & 15), spu_rlmaskqwbyte(AT(vu, p + 16), (int)(p & 15) - 16)); }      /* 16 bytes from any address */
#define ANY(m) spu_extract(spu_orx((vu)(m)), 0)
#define BITS4(m) spu_extract(spu_gather((vu)(m)), 0)
#define LANE(i) ((vb)spu_splats(0x00010203u + 0x04040404u * (i)))
#define SPL(v, i) spu_shuffle(v, v, LANE(i))
#define FIRST(x) spu_extract(spu_cntlz(spu_promote(x, 0)), 0)
/* the constants, placed by hand: .low goes behind the code at 4310, .high behind the code at 8430 */
extern const vb S0, S1, H; extern const vu LANES;
asm(".section .high,\"a\",@progbits\n .balign 16\n .global S0\n .global S1\nS0: .long 0x00010203,0x10111213,0x04050607,0x14151617\nS1: .long 0x08090a0b,0x18191a1b,0x0c0d0e0f,0x1c1d1e1f\n"
    ".section .low,\"a\",@progbits\n .balign 16\n .global H\n .global LANES\nH: .long 0x80800001,0x80800203,0x80800405,0x80800607\nLANES: .long 0,1,2,3\n .text\n");
/* far - or near - distance like the old code: (y*Y [+] x*X) + (w*1 [+] z*Z) for the planes of the view, ((y*Y [+] x*X) + z*Z) - w for the occluders */
#define DV(q, X, Y, Z) spu_add(spu_madd((q).y, Y, spu_mul((q).x, X)), spu_add((q).w, KEEP(spu_mul((q).z, Z))))
#define DO(q, X, Y, Z) spu_sub(spu_add(spu_madd((q).y, Y, spu_mul((q).x, X)), KEEP(spu_mul((q).z, Z))), (q).w)
#define DO1(q, X, Y, Z) spu_sub(spu_add(spu_madd((q).z, Z, spu_mul((q).y, Y)), KEEP(spu_mul((q).x, X))), (q).w)      /* the old program asks for hidden by this sum too: a box is hidden when all five are < 0 in one of the two orders */
static inline __attribute__((always_inline)) vf KEEP(vf x) { __asm__("" : "+r"(x)); return x; }      /* the product must be rounded by itself like in the old program (fm, fa), not joined with the sum (fma) */

NI void rows(u32 p, u32 step, vu *o)            /* four vectors with this distance: first all x, then all y .. */
{
    vu a = lu(p), b = lu(p + step), c = lu(p + 2 * step), d = lu(p + 3 * step), t0 = spu_shuffle(a, c, S0), t1 = spu_shuffle(b, d, S0), t2 = spu_shuffle(a, c, S1), t3 = spu_shuffle(b, d, S1);
    o[0] = spu_shuffle(t0, t1, S0); o[1] = spu_shuffle(t0, t1, S1); o[2] = spu_shuffle(t2, t3, S0); o[3] = spu_shuffle(t2, t3, S1);
}

/* start the transfer list for n objects; a place of 32 or 48 bytes for each (never more than the record of the object itself) */
NI void fetch(ctx *c, int k, u32 p, int n, u32 base, u32 stride)
{
    vu *a = c->at[k], *l = c->list[k]; u32 s = stride == 52 ? 48 : ((base & 15) + 39) & ~15u; vu ls = spu_add(spu_splats((u32)c->buf[k]), ((vu){0, s, 2 * s, 3 * s})), sz = spu_splats(s), b = spu_splats(base), m = spu_splats(15u); int i;
    if (n > NB) n = NB;
    for (i = n; i > 0; i -= 4, p += 8, ls = spu_add(ls, spu_splats(4 * s)), l += 2) {
        vu x = lu(p), e = spu_add(b, spu_mulo((vh)spu_shuffle(x, x, H), (vh)spu_splats(stride))), f = spu_andc(e, m);
        l[0] = spu_shuffle(sz, f, S0); l[1] = spu_shuffle(sz, f, S1); *a++ = spu_add(ls, spu_and(e, m)); }
    spu_dsync(); spu_writech(16, (u32)c->buf[k]); spu_writech(17, 0); spu_writech(18, (u32)c->list[k]); spu_writech(19, n * 8); spu_writech(20, TAG + k); spu_writech(21, 0x44);
}

/* the objects of a leaf: bounds against the planes that are still open (m[0..npg)) and the occluders that can still hide something (m[npg..)); test = 0: all are seen */
NI void leaf(ctx *c, u32 p, int n, u32 base, u32 stride, u32 *bits, const vu *m, int test)
{
    pl4 q[24]; int np = 0, no = 0, i, j, k, g, now = 0; u32 x;
    struct { vf x, y, z, w; } o[72][5];
    if (test) {
        for (g = 0; g < c->npg; g++) for (x = BITS4(m[g]) << 28; x; np++) { const pl4 *s = c->pl + g; vb e; i = FIRST(x); x &= ~(0x80000000u >> i); e = LANE(i);
            { vf a = spu_shuffle(s->x, s->x, e), b = spu_shuffle(s->y, s->y, e), d = spu_shuffle(s->z, s->z, e), f = spu_shuffle(s->w, s->w, e); vu r = spu_shuffle(s->mx, s->mx, e), t = spu_shuffle(s->my, s->my, e), u = spu_shuffle(s->mz, s->mz, e);
              q[np].x = a; q[np].y = b; q[np].z = d; q[np].w = f; q[np].mx = r; q[np].my = t; q[np].mz = u; } }
        for (g = 0; g < c->nog; g++) for (x = BITS4(m[c->npg + g]) << 28; x; no++) { const pl4 *s = c->oc[g]; vb e; i = FIRST(x); x &= ~(0x80000000u >> i); e = LANE(i);
            for (k = 0; k < 5; k++, s++) { vf a = spu_shuffle(s->x, s->x, e), b = spu_shuffle(s->y, s->y, e), d = spu_shuffle(s->z, s->z, e), f = spu_shuffle(s->w, s->w, e); o[no][k].x = a; o[no][k].y = b; o[no][k].z = d; o[no][k].w = f; } }
        fetch(c, 0, p, n, base, stride); }
    for (; n > 0; n -= NB, p += 2 * NB, now ^= 1) {
        vf A[NB / 4][6], one = spu_splats(1.0f), zero = spu_splats(0.0f); vu v[NB / 4]; int nv = n < NB ? (n + 3) >> 2 : NB / 4; const vu *at = c->at[now]; u32 left = ~0u;
        if (test) {
            if (n > NB) fetch(c, now ^ 1, p + 2 * NB, n - NB, base, stride);
            spu_writech(22, 1 << (TAG + now)); spu_writech(23, 2); spu_readch(24);
            for (i = 0; i < nv; i++) {
                vu a = at[i], r0, r1, r2, r3, t0, t1, t2, t3, u0, u1, u2, u3; u32 a0 = spu_extract(a, 0), a1 = spu_extract(a, 1), a2 = spu_extract(a, 2), a3 = spu_extract(a, 3); vu *o6 = (vu *)A[i];
                r0 = lu(a0); r1 = lu(a1); r2 = lu(a2); r3 = lu(a3); u0 = lu(a0 + 8); u1 = lu(a1 + 8); u2 = lu(a2 + 8); u3 = lu(a3 + 8);
                t0 = spu_shuffle(r0, r2, S0); t1 = spu_shuffle(r1, r3, S0); t2 = spu_shuffle(r0, r2, S1); t3 = spu_shuffle(r1, r3, S1); u0 = spu_shuffle(u0, u2, S1); u1 = spu_shuffle(u1, u3, S1);
                r0 = spu_shuffle(t0, t1, S0); r1 = spu_shuffle(t0, t1, S1); r2 = spu_shuffle(t2, t3, S0); r3 = spu_shuffle(t2, t3, S1); u2 = spu_shuffle(u0, u1, S0); u3 = spu_shuffle(u0, u1, S1);
                o6[0] = r0; o6[1] = r1; o6[2] = r2; o6[3] = r3; o6[4] = u2; o6[5] = u3; v[i] = spu_splats(~0u); }
#define FAR(i, X, Y, Z, Mx, My, Mz) vf X = spu_sel(A[i][0], A[i][3], Mx), Y = spu_sel(A[i][1], A[i][4], My), Z = spu_sel(A[i][2], A[i][5], Mz)
            for (j = 0; j < np; j++) { const pl4 Q = q[j];
                for (i = 0; i < nv; i += 2) { FAR(i, X, Y, Z, Q.mx, Q.my, Q.mz); FAR(i + 1, X1, Y1, Z1, Q.mx, Q.my, Q.mz); vf d = DV(Q, X, Y, Z), d1 = DV(Q, X1, Y1, Z1); v[i] = spu_and(v[i], spu_cmpgt(d, zero)); v[i + 1] = spu_and(v[i + 1], spu_cmpgt(d1, zero)); } }
            for (j = 0; j < no; j++) for (i = 0; i < nv; i += 2) if (ANY(spu_or(v[i], v[i + 1]))) {
                vu h0 = v[i], h1 = v[i + 1];
#if E1
                vu g0 = h0, g1 = h1;
#endif
                for (k = 0; k < 5; k++) { vf x = o[j][k].x, y = o[j][k].y, z = o[j][k].z; vu mx = spu_cmpgt(x, zero), my = spu_cmpgt(y, zero), mz = spu_cmpgt(z, zero); FAR(i, X, Y, Z, mx, my, mz); FAR(i + 1, X1, Y1, Z1, mx, my, mz);
                    vf d = DO(o[j][k], X, Y, Z), d1 = DO(o[j][k], X1, Y1, Z1); h0 = spu_and(h0, spu_cmpgt(zero, d)); h1 = spu_and(h1, spu_cmpgt(zero, d1));
#if E1
                    d = DO1(o[j][k], X, Y, Z); d1 = DO1(o[j][k], X1, Y1, Z1); g0 = spu_and(g0, spu_cmpgt(zero, d)); g1 = spu_and(g1, spu_cmpgt(zero, d1)); }
                h0 = spu_or(h0, g0); h1 = spu_or(h1, g1);
#else
                    }
#endif
                v[i] = spu_andc(v[i], h0); v[i + 1] = spu_andc(v[i + 1], h1); }
            for (i = 0, left = 0; i < nv; i++) left |= BITS4(v[i]) << (28 - 4 * i); }
        if (n < NB) left &= ~0u << (NB - n);
        while (left) { u32 b = FIRST(left), y; left &= ~(0x80000000u >> b); y = ((const u16 *)p)[b]; bits[y >> 5] |= 0x80000000u >> (y & 31); }
    }
}

int cull_cell(const u32 *cell, const u32 *set, int view)       /* set: planes (16 bytes numbers, 3 bytes which end is far), how many; view 0 has the occluders */
{
    ctx C, *c = &C; u32 root = cell[7], s = set[0], d, end; int n = set[1], g, k, np, no, sz; vu st[STN], *up = st; const vu lane = LANES, ff = spu_splats(255u), inv = spu_splats(~0u); pl4 *q = c->pl; const node *e;
    const vf one = spu_splats(1.0f), zero = spu_splats(0.0f);
    if (!root) return 0;
    for (g = 1; n > 0; n -= 4, s += 80, q++) { vu w[4]; st[g++] = (vu)spu_cmpgt((vi)spu_splats(n), (vi)lane); rows(s, 20, (vu *)&q->x); rows(s + 16, 20, w);
        q->mx = spu_cmpgt(spu_rlmask(w[0], -24), 0); q->my = spu_xor(spu_cmpeq(spu_and(spu_rlmask(w[0], -16), ff), 4), inv); q->mz = spu_xor(spu_cmpeq(spu_and(spu_rlmask(w[0], -8), ff), 8), inv); }
    np = g - 1; no = 0;
    if (!view) for (n = OCCN, s = OCCP, q = c->oc[0]; n > 0 || no & 1; n -= 4, s += 320, no++) { st[g++] = (vu)spu_cmpgt((vi)spu_splats(n), (vi)lane);
        for (k = 0; k < 80; k += 16, q++) { rows(s + k, 80, (vu *)&q->x); q->mx = spu_cmpgt(q->x, zero); q->my = spu_cmpgt(q->y, zero); q->mz = spu_cmpgt(q->z, zero); } }
    c->npg = np; c->nog = no; sz = g;
    { u32 a = root & ~127u, ls = root - a + NODES; d = a - NODES; end = ((ls + 167) & ~127u) + 1024; getw(NODES, a, end - NODES); e = (const node *)ls; }
    st[0] = (vu){1, 0, d, end};                 /* a level of the walk: nodes still to do, the present one, the node buffer that belongs to them; then the masks */
    for (;;) {
        vu *m = up + sz; vf a = (vf)lu((u32)e->mn), b = (vf)lu((u32)e->mn + 8), ax, ay, az, bx, by, bz; vu out = spu_splats(0u), left = out, some = out;
        ax = SPL(a, 0); ay = SPL(a, 1); az = SPL(a, 2); bx = SPL(b, 1); by = SPL(b, 2); bz = SPL(b, 3);
#define FARP(q, X, Y, Z) vf X = spu_sel(ax, bx, (q).mx), Y = spu_sel(ay, by, (q).my), Z = spu_sel(az, bz, (q).mz)
#define NEARP(q, X, Y, Z) vf X = spu_sel(bx, ax, (q).mx), Y = spu_sel(by, ay, (q).my), Z = spu_sel(bz, az, (q).mz)
        for (g = 0, q = c->pl; g < np; g++, q++) {      /* planes of the view: the far corner must be in front of all; near corner in front too = nothing below needs this plane */
            vu u = up[1 + g], r; FARP(*q, X, Y, Z); NEARP(*q, x, y, z); vf df = DV(*q, X, Y, Z), dn = DV(*q, x, y, z);
            out = spu_or(out, spu_andc(u, spu_cmpgt(df, zero))); r = spu_and(u, spu_cmpgt(zero, dn)); m[1 + g] = r; left = spu_or(left, r); }
        if (!ANY(out)) {
            int nch = e->nchild, open;
            for (g = np + 1, q = c->oc[0]; g <= np + no; g += 2, q += 5) {      /* completely inside an occluder = hidden; completely outside = it hides nothing below */
                vu k0 = up[g], k1 = up[g + 1], i0 = k0, i1 = k1;
#if E1
                vu j0 = k0, j1 = k1, l0 = k0, l1 = k1;
#endif
                if (ANY(spu_or(k0, k1))) {
                    for (k = 0; k < 5; k++, q++) {
                        FARP(q[0], X, Y, Z); NEARP(q[0], x, y, z); FARP(q[5], X1, Y1, Z1); NEARP(q[5], x1, y1, z1);
                        vf f0 = DO(q[0], X, Y, Z), n0 = DO(q[0], x, y, z), f1 = DO(q[5], X1, Y1, Z1), n1 = DO(q[5], x1, y1, z1);
                        i0 = spu_and(i0, spu_cmpgt(zero, f0)); k0 = spu_and(k0, spu_cmpgt(zero, n0)); i1 = spu_and(i1, spu_cmpgt(zero, f1)); k1 = spu_and(k1, spu_cmpgt(zero, n1));
#if E1
                        f0 = DO1(q[0], X, Y, Z); n0 = DO1(q[0], x, y, z); f1 = DO1(q[5], X1, Y1, Z1); n1 = DO1(q[5], x1, y1, z1);
                        j0 = spu_and(j0, spu_cmpgt(zero, f0)); l0 = spu_and(l0, spu_cmpgt(zero, n0)); j1 = spu_and(j1, spu_cmpgt(zero, f1)); l1 = spu_and(l1, spu_cmpgt(zero, n1)); }
                    i0 = spu_or(i0, j0); i1 = spu_or(i1, j1); k0 = spu_or(k0, l0); k1 = spu_or(k1, l1);
#else
                        }
#endif
                    if (ANY(spu_or(i0, i1))) goto next; }
                else q += 5;
                m[g] = k0; m[g + 1] = k1; some = spu_or(some, spu_or(k0, k1)); }
            open = ANY(spu_or(some, left));
            if (open && nch && m + 2 * sz <= st + STN) {          /* go down (when there is room for the masks of the next level too, otherwise the objects of this whole branch are tested one by one here: a node has the numbers of everything below it): the nodes below lie behind each other, more of them are fetched behind what is loaded */
                u32 ch = (u32)e + e->child, f = (ch + 40 * nch + 127) & ~127u, d1 = d, e1 = end; int t;
                if (f > end) { t = (ch & ~127u) - end; if (t > 0) { d1 += t; f -= t; ch -= t; } getw(end, end + d1, f + 1024 - end); e1 = f + 1024; }
                up[0] = spu_insert((u32)e, up[0], 1); up = m; m[0] = (vu){nch, ch, d1, e1}; d = d1; end = e1; e = (const node *)ch; continue; }
            { u32 w = WORLD, cnt = e->nmodel, ea = e->models, base = AT(u32, w + 84), stride = 52; u32 *bits = (u32 *)0x8600;
              for (k = 0; k < 2; k++) { if (cnt) leaf(c, getu(ea, 2 * cnt, INDEX, INDEXN), cnt, base, stride, bits, m + 1, open);
                  cnt = e->nsurf; ea = AT(u32, w + 80) + 2 * e->surf0; base = AT(u32, w + 88) + 68; stride = 96; bits = (u32 *)0x8e00; } }
        }
next:   for (;;) { u32 r = spu_extract(up[0], 0) - 1; if (r) { up[0] = spu_insert(r, up[0], 0); e++; break; } if (up == st) return 1; up -= sz; e = (const node *)spu_extract(up[0], 1); d = spu_extract(up[0], 2); end = spu_extract(up[0], 3); }
    }
}
