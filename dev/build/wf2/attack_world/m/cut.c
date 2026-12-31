/* cut.c: shortened index lists for things that stand still, for the shadow maps (runs inside the game's job r_draw_depth, local address 27000).
 *
 * The grid of the two sun maps stands still in the world (the picture moves by whole texels only), a lamp that stands still has always the same map. So for a thing that stands still it never changes
 * which of its triangles face away from the light, which ones lie between the texel centres and (lamps) which ones lie outside of the map: they never give a texel. The job makes a list without them
 * once, keeps it in the memory of the chip's command pools and lets the chip read the short list from then on.
 * A list is found again by a sum (hash) over everything that decides about its content: placement, scale, index and corner address, number, vertex program, culling, map.
 * This is the version of the checker (attack_shadow), changes against the author's version of 00:03: see the words "checked:"
 * SECOND STAGE ("mesh:"): in the two sun maps a thing with the plain program of nine instructions gets more than a short list: its corners are stored as finished world coordinates, calculated exactly like the chip does it. From then
 * on it needs no commands of its own: its triangles go into one common draw with a program of four instructions. The common draw is called at the place of the first such thing (so all other registers are the ones of the game),
 * its commands are written when the map is finished */
#include <spu_intrinsics.h>
#include "cut.h"
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef vector unsigned int vu; typedef vector signed int vi; typedef vector float vf; typedef vector unsigned char vb; typedef vector unsigned short vh; typedef vector signed short vs; typedef vector double vd;
#define TAG 24
#define COLD __attribute__((noinline, cold, optimize("Os")))      /* rarely used: as short as possible */
enum { PUT = 0x20, PUTF = 0x22, GET = 0x40, GETLLAR = 0xd0, PUTLLC = 0xb4 };
#define UNIT 48                           /* mesh: units of the ring: 4 corners of 12 bytes */
#define RA ((START - OFF_LIST) / UNIT)    /* room for lists in units: first pool */
#define RB ((START - 0x80) / UNIT)        /* second pool */
#define R  (RA + RB)                      /* < 65536; a position is lap << 16 | unit, so later is always larger */
#ifndef SAFE
#define SAFE 4096                         /* mesh: 192 KB (checked: 384 KB) in front of the writing position are never read any more: the chip may still be busy with the lists of this picture and of the last one. checked: alloc() itself gives away at most half of this per picture, whatever the jobs ask for */
#endif
#define KEEP 0xffff
#define WORLD 0x8000                      /* mesh: this entry is an index list with finished world corners behind it */
#if START > 0xc0000
#error corner numbers have 16 bit: 65536 x 12 bytes = one pool
#endif
#define TMAX 128                          /* mesh: larger things keep a list of their own: they need the most memory and win the least */
#define UNITS(n) (((n) + UNIT - 1) / UNIT)
#ifndef MASKSUN
#define MASKSUN ~0u                          /* mesh: also the small things (the draw costs the chip more than the triangles) */
#endif
#define FULL 1024                         /* triangles in LS_OUT (6144 bytes) */
#define GAP 2400                          /* 2 s without a sun map: maybe another map, everything from the beginning */
#define LAPS 0xfff00000u                  /* checked: the ring was written so often that its counter would run over soon: everything from the beginning */
#define WAIT 4                            /* checked: a list is made when its thing has stood still for 4 x 26 ms (4 to 5 pictures), not already in the second picture: data that arrive a little late are complete then */
#define X_ 0x80
#define W4(a, b, c, d) ((vb){ 4*(a),4*(a)+1,4*(a)+2,4*(a)+3, 4*(b),4*(b)+1,4*(b)+2,4*(b)+3, 4*(c),4*(c)+1,4*(c)+2,4*(c)+3, 4*(d),4*(d)+1,4*(d)+2,4*(d)+3 })      /* words: 0..3 of the first, 4..7 of the second */

#define HEAD spu_extract(*(const vu *)LS_HEAD, 0)
static vu line[8] __attribute__((aligned(128), section(".lbuf")));       /* only the buffer of the atomic line: always read from memory before it is used, so it is not loaded with the program */
static vu mark[2], maph[4];
static vf cx, cy, cw;                     /* world -> map: x, y, w (distance along the axis of the lamp), last word = constant part */
static float half;
static u32 V, first, on, sel, plo, plen, persp, sets, tail, mid, now, bt, bt0, bu, bu0, poolA, poolB, bigp, bigea, nfl, miss, pic, tn, tab, full;
static u32 vpid[4], vpgood[4], vpn;
static u32 sub, noway, spos, low; static vu cw_, fw_, st0, st1;            /* mesh: place of the common draw (0: none open), not possible in this job, corner address of the thing where the draw is called, lower pool; cw_: words of the first pool (from the front, word 0 stays free), of the second one (from the end) in LS_W, short lists used, indices saved; fw_: index numbers of the two pools; state of the chip where the draw is called */
#define na ((u32 *)&cw_)[0]
#define nb ((u32 *)&cw_)[1]
#define nhit ((u32 *)&cw_)[2]
#define nsave ((u32 *)&cw_)[3]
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
static COLD void ch(u32 ls, u32 ea, u32 n, u32 cmd) { spu_writech(16, ls); spu_writech(17, 0); spu_writech(18, ea); spu_writech(19, n); spu_writech(20, cmd < 0x80 ? TAG : 0); spu_writech(21, cmd); }
static COLD void done(void) { spu_writech(22, 1 << TAG); spu_writech(23, 2); (void)spu_readch(24); }
static COLD void get(u32 ls, u32 ea, u32 n) { while (n > 0x4000) { ch(ls, ea, 0x4000, GET); ls += 0x4000; ea += 0x4000; n -= 0x4000; } ch(ls, ea, n, GET); done(); }
static COLD u32 *getl(void) { ch((u32)line, HEAD, 128, GETLLAR); (void)spu_readch(27); return (u32 *)line; }
static COLD u32 putl(void) { ch((u32)line, HEAD, 128, PUTLLC); return !spu_readch(27); }
static inline vu nh(vu q, u32 k, vu a) { vh t = spu_add((vh)q, K[k]); return (vu)spu_madd((vs)t, (vs)spu_rlqwbyte(t, 2), (vi)a); }
static inline vu cross(vu a, vu b, vu c, vu d) {        /* sum of the four lanes of each */
    vu x = spu_add(spu_shuffle(a, b, W4(0, 4, 2, 6)), spu_shuffle(a, b, W4(1, 5, 3, 7))), y = spu_add(spu_shuffle(c, d, W4(0, 4, 2, 6)), spu_shuffle(c, d, W4(1, 5, 3, 7)));
    return spu_add(spu_shuffle(x, y, W4(0, 1, 4, 5)), spu_shuffle(x, y, W4(2, 3, 6, 7))); }
