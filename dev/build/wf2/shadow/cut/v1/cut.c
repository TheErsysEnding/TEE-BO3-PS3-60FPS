/* cut.c: shortened index lists for things that stand still, for the shadow maps (runs inside the game's job r_draw_depth, local address 27000).
 *
 * The grid of the two sun maps stands still in the world (the picture moves by whole texels only). So for a thing that stands still it never changes
 * which of its triangles face away from the sun and which ones lie between the texel centres: they never give a texel. The job makes a list without them
 * once, keeps it in memory of the chip's command pools and lets the chip read the short list from then on.
 * A list is found again by a sum (hash) over everything that decides about its content: placement, scale, index and corner address, number, vertex program, culling, map grid. */
#include <spu_intrinsics.h>
#include "cut.h"
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef vector unsigned int vu; typedef vector signed int vi; typedef vector float vf; typedef vector unsigned char vb; typedef vector unsigned short vh; typedef vector signed short vs; typedef vector double vd;
#define TAG 24
#define COLD __attribute__((noinline, cold, optimize("Os")))      /* rarely used: as short as possible */
enum { PUT = 0x20, PUTF = 0x22, GET = 0x40, GETLLAR = 0xd0, PUTLLC = 0xb4 };
#define RA ((START - OFF_LIST) / 16)      /* room for lists in units of 16 bytes: first pool */
#define RB ((START - 0x80) / 16)          /* second pool */
#define R  (RA + RB)                      /* a position is lap << 16 | unit, so later is always larger */
#define SAFE 8192                         /* 128 KB in front of the writing position are never read any more: the chip may still be busy with the lists of the last pictures */
#define KEEP 0xffff
#define MAXOUT 1365                       /* triangles in LS_OUT */
#define X_ 0x80
#define W4(a, b, c, d) ((vb){ 4*(a),4*(a)+1,4*(a)+2,4*(a)+3, 4*(b),4*(b)+1,4*(b)+2,4*(b)+3, 4*(c),4*(c)+1,4*(c)+2,4*(c)+3, 4*(d),4*(d)+1,4*(d)+2,4*(d)+3 })      /* words: 0..3 of the first, 4..7 of the second */

static vu line[8] __attribute__((aligned(128)));
static vu mark[2], mat[4], maph[4];
static vf cx, cy;                         /* world -> texel of the map, x and y (whole texels do not matter) */
static float half, fx, fy;
static u32 V, first, on, sel, sets, tail, mid, now, bt, bt0, bu, bu0, dirty, poolA, poolB, denied, nhit, nsave;
static u32 vpid[4], vpgood[4], vpn;
static const vh K[12] = {                 /* random numbers of the hash */
    { 0x9d3f, 0x41c6, 0x7e2b, 0xd58a, 0x1f63, 0xb9e4, 0x5a07, 0xc3d1 }, { 0x68f5, 0x2b9c, 0xe74d, 0x0a36, 0x93c8, 0x4d7f, 0xf12e, 0x36ab },
    { 0xc154, 0x8e09, 0x35f2, 0x6bd7, 0xda41, 0x17be, 0x7c93, 0xe068 }, { 0x24cd, 0xf57a, 0x4931, 0xbe86, 0x5fe9, 0x8237, 0x0d5c, 0xa3f4 },
    { 0x716e, 0xc8b3, 0x1ad5, 0x9f42, 0xe60b, 0x3c97, 0xb528, 0x54fd }, { 0x0f8a, 0x6d31, 0xd2ec, 0x4715, 0xa97e, 0xfb50, 0x2e84, 0x89c7 },
    { 0xb3a6, 0x5e1d, 0x8b78, 0xf0c9, 0x36d2, 0x647b, 0xcd3f, 0x1892 }, { 0xe91c, 0x3745, 0xa0fe, 0x5283, 0x7bc4, 0xd60d, 0x4fa9, 0x2d36 },
    { 0x5872, 0x91eb, 0xec07, 0x2f5c, 0xc49a, 0x0be1, 0x78d6, 0xb74f }, { 0x46b9, 0xda24, 0x138d, 0x85f3, 0x6e58, 0xa1c7, 0xf93a, 0x3f05 },
    { 0xad61, 0x7fd8, 0x52b4, 0xc96e, 0x08f7, 0xe32c, 0x941b, 0x6a8d }, { 0x3be0, 0x0697, 0xf84a, 0x71dc, 0xbf13, 0x25a5, 0xd879, 0x4c62 } };

