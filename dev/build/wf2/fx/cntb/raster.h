/* rsxsim: from the finished vertices to the picture memory: clipping, triangles, pixels in blocks of 2x2, depth, stencil, alpha test, blending, and the counters */
#ifndef RASTER_H
#define RASTER_H
#include "common.h"
#include "vprog.h"
#include "fprog.h"
typedef struct { i64 A[3], B[3], C[3]; int x0, y0, x1, y1; double X0, Y0, zx, zy, dX1, dY1, dX2, dY2, idet; float z0, zlo, zhi, zadd; const __m128 *o[3]; float rw[3], cw[3]; int front; } Tri;
typedef struct {
    int dbe; float dlo, dhi; int cen, cfmt, cps, cpitch, zpitch, zen, zwr, zf, zfloat, sen, sf, sref, smask, swm, so1, so2, so3, aen, af, aref, ben, eq, eqa, x0, y0, x1, y1, wx, wy, pof, cull, ff, sfc, dfc, sfa, dfa, zfmt, scene, zbound; u32 cmask, cwm, bcol; u8 *col, *zb; float zmin, zmax, pfac, puni; u32 coff, zoff; int cloc, zloc, srgb; u32 *own;
} RS;
static float *srgb_out; int o_pack = 1;   /* linear half -> sRGB value */
static unsigned fxcnt[64][4096][4];
#define SBM 6000000
typedef struct { unsigned d, v, z; float two, own, s; unsigned zf, xy; } Sb; static Sb *sbp; static int sbn;
static void srgb_init(void) { int i; srgb_out = malloc(65536 * 4); for (i = 0; i < 65536; i++) { float f = h2f(i); if (!(f > 0)) f = 0; if (f > 1) f = 1; f = f <= .0031308f ? f * 12.92f : 1.055f * powf(f, 1 / 2.4f) - .055f; srgb_out[i] = o_pack ? floorf(f * 255.f + .5f) / 255.f : f; } }
#define HZW 256
#define HZH 256
typedef struct { u32 key; u32 mn[HZH * HZW]; u8 st[HZH * HZW], ok[HZH * HZW]; } Hz;   /* smallest depth of every 8x8 block; st = 1: the stencil test fails everywhere */
typedef struct { u64 rast, qrast, qhz, qz, zpass, kill, written, same; int x0, y0, x1, y1; } Cnt;
typedef struct { double f[16][4], x[16][4], y[16][4], w, wx, wy; double cw, cwx, cwy; } Pl;
typedef struct { Px px; Blk blk[NBLK]; int nq; int qx[16], qy[16]; u8 cov[16]; u32 zc[64]; float z[64]; Cnt c; } Th;
typedef struct { Ctx *c; RS s; const Tri *t; int nt; const FP *fp; u32 ct; const Tex *tex; Hz *hz; int direct, skipok; u32 tc2d; u8 *od[3]; int hzkey; int shadewin; } Job;
static Th *ths[MAXT]; static Hz *hzs[2]; static u8 *odmap[2][NSTEP][3];
#define SCW 960
#define SCH 720
INL u32 zcode(const RS *s, float z) { if (s->zfloat) { if (!(z > 0)) return 0; u32 u = asu(z); if (o_zround) u += 64; return u >> 7 > 0xffffff ? 0xffffff : u >> 7; } if (!(z > 0)) return 0; if (z >= 1) return 0xffffff; return (u32)(z * 16777215.0 + .5); }
INL int cmpf(int f, u32 a, u32 b) { switch (f & 7) { case 0: return 0; case 1: return a < b; case 2: return a == b; case 3: return a <= b; case 4: return a > b; case 5: return a != b; case 6: return a >= b; default: return 1; } }
INL u8 stop(int op, u8 s, int ref) { switch (op) { case 0: return 0; case 0x1e01: return ref; case 0x1e02: return s == 255 ? 255 : s + 1; case 0x1e03: return s ? s - 1 : 0; case 0x150a: return ~s; case 0x8507: return s + 1; case 0x8508: return s - 1; default: return s; } }
INL float bfac(int f, int k, const float *s, const float *d, const float *bc) { switch (f) { case 0: return 0; case 1: return 1; case 0x300: return s[k]; case 0x301: return 1 - s[k]; case 0x302: return s[3]; case 0x303: return 1 - s[3]; case 0x304: return d[3]; case 0x305: return 1 - d[3]; case 0x306: return d[k]; case 0x307: return 1 - d[k]; case 0x308: { float m = 1 - d[3]; return k == 3 ? 1 : s[3] < m ? s[3] : m; } case 0x8001: return bc[k]; case 0x8002: return 1 - bc[k]; case 0x8003: return bc[3]; case 0x8004: return 1 - bc[3]; default: return 1; } }
INL float beq(int e, float a, float b) { switch (e) { case 0x8007: return a < b ? a : b; case 0x8008: return a > b ? a : b; case 0x800a: return a - b; case 0x800b: return b - a; default: return a + b; } }
INL float sat1(float x) { return x > 0 ? x < 1 ? x : 1 : 0; }
static u32 *idb[2]; static u32 idn;   /* number of the draw that wrote the pixel last: [0] without, [1] with blending */
INL int dbok(const RS *s, u32 od) { float f = s->zfloat ? asf(od << 7) : od / 16777215.f; return f >= s->dlo && f <= s->dhi; }
/* depth and stencil test at one pixel with writing; returns 1 when the pixel is visible */
INL int ztest(const RS *s, Hz *h, int x, int y, u32 zc) {
    if (!s->zbound) return 1; u8 *p = s->zb + (size_t)y * s->zpitch + 4 * x; u32 v = be32(p), st = v & 255, od = v >> 8, nv = v;
    if (s->dbe && !dbok(s, od)) return 0;
    if (s->sen && !cmpf(s->sf, s->sref & s->smask, st & s->smask)) { u8 n = stop(s->so1, st, s->sref); nv = (v & ~255u) | (st & ~s->swm) | (n & s->swm); if (nv != v) { wbe32(p, nv); h->ok[(y >> 3) * HZW + (x >> 3)] = 0; } return 0; }
    if (s->zen && !cmpf(s->zf, zc, od)) { if (s->sen) { u8 n = stop(s->so2, st, s->sref); nv = (v & ~255u) | (st & ~s->swm) | (n & s->swm); if (nv != v) { wbe32(p, nv); h->ok[(y >> 3) * HZW + (x >> 3)] = 0; } } return 0; }
    if (s->sen) { u8 n = stop(s->so3, st, s->sref); nv = (nv & ~255u) | (st & ~s->swm) | (n & s->swm); }
    if (s->zen && s->zwr) { nv = (nv & 255) | zc << 8; if (s->own) s->own[((size_t)y * s->zpitch >> 2) + x] = idn + 1; }
    if (nv != v) { wbe32(p, nv); h->ok[(y >> 3) * HZW + (x >> 3)] = 0; } return 1;
}
INL int zpeek(const RS *s, int x, int y, u32 zc) { if (!s->zbound) return 1; u32 v = be32(s->zb + (size_t)y * s->zpitch + 4 * x); if (s->dbe && !dbok(s, v >> 8)) return 0; if (s->sen && !cmpf(s->sf, s->sref & s->smask, v & s->smask)) return 0; return !s->zen || cmpf(s->zf, zc, v >> 8); }
/* writes the colour; returns 1 when the memory changed */
static int cwrite(const RS *s, int x, int y, const float *q) {
    u8 *p = s->col + (size_t)y * s->cpitch + (size_t)x * s->cps; int k;
    if (s->cps == 4 && s->cfmt != 13) { u32 v = be32(p), n; float c[4], d[4]; for (k = 0; k < 4; k++) c[k] = sat1(q[k]); if (s->srgb) for (k = 0; k < 3; k++) c[k] = srgb_out[f2h(c[k])];
        if (s->ben) { float bc[4] = { (s->bcol >> 16 & 255) / 255.f, (s->bcol >> 8 & 255) / 255.f, (s->bcol & 255) / 255.f, (s->bcol >> 24) / 255.f }, o[4]; d[0] = (v >> 16 & 255) / 255.f; d[1] = (v >> 8 & 255) / 255.f; d[2] = (v & 255) / 255.f; d[3] = (v >> 24) / 255.f; for (k = 0; k < 3; k++) o[k] = beq(s->eq, c[k] * bfac(s->sfc, k, c, d, bc), d[k] * bfac(s->dfc, k, c, d, bc)); o[3] = beq(s->eqa, c[3] * bfac(s->sfa, 3, c, d, bc), d[3] * bfac(s->dfa, 3, c, d, bc)); for (k = 0; k < 4; k++) c[k] = sat1(o[k]); }
        n = (u32)(c[3] * 255.f + .5f) << 24 | (u32)(c[0] * 255.f + .5f) << 16 | (u32)(c[1] * 255.f + .5f) << 8 | (u32)(c[2] * 255.f + .5f); n = (n & s->cwm) | (v & ~s->cwm); if (n != v) wbe32(p, n); return n != v; }
    if (s->cfmt == 13) { u32 n = asu(q[0]), v = be32(p); if (n != v) wbe32(p, n); return n != v; }
    if (s->cfmt == 11) { u16 h[4]; float o[4]; memcpy(o, q, 16); if (s->ben) { float d[4], bc[4] = { 0, 0, 0, 0 }; for (k = 0; k < 4; k++) d[k] = h2f(be16(p + 2 * k)); for (k = 0; k < 3; k++) o[k] = beq(s->eq, q[k] * bfac(s->sfc, k, q, d, bc), d[k] * bfac(s->dfc, k, q, d, bc)); o[3] = beq(s->eqa, q[3] * bfac(s->sfa, 3, q, d, bc), d[3] * bfac(s->dfa, 3, q, d, bc)); } for (k = 0; k < 4; k++) h[k] = __builtin_bswap16(f2h(o[k])); if (memcmp(p, h, 8)) { memcpy(p, h, 8); return 1; } return 0; }
    return 0;
}
static float o_cq = 0, o_cr = .5f; static int o_trace = 0, o_px = -1, o_py = -1; static u32 o_pt;
static void pixinfo(const Job *J, int x, int y, u32 zc, const char *what, const float *q, u32 before) { const RS *s = &J->s; if (o_pt && (s->cen ? s->coff : s->zoff) != o_pt) return; const Ctx *c = J->c; u32 z = s->zbound ? be32(s->zb + (size_t)y * s->zpitch + 4 * x) : 0, v = s->cen ? be32(s->col + (size_t)y * s->cpitch + (size_t)x * s->cps) : 0; printf("%c step %2d draw %4d z %06x depth/stencil now %08x %-10s", 'A' + c->id, c->step, c->sdraw - 1, zc, z, what); if (q) printf(" out %.4f %.4f %.4f %.4f colour %08x -> %08x", q[0], q[1], q[2], q[3], before, v); printf("\n"); }
static void flush(Job *J, Th *t) {
    int nq = t->nq, j, k, c; if (!nq) return; t->nq = 0; const RS *s = &J->s; if (o_trace && o_px >= 0) { tr_lane = -1; for (j = 0; j < nq; j++) for (k = 0; k < 4; k++) if (t->cov[j] >> k & 1 && t->qx[j] + (k & 1) == o_px && t->qy[j] + (k >> 1) == o_py) tr_lane = 4 * j + k; if (tr_lane >= 0) { int a_, v_ = tr_lane >> 4; printf("%c step %d draw %d: inputs\n", 'A' + J->c->id, J->c->step, J->c->sdraw - 1); for (a_ = 0; a_ < 15; a_++) if (J->fp->inmask >> a_ & 1) { float q_[4][16]; for (c = 0; c < 4; c++) _mm512_storeu_ps(q_[c], t->px.in[a_][c][v_]); printf("   in %2d: %g %g %g %g\n", a_, q_[0][tr_lane & 15], q_[1][tr_lane & 15], q_[2][tr_lane & 15], q_[3][tr_lane & 15]); } } } fp_run(&t->px, J->fp, nq); tr_lane = -1; if (J->c->id == 0) { int q_; for (q_ = 0; q_ < nq; q_++) { float fx_ = J->fp->inmask >> 12 & 1 ? ((float *)&t->px.in[12][0][0])[4 * q_] : -1, sx_ = J->fp->inmask >> 12 & 1 ? ((float *)&t->px.in[12][3][0])[4 * q_] : -1; __sync_fetch_and_add(&fxcnt[J->c->step & 63][(J->c->sdraw - 1) & 4095][(fx_ == 0) | (sx_ == 0) << 1], 1); } } if (J->c->id == 0 && J->c->step == 36 && (J->fp->inmask >> 12 & 1)) { int q_, k_; for (q_ = 0; q_ < nq; q_++) for (k_ = 0; k_ < 4; k_++) if (t->cov[q_] >> k_ & 1) { int x_ = t->qx[q_] + (k_ & 1), y_ = t->qy[q_] + (k_ >> 1); if (!zpeek(&J->s, x_, y_, t->zc[4 * q_ + k_])) continue; u32 v_ = J->s.zbound ? be32(J->s.zb + (size_t)y_ * J->s.zpitch + 4 * x_) >> 8 : 0; int n_ = __sync_fetch_and_add(&sbn, 1); if (n_ < SBM) { sbp[n_].d = J->c->sdraw - 1; sbp[n_].v = v_; sbp[n_].z = t->zc[4 * q_ + k_]; sbp[n_].two = ((float *)&t->px.in[12][0][0])[4 * q_ + k_]; sbp[n_].own = ((float *)&t->px.in[12][2][0])[4 * q_ + k_]; sbp[n_].s = ((float *)&t->px.in[12][3][0])[4 * q_ + k_]; sbp[n_].zf = J->s.zfloat; sbp[n_].xy = x_ | y_ << 16; } } } int full = J->ct & 0x40, zex = (J->ct & 0xe) != 0; float q[4][64] ALN(64), ze[64] ALN(64); int nv = (4 * nq + 15) / 16;
    for (c = 0; c < 4; c++) { __m512 o[4]; int v; rd_reg(&t->px, !full, 0, c, nv, o); for (v = 0; v < nv; v++) _mm512_store_ps(q[c] + 16 * v, o[v]); } if (zex) { __m512 o[4]; int v; rd_reg(&t->px, 0, 1, 2, nv, o); for (v = 0; v < nv; v++) _mm512_store_ps(ze + 16 * v, o[v]); }
    for (j = 0; j < nq; j++) for (k = 0; k < 4; k++) if (t->cov[j] >> k & 1) {
        int l = 4 * j + k, x = t->qx[j] + (k & 1), y = t->qy[j] + (k >> 1); float o[4] = { q[0][l], q[1][l], q[2][l], q[3][l] }; u32 zc = zex ? zcode(s, ze[l]) : t->zc[l]; int dead = t->px.kill >> l & 1;
        if (!dead && s->aen) dead = !cmpf(s->af, (u32)(sat1(o[3]) * 255.f + .5f), s->aref);
        int pi = x == o_px && y == o_py; u32 was = pi && s->cen ? be32(s->col + (size_t)y * s->cpitch + (size_t)x * s->cps) : 0; if (dead) { if (pi) pixinfo(J, x, y, zc, "killed", o, was); if (zpeek(s, x, y, zc)) t->c.kill++; continue; }
        if (!ztest(s, J->hz, x, y, zc)) { if (pi) pixinfo(J, x, y, zc, "hidden", o, was); continue; } t->c.zpass++; if (J->od[2] && J->od[2][y * SCW + x] < 255) J->od[2][y * SCW + x]++;
        if (s->cen && s->cmask) { t->c.written++; if (!cwrite(s, x, y, o)) t->c.same++; if (idb[0] && s->scene) idb[s->ben][y * SCW + x] = idn + 1; } if (pi) pixinfo(J, x, y, zc, "visible", o, was); }
}
static void planes(const Job *J, const Tri *t, Pl *p) {
    int a, c; double d1x = t->dX1, d1y = t->dY1, d2x = t->dX2, d2y = t->dY2, id = t->idet, w0 = t->rw[0], w1 = t->rw[1], w2 = t->rw[2]; const FP *f = J->fp;
#define PL(F, X, Y, v0, v1, v2) { double e1 = (v1) - (v0), e2 = (v2) - (v0); F = (v0); X = (e1 * d2y - e2 * d1y) * id; Y = (e2 * d1x - e1 * d2x) * id; }
    PL(p->w, p->wx, p->wy, w0, w1, w2);
    for (a = 1; a < 14; a++) { if (!(f->inmask >> a & 1)) continue; int o = a == 1 ? 1 : a == 2 ? 2 : a == 3 ? 5 : a - 4 + 7; const float *q0 = (const float *)&t->o[0][o], *q1 = (const float *)&t->o[1][o], *q2 = (const float *)&t->o[2][o]; for (c = 0; c < 4; c++) if (f->incomp[a] >> c & 1) PL(p->f[a][c], p->x[a][c], p->y[a][c], q0[c] * w0, q1[c] * w1, q2[c] * w2); }
}
/* smallest depth and stencil state of an 8x8 block */
static void hz_fill(const RS *s, Hz *h, int bx, int by) { int x, y, b = by * HZW + bx, sf = s->sen; u32 mn = ~0u; for (y = 0; y < 8; y++) { const u8 *p = s->zb + (size_t)(by * 8 + y) * s->zpitch + 32 * bx; for (x = 0; x < 8; x++) { u32 v = be32(p + 4 * x); if (sf && cmpf(s->sf, s->sref & s->smask, v & s->smask)) sf = 0; if (v >> 8 < mn) mn = v >> 8; } } h->mn[b] = mn; h->st[b] = sf; h->ok[b] = 1; }
static void raster(Job *J, int tid, int nt) {
    Th *t = ths[tid]; const RS *s = &J->s; int i, k; Pl pl; Hz *hz = J->hz; const int hzuse = s->zbound && (s->zen && ((s->zf & 7) == 4 || (s->zf & 7) == 6) || s->sen); const FP *f = J->fp; const double S = 1 << o_sub; (void)S;
    for (i = 0; i < J->nt; i++) {
        const Tri *T = &J->t[i]; int have = 0, bx, by, by0 = T->y0 >> 3, by1 = T->y1 >> 3, bx0 = T->x0 >> 3, bx1 = T->x1 >> 3; if (T->x0 > T->x1 || T->y0 > T->y1) continue;
        for (by = by0; by <= by1; by++) { if (by % nt != tid) continue;
            for (bx = bx0; bx <= bx1; bx++) {
                int px = bx * 8, py = by * 8, qx, qy, hzs_ = -1; i64 E[3]; int out = 0; for (k = 0; k < 3; k++) { E[k] = T->A[k] * px + T->B[k] * py + T->C[k]; i64 m = E[k] + (T->A[k] > 0 ? 7 * T->A[k] : 0) + (T->B[k] > 0 ? 7 * T->B[k] : 0); if (m < 0) out = 1; } if (out) continue;
                for (qy = 0; qy < 8; qy += 2) { if (py + qy + 1 < T->y0 || py + qy > T->y1) continue;
                    for (qx = 0; qx < 8; qx += 2) { int x = px + qx, y = py + qy, cov = 15; if (x + 1 < T->x0 || x > T->x1) continue;
                        for (k = 0; k < 3; k++) { i64 e = E[k] + T->A[k] * qx + T->B[k] * qy, e1 = e + T->A[k], e2 = e + T->B[k], e3 = e1 + T->B[k]; cov &= (e >= 0) | (e1 >= 0) << 1 | (e2 >= 0) << 2 | (e3 >= 0) << 3; if (!cov) break; }
                        if (!cov) continue; if (x < T->x0) cov &= 10; if (x + 1 > T->x1) cov &= 5; if (y < T->y0) cov &= 12; if (y + 1 > T->y1) cov &= 3; if (!cov) continue;
                        int n = __builtin_popcount(cov); t->c.rast += n; t->c.qrast++; if (x < t->c.x0) t->c.x0 = x; if (y < t->c.y0) t->c.y0 = y; if (x + 1 > t->c.x1) t->c.x1 = x + 1; if (y + 1 > t->c.y1) t->c.y1 = y + 1;
                        if (J->od[0]) for (k = 0; k < 4; k++) if (cov >> k & 1) { u8 *o = &J->od[0][(y + (k >> 1)) * SCW + x + (k & 1)]; if (*o < 255) ++*o; }
                        u32 zc[4]; float zz[4]; int vis = 0; { double z = (double)T->z0 + T->zadd + T->zx * (x + .5 - T->X0) + T->zy * (y + .5 - T->Y0); for (k = 0; k < 4; k++) { float q = (float)(z + (k & 1 ? T->zx : 0) + (k >> 1 ? T->zy : 0)); if (q < s->zmin) q = s->zmin; if (q > s->zmax) q = s->zmax; zz[k] = q; zc[k] = zcode(s, q); if (cov >> k & 1 && zpeek(s, x + (k & 1), y + (k >> 1), zc[k])) vis = 1; } }
                        if (hzs_ < 0) { hzs_ = 1; if (hzuse && px + 8 <= HZW * 8 && py + 8 <= HZH * 8) { int b = by * HZW + bx; if (!hz->ok[b]) hz_fill(s, hz, bx, by); if (hz->st[b]) hzs_ = 0; else if (s->zen && ((s->zf & 7) == 4 || (s->zf & 7) == 6)) { double z = (double)T->z0 + T->zadd + T->zx * (px + (T->zx > 0 ? 7.5 : .5) - T->X0) + T->zy * (py + (T->zy > 0 ? 7.5 : .5) - T->Y0); if (z > T->zhi + T->zadd) z = T->zhi + T->zadd; u32 zm = zcode(s, (float)z); if ((s->zf & 7) == 6 ? zm < hz->mn[b] : zm <= hz->mn[b]) hzs_ = 0; } } }
                        if (hzs_ || vis) { t->c.qhz++; if (J->od[1]) for (k = 0; k < 4; k++) { u8 *o = &J->od[1][(y + (k >> 1)) * SCW + x + (k & 1)]; if (*o < 255) ++*o; } } if (vis) t->c.qz++;
                        if (J->direct) { for (k = 0; k < 4; k++) if (cov >> k & 1 && x + (k & 1) == o_px && y + (k >> 1) == o_py) pixinfo(J, o_px, o_py, zc[k], zpeek(s, o_px, o_py, zc[k]) ? "visible" : "hidden", 0, 0); for (k = 0; k < 4; k++) if (cov >> k & 1 && ztest(s, hz, x + (k & 1), y + (k >> 1), zc[k])) { t->c.zpass++; if (J->od[2] && J->od[2][(y + (k >> 1)) * SCW + x + (k & 1)] < 255) J->od[2][(y + (k >> 1)) * SCW + x + (k & 1)]++; } continue; }
                        if (!vis && J->skipok) { for (k = 0; k < 4; k++) if (cov >> k & 1 && x + (k & 1) == o_px && y + (k >> 1) == o_py) pixinfo(J, o_px, o_py, zc[k], "hidden", 0, 0); continue; }
                        if (!have) { planes(J, T, &pl); have = 1; }
                        int q = t->nq++, a, c; t->qx[q] = x; t->qy[q] = y; t->cov[q] = cov; memcpy(&t->zc[4 * q], zc, 16); double fx = x + .5 - T->X0, fy = y + .5 - T->Y0; double rw = pl.w + pl.wx * fx + pl.wy * fy; __m256d DX = _mm256_setr_pd(0, 1, 0, 1), DY = _mm256_setr_pd(0, 0, 1, 1), W = _mm256_add_pd(_mm256_set1_pd(rw), _mm256_add_pd(_mm256_mul_pd(DX, _mm256_set1_pd(pl.wx)), _mm256_mul_pd(DY, _mm256_set1_pd(pl.wy)))), IW = _mm256_div_pd(_mm256_set1_pd(1), W); __m128 wf = _mm256_cvtpd_ps(W);
#define PUT(at, co, v) _mm_store_ps((float *)&t->px.in[at][co][0] + 4 * q, v)
                        PUT(0, 0, _mm_add_ps(_mm_set1_ps(x + .5f - s->wx), _mm_setr_ps(0, 1, 0, 1))); { __m128 yy = _mm_add_ps(_mm_set1_ps(y + .5f - s->wy), _mm_setr_ps(0, 0, 1, 1)); if (J->shadewin >> 12 & 1) yy = _mm_sub_ps(_mm_set1_ps(J->shadewin & 0xfff), yy); PUT(0, 1, yy); } PUT(0, 2, _mm_loadu_ps(zz)); PUT(0, 3, wf);
                        if (f->inmask >> 14 & 1) { __m128 v = _mm_set1_ps(T->front ? 1.f : -1.f); for (c = 0; c < 4; c++) PUT(14, c, v); }
                        u32 im = f->inmask & 0x3ffe; while (im) { a = __builtin_ctz(im); im &= im - 1; int m = f->incomp[a]; int two = a >= 4 && J->tc2d >> (a - 4) & 1;
                            for (c = 0; c < 4; c++) if (m >> c & 1) { if (two && c == 2) { PUT(a, c, _mm_setzero_ps()); continue; } if (two && c == 3) { PUT(a, c, _mm256_cvtpd_ps(IW)); continue; }
                                double v = pl.f[a][c] + pl.x[a][c] * fx + pl.y[a][c] * fy; __m256d V = _mm256_mul_pd(_mm256_add_pd(_mm256_set1_pd(v), _mm256_add_pd(_mm256_mul_pd(DX, _mm256_set1_pd(pl.x[a][c])), _mm256_mul_pd(DY, _mm256_set1_pd(pl.y[a][c])))), IW); __m128 u = _mm256_cvtpd_ps(V); if (a <= 2) { u = _mm_min_ps(_mm_max_ps(u, _mm_setzero_ps()), _mm_set1_ps(1)); if (o_cq > 0) u = _mm_mul_ps(_mm_floor_ps(_mm_add_ps(_mm_mul_ps(u, _mm_set1_ps(o_cq)), _mm_set1_ps(o_cr))), _mm_set1_ps(1.f / o_cq)); } PUT(a, c, u); } }
                        if (t->nq == 16) flush(J, t);
                    } }
            } }
    }
    flush(J, t);
}
/* ---- threads ---- */
static atomic_int gen, done_; static Job *gjob; static pthread_t thr[MAXT];
static void *worker(void *a) { int id = (int)(intptr_t)a, g = 0, n; for (;;) { n = 0; while (atomic_load(&gen) == g) { if (++n < 4000) _mm_pause(); else usleep(50); } g = atomic_load(&gen); raster(gjob, id, o_threads); atomic_fetch_add(&done_, 1); } return 0; }
static void ras_init(void) { int i; srgb_init(); for (i = 0; i < MAXT; i++) { ths[i] = aligned_alloc(64, (sizeof(Th) + 63) & ~63ul); memset(ths[i], 0, sizeof(Th)); ths[i]->px.blk = ths[i]->blk; } for (i = 0; i < 2; i++) { hzs[i] = calloc(1, sizeof(Hz)); hzs[i]->key = ~0u; } for (i = 1; i < o_threads; i++) pthread_create(&thr[i], 0, worker, (void *)(intptr_t)i); }
static void run_job(Job *J, i64 area) { int i; for (i = 0; i < MAXT; i++) { memset(&ths[i]->c, 0, sizeof(Cnt)); ths[i]->c.x0 = ths[i]->c.y0 = 1 << 20; ths[i]->c.x1 = ths[i]->c.y1 = -1; ths[i]->px.tex = J->tex; ths[i]->nq = 0; }
    if (o_threads == 1 || area < 3000) { raster(J, 0, 1); return; }
    gjob = J; atomic_store(&done_, 0); atomic_fetch_add(&gen, 1); raster(J, 0, o_threads); while (atomic_load(&done_) < o_threads - 1) _mm_pause(); }
#endif