static inline vf fabs4(vf a) { return (vf)spu_and((vu)a, spu_splats(0x7fffffffu)); }
static inline vf min4(vf a, vf b) { return spu_sel(a, b, spu_cmpgt(a, b)); }
static inline vf max4(vf a, vf b) { return spu_sel(b, a, spu_cmpgt(a, b)); }
static inline vi floor4(vf a) { vi i = spu_convts(a, 0); return spu_add(i, (vi)spu_cmpgt(spu_convtf(i, 0), a)); }       /* mask is -1 */

/* position of the oldest list that may still be used, and of the middle of the ring */
static COLD void window(u32 h) {
    u32 i = h & 0xffff, l = h & ~0xffffu; now = h; tail = i + SAFE < R ? l - 0x10000 + i + SAFE : l + i + SAFE - R; mid = i + R / 2 < R ? l - 0x10000 + i + R / 2 : l + i + R / 2 - R; }
static u32 addr(u32 p) { u32 i = p & 0xffff; return i < RA ? poolA + OFF_LIST + UNIT * i : poolB + 0x80 + UNIT * (i - RA); }

/* n units of the ring. checked: all jobs of a picture together get at most SAFE / 2 (words 26, 27 of the header), so what the chip may still read is never written over; 0: nothing left for this picture */
static COLD u32 alloc(u32 n, u32 a, u32 b) {
    u32 *h, i, l, p;
    do {
        h = getl(); p = h[4]; i = p & 0xffff; l = p & ~0xffffu; if (h[26] != h[25]) { h[26] = h[25]; h[27] = 0; }
        if (i < RA && i + n > RA) i = RA; if (i + n > R) { i = 0; l += 0x10000; }
        h[27] += (l | i) + n - p; if (l != (p & ~0xffffu)) h[27] -= 0x10000 - R;
        if (h[27] > SAFE / 2) return 0;
        p = l | i; h[4] = p + n; h[8] += a != 0; h[9] += a; h[10] += b; } while (!putl());
    window(h[4]); return p; }

/* the pools have been out of the game's use for some pictures: empty the tables, put the marks */
static COLD void clear(void) {
    vu *z = (vu *)LS_TAB; u32 i, a, b, *h, s = 9;
    for (i = 0; i < 256; i++) z[i] = spu_splats(0u);
    ch((u32)&mark[0], 0x1997400 + 0xca500, 16, GET); ch((u32)&mark[1], 0x1a8ac80 + 0xca500, 16, GET); done();
    a = spu_extract(mark[0], 2); b = spu_extract(mark[1], 2);
    if (a >= 0x30000000 && b >= 0x30000000 && a != b && !((a | b) & 127)) {
        for (i = OFF_TAB; i < OFF_LIST; i += 0x1000) ch(LS_TAB, a + i, 0x1000, PUT);
        mark[0] = (vu){ MARK0, MARK1, HEAD, START }; ch((u32)&mark[0], a, 16, PUTF); ch((u32)&mark[0], b, 16, PUTF); done(); s = 3; }
    do { h = getl(); h[2] = s; h[4] = 0x10000; h[5] = a; h[6] = b; h[27] = 0; } while (!putl()); }

/* cb: address of the callback, its two lowest bits: 0 sun, 1 lamp. The counting and the time go on while the switch is off, so everything is ready when it is switched on */
COLD void init(vu a4, u32 cb) {
    u32 *h, me;
    do {
        me = 0; h = getl();
        if (h[1] != START || h[2] == 2 || h[2] > 3) return;                  /* the start of the pools has not been moved, or given up for good */
        if (h[7] - h[11] > GAP || (h[2] == 3 && h[4] > LAPS)) { if (cb & 3) return; h[2] = 0; }
        if (cb & 3) { if (h[2] != 3) return; break; }
        h[11] = h[7];
        if (!h[2]) { h[2] = 1; h[3] = h[25]; }
        if (h[2] == 1 && h[25] - h[3] > 23) { h[2] = 2; me = 1; }            /* 24 pictures later nobody uses the front part of the pools any more. checked: pictures are counted by the main processor (word 25), not by the number of sun lists */
    } while (!putl());
    if (me) clear();
    if (me || h[2] != 3 || h[0] != 1) return;
    V = spu_extract(a4, 2); first = 1; miss = 0; sub = noway = 0; poolA = h[5]; poolB = h[6]; pic = h[25]; tn = h[7] >> 5 & 127; window(h[4]);
    plo = (poolA < poolB ? poolA : poolB) + 0x50000000; plen = 0x402000 + (poolA < poolB ? poolB - poolA : poolA - poolB);      /* checked: pool 3c0000 + the corners made in every picture behind it 42000 */
    ch((u32)&mark[0], poolA, 16, GET); ch((u32)&mark[1], poolB, 16, GET);
    *(vu *)FLAG_LS = spu_splats(cb & 3 ? ~63u : MASKSUN); }                                       /* things with at least 64 indices */

/* mesh: writes the common draw to the place that was called: own program (slots 508..511, the game never uses more than 147), per corner address one BEGIN .. END, then everything back to what the game has written there */
static COLD void finish(void) {
    static const vu P[4] = { { 0x00009c6c, 0x0097502a, 0x8106c0c3, 0x6041fffc },        /* MUL R1, v0.y, c373      : the last four instructions of the game's calculation, */
        { 0x00009c6c, 0x01174000, 0x0106c0c3, 0x60a1fffc },                                /* MAD R1, v0.x, c372, R1  : with the world corner as input */
        { 0x00009c6c, 0x01176055, 0x0106c0c3, 0x60a1fffc },                                /* MAD R1, v0.z, c374, R1 */
        { 0x401f9c6c, 0x0117707f, 0x8106c0c3, 0x60a1ff81 } };                                /* MAD HPOS, v0.w (1), c375, R1; end */
    vu *o = (vu *)LS_OUT, *s; u32 *w = (u32 *)LS_W, i;
    if (!sub) return;
    o[0] = (vu){ 0, 0x41e9c, 508, 16 << 18 | 0xb80 }; for (i = 0; i < 4; i++) o[1 + i] = P[i];
    o[5] = (vu){ 0x41ea0, 508, 0x41740, 0x10c32 }; o += 6;                                 /* corners: 3 floats, 12 bytes */
#define GROUP(a, from, to) o[0] = spu_insert((a) + 0x50000000, ((vu){ 0x41680, 0, 0x41714, 0 }), 1); o[1] = spu_insert(low + 0x50000000, ((vu){ 2 << 18 | 0x181c, 0, 0x11, 0 }), 1); \
        o[2] = (vu){ 0x41808, 5, 0, 0 }; o += 3; for (s = (vu *)&w[from]; s < (vu *)&w[to]; ) *o++ = *s++; *o++ = (vu){ 0x41808, 0, 0, 0 };
    if (na > 1) { w[0] = 0x40000000 | (na - 1) << 18 | 0x1824; for (i = na; i & 3; i++) w[i] = 0; GROUP(poolA + OFF_LIST, 0, i) }                 /* 0 = no command */
    if (nb < CAPW) { i = nb - 1; w[i] = 0x40000000 | (CAPW - nb) << 18 | 0x1824; while (i & 3) w[--i] = 0; GROUP(poolB + 0x80, i, CAPW) }
    o[0] = spu_insert(spos, ((vu){ 0x41680, 0, 0x41740, 0x10845 }), 1); o[1] = (vu){ 0x41714, 0, 0x41ea0, 0 }; o[2] = (vu){ 0x20000, 0, 0, 0 };
    ch(LS_OUT, sub, (u32)(o + 3) - LS_OUT, PUT); done(); sub = 0; }