#ifdef WHY                                /* tests only: why has a big thing no short list? {index address, reason} behind the corners */
static u32 lgn; static void why(u32 off, u32 r) { if (lgn < 0x900) { *(u32 *)(LS_END + lgn) = off; *(u32 *)(LS_END + lgn + 4) = r; lgn += 8; } }
#else
#define why(a, b)
#endif
static inline void ch(u32 ls, u32 ea, u32 n, u32 tag, u32 cmd) { spu_writech(16, ls); spu_writech(17, 0); spu_writech(18, ea); spu_writech(19, n); spu_writech(20, tag); spu_writech(21, cmd); }
static COLD void dma(u32 ls, u32 ea, u32 n, u32 cmd) { while (n > 0x4000) { ch(ls, ea, 0x4000, TAG, cmd); ls += 0x4000; ea += 0x4000; n -= 0x4000; } ch(ls, ea, n, TAG, cmd); }
static void done(void) { spu_writech(22, 1 << TAG); spu_writech(23, 2); (void)spu_readch(24); }
static COLD u32 *getl(void) { ch((u32)line, HEAD_EA, 128, 0, GETLLAR); (void)spu_readch(27); return (u32 *)line; }
static COLD u32 putl(void) { ch((u32)line, HEAD_EA, 128, 0, PUTLLC); return !spu_readch(27); }
static inline vu nh(vu q, u32 k, vu a) { vh t = spu_add((vh)q, K[k]); return (vu)spu_madd((vs)t, (vs)spu_rlqwbyte(t, 2), (vi)a); }
static inline vu cross(vu a, vu b, vu c, vu d) {        /* sum of the four lanes of each */
    vu x = spu_add(spu_shuffle(a, b, W4(0, 4, 2, 6)), spu_shuffle(a, b, W4(1, 5, 3, 7))), y = spu_add(spu_shuffle(c, d, W4(0, 4, 2, 6)), spu_shuffle(c, d, W4(1, 5, 3, 7)));
    return spu_add(spu_shuffle(x, y, W4(0, 1, 4, 5)), spu_shuffle(x, y, W4(2, 3, 6, 7))); }
static inline vf fabs4(vf a) { return (vf)spu_and((vu)a, spu_splats(0x7fffffffu)); }
static inline vf min4(vf a, vf b) { return spu_sel(a, b, spu_cmpgt(a, b)); }
static inline vf max4(vf a, vf b) { return spu_sel(b, a, spu_cmpgt(a, b)); }
static inline vi floor4(vf a) { vi i = spu_convts(a, 0); return spu_add(i, (vi)spu_cmpgt(spu_convtf(i, 0), a)); }       /* mask is -1 */

/* position of the oldest list that may still be used, and of the middle of the ring */
static void window(u32 h) {
    u32 i = h & 0xffff, l = h & ~0xffffu; now = h; tail = i + SAFE < R ? l - 0x10000 + i + SAFE : l + i + SAFE - R; mid = i + R / 2 < R ? l - 0x10000 + i + R / 2 : l + i + R / 2 - R; }

static COLD u32 alloc(u32 n, u32 a, u32 b) {
    u32 *h, i, l, p;
    do { h = getl(); i = h[4] & 0xffff; l = h[4] & ~0xffffu; if (i < RA && i + n > RA) i = RA; if (i + n > R) { i = 0; l += 0x10000; } p = l | i; h[4] = p + n; h[8] += a != 0; h[9] += a; h[10] += b; } while (!putl());
    window(h[4]); return p; }

