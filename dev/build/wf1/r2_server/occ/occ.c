/* The big flat shapes of the world that hide things ("occluders": 4 corners each) for this picture: the loop of 3ee3a8 (3ee718..3eefbc) as one function without calls.
 * Same single precision operations in the same order as the original with its small helpers (9715c0 copy, 971750 minus, 9713fc cross product, 96e9f0 length 1, 97322c and 9857f4 products,
 * 96eaac, 96ea58), so every stored number is the same. What is left out: side planes that the original calculates and then overwrites with the plane before (sides that lie
 * outside of the picture), and clipping of sides whose both corners lie inside of a plane.
 * Only the main thread comes here, once per picture. No memory of its own, no constants outside the code. */
typedef unsigned int u32; typedef unsigned char u8;
typedef struct { float x, y, z, d; } plane;                                /* 16 bytes */
typedef struct { float x, y, z, d; u8 side[4]; } vplane;                   /* 20 bytes, planes of the view */
typedef struct { u32 a0; vplane p[14]; int n; } view;                      /* +4 planes, +284 number */
typedef struct { u32 flags, a4[4]; float c[4][3]; } occl;                  /* 68 bytes */
typedef struct { u8 a0[20]; float nx, ny, nz, nd; u32 a36; u8 use; } glob; /* 1967940: +20 near plane, +40 it is used */
typedef struct { u32 a0[249]; u32 n; const occl *o; } world;               /* +996, +1000 */
#define MAXO 64
/* the numbers of the original: 0.0 and 0.25 in front of 3ee3a8, 1.0 in front of 96e9f0 */
static inline const float *num0(void) { const float *p; __asm__("lis %0,a3ee398@ha\n\taddi %0,%0,a3ee398@l" : "=b"(p)); return p; }
static inline const float *num1(void) { const float *p; __asm__("lis %0,a96e9e8@ha\n\taddi %0,%0,a96e9e8@l" : "=b"(p)); return p; }
static inline float madd(float a, float b, float c) { float r; __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c)); return r; }
static inline float msub(float a, float b, float c) { float r; __asm__("fmsubs %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c)); return r; }
static inline float sqrts(float a) { float r; __asm__("fsqrts %0,%1" : "=f"(r) : "f"(a)); return r; }
static inline float sel(float a, float b, float c) { float r; __asm__("fsel %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c)); return r; }
#define DOT(ax, ay, az, bx, by, bz) ({ float t_ = (ay) * (by); t_ = madd(ax, bx, t_); madd(az, bz, t_); })
#define OUT(v) (!((v) >= zero))                                            /* like the original: a number that is none counts as outside */
/* one side of the shape against the planes of the view from plane k on, cut at every plane that it crosses: 1 = something is left. The way of the original, number for number */
static __attribute__((noinline)) u32 cut(const view *v, int k, int near, const float *a, const float *b)
{
    float ax = a[0], ay = a[1], az = a[2], bx = b[0], by = b[1], bz = b[2], zero = num0()[0];
    for (; k < v->n; k++) {
        const vplane *p = &v->p[k]; float da, db, t, s; u32 oa, ob;
        if (k == near) continue;
        da = DOT(p->x, p->y, p->z, ax, ay, az) + p->d; db = DOT(p->x, p->y, p->z, bx, by, bz) + p->d; oa = OUT(da); ob = OUT(db);
        if (oa & ob) return 0;
        if (oa == ob) continue;
        if (oa) { t = db / (db - da); s = ax - bx; ax = madd(t, s, bx); s = ay - by; ay = madd(t, s, by); s = az - bz; az = madd(t, s, bz); }
        else { t = da / (da - db); s = bx - ax; bx = madd(t, s, ax); s = by - ay; by = madd(t, s, ay); s = bz - az; bz = madd(t, s, az); }
    }
    return 1;
}
void occ_all(const glob *g, const float *org, const view *v, const float *pt, int near, plane *out, world *const *wp, u32 *num)
{
    const world *w = *wp; const occl *o = w->o; u32 left = w->n, cnt = *num; float dist[MAXO]; plane *q = out; const float zero = num0()[0], quart = num0()[3], one = num1()[0];
    if (!left) return;
    do {
        const float (*c)[3] = (const float (*)[3])o->c; const occl *me = o; u32 vis, go, i; int k; float ex, ey, ez, fx, fy, fz, nx, ny, nz, nd, l, r, neg; plane *q0 = q;
        o++; if (!(me->flags & 1)) continue;
        if (g->use) {
            u32 s = 0;
            for (i = 0; i < 4; i++) s += OUT(DOT(g->nx, g->ny, g->nz, c[i][0], c[i][1], c[i][2]) + g->nd);
            if (s == 4) continue;
        }
        /* which sides can be seen */
        vis = 0; go = 15;
        for (k = 0; k < v->n; k++) {
            const vplane *p = &v->p[k]; u32 m, n, x;
            if (k == near) continue;
            { float d0 = DOT(p->x, p->y, p->z, c[0][0], c[0][1], c[0][2]) + p->d, d1 = DOT(p->x, p->y, p->z, c[1][0], c[1][1], c[1][2]) + p->d, d2 = DOT(p->x, p->y, p->z, c[2][0], c[2][1], c[2][2]) + p->d, d3 = DOT(p->x, p->y, p->z, c[3][0], c[3][1], c[3][2]) + p->d;
              m = OUT(d0) | OUT(d1) << 1 | OUT(d2) << 2 | OUT(d3) << 3; }
            if (!m) continue;
            n = m >> 1 | (m & 1) << 3; go &= ~(m & n); x = go & (m ^ n); if (!x) { if (!go) break; continue; }
            go &= ~x; i = 0;
            do { if (x & 1) vis |= cut(v, k, near, c[i], c[(i + 1) & 3]) << i; i++; } while (x >>= 1);
            if (!go) break;
        }
        vis |= go;
        /* plane of the shape, turned so that the eye is in front of it */
        ex = c[1][0] - c[0][0]; ey = c[1][1] - c[0][1]; ez = c[1][2] - c[0][2]; fx = c[3][0] - c[0][0]; fy = c[3][1] - c[0][1]; fz = c[3][2] - c[0][2];
#define CROSS() do { r = ez * fy; nx = msub(ey, fz, r); r = ex * fz; ny = msub(ez, fx, r); r = ey * fx; nz = msub(ex, fy, r); } while (0)
#define UNIT() do { l = sqrts(DOT(nx, ny, nz, nx, ny, nz)); r = one / sel(-l, one, l); nx = nx * r; ny = ny * r; nz = nz * r; } while (0)
        CROSS(); UNIT(); nd = DOT(nx, ny, nz, c[0][0], c[0][1], c[0][2]);
        l = DOT(nx, ny, nz, org[0], org[1], org[2]) - nd; neg = l; i = OUT(l);
        if (i) { nx = -nx; ny = -ny; nz = -nz; nd = -nd; }
        q[0].x = nx; q[0].y = ny; q[0].z = nz; q[0].d = nd;
        {
            float px = nx, py = ny, pz = nz, pd = nd; u32 j, in = 1; const float *a = c[0];
            for (j = 0; j < 4; j++, a += 3) {
                if (vis >> j & 1 || (!vis && in)) {
                    const float *b = j == 3 ? c[0] : a + 3;
                    ex = b[0] - a[0]; ey = b[1] - a[1]; ez = b[2] - a[2]; fx = org[0] - a[0]; fy = org[1] - a[1]; fz = org[2] - a[2];
                    CROSS(); UNIT(); nd = DOT(nx, ny, nz, a[0], a[1], a[2]);
                    if (i) { nx = -nx; ny = -ny; nz = -nz; nd = -nd; }
                    if (vis) { px = nx; py = ny; pz = nz; pd = nd; }
                    else if (!(DOT(nx, ny, nz, pt[0], pt[1], pt[2]) <= nd)) in = 0;
                }
                q[1 + j].x = px; q[1 + j].y = py; q[1 + j].z = pz; q[1 + j].d = pd;
            }
            if (!vis && !in) continue;                                     /* nothing of its edge is in the picture and it does not cover the picture either */
        }
        { float x = c[0][0] * quart, y = c[0][1] * quart, z = c[0][2] * quart; x = madd(quart, x, c[1][0]); y = madd(quart, y, c[1][1]); z = madd(quart, z, c[1][2]); x = madd(quart, x, c[2][0]); y = madd(quart, y, c[2][1]); z = madd(quart, z, c[2][2]);
          x = madd(quart, x, c[3][0]); y = madd(quart, y, c[3][1]); z = madd(quart, z, c[3][2]); x = org[0] - x; y = org[1] - y; z = org[2] - z; l = DOT(x, y, z, x, y, z); }
        if (cnt < MAXO) { dist[cnt++] = l; q = q0 + 5; }
        else {                                                             /* full: takes the place of the farthest one */
            u32 f = 0, j;
            for (j = 1; j < MAXO; j++) if (!(dist[j] <= dist[f])) f = j;
            if (!(dist[f] <= l)) { u32 *s = (u32 *)q0, *d = (u32 *)(out + 5 * f); dist[f] = l; for (j = 0; j < 20; j++) d[j] = s[j]; }
        }
    } while (--left);
    *num = cnt;
}