/* mesh: first finished thing of the map: a piece of command memory for the common draw (like the game takes its own pieces), and the call of it in front of the command that comes next. 0: not possible here */
static COLD u32 begin(u32 ctx, u32 *cmd, u32 pos) {
    u32 o, cur = cmd[2];
    if (noway || cur + 16 > cmd[1] || plen > 0x2000000) return 0;                                            /* no room in this buffer: the next thing will do it */
    o = ((u32 (*)(u32, u32))0x179f0)(*(u32 *)0x26b20, 0x4000);                            /* the game's function: atomic addition, returns the old value */
    if ((int)o > (int)(*(u32 *)(*(u32 *)0x26b90 + 608) - 0x4000)) { noway = 1; return 0; }
    sub = *(u32 *)0x26b10 + o; *(u32 *)cur = (sub & 0x0fffffff) | 2; cmd[2] = cur + 4;
    st0 = *(vu *)(ctx + 1152); st1 = *(vu *)(ctx + 1216); spos = pos; low = poolA < poolB ? poolA : poolB; na = 1; nb = CAPW;
    fw_ = (vu){ (poolA + OFF_LIST - low) >> 1, ((poolB + 0x80 - low) >> 1) - UNIT / 2 * RA, 0, 0 }; return 1; }

/* mesh: a finished thing (t triangles at place p of the ring) comes into the common draw. Returns 0 = nothing to draw here, or n = the game's own list (other state of the chip than the first one, or no memory) */
static inline u32 same(u32 ctx) { return !spu_extract(spu_orx(spu_or(spu_xor(st0, *(vu *)(ctx + 1152)), spu_xor(st1, *(vu *)(ctx + 1216)))), 0); }
static inline __attribute__((always_inline)) u32 world(u32 p, u32 t, u32 n, u32 ctx, u32 *cmd, u32 pos) {
    u32 i = p & 0xffff, c = 3 * t, k; vu q, a, w, x;
    if (__builtin_expect(!sub, 0) && !begin(ctx, cmd, pos)) return n;
    if (__builtin_expect(!same(ctx), 0)) return n;
    if (__builtin_expect(na + 12 > nb, 0)) { finish(); if (!begin(ctx, cmd, pos)) return n; }
    q = cw_; a = spu_cmpgt(spu_splats((u32)RA), spu_promote(i, 0)); a = spu_shuffle(a, a, W4(0, 0, 0, 0));             /* all ones: first pool */
    w = spu_add(spu_sel(spu_rlqwbyte(fw_, 4), fw_, a), spu_promote(UNIT / 2 * i, 0));
    for (;;) {
        k = c > 255 ? 255 : c;                                                                                           /* whole triangles: the words of the second pool stand in reverse order */
        q = spu_add(q, spu_andc(((vu){ 0, ~0u, 0, 0 }), a)); x = spu_sel(spu_rlqwbyte(q, 4), q, a);                          /* number of the word: nb - 1 or na */
        *(u32 *)(LS_W + 4 * spu_extract(x, 0)) = (k - 1) << 24 | spu_extract(w, 0);
        q = spu_sub(q, spu_and(((vu){ ~0u, 0, 0, 0 }), a));
        if (__builtin_expect(!(c -= k), 1)) break;
        w = spu_add(w, spu_promote(k, 0)); }
    cw_ = spu_add(q, ((vu){ 0, 0, 1, n - 3 * t })); return 0; }
static __attribute__((noinline)) u32 world_(u32 p, u32 t, u32 n, u32 ctx, u32 *cmd, u32 pos) { return world(p, t, n, ctx, cmd, pos); }

COLD void fini(void) {
    u32 *h;
    if (!spu_extract(*(vu *)FLAG_LS, 0)) return;
    *(vu *)FLAG_LS = spu_splats(0u); finish(); done();
    if (nhit) do { h = getl(); h += 12 + sel * 4; h[0]++; h[1] = nhit; h[2] = nsave; } while (!putl()); }

/* first draw of a map */
static COLD void newmap(void) {
    const vf *m = (const vf *)(V + 0x400); vu w = (vu){ MARK0, MARK1, HEAD, START }, *z; u32 i, *h; float q, fx, fy; const vb hi = W4(0, 1, 4, 5);
    first = 0; on = 0; done();
    if (spu_extract(spu_orx(spu_or(spu_xor(mark[0], w), spu_xor(mark[1], w))), 0)) { do { h = getl(); h[2] = 9; } while (!putl()); return; }           /* the game uses this memory after all: never again */
#define COL(l) spu_shuffle(spu_shuffle(m[0], m[1], W4(l, 4 + l, l, 4 + l)), spu_shuffle(m[2], m[3], W4(l, 4 + l, l, 4 + l)), hi)
    cx = COL(0); cy = COL(1); cw = COL(3); half = *(float *)(V + 0x910) * .5f;
    persp = spu_extract(spu_orx(spu_xor((vu)cw, (vu)((vf){ 0, 0, 0, 1.f }))), 0) != 0;
    q = 0; for (i = 0; i < 3; i++) { fx = persp ? spu_extract(cw, i) : spu_extract(cx, i) * half; q += fx * fx; }
    if (persp) { if (q < .99f || q > 1.01f || half > 1024.f) return; sel = 2; }                                                /* w must be the distance in units of the world */
    else {
        fx = spu_extract(cx, 3) * half; fy = spu_extract(cy, 3) * half; fx -= (float)(int)fx; fy -= (float)(int)fy;             /* parallel light: only the part of a texel counts (0 in all recordings: the window moves by whole texels) */
        cx = spu_insert(fx, cx, 3); cy = spu_insert(fy, cy, 3); sel = q > .4f; }                                               /* q = (texels per unit)^2: near map 1.78, far map 0.11 */
    for (i = 0; i < 4; i++) maph[i] = nh((vu)cw, i + 8, nh((vu)cy, i + 7, nh((vu)cx, i + 6, spu_add((vu)spu_splats(half), persp))));      /* checked: with the size of the map */
    sets = sel ? 256 : 512; bt = bt0 = sel ? 1024 : 2048; bu = bu0 = sel ? 256 : 512;
    tab = poolA + OFF_TAB + (sel ? 0x4000 + sel * 0x4000 : 0) - LS_TAB; get(LS_TAB, tab + LS_TAB, sets * 64); get(LS_SEEN, poolA + OFF_SEEN + sel * 0x1000, 0x1000);
    /* checked: every fourth picture forgets one set of the table, so every list is made anew after 2048 (1024) pictures at the latest and a wrong one could not stay for ever; it costs about 10 us per picture in the far list */
    if (!(pic & 3)) { z = (vu *)LS_TAB + 4 * (pic >> 2 & (sets - 1)); z[0] = z[1] = z[2] = z[3] = spu_splats(0u); ch((u32)z, tab + (u32)z, 64, PUTF); }
    on = 1; }