/* the pools have been out of the game's use for some pictures: empty the tables, put the marks */
static COLD void clear(void) {
    vu *z = (vu *)LS_TAB; u32 i, a, b, *h, s = 9;
    for (i = 0; i < 1024; i++) z[i] = spu_splats(0u);
    ch((u32)&mark[0], 0x1997400 + 0xca500, 16, TAG, GET); ch((u32)&mark[1], 0x1a8ac80 + 0xca500, 16, TAG, GET); done();
    a = spu_extract(mark[0], 2); b = spu_extract(mark[1], 2);
    if (a >= 0x30000000 && b >= 0x30000000 && a != b && !((a | b) & 127)) {
        for (i = OFF_TAB; i < OFF_LIST; i += 0x2000) ch(LS_TAB, a + i, 0x2000, TAG, PUT);
        mark[0] = (vu){ MARK0, MARK1, HEAD_EA, START }; ch((u32)&mark[0], a, 16, TAG, PUTF); ch((u32)&mark[0], b, 16, TAG, PUTF); done(); s = 3; }
    do { h = getl(); h[2] = s; h[4] = 0x10000; h[5] = a; h[6] = b; } while (!putl()); }

COLD void init(vu a3, vu a4, u32 cb) {
    u32 *h = getl(); (void)a3;
    if (h[0] != 1 || h[1] != START) return;
    if (h[2] != 3) {                      /* not ready: after 48 sun lists (24 pictures) nobody uses the front part of the pools any more */
        if (cb & 3) return;
        do { h = getl(); if (h[2] > 1) return; h[2] = ++h[3] < 48 ? 1 : 2; } while (!putl());
        if (h[2] == 2) clear();
        return; }
    V = spu_extract(a4, 2); first = 1; poolA = h[5]; poolB = h[6]; window(h[4]);
    ch((u32)&mark[0], poolA, 16, TAG, GET); ch((u32)&mark[1], poolB, 16, TAG, GET);
    *(vu *)FLAG_LS = spu_splats(1u); }

COLD void fini(void) {
    u32 *h;
    if (!spu_extract(*(vu *)FLAG_LS, 0)) return;
    *(vu *)FLAG_LS = spu_splats(0u);
    if (dirty) { dma(LS_SEEN, poolA + OFF_SEEN + sel * 0x1000, 0x1000, PUT); done(); }
    if (nhit) do { h = getl(); h[12 + sel * 4]++; h[13 + sel * 4] = nhit; h[14 + sel * 4] = nsave; } while (!putl()); }

/* first draw of a map */
static COLD void newmap(const vu *m) {
    vf a = (vf)m[0], b = (vf)m[1], c = (vf)m[2], t = (vf)m[3]; vu k0, k1; u32 i; float q;
    for (i = 0; i < 4; i++) mat[i] = m[i];
    on = 0;
    if (first) {
        vu w = (vu){ MARK0, MARK1, HEAD_EA, START }; first = 0; done();
        if (spu_extract(spu_orx(spu_or(spu_xor(mark[0], w), spu_xor(mark[1], w))), 0)) { u32 *h; do { h = getl(); h[2] = 9; } while (!putl()); return; } }    /* the game uses this memory after all: never again */
    if (spu_extract(a, 3) != 0 || spu_extract(b, 3) != 0 || spu_extract(c, 3) != 0 || spu_extract(t, 3) != 1.f) return;        /* parallel light only */
    half = *(float *)(V + 0x910) * .5f;
    cx = spu_shuffle(spu_shuffle(a, b, W4(0, 4, 0, 4)), c, W4(0, 1, 4, 4)); cy = spu_shuffle(spu_shuffle(a, b, W4(1, 5, 1, 5)), c, W4(0, 1, 5, 5));
    fx = spu_extract(t, 0) * half; fy = spu_extract(t, 1) * half; fx -= (float)(int)fx; fy -= (float)(int)fy;                  /* 0 in all recordings: the window moves by whole texels */
    k0 = (vu)spu_insert(fx, cx, 3); k1 = (vu)spu_insert(fy, cy, 3);
    for (i = 0; i < 4; i++) maph[i] = nh(k1, i + 7, nh(k0, i + 6, spu_splats(0u)));
    q = spu_extract(cx, 0) * spu_extract(cx, 0) + spu_extract(cx, 1) * spu_extract(cx, 1) + spu_extract(cx, 2) * spu_extract(cx, 2); q *= half * half;       /* (texels per unit)^2: near map 1.78, far map 0.11 */
    sel = q > .4f; sets = sel ? 256 : 512; bt = bt0 = sel ? 2048 : 5120; bu = bu0 = sel ? 256 : 768;
    dma(LS_TAB, poolA + OFF_TAB + sel * 0x8000, sets * 64, GET); dma(LS_SEEN, poolA + OFF_SEEN + sel * 0x1000, 0x1000, GET); done();
    on = 1; }