/* does this vertex program place a corner in the normal way? Only sums and products of the position (and passed on texture coordinates) with the matrices c372..379 and c392:
 * no other constant (time, wind, bones), no scalar unit, no condition, no indexed constant, no reading of textures. (Checked offline: all 18 programs of the map that pass calculate exactly the normal placement.) */
static COLD u32 plain(u32 rec) {
    u32 *buf = (u32 *)LS_POS; u32 i, n, w, c, m, a, k, ea, ok = 0;
    for (i = 0; i < 4; i++) if (vpid[i] == rec) return vpgood[i];
    get((u32)buf, rec & ~15u, 16); ea = buf[1];
    if (ea >= 0x30000000 && ea < 0x39f00000 && !(ea & 15)) {
        get((u32)buf, ea, 512); n = buf[1] >> 16; k = 0; ok = n && n <= 24;
        for (i = 4; ok && i < 128; i += 1 + c) {
            w = buf[i]; if (w == 0x20000) break;
            c = w >> 18 & 0x7ff; m = w & 0xfffc;
            if (m == 0x1efc || (w & 3) || i + 1 + c > 128) { ok = 0; break; }                                                  /* own constants */
            if (m >= 0xb80 && m < 0xc00) for (a = i + 1; a + 3 <= i + c; a += 4, k++) {
                u32 d0 = buf[a], d1 = buf[a + 1], d2 = buf[a + 2], d3 = buf[a + 3], vo = d1 >> 22 & 31, use = vo == 4 ? 7 : vo == 3 ? 5 : vo == 1 ? 1 : vo ? 3 : 0, ci = d1 >> 12 & 1023, in = d1 >> 8 & 15, j;
                u32 s[3] = { d2 >> 23, d2 >> 6, d3 >> 21 };
                if (d1 >> 27 || vo > 7 || (d0 & 0x24006000) || (d3 & 2)) ok = 0;                                                /* scalar unit, other operation, saturate / condition, indexed */
                for (j = 0; j < 3; j++) if (use >> j & 1) { u32 ty = s[j] & 3; if (ty == 0 || (ty == 3 && (ci < 372 || ci > 379) && ci != 392) || (ty == 2 && in != 0 && in != 8)) ok = 0; } } }
        if (k != n) ok = 0;
        if (ok && n == 9) { for (i = 7, w = 0, a = 0; i < 50; i++) { w = (w << 5 | w >> 27) ^ buf[i]; a = (a << 7 | a >> 25) + w; } if (w == 0x29d28c37 && a == 0xb81285c6) ok = 2; } }      /* mesh: exactly these nine instructions in this order (a sum over the piece of commands) */
    vpid[vpn & 3] = rec; vpgood[vpn & 3] = ok; vpn++; return ok; }

/* LS_OUT is full: only for things with many triangles, they get the room for the whole old list */
static COLD u32 flush(u32 tri) {
    if (!nfl) { if (tri > 8192 || bu != bu0) return 1; if (!(bigp = alloc(UNITS(6 * tri), 0, 0))) return full = 1; bigea = addr(bigp); bu = 0; }
    ch(LS_OUT, bigea + nfl * 6 * FULL, 6 * FULL, PUT); done(); nfl++; return 0; }

static inline vf pt(vu o, int j) { u32 a = spu_extract(o, j); return spu_rlqwbyte(*(vf *)(a & ~15u), a); }
#define QUAD(X, Y, W, a, b, c, d) { vf a_ = a, b_ = b, c_ = c, d_ = d, p_ = spu_shuffle(a_, b_, W4(0, 4, 1, 5)), q_ = spu_shuffle(c_, d_, W4(0, 4, 1, 5)); X = spu_shuffle(p_, q_, W4(0, 1, 4, 5)); Y = spu_shuffle(p_, q_, W4(2, 3, 6, 7)); \
    W = spu_shuffle(spu_shuffle(a_, b_, W4(2, 6, 2, 6)), spu_shuffle(c_, d_, W4(2, 6, 2, 6)), W4(0, 1, 4, 5)); }
static inline float dot(vf a, vf c) { return spu_extract(a, 0) * spu_extract(c, 0) + spu_extract(a, 1) * spu_extract(c, 1) + spu_extract(a, 2) * spu_extract(c, 2); }
static inline float sum(vf c) { c = fabs4(c); return spu_extract(c, 0) + spu_extract(c, 1) + spu_extract(c, 2); }

/* writes the triangles that can give a texel into LS_OUT, returns their number (KEEP: not possible) */
static __attribute__((noinline)) u32 bake(u32 iea, u32 tri, u32 pea, vf o, const vf *rows, u32 cull) {
    const vb ID = { 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15 }, LO = { X_,X_,0,1, X_,X_,2,3, X_,X_,4,5, X_,X_,6,7 }, C0 = { 0,1,X_,X_, 0,1,X_,X_, 8,9,X_,X_, 8,9,X_,X_ }, C1 = { 2,3,X_,X_, 2,3,X_,X_, 10,11,X_,X_, 10,11,X_,X_ }, C2 = { 4,5,X_,X_, 4,5,X_,X_, 12,13,X_,X_, 12,13,X_,X_ };
    const vf HALF_ = spu_splats(.5f), ZERO = spu_splats(0.f); const vu PM = spu_splats(persp ? ~0u : 0u); const vi LIM0 = spu_splats(persp ? 0 : -0x10000000), LIM1 = spu_splats(persp ? (int)(2 * half) - 1 : 0x10000000);
    float s = spu_extract(o, 3), big; double w, bx = spu_extract(cx, 3), by = -spu_extract(cy, 3), bw = spu_extract(cw, 3), r; u32 i, j, t0, k, no = 0, sh = persp ? 4 : 3; vf A[3], VX, VY, VZ, VB, KK, IH; u16 *out = (u16 *)LS_OUT, *p = (u16 *)LS_IDX; vh *q = (vh *)LS_IDX;
    if (persp) { bx *= half; by *= half; }
    for (j = 0, big = 0; j < 3; j++) {                                                                                      /* place of the thing in the map, in texels (lamps: texels x w) */
        w = (double)spu_extract(o, 0) * spu_extract(rows[0], j) + (double)spu_extract(o, 1) * spu_extract(rows[1], j) + (double)spu_extract(o, 2) * spu_extract(rows[2], j) + spu_extract(rows[3], j);
        bx += w * spu_extract(cx, j) * half; by -= w * spu_extract(cy, j) * half; bw += w * spu_extract(cw, j); big += __builtin_fabsf((float)w);
        A[j] = (vf){ dot(rows[j], cx) * half * s, -dot(rows[j], cy) * half * s, 0, 0 }; A[j] = persp ? spu_insert(dot(rows[j], cw) * s, A[j], 2) : spu_shuffle(A[j], A[j], W4(0, 1, 0, 1)); }
    if (persp) VB = (vf){ (float)bx, (float)by, (float)bw, 0 };
    else {                                                                                                                  /* whole texels away */
        r = bx + 6755399441055744.0; __asm__("" : "+r"(r)); bx -= r - 6755399441055744.0; r = by + 6755399441055744.0; __asm__("" : "+r"(r)); by -= r - 6755399441055744.0;
        VB = (vf){ (float)bx, (float)by, (float)bx, (float)by }; }
    VX = A[0]; VY = A[1]; VZ = A[2];
    /* safety distance in texels: 1/128 (the chip rounds to 1/4096) + twice what its 32 bit arithmetic can be wrong (lamps: divided by w, and more outside of the map) */
    KK = spu_splats(2.5e-6f * (big + 65536.f * s) * half * spu_extract(max4(max4(spu_splats(sum(cx)), spu_splats(sum(cy))), spu_splats(sum(cw))), 0)); IH = spu_splats(1.f / half);
    for (t0 = 0; t0 < tri; t0 += k) {
        u32 ea = iea + 6 * t0, mis = ea & 15, nq, lo, hi, n, whole; vh mn, mx, first_; vu base; vf *c;
        k = tri - t0 < 512 ? tri - t0 : 512; nq = (6 * k + 15) >> 4;
        get(LS_IDX, ea & ~15u, (mis + 6 * k + 15) & ~15u);
        if (mis) { vb rot = (vb)spu_add((vu)ID, spu_splats(mis * 0x01010101u)); vh a = q[0]; for (i = 0; i < nq; i++) { vh b = q[i + 1]; q[i] = (vh)spu_shuffle((vb)a, (vb)b, rot); a = b; } }
again:  first_ = spu_splats(p[0]); for (i = 3 * k; i < 8 * nq; i++) p[i] = p[0]; q[nq] = first_; q[nq + 1] = first_;
        mn = mx = first_; for (i = 0; i < nq; i++) { mn = spu_sel(mn, q[i], spu_cmpgt(mn, q[i])); mx = spu_sel(mx, q[i], spu_cmpgt(q[i], mx)); }
        for (i = 1, lo = spu_extract(mn, 0), hi = spu_extract(mx, 0); i < 8; i++) { u32 a = spu_extract(mn, i), b = spu_extract(mx, i); lo = a < lo ? a : lo; hi = b > hi ? b : hi; }
        lo &= ~1u; n = (hi + 2 - lo) >> 1; whole = n > (persp ? NPOS / 4 : NPOS / 2);
        if (whole && k > 64) { k = k > 256 ? 256 : k > 128 ? 128 : 64; nq = 6 * k >> 4; goto again; }                          /* corners too far apart: smaller pieces */
        c = (vf *)LS_POS;
        if (!whole) {                                                                                                       /* x y z w as 16 bit numbers -> texel position x y (lamps: x y w) */
            u32 src = persp ? LS_POS + NPOS * 4 : LS_POS; get(src, pea + 8 * lo, 16 * n);
#define PLACE(v) spu_madd(spu_convtf((vi)spu_shuffle(v, v, C0), 16), VX, spu_madd(spu_convtf((vi)spu_shuffle(v, v, C1), 16), VY, spu_madd(spu_convtf((vi)spu_shuffle(v, v, C2), 16), VZ, VB)))
            if (persp) for (i = 0; i < 2 * n; i++) {
                vb v = spu_rlqwbyte(*(vb *)(src + 8 * (i & ~1u)), 8 * i); vf a, d, e; v = spu_shuffle(v, v, W4(0, 1, 0, 1)); a = PLACE(v);
                d = spu_shuffle(a, a, W4(2, 2, 2, 2)); e = spu_re(d); e = spu_madd(spu_nmsub(e, d, spu_splats(1.f)), e, e);
                c[i] = spu_shuffle(spu_madd(a, e, spu_splats(half)), a, W4(0, 1, 6, 6)); }
            else for (i = 0; i < n; i++) { vb v = (vb)c[i]; c[i] = PLACE(v); } }
        base = spu_splats(LS_POS - (lo << sh));
        for (i = 0; i < k; i += 4) {
            u32 g = (i >> 2) * 3, bits = 15;
            if (!whole) {
                vu o0, o1, o2, away, none, hit, bad, behind, keep; vf X0, Y0, W0, X1, Y1, W1, X2, Y2, W2, ux, uy, vx, vy, ar, lx, ly, hx, hy, wl, wh, m, e, dd; vi i0, i1, j0, j1;
#define CORN(g) spu_add(spu_sl((vu)spu_shuffle((vb)spu_rlqwbyte(q[(g) >> 1], ((g) & 1) << 3), (vb)first_, LO), sh), base)
                o0 = CORN(g); o1 = CORN(g + 1); o2 = CORN(g + 2);
                QUAD(X0, Y0, W0, pt(o0, 0), pt(o0, 3), pt(o1, 2), pt(o2, 1)) QUAD(X1, Y1, W1, pt(o0, 1), pt(o1, 0), pt(o1, 3), pt(o2, 2)) QUAD(X2, Y2, W2, pt(o0, 2), pt(o1, 1), pt(o2, 0), pt(o2, 3))
                ux = spu_sub(X1, X0); uy = spu_sub(Y1, Y0); vx = spu_sub(X2, X0); vy = spu_sub(Y2, Y0); ar = spu_msub(ux, vy, spu_mul(vx, uy));
                lx = min4(X0, min4(X1, X2)); hx = max4(X0, max4(X1, X2)); ly = min4(Y0, min4(Y1, Y2)); hy = max4(Y0, max4(Y1, Y2)); wl = min4(W0, min4(W1, W2)); wh = max4(W0, max4(W1, W2));
                bad = spu_and(PM, spu_cmpgt(spu_splats(8.f), wl)); behind = spu_and(bad, spu_cmpgt(ZERO, wh));                /* lamps: too near for a division, or completely behind the lamp */
                m = max4(max4(hx, spu_sub(ZERO, lx)), max4(hy, spu_sub(ZERO, ly))); keep = spu_or(bad, spu_cmpgt(m, spu_splats(2048.f)));                     /* so far away that 32 bit are not enough */
                e = spu_re(wl); e = spu_madd(spu_nmsub(e, wl, spu_splats(1.f)), e, e); e = spu_sel(spu_splats(1.f), spu_mul(e, spu_madd(m, IH, spu_splats(2.f))), PM); dd = spu_madd(e, KK, spu_splats(1.f / 128));
                e = spu_madd(spu_add(dd, dd), spu_add(spu_add(fabs4(ux), fabs4(uy)), spu_add(fabs4(vx), fabs4(vy))), spu_mul(spu_splats(8.f), spu_mul(dd, dd)));
                away = cull ? spu_andc(spu_cmpgt(spu_sub(ZERO, e), ar), keep) : spu_splats(0u);                              /* surely turned away from the light */
                e = spu_add(dd, HALF_); i0 = spu_sub(spu_splats(0), floor4(spu_sub(e, lx))); j0 = spu_sub(spu_splats(0), floor4(spu_sub(e, ly)));
                e = spu_sub(dd, HALF_); i1 = floor4(spu_add(hx, e)); j1 = floor4(spu_add(hy, e));                             /* first and last centre in the box: i + .5 */
                i0 = spu_sel(i0, LIM0, spu_cmpgt(LIM0, i0)); j0 = spu_sel(j0, LIM0, spu_cmpgt(LIM0, j0)); i1 = spu_sel(i1, LIM1, spu_cmpgt(i1, LIM1)); j1 = spu_sel(j1, LIM1, spu_cmpgt(j1, LIM1));       /* lamps: only centres inside the map */
                none = spu_or(spu_or(spu_andc(spu_or(spu_cmpgt(i0, i1), spu_cmpgt(j0, j1)), bad), away), behind);
                i1 = spu_sub(i1, i0); j1 = spu_sub(j1, j0);
                hit = spu_andc(spu_or(spu_or(spu_cmpgt(i1, 3), spu_cmpgt(j1, 3)), keep), none);                              /* more than 4 x 4 centres: stays */
                if (spu_extract(spu_gather(spu_or(none, hit)), 0) != 15) {                                                   /* the centres one by one, against the three edges moved out by the safety distance */
                    vu open = spu_nor(none, hit), sw = spu_cmpgt(ZERO, ar); vf px, py, e0, e1, e2, ex, ey, wx, wy, x1, y1; int jj, ii, jm, im; vi zi, zj;
                    x1 = spu_sel(X1, X2, sw); y1 = spu_sel(Y1, Y2, sw); X2 = spu_sel(X2, X1, sw); Y2 = spu_sel(Y2, Y1, sw); X1 = x1; Y1 = y1;
                    ux = spu_sub(X1, X0); uy = spu_sub(Y1, Y0); wx = spu_sub(X2, X1); wy = spu_sub(Y2, Y1); ex = spu_sub(X0, X2); ey = spu_sub(Y0, Y2);
                    px = spu_add(spu_convtf(i0, 0), HALF_); py = spu_add(spu_convtf(j0, 0), HALF_);
                    e0 = spu_madd(dd, spu_add(fabs4(ux), fabs4(uy)), spu_msub(ux, spu_sub(py, Y0), spu_mul(uy, spu_sub(px, X0))));
                    e1 = spu_madd(dd, spu_add(fabs4(wx), fabs4(wy)), spu_msub(wx, spu_sub(py, Y1), spu_mul(wy, spu_sub(px, X1))));
                    e2 = spu_madd(dd, spu_add(fabs4(ex), fabs4(ey)), spu_msub(ex, spu_sub(py, Y2), spu_mul(ey, spu_sub(px, X2))));
                    zi = spu_and(i1, (vi)open); zj = spu_and(j1, (vi)open);
                    im = spu_extract(spu_orx((vu)zi), 0); jm = spu_extract(spu_orx((vu)zj), 0);
                    for (jj = 0; jj <= jm; jj++) {
                        vf f0 = e0, f1 = e1, f2 = e2; vu inj = spu_andc(open, spu_cmpgt(spu_splats(jj), j1));
                        for (ii = 0; ii <= im; ii++) {
                            vu in = spu_andc(inj, spu_or(spu_cmpgt(spu_splats(ii), i1), (vu)spu_rlmaska((vi)spu_or(spu_or((vu)f0, (vu)f1), (vu)f2), -31)));          /* a negative one: outside */
                            hit = spu_or(hit, in); f0 = spu_sub(f0, uy); f1 = spu_sub(f1, wy); f2 = spu_sub(f2, ey); }
                        e0 = spu_add(e0, ux); e1 = spu_add(e1, wx); e2 = spu_add(e2, ex); } }
                bits = spu_extract(spu_gather(hit), 0); }
            for (j = 0; j < 4 && i + j < k; j++) if (bits >> (3 - j) & 1) { u32 a = 3 * (i + j), b; if (no == FULL) { if (flush(tri)) return KEEP; no = 0; } b = 3 * no; out[b] = p[a]; out[b + 1] = p[a + 1]; out[b + 2] = p[a + 2]; no++; } } }
    return nfl * FULL + no; }