/* does this vertex program place a corner in the normal way? Only sums and products of the position (and passed on texture coordinates) with the matrices c372..379 and c392:
 * no other constant (time, wind, bones), no scalar unit, no condition, no indexed constant, no reading of textures. (Checked offline: all 18 programs of the map that pass calculate exactly the normal placement.) */
static COLD u32 plain(u32 rec) {
    u32 *buf = (u32 *)LS_POS; u32 i, n, w, c, m, a, k, ea, ok = 0;
    for (i = 0; i < 4; i++) if (vpid[i] == rec) return vpgood[i];
    ch((u32)buf, rec & ~15u, 16, TAG, GET); done(); ea = buf[1];
    if (ea >= 0x30000000 && ea < 0x39f00000 && !(ea & 15)) {
        ch((u32)buf, ea, 512, TAG, GET); done(); n = buf[1] >> 16; k = 0; ok = n && n <= 24;
        for (i = 4; ok && i < 128; i += 1 + c) {
            w = buf[i]; if (w == 0x20000) break;
            c = w >> 18 & 0x7ff; m = w & 0xfffc;
            if (m == 0x1efc || (w & 3) || i + 1 + c > 128) { ok = 0; break; }                                                  /* own constants */
            if (m >= 0xb80 && m < 0xc00) for (a = i + 1; a + 3 <= i + c; a += 4, k++) {
                u32 d0 = buf[a], d1 = buf[a + 1], d2 = buf[a + 2], d3 = buf[a + 3], vo = d1 >> 22 & 31, use = vo == 4 ? 7 : vo == 3 ? 5 : vo == 1 ? 1 : vo ? 3 : 0, ci = d1 >> 12 & 1023, in = d1 >> 8 & 15, j;
                u32 s[3] = { d2 >> 23, d2 >> 6, d3 >> 21 };
                if (d1 >> 27 || vo > 7 || (d0 & 0x24006000) || (d3 & 2)) ok = 0;                                                /* scalar unit, other operation, saturate / condition, indexed */
                for (j = 0; j < 3; j++) if (use >> j & 1) { u32 ty = s[j] & 3; if (ty == 0 || (ty == 3 && (ci < 372 || ci > 379) && ci != 392) || (ty == 2 && in != 0 && in != 8)) ok = 0; } } }
        if (k != n) ok = 0; }
    vpid[vpn & 3] = rec; vpgood[vpn & 3] = ok; vpn++; return ok; }

static inline vf pt(vu o, int j) { u32 a = spu_extract(o, j); return spu_rlqwbyte(*(vf *)(a & ~15u), a); }
#define QUAD(X, Y, a, b, c, d) { vf p_ = spu_shuffle(a, b, W4(0, 4, 1, 5)), q_ = spu_shuffle(c, d, W4(0, 4, 1, 5)); X = spu_shuffle(p_, q_, W4(0, 1, 4, 5)); Y = spu_shuffle(p_, q_, W4(2, 3, 6, 7)); }