/* mesh: from the short list in LS_OUT (t triangles, one piece) to the finished form: numbers the corners that are used, in the order of the memory, and calculates their places in the world with the roundings of the chip.
 * Returns its place in the ring; 0: no room in this picture; 1: the corners lie too far apart */
#define NMAP (8 * NPOS / 2)
/* The arithmetic of the chip's vertex unit, found by comparing six recorded sun maps of the real chip with all sensible ways (round.py): every product is rounded to the nearest 32 bit number; in a sum the smaller number
 * is first cut off half a step below the last place of the larger one, and the result is cut off, too */
#define MU(a, b) spu_roundtf(spu_mul(a, b))
static __attribute__((noinline)) vf add1(vf x, vf y) {
    vu a = (vu)x, b = (vu)y, ea = spu_and(spu_rlmask(a, -23), 255), eb = spu_and(spu_rlmask(b, -23), 255), e = spu_sel(ea, eb, spu_cmpgt(eb, ea)), o = spu_splats(1u << 24), k = spu_splats((1u << 24) - 2), m;
    vi l = spu_splats(-31), d = (vi)spu_sub(ea, e), f = (vi)spu_sub(eb, e), sa = spu_rlmaska((vi)a, -31), sb = spu_rlmaska((vi)b, -31), s;
    d = spu_sel(d, l, spu_cmpgt(l, d)); f = spu_sel(f, l, spu_cmpgt(l, f));
    a = spu_andc(spu_sel(o, spu_sl(a, 1), k), spu_cmpeq(ea, 0)); b = spu_andc(spu_sel(o, spu_sl(b, 1), k), spu_cmpeq(eb, 0));          /* 25 bits: one more than the numbers have */
    s = spu_add(spu_sub(spu_xor((vi)spu_rlmask(a, d), sa), sa), spu_sub(spu_xor((vi)spu_rlmask(b, f), sb), sb));
    sa = spu_rlmaska(s, -31); m = (vu)spu_sub(spu_xor(s, sa), sa);
    m = spu_andc(m, spu_rlmask(spu_splats(~0u), spu_sub(-24, (vi)spu_cntlz(m))));                                                    /* the first 24 bits */
    a = spu_add((vu)spu_convtf((vi)m, 0), spu_sl(spu_add(e, (u32)-151), 23));
    return (vf)spu_or(spu_andc(a, spu_cmpeq(m, 0)), spu_and((vu)s, 0x80000000u)); }
static COLD u32 mesh(u32 tri, u32 t, u32 pea, vf xs, const vf *rows) {
    u16 *o = (u16 *)LS_OUT, *m = (u16 *)LS_POS; u32 i, j, k, n, lo = 65535, hi = 0, nv = 0, r1, p, e, c0, no = 0; float *w = (float *)(LS_IDX + 0x400); const short *v = (const short *)LS_IDX;
    vd S = spu_extend(spu_splats(spu_extract(xs, 3))), A[3], B[3], C[3];
    for (i = 0; i < 3 * t; i++) { u32 a = o[i]; if (a < lo) lo = a; if (a > hi) hi = a; }
    n = hi - lo + 1; if (n > NMAP) return 1;
    for (i = 0; i < n; i++) m[i] = 0;
    for (i = 0; i < 3 * t; i++) m[o[i] - lo] = 1;
    for (i = 0; i < n; i++) if (m[i]) m[i] = ++nv;
    r1 = UNITS(6 * t); if (!(p = alloc(r1 + UNITS(12 * nv), tri, t))) return 0;
    i = p & 0xffff; if (i >= RA) i -= RA; c0 = 4 * (i + r1) - 1; e = addr(p);
    for (i = 0; i < 3 * t; i++) o[i] = c0 + m[o[i] - lo];
    ch(LS_OUT, e, UNIT * r1, PUT); e += UNIT * r1;
    spu_mtfpscr(spu_splats(0u));
    for (k = 0; k < 3; k++) { A[k] = spu_extend(spu_splats(spu_extract(rows[0], k))); B[k] = spu_extend(spu_splats(spu_extract(rows[1], k))); C[k] = spu_extend(spu_splats(spu_extract(rows[2], k))); }
    for (i = lo & ~1u; i <= hi; i += 128) {
        k = hi + 1 - i; if (k > 128) k = 128;
        get(LS_IDX, pea + 8 * i, 8 * ((k + 1) & ~1u));
        for (j = 0; j < k; j += 2) {                                       /* two corners side by side */
            u32 a = i + j, u0 = a >= lo && m[a - lo], u1 = a + 1 <= hi && m[a + 1 - lo]; vd X, Y, Z; vf T, G[3]; vi q;
            if (!(u0 | u1)) continue;
            q = *(const vi *)&v[4 * j];                                     /* x0y0 z0w0 x1y1 z1w1 */
            X = spu_extend(add1(MU(spu_extend(spu_convtf(spu_rlmaska(spu_shuffle(q, q, W4(0, 0, 2, 2)), -16), 0)), S), spu_splats(spu_extract(xs, 0))));
            Y = spu_extend(add1(MU(spu_extend(spu_convtf(spu_rlmaska(spu_sl(spu_shuffle(q, q, W4(0, 0, 2, 2)), 16), -16), 0)), S), spu_splats(spu_extract(xs, 1))));
            Z = spu_extend(add1(MU(spu_extend(spu_convtf(spu_rlmaska(spu_shuffle(q, q, W4(1, 1, 3, 3)), -16), 0)), S), spu_splats(spu_extract(xs, 2))));
            for (n = 0; n < 3; n++) { T = MU(Y, B[n]); T = add1(MU(X, A[n]), T); T = add1(MU(Z, C[n]), T); G[n] = add1(spu_splats(spu_extract(rows[3], n)), T); }
            if (u0) { w[no++] = spu_extract(G[0], 0); w[no++] = spu_extract(G[1], 0); w[no++] = spu_extract(G[2], 0); }
            if (u1) { w[no++] = spu_extract(G[0], 2); w[no++] = spu_extract(G[1], 2); w[no++] = spu_extract(G[2], 2); }
            if (no >= 516) {                                               /* 2064 bytes: 43 units away, the rest to the front */
                ch((u32)w, e, 2064, PUT); done(); e += 2064; for (n = 516; n < no; n++) w[n - 516] = w[n]; no -= 516; } } }
    if (no) ch((u32)w, e, UNIT * UNITS(4 * no), PUT);
    return p; }

static const vu F = { ~0u, ~0u, 0, 0xffff0000u };

#define HIT(e, no) t = spu_extract(e, 3) & 0xffff; p = spu_extract(e, 2); if (t == KEEP) { why(off, 3 << 16 | n / 3); return n; } if (!t || p >= tail) { if (t & WORLD) return W_(p, t & (WORLD - 1), n, ctx, cmd, pos); nhit++; nsave += n - 3 * t; *noff = addr(p) + 0x50000000; return 3 * t; }