/* writes the triangles that can give a texel into LS_OUT, returns their number (KEEP: not possible). d = safety distance in texels: what the chip's 32 bit arithmetic can be wrong, times 2 */
static __attribute__((noinline)) u32 bake(u32 iea, u32 tri, u32 pea, vf o, const vf *rows, u32 cull) {
    const vb ID = { 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 }, LO = { X_,X_,0,1, X_,X_,2,3, X_,X_,4,5, X_,X_,6,7 }, C0 = { 0,1,X_,X_, 0,1,X_,X_, 8,9,X_,X_, 8,9,X_,X_ }, C1 = { 2,3,X_,X_, 2,3,X_,X_, 10,11,X_,X_, 10,11,X_,X_ }, C2 = { 4,5,X_,X_, 4,5,X_,X_, 12,13,X_,X_, 12,13,X_,X_ };
    float s = spu_extract(o, 3), W[3], sx, sy, big; double w, bx = fx, by = -fy, r; u32 i, j, t0, no = 0; vf VX, VY, VZ, VB, A[3], dd, d2, d8, lim; u16 *out = (u16 *)LS_OUT, *p = (u16 *)LS_IDX; vh *q = (vh *)LS_IDX;
    for (j = 0, big = 0; j < 3; j++) {
        w = (double)spu_extract(o, 0) * spu_extract(rows[0], j) + (double)spu_extract(o, 1) * spu_extract(rows[1], j) + (double)spu_extract(o, 2) * spu_extract(rows[2], j) + spu_extract(rows[3], j);
        bx += w * spu_extract(cx, j) * half; by -= w * spu_extract(cy, j) * half; W[j] = (float)w; big += __builtin_fabsf(W[j]); }
    for (j = 0; j < 3; j++) {
        sx = (spu_extract(rows[j], 0) * spu_extract(cx, 0) + spu_extract(rows[j], 1) * spu_extract(cx, 1) + spu_extract(rows[j], 2) * spu_extract(cx, 2)) * half * s;
        sy = -(spu_extract(rows[j], 0) * spu_extract(cy, 0) + spu_extract(rows[j], 1) * spu_extract(cy, 1) + spu_extract(rows[j], 2) * spu_extract(cy, 2)) * half * s;
        A[j] = (vf){ sx, sy, sx, sy }; }
    VX = A[0]; VY = A[1]; VZ = A[2];
    r = bx + 6755399441055744.0; __asm__("" : "+r"(r)); bx -= r - 6755399441055744.0; r = by + 6755399441055744.0; __asm__("" : "+r"(r)); by -= r - 6755399441055744.0;            /* whole texels away */
    sx = (float)bx; sy = (float)by; VB = (vf){ sx, sy, sx, sy };
    sx = 0; sy = 0; for (j = 0; j < 3; j++) { sx += __builtin_fabsf(spu_extract(cx, j)); sy += __builtin_fabsf(spu_extract(cy, j)); } if (sy > sx) sx = sy;
    dd = spu_splats(1.f / 128 + 2.5e-6f * (big + 65536.f * s) * sx * half); d2 = spu_add(dd, dd); d8 = spu_mul(spu_splats(8.f), spu_mul(dd, dd));
    for (t0 = 0; t0 < tri; t0 += 512) {
        u32 k = tri - t0 < 512 ? tri - t0 : 512, ea = iea + 6 * t0, mis = ea & 15, nq = (6 * k + 15) >> 4, lo, hi, n; vh mn, mx, first_; vu base; vf *c = (vf *)LS_POS;
        ch(LS_IDX, ea & ~15u, (mis + 6 * k + 15) & ~15u, TAG, GET); done();
        if (mis) { vb sh = (vb)spu_add((vu)ID, spu_splats(mis * 0x01010101u)); vh a = q[0]; for (i = 0; i < nq; i++) { vh b = q[i + 1]; q[i] = (vh)spu_shuffle((vb)a, (vb)b, sh); a = b; } }
        first_ = spu_splats(p[0]); for (i = 3 * k; i < 8 * nq; i++) p[i] = p[0]; q[nq] = first_; q[nq + 1] = first_;
        mn = mx = first_; for (i = 0; i < nq; i++) { mn = spu_sel(mn, q[i], spu_cmpgt(mn, q[i])); mx = spu_sel(mx, q[i], spu_cmpgt(q[i], mx)); }
        for (i = 1, lo = spu_extract(mn, 0), hi = spu_extract(mx, 0); i < 8; i++) { u32 a = spu_extract(mn, i), b = spu_extract(mx, i); lo = a < lo ? a : lo; hi = b > hi ? b : hi; }
        lo &= ~1u; n = hi + 1 - lo;
        if (n > NPOS) { if (no + k > MAXOUT) return KEEP; for (i = 0; i < 3 * k; i++) out[3 * no + i] = p[i]; no += k; continue; }                       /* corners too far apart: this piece stays whole */
        n = (n + 1) >> 1; dma(LS_POS, pea + 8 * lo, 16 * n, GET); done();
        for (i = 0; i < n; i += 4) {                                                                                        /* two corners per 16 bytes: x y z w as 16 bit numbers -> texel position x y */
#define ONE(m) { vb v = (vb)c[i + m]; c[i + m] = spu_madd(spu_convtf((vi)spu_shuffle(v, v, C0), 16), VX, spu_madd(spu_convtf((vi)spu_shuffle(v, v, C1), 16), VY, spu_madd(spu_convtf((vi)spu_shuffle(v, v, C2), 16), VZ, VB))); }
            ONE(0) ONE(1) ONE(2) ONE(3) }
        base = spu_splats(LS_POS - 8 * lo);
        for (i = 0; i < k; i += 4) {
            u32 g = (i >> 2) * 3; vu o0, o1, o2, away, none, hit; vf X0, Y0, X1, Y1, X2, Y2, ux, uy, vx, vy, ar, x1, y1, lx, ly, hx, hy; vi i0, i1, j0, j1; u32 bits;
#define HALF(g) spu_add(spu_sl((vu)spu_shuffle((vb)spu_rlqwbyte(q[(g) >> 1], ((g) & 1) << 3), (vb)first_, LO), 3), base)
            o0 = HALF(g); o1 = HALF(g + 1); o2 = HALF(g + 2);
            QUAD(X0, Y0, pt(o0, 0), pt(o0, 3), pt(o1, 2), pt(o2, 1)) QUAD(X1, Y1, pt(o0, 1), pt(o1, 0), pt(o1, 3), pt(o2, 2)) QUAD(X2, Y2, pt(o0, 2), pt(o1, 1), pt(o2, 0), pt(o2, 3))
            ux = spu_sub(X1, X0); uy = spu_sub(Y1, Y0); vx = spu_sub(X2, X0); vy = spu_sub(Y2, Y0); ar = spu_msub(ux, vy, spu_mul(vx, uy));
            lim = spu_madd(d2, spu_add(spu_add(fabs4(ux), fabs4(uy)), spu_add(fabs4(vx), fabs4(vy))), d8);
            away = cull ? spu_cmpgt(spu_sub(spu_splats(0.f), lim), ar) : spu_splats(0u);                                     /* surely turned away from the sun */
            lx = spu_sub(min4(X0, min4(X1, X2)), spu_add(dd, spu_splats(.5f))); hx = spu_add(max4(X0, max4(X1, X2)), spu_sub(dd, spu_splats(.5f)));
            ly = spu_sub(min4(Y0, min4(Y1, Y2)), spu_add(dd, spu_splats(.5f))); hy = spu_add(max4(Y0, max4(Y1, Y2)), spu_sub(dd, spu_splats(.5f)));
            i0 = spu_sub(spu_splats(0), floor4(spu_sub(spu_splats(0.f), lx))); j0 = spu_sub(spu_splats(0), floor4(spu_sub(spu_splats(0.f), ly))); i1 = floor4(hx); j1 = floor4(hy);      /* first and last centre in the box: i + .5 */
            none = spu_or(spu_or(spu_cmpgt(i0, i1), spu_cmpgt(j0, j1)), away);
            i1 = spu_sub(i1, i0); j1 = spu_sub(j1, j0);
            hit = spu_andc(spu_or(spu_cmpgt(i1, 3), spu_cmpgt(j1, 3)), none);                                                  /* more than 4 x 4 centres: stays */
            bits = spu_extract(spu_gather(spu_or(none, hit)), 0);
            if (bits != 15) {                                                                                                /* the centres one by one, against the three edges moved out by the safety distance */
                vu open = spu_nor(none, hit), sw = spu_cmpgt(spu_splats(0.f), ar); vf px, py, e0, e1, e2, ex, ey, wx, wy; int jj, ii, jm, im; vi zi, zj;
                x1 = spu_sel(X1, X2, sw); y1 = spu_sel(Y1, Y2, sw); X2 = spu_sel(X2, X1, sw); Y2 = spu_sel(Y2, Y1, sw); X1 = x1; Y1 = y1;
                ux = spu_sub(X1, X0); uy = spu_sub(Y1, Y0); wx = spu_sub(X2, X1); wy = spu_sub(Y2, Y1); ex = spu_sub(X0, X2); ey = spu_sub(Y0, Y2);
                px = spu_add(spu_convtf(i0, 0), spu_splats(.5f)); py = spu_add(spu_convtf(j0, 0), spu_splats(.5f));
                e0 = spu_madd(dd, spu_add(fabs4(ux), fabs4(uy)), spu_msub(ux, spu_sub(py, Y0), spu_mul(uy, spu_sub(px, X0))));
                e1 = spu_madd(dd, spu_add(fabs4(wx), fabs4(wy)), spu_msub(wx, spu_sub(py, Y1), spu_mul(wy, spu_sub(px, X1))));
                e2 = spu_madd(dd, spu_add(fabs4(ex), fabs4(ey)), spu_msub(ex, spu_sub(py, Y2), spu_mul(ey, spu_sub(px, X2))));
                zi = spu_and(i1, (vi)open); zj = spu_and(j1, (vi)open);
                im = spu_extract(zi, 0) | spu_extract(zi, 1) | spu_extract(zi, 2) | spu_extract(zi, 3); jm = spu_extract(zj, 0) | spu_extract(zj, 1) | spu_extract(zj, 2) | spu_extract(zj, 3);
                for (jj = 0; jj <= jm; jj++) {
                    vf f0 = e0, f1 = e1, f2 = e2; vu inj = spu_andc(open, spu_cmpgt(spu_splats(jj), j1));
                    for (ii = 0; ii <= im; ii++) {
                        vu in = spu_andc(inj, spu_or(spu_cmpgt(spu_splats(ii), i1), (vu)spu_rlmaska((vi)spu_or(spu_or((vu)f0, (vu)f1), (vu)f2), -31)));          /* a negative one: outside */
                        hit = spu_or(hit, in); f0 = spu_sub(f0, uy); f1 = spu_sub(f1, wy); f2 = spu_sub(f2, ey); }
                    e0 = spu_add(e0, ux); e1 = spu_add(e1, wx); e2 = spu_add(e2, ex); } }
            bits = spu_extract(spu_gather(hit), 0);
            for (j = 0; j < 4 && i + j < k; j++) if (bits >> (3 - j) & 1) { u32 a = 3 * (i + j), b = 3 * no; if (no >= MAXOUT) return KEEP; out[b] = p[a]; out[b + 1] = p[a + 1]; out[b + 2] = p[a + 2]; no++; } } }
    return no; }