#define W_ world_
/* not in the first set (or overwritten in the meantime): perhaps in the second one; otherwise make it, as far as the time of this picture allows */
static COLD u32 make(u32 n, u32 off, const vu *rows, const u32 *xs, vu *w, u32 *noff, vu h, vu key, u32 pos, u32 prog, u32 cull, u32 ctx, u32 *cmd) {
    u32 t = spu_extract(h, 3), i, k, r, p, d, old = ~0u, tri = n / 3, *s = (u32 *)LS_SEEN + (t & 1023), *s1 = (u32 *)LS_SEEN + (t >> 10 & 1023), c = spu_extract(h, 2) & ~127u; vu *w1 = (vu *)LS_TAB + 4 * ((t >> 16 ^ t >> 5) & (sets - 1)), *o = w;
    if (tri * 3 != n) return n;
    for (k = 0; k < 2; k++, w = w1) for (i = 0; i < 4; i++) {
        if (!spu_extract(spu_orx(spu_and(spu_xor(w[i], key), F)), 0)) { HIT(w[i], n) old = 0; o = w + i; goto found; }               /* or the old entry of the same thing: gets a new list */
        p = spu_extract(w[i], 2); if (p < tail) p = 0;                                                                         /* checked: empty places and lists that are written over go first, in both sets; then the oldest of all eight */
        if (p < old) { old = p; o = w + i; } }
found:
    if (!bt) return n;
    d = *s ^ c; if (d > 127) d = *s1 ^ c;
    if (d > 127) {                                                                                                           /* only things that have not moved for some pictures: the first time only a note with the time (one of two places) */
        if (pic & 1) s = s1;
        *s = c | tn; ch((u32)s & ~15u, poolA + OFF_SEEN + sel * 0x1000 + ((u32)s & ~15u) - LS_SEEN, 16, PUT); why(off, 5 << 16 | tri);
        if (++miss > 128 && !nhit) { done(); *(vu *)FLAG_LS = spu_splats(0u); }                                              /* nothing is known here: the light or the lamp moves in every picture. No more searching in this job */
        return n; }
    if (((tn - d) & 127) < WAIT) return n;
    if (tri > bt && bt != bt0) { bt = 0; why(off, 1 << 16 | tri); return n; }
    if (old > mid) { why(off, 2 << 16 | tri); return n; }                                                                    /* eight young ones: stays without. checked: the ring does not move for that any more, a place gets free when its set is forgotten */
    w = o; t = KEEP; bt = tri < bt ? bt - tri : 0; p = now; nfl = 0; full = 0;
    k = plain(prog);
    if (k && !spu_extract(spu_orx(spu_shuffle(spu_or(spu_or(rows[0], rows[1]), rows[2]), key, W4(3, 3, 3, 3))), 0) && spu_extract((vf)rows[3], 3) == 1.f)
        t = bake(off + 0xb0000000, tri, pos + 0xb0000000, *(const vf *)xs, (const vf *)rows, cull == 0x8000);
    if (full) return n;                                                                                                      /* checked: no room left in this picture, next time again */
    if (t != KEEP && t && t <= TMAX && !nfl && k == 2 && sel < 2 && cull == 0x8000 && (!sub || same(ctx))) {                      /* mesh: finished corners */
        p = mesh(tri, t, pos + 0xb0000000, *(const vf *)xs, (const vf *)rows);
        if (!p) { bt = 0; return n; }
        if (p != 1) { *w = spu_or(key, ((vu){ 0, 0, p, WORLD | t })); done(); ch((u32)w, tab + (u32)w, 16, PUTF); done(); return world_(p, t, n, ctx, cmd, pos); } }
    if (t != KEEP && 8 * t > 7 * tri) t = KEEP;                                                                              /* hardly shorter: the game's own list */
    if (t != KEEP && t) {                                                                                                    /* otherwise no list, only the age */
        r = UNITS(6 * (t - nfl * FULL));
        if (nfl) { p = bigp; off = bigea; alloc(0, tri, t); }
        else {
            if (r > bu && bu != bu0) { bt = 0; return n; }
            if (!(p = alloc(r, tri, t))) { bt = 0; return n; }
            bu = r < bu ? bu - r : 0; off = addr(p); }
        if (r) ch(LS_OUT, off + nfl * 6 * FULL, UNIT * r, PUT);
        *noff = off + 0x50000000; }
    *w = spu_or(key, ((vu){ 0, 0, p, t })); ch((u32)w, tab + (u32)w, 16, PUTF); done();       /* first the list, then the entry; the chip gets the command later than both */
    if (t == KEEP) return n;
    nhit++; nsave += n - 3 * t; return 3 * t; }

#undef W_
#define W_ world                          /* here the fast form */
/* n indices at off; returns the number of indices to draw (0: nothing left), *noff = where they are. All conditions are worked out side by side, the branches come at the end */
u32 look(u32 n, u32 off, const vu *rows, const vu *xs, u32 ctx, u32 *noff, u32 *cmd) {
    vu a0, a1, a2, a3, q, h, key, e, e0, e1, e2, e3, m0, m1, m2, m3, *w; u32 pos, prog, cull, t, p, rec, bad;
    *noff = off;
    if (__builtin_expect(first, 0)) newmap();
    rec = spu_extract(xs[3], 0) + 0x34; q = *(vu *)(rec & ~15u); pos = spu_extract(spu_rlqwbyte(q, rec), 0) + spu_extract(xs[2], 0);
    cull = spu_extract(*(vu *)(ctx + 1152), 2) & 0xc000; prog = spu_extract(*(vu *)(ctx + 1168), 0);
    /* corners 16 bit, all in main memory, corners and indices not in the command pools (nothing that is made anew in every picture) */
    bad = !on | (n > 0xffff) | ((spu_extract(xs[1], 1) & 0x103) != 1) | (~(off & pos) >> 31) | (((pos | ctx) & 15) != 0) | (pos - plo < plen) | (off - plo < plen) | (cull == 0xc000) | !cull;
    a0 = maph[0]; a1 = maph[1]; a2 = maph[2]; a3 = maph[3];
#define MIX(v, i) q = (v); a0 = nh(q, i, a0); a1 = nh(q, i + 1, a1); a2 = nh(q, i + 2, a2); a3 = nh(q, i + 3, a3);
    MIX(q, 6) MIX(rows[0], 0) MIX(rows[1], 1) MIX(rows[2], 2) MIX(rows[3], 3) MIX(xs[0], 4) MIX(((vu){ off, n | cull << 2, pos, prog }), 5)
    h = cross(a0, a1, a2, a3); key = spu_and(spu_shuffle(h, h, W4(0, 1, 2, 2)), F); t = spu_extract(h, 3); w = (vu *)LS_TAB + 4 * ((t ^ t >> 15) & (sets - 1));
    e0 = w[0]; e1 = w[1]; e2 = w[2]; e3 = w[3];
#define SAME(e) (vu)spu_shuffle(spu_cmpeq(spu_orx(spu_and(spu_xor(e, key), F)), 0), key, W4(0, 0, 0, 0))
    m0 = SAME(e0); m1 = SAME(e1); m2 = SAME(e2); m3 = SAME(e3); e = spu_sel(spu_sel(spu_sel(e0, e1, m1), e2, m2), e3, m3);        /* checked: exactly one of them, also when two jobs have written the same thing into two places */
    if (__builtin_expect(bad, 0)) { why(off, 4 << 16 | n / 3); return n; }
    if (__builtin_expect(spu_extract(spu_or(spu_or(m0, m1), spu_or(m2, m3)), 0) != 0, 1)) { HIT(e, n) }
    return make(n, off, rows, (const u32 *)xs, w, noff, h, key, pos, prog, cull, ctx, cmd); }