static const vu F = { ~0u, ~0u, 0, 0xffff0000u };

/* not there (or overwritten in the meantime): make it, as far as the time of this picture allows */
static COLD u32 make(u32 n, u32 off, const vu *rows, const u32 *xs, vu *w, u32 *noff, u32 rigid, vu h, vu key, u32 pos, u32 prog, u32 cull) {
    u32 t = spu_extract(h, 3), i, r, p, tri; vu e;
    tri = n * 43691 >> 17; if (tri * 3 != n) return n;
    if (rigid) { u32 *s = (u32 *)LS_SEEN + (t & 1023), c = spu_extract(h, 2); if (*s != c) { *s = c; dirty = 1; why(off, 5 << 16 | tri); return n; } }     /* only things that have not moved since the last picture */
    if (tri > bt && bt != bt0) { bt = 0; why(off, 1 << 16 | tri); return n; }
    for (i = 1, r = 0; i < 4; i++) if (spu_extract(w[i], 2) < spu_extract(w[r], 2)) r = i;                                      /* the oldest of the four places */
    for (i = 0; i < 4; i++) if (!spu_extract(spu_orx(spu_and(spu_xor(w[i], key), F)), 0)) r = i;                               /* or the old entry of the same thing */
    if (spu_extract(w[r], 2) > mid) { if (!(++denied & 15)) alloc(64, 0, 0); why(off, 2 << 16 | tri); return n; }                                       /* four young ones: stays without; the ring moves on slowly so that this ends some time */
    w += r; t = KEEP; bt = tri < bt ? bt - tri : 0; p = 0;
    if (plain(prog) && !spu_extract(spu_orx(spu_shuffle(spu_or(spu_or(rows[0], rows[1]), rows[2]), key, W4(3, 3, 3, 3))), 0) && spu_extract((vf)rows[3], 3) == 1.f)
        t = bake(off + 0xb0000000, tri, pos + 0xb0000000, *(const vf *)xs, (const vf *)rows, cull == 0x8000);
    if (t != KEEP && 8 * t > 7 * tri) t = KEEP;                                                                              /* hardly shorter: the game's own list */
    r = (6 * t + 15) >> 4;
    if (t != KEEP && r > bu) { if (bu != bu0) { bt = 0; return n; } t = KEEP; }
    if (t != KEEP && t) { bu -= r; p = alloc(r, tri, t); i = p & 0xffff; off = i < RA ? poolA + OFF_LIST + 16 * i : poolB + 0x80 + 16 * (i - RA); ch(LS_OUT, off, 16 * r, TAG, PUT); *noff = off + 0x50000000; }
    else p = now;                                                                                                            /* no list, only the age */
    e = (vu){ 0, 0, p, t }; *w = spu_or(key, e); ch((u32)w, poolA + OFF_TAB + sel * 0x8000 + ((u32)w - LS_TAB), 16, TAG, PUTF); done();       /* first the list, then the entry; the chip gets the command later than both */
    return t == KEEP ? n : 3 * t; }

/* n indices at off; returns the number of indices to draw (0: nothing left), *noff = where they are */
u32 look(u32 n, u32 off, const vu *rows, const u32 *xs, u32 ctx, u32 *noff, u32 rigid) {
    const vu *m = (const vu *)(V + 0x400); vu a0, a1, a2, a3, q, h, key, e, e0, e1, e2, e3, m0, m1, m2, m3, *w; u32 pos, prog, cull, t, p, i;
    *noff = off;
    if (n < 72 || n > 0xffff) return n;                                                                                       /* fewer than 24 triangles are not worth the search */
    if (first || spu_extract(spu_orx(spu_or(spu_or(spu_xor(m[0], mat[0]), spu_xor(m[1], mat[1])), spu_or(spu_xor(m[2], mat[2]), spu_xor(m[3], mat[3])))), 0)) newmap(m);
    if (!on) return n;
    pos = *(u32 *)(xs[12] + 0x34) + xs[8]; cull = *(u32 *)(ctx + 1160) & 0xc000; prog = *(u32 *)(ctx + 1168);
    if ((xs[5] & 3) != 1 || !((off & pos) >> 31) || (pos & 15) || cull == 0xc000 || !cull) { why(off, 4 << 16 | n / 3); return n; }                          /* corners 16 bit, all in main memory */
    a0 = maph[0]; a1 = maph[1]; a2 = maph[2]; a3 = maph[3];
#define MIX(v, i) q = (v); a0 = nh(q, i, a0); a1 = nh(q, i + 1, a1); a2 = nh(q, i + 2, a2); a3 = nh(q, i + 3, a3);
    MIX(rows[0], 0) MIX(rows[1], 1) MIX(rows[2], 2) MIX(rows[3], 3) MIX(*(const vu *)xs, 4) MIX(((vu){ off, n | cull << 2, pos, prog }), 5)
    h = cross(a0, a1, a2, a3); key = spu_and(spu_shuffle(h, h, W4(0, 1, 2, 2)), F); t = spu_extract(h, 3); w = (vu *)LS_TAB + 4 * ((t ^ t >> 15) & (sets - 1));
    e0 = w[0]; e1 = w[1]; e2 = w[2]; e3 = w[3];
#define SAME(e) (vu)spu_shuffle(spu_cmpeq(spu_orx(spu_and(spu_xor(e, key), F)), 0), key, W4(0, 0, 0, 0))
    m0 = SAME(e0); m1 = SAME(e1); m2 = SAME(e2); m3 = SAME(e3); e = spu_or(spu_or(spu_and(e0, m0), spu_and(e1, m1)), spu_or(spu_and(e2, m2), spu_and(e3, m3)));
    if (spu_extract(spu_or(spu_or(m0, m1), spu_or(m2, m3)), 0)) {
        t = spu_extract(e, 3) & 0xffff; p = spu_extract(e, 2);
        if (t == KEEP) { why(off, 3 << 16 | n / 3); return n; }
        if (!t || p >= tail) { nhit++; nsave += n - 3 * t; i = p & 0xffff; *noff = (i < RA ? poolA + OFF_LIST + 16 * i : poolB + 0x80 + 16 * (i - RA)) + 0x50000000; return 3 * t; } }
    return bt ? make(n, off, rows, xs, w, noff, rigid, h, key, pos, prog, cull) : n; }
