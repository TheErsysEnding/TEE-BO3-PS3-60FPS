/* filt.c - runs inside the game's own drawing jobs (r_draw_depth, r_draw_lit_static_model) at the place where a finished piece of the
 * command list (at most 4 KB, whole commands) goes from the local store to the main memory (stub: job.S).
 * It follows the commands of the list. For every draw of rigid triangles it transforms the corners like the vertex programs do and writes a
 * new index list without the triangles that cannot show a single pixel: outside of the picture, back side, or no pixel centre inside the
 * box around the triangle. The order of the other triangles stays. The new list goes into the command memory of the same picture, the words
 * of the draw are changed in place (no command moves). Everything that is not known exactly stays as the game wrote it. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
typedef vector float vf; typedef vector unsigned int vu; typedef vector signed int vi; typedef vector unsigned char vb; typedef vector unsigned short vh;
#define IO 0x30000000u                       /* main memory the graphics chip can read starts here */
#define JOB 0x3f80                           /* the 128 bytes that describe the job (written by the job kernel); +48 = data of this picture */
#ifndef LIMIT
#define LIMIT 0x300000                       /* take no command memory behind this place */
#endif
#define FDS 0x3422080u                       /* 1997400 + 1a8ac80: the two picture blocks take turns, so this minus our block = block of the picture before */
#define NOTE 0x36f000                        /* 128 bytes at the end of each of the two command memories: pieces taken by our lists in its last picture, one word per kind of list. Everybody takes pieces of 16 KB, the last one ends at 36c000; behind 36fa80 other parts have their places */
#define ROOM 0x32c000                        /* game + our lists together shall end here (stays below shadow's 32fb00 cutoff with world form c0000) */
#define TOP 0x39f00000u                      /* end of the mapped main memory */
#define RING 2048                            /* corners in the window (power of two) */
#define PI 768                               /* indices per piece (a multiple of 48) */
#define IBS 8192                             /* buffer for indices */
#define NP 16                                /* pieces in work */
#define AH 8                                 /* pieces ahead, one transfer group each */
#define ND 74                                /* draws per round (4 KB of commands hold 73) */
#ifndef SPARE
#define SPARE 48                             /* corners loaded for nothing at most, per draw that is joined */
#endif
#define NM 24                                /* matrices per round */
#define OUTH 1024                            /* a half of the output buffer is sent from this size on */
#ifndef ON
#define ON 13
#endif
/* mark; switch: 1 = depth pass and weapon (lists 29, 30), 4 = fixed models (1, 8), 8 = walls (0, 7), 40 (hex) = only when the chip is late (see idle), 2 = count; smallest draw (indices); end of the command memory; address of the counters (128 bytes); 0; 0; 1 = the second part of the program is there */
volatile u32 head[8] __attribute__((section(".head"), aligned(16))) = { 0x0de715f1, ON, 3, LIMIT, 0, 0, 0, 0 };
enum { GET = 0x40, PUT = 0x20, PUTF = 0x22, GETLLAR = 0xd0, PUTLLC = 0xb4 };
enum { T_IDX = 1, T_POS = 9, T_OUT = 17, T_CMD = 19 };                          /* transfer groups */
static inline void dma(const void *ls, u32 ea, u32 n, u32 tag, u32 c) { spu_writech(MFC_LSA, (u32)ls); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, ea); spu_writech(MFC_Size, n); spu_writech(MFC_TagID, tag); spu_writech(MFC_Cmd, c); }
static inline void done(u32 m) { spu_writech(MFC_WrTagMask, m); spu_writech(MFC_WrTagUpdate, 2); (void)spu_readch(MFC_RdTagStat); }

struct mat { vf a, b, c, d, e; };                                               /* corner (x y z 1) -> x, y (window from the middle, times w), w; e = { tolerance: error of a corner E, E * K0, error per unit of the corner (float corners), smallest w } */
struct draw { u32 *c; u32 ea, n, vb; u16 m, nw; u8 fl, jn; u16 swp; u32 la, lo, t; } __attribute__((aligned(16)));          /* fl: 1 = 16 bytes per corner (float), 4 = back sides are not drawn; jn = same corners and matrix as the draw before, indices follow directly */
struct piece { u8 *ip; struct draw *d; u32 n, nd, lo, hi, low, ie, tag, is; u16 s0, n0, s1, n1; u8 first, last, wide, seen; } __attribute__((aligned(16)));
static vf ring[RING] __attribute__((aligned(128)));                             /* corners: raw, later { x, y, tolerance, - }, x and y in pixels + 2048, pixel centres at whole numbers from 2049 on */
static u8 ib[IBS] __attribute__((aligned(128)));
static u8 out[2][OUTH + PI * 2 + 256] __attribute__((aligned(128)));          /* filled up to OUTH + 112 when the longest piece (2 * PI) begins, 48 bytes more are written behind the last index */
static struct mat mt[NM]; static struct draw dt[ND]; static struct piece pt[NP]; static u8 line[128] __attribute__((aligned(128)));
static vu mk[PI / 12 + 8];                                                      /* 4 bits (first word) per 4 triangles of the piece: 1 = stays */
static vf C[24], cam[4]; static vu tmpq[1]; static vu lows[2];
static struct { u32 ea, ok; } pg[32];
static u32 st[16];
/* state of the list; comes with the code, so it is fresh for every job. Every number has 16 bytes of its own, that makes short and fast code */
#define VAR(t, n, v) static t n __attribute__((section(".data"), aligned(16))) = v;
VAR(u32, S_fresh, 1) VAR(u32, S_on, 0) VAR(u32, S_valid, 0) VAR(u32, S_dirty, 1) VAR(u32, S_camd, 1) VAR(u32, S_prog, 0) VAR(u32, S_npg, 0) VAR(u32, S_dead, 0) VAR(u32, S_pos, 0) 
VAR(u32, S_cap, 0) VAR(u32, S_got, 0) VAR(u32, S_nd, 0) VAR(u32, S_nm, 0) VAR(u32, S_h, 0) VAR(u32, S_fd, 0) VAR(u32, S_pool, 0) VAR(u32, S_o, 0) VAR(u32, S_oe, 0)
VAR(u32, S_half, 0) VAR(u32, S_swp, 0) VAR(u32, S_base, 0) VAR(u32, S_curm, 0) VAR(u32, S_full, 0) VAR(u32, S_chk, 1) VAR(u32, S_ok, 0) VAR(u32, S_sz, 8) VAR(u32, S_fl, 0) VAR(u32, S_off, 0) VAR(u32, S_low, 0) VAR(u32, S_top, 0) VAR(float, S_cx, 0) VAR(float, S_cy, 0) VAR(float, S_k0, 0) VAR(float, S_kw, 0) VAR(float, S_vw, 0) VAR(float, S_vh, 0) VAR(float, S_zn, 0)
static float S_v[8] __attribute__((aligned(16)));
static u32 S_w[16] __attribute__((section(".data"), aligned(16))) = { ~0u, 0, 0, 0, ~0u, 0, 0, 0, 0, 0, ~0u, 0, 0, 0, 0, 0 };   /* see wl[]. AA, cull, window place, polygon mode: unknown until the list has set them (every list does so in its first piece); base, restart, instance divider: 0 as the chip starts, nobody writes them in these lists */

#define P(a, b, c, d) (vb){ a, a + 1, a + 2, a + 3, b, b + 1, b + 2, b + 3, c, c + 1, c + 2, c + 3, d, d + 1, d + 2, d + 3 }
#define SPL(k) P(4 * k, 4 * k, 4 * k, 4 * k)
#define SH(a, b, ...) spu_shuffle(a, b, (__VA_ARGS__))
static const vb count16 = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 };
#define SHIFT(n) (vb)spu_add((vu)count16, spu_splats((u32)(n) * 0x01010101u))              /* pattern: 16 bytes from place n of two pieces */
#define ABS(x) (vf)spu_and((vu)(x), spu_splats(0x7fffffffu))
#define MAXV(a, b) spu_sel(a, b, spu_cmpgt(b, a))
#define MINV(a, b) spu_sel(a, b, spu_cmpgt(a, b))
#define COLD __attribute__((noinline, optimize("Os")))
static inline float fmaxs(float a, float b) { return a > b ? a : b; }
static inline float fabss(float a) { return a < 0 ? -a : a; }

/* ---- command memory of the picture ---- */
static COLD u32 kind(void) { u32 k = *(u8 *)(JOB + 60); return k < 29 ? *(u8 *)(JOB + 67) : k; }          /* number of the list: r_draw_depth has it here; the other jobs have an address there and the list 7 bytes behind */
static COLD void cmd(const void *ls, u32 ea, u32 n, u32 c) { dma(ls, ea, n, T_CMD, c); done(1 << T_CMD); }
static COLD int word2(u32 ea) { cmd(tmpq, ea, 16, GET); return spu_extract(tmpq[0], 2); }
/* does the chip wait for us? The drawing thread counts (part late.S, word 2 behind the note, one number per command memory): the picture begins and the chip has already finished everything before it: one more, else 0.
 * From 4 on (8 pictures) our work brings nothing, then it would only cost time of the SPEs */
#define LATE (NOTE + 128)
static COLD int idle(void) { return word2(word2(FDS - S_fd + 0xca500) + LATE) > 3; }
/* takes n bytes (multiple of 16 KB), returns the place or ~0. The memory is shared with all commands of the picture; when it is full the game's own lists lose their end. Most of our lists are made before the last jobs of the game ask,
 * so the counter alone does not protect them: every job has a limit (20, 12 or 4 pieces, 56 for all jobs together), and the limits shrink when the picture before left less than 64 pieces beside our lists */
static COLD u32 grab(u32 n) {
    u32 k = kind() & 31, o; vu q;
    if (!S_pool) {
        int b, i; q = spu_splats(0u); S_pool = word2(S_fd + 0xca500); b = (int)(ROOM - word2(FDS - S_fd + 0xda260)) >> 14; cmd(line, word2(FDS - S_fd + 0xca500) + NOTE, 128, GET);
        for (i = 0; i < 128; i += 16) q = spu_add(q, *(vu *)(line + i));
        q = spu_add(q, spu_rlqwbyte(q, 8)); q = spu_add(q, spu_rlqwbyte(q, 4)); o = spu_extract(q, 0); if (o <= 64) b += o;                       /* a larger number is not ours */
        if (b > 64) b = 64; if (b < 0) b = 0; S_cap = (k == 29 ? 20 : k == 1 ? 12 : 4) * b >> 6;
    }
    o = ~0u;
    if (S_got + (n >> 14) <= S_cap) {
        for (;;) {                                                              /* the counter = word 2 of piece 6 of its line (S_fd is a multiple of 128) */
            dma(line, S_fd + 0xda200, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); q = ((vu *)line)[6]; o = spu_extract(q, 2); if (o + n > head[3]) { o = ~0u; break; }
            ((vu *)line)[6] = spu_insert(o + n, q, 2); spu_dsync(); dma(line, S_fd + 0xda200, 128, 0, PUTLLC); if (!(spu_readch(MFC_RdAtomicStat) & 1)) { o += S_pool; S_got += n >> 14; break; }
        }
    }
    tmpq[0] = spu_splats(S_got); cmd((u32 *)tmpq + (k & 3), S_pool + NOTE + 4 * k, 4, PUT); return o;
}
/* ---- output: a stream of index lists. S_o = next free byte in out[S_half]; the first byte not sent yet lies at out[S_half] + (S_base & 127) and belongs to the address S_base (multiple of 16) */
static inline u32 eaof(void) { return S_base + (S_o - (u32)out[S_half] - (S_base & 127)); }
static void swap(int all) {                                                     /* sends what is complete and goes on in the other half */
    u8 *b = out[S_half]; u32 s = S_base & 127, e = S_o - (u32)b, n = (all ? e + 15 : e) & ~15u; vb rest = *(vb *)(b + (e & ~15u));
    if (n > s) dma(b + s, S_base, n - s, T_OUT + S_half, PUT);
    S_base += n - s; S_half ^= 1; S_swp++; done(1 << (T_OUT + S_half)); b = out[S_half] + (S_base & 127); *(vb *)b = rest; S_o = (u32)b + (all ? 0 : e & 15);
}
/* words of a drawing command for n indices at address a: the first part ends at a border of 128 bytes, then 256 each (rule of the game's own library) */
static inline u32 parts(u32 a, u32 n) { u32 r = ((0u - a) & 127) >> 1; if (!r || r >= n) r = 256; return n <= r ? 1 : 1 + ((n - r + 255) >> 8); }
static int begin(struct draw *d, u32 m) {                                       /* place for the new list of a draw, at most m indices */
    u32 a, z; S_o = (S_o + 15) & ~15u; a = eaof(); z = parts(a, m) > d->nw ? (0u - a) & 127 : 0;
    if (__builtin_expect(a + z + 2 * m + 16 > S_oe, 0)) {
        u32 n = (2 * m + 16 + 16383) & ~16383u, g; if (S_oe) swap(1); g = grab(n); if (g == ~0u) { S_full = 1; S_oe = 0; st[9]++; return 0; }
        S_base = g; S_oe = g + n; S_o = (u32)out[S_half] + (g & 127); a = g; z = 0; if (parts(a, m) > d->nw) { S_full = 1; return 0; }      /* the memory always starts at a multiple of 128 */
    }
    S_o += z; d->la = a + z; d->lo = S_o; d->swp = S_swp; return 1;
}
static COLD void clear(struct draw *d) { u32 k, e = 10 + d->nw, *c = d->c; for (k = 0; k < e && ((u32)&c[k] & 15); k++) c[k] = 0; for (; k + 4 <= e; k += 4) *(vu *)&c[k] = spu_splats(0u); for (; k < e; k++) c[k] = 0; st[5]++; }
static void words(struct draw *d, u32 n) {                                      /* new words for the draw: n indices at d->la */
    u32 a = d->la, k = 8, f = 0, r, *c = d->c, e = 10 + d->nw; c[3] = a - IO; r = ((0u - a) & 127) >> 1; if (!r || r >= n) r = 256;
    while (n) { if (r > n) r = n; c[k++] = (r - 1) << 24 | f; f += r; n -= r; r = 256; }
    if (k == e - 2) return; c[7] = 0x40001824 | (k - 8) << 18; c[k++] = 0x41808; while (k < e) c[k++] = 0;
}
/* ---- corners ---- */
static void trans(const struct mat *m, vf *o, u32 n, int flt) {                 /* n corners (multiple of 4): raw data at the end of the place (whole numbers) or in place (float) -> { x, y, tolerance, - } */
    const vb s0 = SPL(0), s1 = SPL(1), s2 = SPL(2), s3 = SPL(3); const vb x01 = P(0, 16, 4, 20), x23 = P(8, 24, 12, 28), e0 = P(0, 4, 16, 16), e1 = P(8, 12, 20, 20), e2 = P(0, 4, 24, 24), e3 = P(8, 12, 28, 28);
    const vf ax = SH(m->a, m->a, s0), ay = SH(m->a, m->a, s1), aw = SH(m->a, m->a, s2), bx = SH(m->b, m->b, s0), by = SH(m->b, m->b, s1), bw = SH(m->b, m->b, s2), cx = SH(m->c, m->c, s0), cy = SH(m->c, m->c, s1), cw = SH(m->c, m->c, s2), dx = SH(m->d, m->d, s0), dy = SH(m->d, m->d, s1), dw = SH(m->d, m->d, s2);
    const vf E = SH(m->e, m->e, s0), EK = SH(m->e, m->e, s1), EF = SH(m->e, m->e, s2), wmin = SH(m->e, m->e, s3), one = spu_splats(1.f), ox = spu_splats(S_cx), oy = spu_splats(S_cy), m0 = spu_splats(1.f / 64), big = spu_splats(1e9f), zero = spu_splats(0.f); const vu sign = spu_splats(0x80000000u);
    /* behind or near the eye: r = 0 and a tolerance larger than everything */
#define ONE4(x, y, z, o, EE, EEK, WM) { \
        vf X = spu_madd(z, cx, spu_madd(y, bx, spu_madd(x, ax, dx))), Y = spu_madd(z, cy, spu_madd(y, by, spu_madd(x, ay, dy))), W = spu_madd(z, cw, spu_madd(y, bw, spu_madd(x, aw, dw))), r = spu_re(W), t, u, v; vu near = spu_cmpgt(WM, W); \
        r = spu_madd(spu_nmsub(W, r, one), r, r); r = spu_sel(r, zero, near); X = spu_mul(X, r); Y = spu_mul(Y, r); t = spu_add((vf)spu_andc((vu)X, sign), (vf)spu_andc((vu)Y, sign)); t = spu_madd(spu_madd(t, EE, EEK), r, m0); t = spu_sel(t, big, near); X = spu_add(X, ox); Y = spu_add(Y, oy); \
        u = SH(X, Y, x01); v = SH(X, Y, x23); (o)[0] = SH(u, t, e0); (o)[1] = SH(u, t, e1); (o)[2] = SH(v, t, e2); (o)[3] = SH(v, t, e3); }
    if (!flt) {
        const vb px = { 0, 1, 128, 128, 8, 9, 128, 128, 16, 17, 128, 128, 24, 25, 128, 128 }, py = { 2, 3, 128, 128, 10, 11, 128, 128, 18, 19, 128, 128, 26, 27, 128, 128 }, pz = { 4, 5, 128, 128, 12, 13, 128, 128, 20, 21, 128, 128, 28, 29, 128, 128 };
        const vb *q = (const vb *)(o + n) - (n >> 1);
#define RAW(k, x, y, z) vf x = spu_convtf((vi)SH(q[2 * k], q[2 * k + 1], px), 16), y = spu_convtf((vi)SH(q[2 * k], q[2 * k + 1], py), 16), z = spu_convtf((vi)SH(q[2 * k], q[2 * k + 1], pz), 16)
        for (; n >= 16; n -= 16, q += 8, o += 16) { RAW(0, xa, ya, za); RAW(1, xb, yb, zb); RAW(2, xc, yc, zc); RAW(3, xd, yd, zd); ONE4(xa, ya, za, o, E, EK, wmin) ONE4(xb, yb, zb, o + 4, E, EK, wmin) ONE4(xc, yc, zc, o + 8, E, EK, wmin) ONE4(xd, yd, zd, o + 12, E, EK, wmin) }
        if (n & 8) { RAW(0, xa, ya, za); RAW(1, xb, yb, zb); ONE4(xa, ya, za, o, E, EK, wmin) ONE4(xb, yb, zb, o + 4, E, EK, wmin) q += 4; o += 8; }
        if (n & 4) { RAW(0, x, y, z); ONE4(x, y, z, o, E, EK, wmin) }
    } else { const vf k0 = spu_splats(S_k0); for (; n; n -= 4, o += 4) {
        vf u0 = SH(o[0], o[1], x01), u1 = SH(o[2], o[3], x01), v0 = SH(o[0], o[1], x23), v1 = SH(o[2], o[3], x23), x = SH(u0, u1, P(0, 4, 16, 20)), y = SH(u0, u1, P(8, 12, 24, 28)), z = SH(v0, v1, P(0, 4, 16, 20)), p = spu_madd(spu_add(spu_add(ABS(x), ABS(y)), ABS(z)), EF, E), pk = spu_mul(p, k0), pw_ = spu_mul(p, spu_splats(64.f)); pw_ = MAXV(pw_, wmin);
        ONE4(x, y, z, o, p, pk, pw_) } }
}
/* ---- triangles ---- */
#define B6(k) 6 * k, 6 * k + 1, 6 * k + 2, 6 * k + 3, 6 * k + 4, 6 * k + 5
#define Z2 128, 128
#define Z6 Z2, Z2, Z2
/* which bytes stay when the triangles with the bits of the number stay (8 = first of four) */
static const vb keep4[16][2] = {
#define K0_ { { Z6, Z6, Z2, Z2 }, { Z6, Z6, Z2, Z2 } }
#define K1_(a) { { B6(a), Z6, Z2, Z2 }, { Z6, Z6, Z2, Z2 } }
#define K2_(a, b) { { B6(a), B6(b), Z2, Z2 }, { Z6, Z6, Z2, Z2 } }
#define K3_(a, b, c) { { B6(a), B6(b), 6 * c, 6 * c + 1, 6 * c + 2, 6 * c + 3 }, { 6 * c + 4, 6 * c + 5, Z6, Z6, Z2 } }
    K0_, K1_(3), K1_(2), K2_(2, 3), K1_(1), K2_(1, 3), K2_(1, 2), K3_(1, 2, 3), K1_(0), K2_(0, 3), K2_(0, 2), K3_(0, 2, 3), K2_(0, 1), K3_(0, 1, 3), K3_(0, 1, 2),
    { { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 }, { 16, 17, 18, 19, 20, 21, 22, 23, Z6, Z2 } } };
/* which of the n triangles of a piece can show a pixel -> mk[]. ip = first index (any even address), off = place of corner 0 in the window, back = back sides are not drawn.
 * Every corner may lie anywhere within its tolerance t: box = smallest x - t .. largest x + t; no pixel centre (whole number 2049 .. 2048 + width) inside, the same for y: nothing to see.
 * Area: when the corners move by t, twice the area changes by at most 2 t (2 width + 2 height of the box of the three points) / 2 + 8 t t = 2 t (width + height of the widened box). */
static void masks(const u8 *ip, int n, u32 off, int back) {
    const vb al = SHIFT((u32)ip & 15); const vh ad = spu_splats((u16)off), ma = spu_splats((u16)(RING - 1)); vu *k = mk;
    const vb x01 = P(0, 16, 4, 20), lo = P(0, 4, 16, 20), hi = P(8, 12, 24, 28), z0 = P(8, 24, 8, 24), z1 = P(8, 24, 8, 24), z2 = P(0, 4, 16, 20);
    const vf left = spu_splats(2049.f), right = spu_splats(2048.f + S_vw), low = spu_splats(2048.f + S_vh), cf = spu_splats(back ? 2.f : 1e20f), zero = spu_splats(0.f); const vu fl = spu_splats(~4095u);
    const vb *q = (const vb *)((u32)ip & ~15u); vb qc = q[0];
#define V_(i, k) (*(const vf *)((u32)ring + spu_extract(i, k)))
#define FOUR(a0, b0, c0, a1, b1, c1, a2, b2, c2, a3, b3, c3, KK) { \
        vf a0_ = a0, a1_ = a1, a2_ = a2, a3_ = a3, b0_ = b0, b1_ = b1, b2_ = b2, b3_ = b3, c0_ = c0, c1_ = c1, c2_ = c2, c3_ = c3, p, r, s, ax, ay, am, bx, by, bm, cx, cy, cm, d, w, xl, xh, yl, yh; vu g, h; \
        p = SH(a0_, a1_, x01); r = SH(a2_, a3_, x01); s = SH(SH(a0_, a1_, z0), SH(a2_, a3_, z1), z2); ax = SH(p, r, lo); ay = SH(p, r, hi); am = s; \
        p = SH(b0_, b1_, x01); r = SH(b2_, b3_, x01); s = SH(SH(b0_, b1_, z0), SH(b2_, b3_, z1), z2); bx = SH(p, r, lo); by = SH(p, r, hi); bm = s; \
        p = SH(c0_, c1_, x01); r = SH(c2_, c3_, x01); s = SH(SH(c0_, c1_, z0), SH(c2_, c3_, z1), z2); cx = SH(p, r, lo); cy = SH(p, r, hi); cm = s; \
        am = MAXV(am, bm); am = MAXV(am, cm); \
        g = spu_cmpgt(ax, bx); xl = spu_sel(ax, bx, g); xh = spu_sel(bx, ax, g); xl = MINV(xl, cx); xh = MAXV(xh, cx); \
        g = spu_cmpgt(ay, by); yl = spu_sel(ay, by, g); yh = spu_sel(by, ay, g); yl = MINV(yl, cy); yh = MAXV(yh, cy); \
        xl = spu_sub(xl, am); xh = spu_add(xh, am); yl = spu_sub(yl, am); yh = spu_add(yh, am); \
        bx = spu_sub(bx, ax); by = spu_sub(by, ay); cx = spu_sub(cx, ax); cy = spu_sub(cy, ay); d = spu_msub(bx, cy, spu_mul(by, cx)); w = spu_add(spu_sub(xh, xl), spu_sub(yh, yl)); d = spu_madd(w, spu_mul(am, cf), d); \
        g = spu_or(spu_or(spu_cmpgt(left, xh), spu_cmpgt(xl, right)), spu_or(spu_cmpgt(left, yh), spu_cmpgt(yl, low))); \
        h = spu_and(spu_cmpgt((vf)spu_and((vu)xh, fl), xl), spu_cmpgt((vf)spu_and((vu)yh, fl), yl)); KK = spu_gather(spu_andc(spu_and(h, spu_cmpgt(d, zero)), g)); }
#define ADR(a, e, o) vu a##_ = (vu)spu_and(spu_add((vh)a, ad), ma), e = spu_rlmask(a##_, -12), o = spu_sl(a##_, 4)
    for (; n > 8; n -= 16) {
        vb q1 = q[1], q2 = q[2], q3 = q[3], q4 = q[4], q5 = q[5], q6 = q[6], a = SH(qc, q1, al), b = SH(q1, q2, al), c = SH(q2, q3, al), d = SH(q3, q4, al), e = SH(q4, q5, al), f = SH(q5, q6, al); q += 6; qc = q6;
        ADR(a, ae, ao); ADR(b, be, bo); ADR(c, ce, co); ADR(d, de, d0); ADR(e, ee, eo); ADR(f, fe, fo);
        FOUR(V_(ae, 0), V_(ao, 0), V_(ae, 1), V_(ao, 1), V_(ae, 2), V_(ao, 2), V_(ae, 3), V_(ao, 3), V_(be, 0), V_(bo, 0), V_(be, 1), V_(bo, 1), k[0])
        FOUR(V_(be, 2), V_(bo, 2), V_(be, 3), V_(bo, 3), V_(ce, 0), V_(co, 0), V_(ce, 1), V_(co, 1), V_(ce, 2), V_(co, 2), V_(ce, 3), V_(co, 3), k[1])
        FOUR(V_(de, 0), V_(d0, 0), V_(de, 1), V_(d0, 1), V_(de, 2), V_(d0, 2), V_(de, 3), V_(d0, 3), V_(ee, 0), V_(eo, 0), V_(ee, 1), V_(eo, 1), k[2])
        FOUR(V_(ee, 2), V_(eo, 2), V_(ee, 3), V_(eo, 3), V_(fe, 0), V_(fo, 0), V_(fe, 1), V_(fo, 1), V_(fe, 2), V_(fo, 2), V_(fe, 3), V_(fo, 3), k[3])
        k += 4;
    }
    for (; n > 0; n -= 8) {
        vb q1 = q[1], q2 = q[2], q3 = q[3], a = SH(qc, q1, al), b = SH(q1, q2, al), c = SH(q2, q3, al); q += 3; qc = q3;
        ADR(a, ae, ao); ADR(b, be, bo); ADR(c, ce, co);
        FOUR(V_(ae, 0), V_(ao, 0), V_(ae, 1), V_(ao, 1), V_(ae, 2), V_(ao, 2), V_(ae, 3), V_(ao, 3), V_(be, 0), V_(bo, 0), V_(be, 1), V_(bo, 1), k[0])
        FOUR(V_(be, 2), V_(bo, 2), V_(be, 3), V_(bo, 3), V_(ce, 0), V_(co, 0), V_(ce, 1), V_(co, 1), V_(ce, 2), V_(co, 2), V_(ce, 3), V_(co, 3), k[1])
        k += 2;
    }
}
/* copies the triangles with a bit in k[] to the output; ip = first index, n groups of 4 triangles */
static void pack(const u8 *ip, const vu *k, int n) {
    const vb al = SHIFT((u32)ip & 15), b8 = P(8, 12, 16, 20), cnt = { 0, 6, 6, 12, 6, 12, 12, 18, 6, 12, 12, 18, 12, 18, 18, 24 }; const vb *q = (const vb *)((u32)ip & ~15u); vb qc = q[0]; u32 o = S_o; vb acc = spu_andc(*(vb *)(o & ~15u), (vb)spu_rlmaskqwbyte(spu_splats(~0u), -(int)(o & 15)));
#define PUT4(sa, sb, KK) { u32 k_ = spu_extract(KK, 0), f_ = o & 15, n_ = spu_extract(spu_rlqwbyte((vu)cnt, k_), 0) >> 24; const vb *t_ = (const vb *)((u32)keep4 + (k_ << 5)); vb y0 = SH(sa, sb, t_[0]), y1 = SH(sa, sb, t_[1]); vb *z_ = (vb *)(o & ~15u); \
        z_[0] = spu_or(acc, spu_rlmaskqwbyte(y0, -(int)f_)); z_[1] = spu_or(spu_slqwbyte(y0, 16 - f_), spu_rlmaskqwbyte(y1, -(int)f_)); z_[2] = spu_slqwbyte(y1, 16 - f_); o += n_; acc = *(vb *)(o & ~15u); }
    for (; n > 1; n -= 2, k += 2) { vb q1 = q[1], q2 = q[2], q3 = q[3], a = SH(qc, q1, al), b = SH(q1, q2, al), c = SH(q2, q3, al), sb = SH(b, c, b8), sc = spu_slqwbyte(c, 8); q += 3; qc = q3; PUT4(a, b, k[0]) PUT4(sb, sc, k[1]) }
    if (n) { vb q1 = q[1], q2 = q[2], a = SH(qc, q1, al), b = SH(q1, q2, al); PUT4(a, b, k[0]) }
    S_o = o;
}
static inline u32 count(const vu *k, u32 n) { vu s = spu_splats(0u); for (; n; n--) s = spu_add(s, (vu)spu_cntb((vb)*k++)); return spu_extract(s, 0); }
static void whole(struct draw *d, const u8 *ip, u32 t0) {                       /* a draw that lies completely in this piece, from triangle t0 on */
    u32 n = d->t, t1, g0, g1, s; vu keep, *k = mk; t1 = t0 + n - 1; g0 = t0 >> 2; g1 = t1 >> 2; keep = k[g1]; k[g1] = spu_and(keep, spu_promote(15u << (3 - (t1 & 3)), 0)); k[g0] = spu_and(k[g0], spu_promote(15u >> (t0 & 3), 0));
    s = count(&k[g0], g1 - g0 + 1); st[2] += n; st[3] += s;
    if (s == n) st[4]++; else if (!s) clear(d); else if (begin(d, 3 * s)) { pack(ip + 24 * g0, &k[g0], g1 - g0 + 1); words(d, 3 * s); if (S_o - (u32)out[S_half] >= OUTH) swap(0); }
    k[g1] = keep;
}
/* ---- pieces: fill = send for the indices, scan = which corners, send for them, work = corners and triangles ---- */
VAR(u32, pf, 0) VAR(u32, ps, 0) VAR(u32, pw, 0) VAR(u32, fdr, 0) VAR(u32, fpo, 0) VAR(u32, ih, 0) VAR(u32, it, 0)
static int fill(void) {
    struct draw *d = &dt[fdr]; struct piece *p; u32 n, ea, x, len, pos, k = 1, last; if (fdr == S_nd) return 0;
    n = d->n - fpo; last = n <= PI; if (!last) n = PI; else if (!fpo) while (fdr + k < S_nd && dt[fdr + k].jn && n + dt[fdr + k].n <= PI) n += dt[fdr + k++].n;
    ea = d->ea + 2 * fpo; x = ea & 15; len = ((x + 2 * n + 15) & ~15u) + 48; pos = ih; if ((pos & (IBS - 1)) + len > IBS) pos = (pos + IBS - 1) & ~(IBS - 1u);
    if (pos + len - it > IBS) return 0;
    p = &pt[pf & (NP - 1)]; p->ip = ib + (pos & (IBS - 1)) + x; p->d = d; p->n = n; p->nd = k; p->first = fpo == 0; p->last = last; p->wide = p->seen = 0; p->tag = T_IDX + (pf & 7); p->is = ih; p->ie = ih = pos + len; dma(p->ip - x, ea - x, len - 48, T_IDX + (pf & 7), GET);
    pf++; if (last) { fdr += k; fpo = 0; } else fpo += n; return 1;
}
static void range(struct piece *p, const u8 *ip, u32 n) {                       /* smallest and largest corner number of n indices */
    u32 a = (u32)ip & 15, k = n >> 3, r = n & 7; const vh *q = (const vh *)((u32)ip & ~15u); vb al = SHIFT(a); vh q0 = *q++, q1, v, l = spu_splats((u16)0xffff), h = spu_splats((u16)0);
    if (k >= 4) { vh l1 = l, h1 = h, v1, v2, v3, q2, q3, q4; for (; k >= 4; k -= 4) { q1 = q[0]; q2 = q[1]; q3 = q[2]; q4 = q[3]; q += 4; v = SH(q0, q1, al); v1 = SH(q1, q2, al); v2 = SH(q2, q3, al); v3 = SH(q3, q4, al); q0 = q4;
        { vu g = (vu)spu_cmpgt(v, v1), f = (vu)spu_cmpgt(v2, v3); vh mn = spu_sel(v, v1, (vh)g), mx = spu_sel(v1, v, (vh)g), m2 = spu_sel(v2, v3, (vh)f), x2 = spu_sel(v3, v2, (vh)f); l = spu_sel(l, mn, spu_cmpgt(l, mn)); h = spu_sel(h, mx, spu_cmpgt(mx, h)); l1 = spu_sel(l1, m2, spu_cmpgt(l1, m2)); h1 = spu_sel(h1, x2, spu_cmpgt(x2, h1)); } }
        l = spu_sel(l, l1, spu_cmpgt(l, l1)); h = spu_sel(h, h1, spu_cmpgt(h1, h)); }
    for (; k; k--) { q1 = *q++; v = SH(q0, q1, al); q0 = q1; l = spu_sel(l, v, spu_cmpgt(l, v)); h = spu_sel(h, v, spu_cmpgt(v, h)); }
    if (r) { vh f; q1 = *q; v = SH(q0, q1, al); f = SH(v, v, (vb)spu_splats((u16)0x0001)); v = spu_sel(f, v, (vh)spu_maskh(0xff00u >> r & 0xff)); l = spu_sel(l, v, spu_cmpgt(l, v)); h = spu_sel(h, v, spu_cmpgt(v, h)); }
    v = spu_rlqwbyte(l, 8); l = spu_sel(l, v, spu_cmpgt(l, v)); v = spu_rlqwbyte(l, 4); l = spu_sel(l, v, spu_cmpgt(l, v)); v = spu_rlqwbyte(l, 2); l = spu_sel(l, v, spu_cmpgt(l, v)); p->lo = spu_extract(l, 0);
    v = spu_rlqwbyte(h, 8); h = spu_sel(h, v, spu_cmpgt(v, h)); v = spu_rlqwbyte(h, 4); h = spu_sel(h, v, spu_cmpgt(v, h)); v = spu_rlqwbyte(h, 2); h = spu_sel(h, v, spu_cmpgt(v, h)); p->hi = spu_extract(h, 0);
}
static void getc(struct draw *d, u32 from, u32 slot, u32 n, u32 tag) {          /* corners from.. into the window; whole numbers into the upper half of their place, float in place */
    if (d->fl & 1) { u32 ea = d->vb + 16 * from; u8 *l = (u8 *)&ring[slot]; for (n *= 16; n > 16384; n -= 16384, ea += 16384, l += 16384) dma(l, ea, 16384, tag, GET); dma(l, ea, n, tag, GET); }
    else dma((u8 *)&ring[slot + n] - 8 * n, d->vb + 8 * from, 8 * n, tag, GET);
}
static int scan(void) {
    struct piece *p = &pt[ps & (NP - 1)]; struct draw *d = p->d; u32 sh = d->fl & 1 ? 4 : 3, off = S_off, low = S_low, from = S_top, end, k, t = T_POS + (ps & 7), nh; vu v;
    if (!p->seen) {
        done(1 << p->tag); p->seen = 1; range(p, p->ip, d->n - (p->first && p->last ? 0 : d->n - p->n));
        if (p->nd > 1) { u32 lo = p->lo, hi = p->hi, sum = hi - lo + 1 + SPARE, n = d->n, i, l, h; for (i = 1; i < p->nd; i++) { range(p, p->ip + 2 * n, d[i].n); l = p->lo < lo ? p->lo : lo; h = p->hi > hi ? p->hi : hi; sum += p->hi - p->lo + 1 + SPARE; if (h - l + 1 > sum) break; lo = l; hi = h; n += d[i].n; }
            p->lo = lo; p->hi = hi; if (i < p->nd) { u32 j; for (j = pf; j != ps + 1; j--) pt[j & (NP - 1)] = pt[(j - 1) & (NP - 1)]; pf++; pt[j & (NP - 1)] = *p; { struct piece *q = &pt[j & (NP - 1)]; q->ip = p->ip + 2 * n; q->d = d + i; q->n = p->n - n; q->nd = p->nd - i; q->seen = 0; } p->n = n; p->nd = i; p->ie = p->is; } }
    }
    p->n0 = p->n1 = 0;
    if (d->vb + ((p->hi + 4) << sh) > TOP) goto wide;                           /* numbers that lead out of the memory (never seen): the draw stays as it is */
    if (p->first || (int)p->lo < (int)low || ((int)p->hi >= (int)from ? S_h + p->hi + 4 - from : S_h) - (p->lo + off) > RING) {            /* new window */
        k = ((d->vb + (p->lo << sh)) & ((4 << sh) - 1)) >> sh; low = from = p->lo - k; off = S_h - low;
        if (p->hi + 4 - low > RING) {
wide:       p->wide = 1; S_low = 0x7fffffff; S_top = 0; ps++; st[7]++; return 1; }
    }
    end = (int)p->hi >= (int)from ? from + ((p->hi + 4 - from) & ~3u) : from; nh = end != from ? end + off : S_h; p->low = p->lo + off;
    v = MINV(lows[0], lows[1]); v = MINV(v, spu_rlqwbyte(v, 8)); v = MINV(v, spu_rlqwbyte(v, 4)); if ((int)(nh - spu_extract(v, 0)) > RING) return 0;             /* the window is still in use */
    if (end != from) { u32 n = end - from, s = (from + off) & (RING - 1), a = n > RING - s ? RING - s : n; p->s0 = s; p->n0 = a; getc(d, from, s, a, t); if (n > a) { p->s1 = 0; p->n1 = n - a; getc(d, from + a, 0, n - a, t); } st[6] += n; }
    ((u32 *)lows)[ps & 7] = p->low; S_h = nh; S_off = off; S_low = low; S_top = end; ps++; return 1;
}
static void work(void) {
    struct piece *p = &pt[pw & (NP - 1)]; struct draw *d = p->d; const struct mat *m = &mt[d->m]; u32 k, n = p->n * 43691u >> 17, g = (n + 3) >> 2;
    if (p->n0) { done(1 << (T_POS + (pw & 7))); trans(m, &ring[p->s0], p->n0, d->fl & 1); if (p->n1) trans(m, &ring[p->s1], p->n1, d->fl & 1); }
    if (!S_full) {
        if (p->wide) { st[8] += n; for (k = 0; k < g; k++) mk[k] = spu_splats(15u); } else masks(p->ip, n, p->low - p->lo, d->fl & 4);
        if (p->first && p->last) { u32 t = 0; for (k = p->nd; k; k--, d++) { whole(d, p->ip, t); t += d->t; if (S_full) break; } }
        else {
            mk[g - 1] = spu_and(mk[g - 1], spu_promote(15u << ((0u - n) & 3), 0));
            if (!p->first || begin(d, d->n)) { pack(p->ip, mk, g); if (S_o - (u32)out[S_half] >= OUTH) swap(0);
                if (p->last) { k = (eaof() - d->la) >> 1; st[2] += d->t; st[3] += k * 43691u >> 17; if (k == d->n) { if (d->swp == (u16)S_swp) S_o = d->lo; st[4]++; } else if (!k) clear(d); else words(d, k); } }
        }
    }
    ((u32 *)lows)[pw & 7] = 0x7fffffff; it = p->ie; pw++;
}
static void run(void) {                                                         /* all draws that have been collected */
    pf = ps = pw = fdr = fpo = ih = it = 0; lows[0] = lows[1] = spu_splats(0x7fffffffu); if (S_nd) for (;;) { while (pf - ps < AH && pf - pw < NP - 1 && fill()) ; if (pw == pf) break; while (ps != pf && ps - pw < AH && scan()) ; work(); }
    S_nd = S_nm = 0; S_dirty = 1;
}
/* ---- state ---- */
/* registers of the chip that matter, and their last value. From W_ODD on they must keep the value of the start: base of the corners, base of the indices, restart, place of the window, every n-th corner only: 0; surfaces are filled: 1b02 */
enum { W_AA, W_SX, W_SY, W_FMT, W_CULL, W_FACE, W_FRONT, W_ODD, W_N = W_ODD + 7 };
static const u16 wl[W_N] = { 0x208, 0x8c0, 0x8c4, 0x1740, 0x183c, 0x1830, 0x1834, 0x1738, 0x173c, 0x1dac, 0x2b8, 0x1fc0, 0x1828, 0x182c };
static COLD void camera(void) {                                                 /* clip -> window: columns { x, y from the middle of the picture, times w; w } */
    u32 k; u32 sx = S_w[W_SX], sy = S_w[W_SY]; float w = sx >> 16, h = sy >> 16, x0 = (sx & 0xffff) + .5f * w, y0 = (sy & 0xffff) + .5f * h, kx = 0, ky = 0, kw = 0;
    for (k = 0; k < 4; k++) { float x = spu_extract(C[k], 0), y = spu_extract(C[k], 1), q = spu_extract(C[k], 3); x = x * S_v[4] + q * (S_v[0] - x0); y = y * S_v[5] + q * (S_v[1] - y0); cam[k] = (vf){ x, y, q, 0 }; if (k < 3) { kx += fabss(x); ky += fabss(y); kw += fabss(q); } }
    S_k0 = fmaxs(kx, ky); S_kw = fmaxs(kw, 1.f); S_cx = .5f * w + 2048.5f; S_cy = .5f * h + 2048.5f; S_vw = w; S_vh = h; S_camd = 0; S_dirty = 1; if (w * h < 480000.f) S_full = 1;       /* split screen: more than one view shares the command memory, nobody has measured how much is left there: everything stays as it is */
    /* the depth must be the same number for all corners (z = c375.z, depth z / w): then only the plane w = z cuts triangles. Corners in front of it get the endless tolerance. Any other form: all corners */
    S_zn = !(spu_extract(C[0], 2) || spu_extract(C[1], 2) || spu_extract(C[2], 2)) && spu_extract(C[3], 2) >= 0 && w > 0 && h > 0 && w <= 2000 && h <= 2000 ? spu_extract(C[3], 2) : 1e30f;
}
static void matrix(struct mat *m) {
    const vb s0 = SPL(0), s1 = SPL(1), s2 = SPL(2); vf a, b, c, d, o = C[20], s = SH(o, o, SPL(3)), ao = ABS(o), at = ABS(C[7]), l = ABS(C[4]); float e, ef, sc;
#define ROW(r) spu_madd(cam[2], SH(r, r, s2), spu_madd(cam[1], SH(r, r, s1), spu_mul(cam[0], SH(r, r, s0))))
    a = ROW(C[4]); b = ROW(C[5]); c = ROW(C[6]); d = spu_add(ROW(C[7]), cam[3]); d = spu_madd(c, SH(o, o, s2), spu_madd(b, SH(o, o, s1), spu_madd(a, SH(o, o, s0), d)));
    m->a = spu_mul(a, s); m->b = spu_mul(b, s); m->c = spu_mul(c, s); m->d = d;
    /* error of a corner: 2^-19 * (largest shift + length of the corner * largest number of the matrix, at least 1) */
    b = ABS(C[5]); c = ABS(C[6]); l = MAXV(l, b); l = MAXV(l, c); sc = fmaxs(fmaxs(fmaxs(spu_extract(l, 0), spu_extract(l, 1)), spu_extract(l, 2)), 1.f);
    e = spu_extract(ao, 0) + spu_extract(ao, 1) + spu_extract(ao, 2); ef = spu_extract(ao, 3) * sc; e *= sc; if (!(S_fl & 1)) e += 98304.f * ef; e += fmaxs(fmaxs(spu_extract(at, 0), spu_extract(at, 1)), spu_extract(at, 2)); e *= S_kw * (1.f / 524288); ef *= S_kw * (1.f / 524288);
    m->e = (vf){ e, e * S_k0, ef, fmaxs(64 * e, S_zn * 1.001f + e) };
    if (spu_extract(spu_orx(spu_xor((vu)SH(SH(C[4], C[5], P(12, 28, 12, 28)), SH(C[6], C[7], P(12, 28, 12, 28)), P(0, 4, 16, 20)), ((vu){ 0, 0, 0, 0x3f800000 }))), 0)) m->e = spu_insert(1e30f, m->e, 3);      /* last column not 0 0 0 1: keep everything */
}
static COLD void set(u32 r, u32 v) {
    u32 k; S_chk = 1;
    if (r - 0xa20 < 0x20) { ((u32 *)S_v)[(r - 0xa20) >> 2] = v; S_valid |= 1u << 30; S_camd = 1; return; }
    if (r == 0x1680) { S_pos = v; return; }
    for (k = 0; k < W_N; k++) if (wl[k] == r) { S_w[k] = v; if (k <= W_FMT) S_dirty = 1; if (k < W_FMT) S_camd = 1; return; }
    if (r < 0x1efc) S_prog = 0; else S_dead = 1;                                /* a program inside of the list (b80 .., 1ea0); constants without their number in front (1f00 ..): nobody writes that */
}
/* the registers that set() wants to see, one bit each */
#define RB(r) (0x80000000u >> ((r) >> 2 & 31))
static const u32 regs[64] = { [0x208 >> 7] = RB(0x208), [0x2b8 >> 7] = RB(0x2b8), [0x8c0 >> 7] = RB(0x8c0) | RB(0x8c4), [0xa20 >> 7] = 0x00ff0000, [0xb80 >> 7] = ~0u, [0x1680 >> 7] = RB(0x1680), [0x1738 >> 7] = RB(0x1738) | RB(0x173c) | RB(0x1740),
    [0x1830 >> 7] = RB(0x1828) | RB(0x182c) | RB(0x1830) | RB(0x1834) | RB(0x183c), [0x1dac >> 7] = RB(0x1dac), [0x1ea0 >> 7] = RB(0x1ea0) | RB(0x1efc), [0x1f00 >> 7] = ~0u, [0x1fc0 >> 7] = RB(0x1fc0) };
static void constants(const u32 *w, u32 n) {                                    /* first number, then whole vectors */
    int r = w[0] - 372; u32 k; const vb *q = (const vb *)((u32)(w + 1) & ~15u); vb al = SHIFT((u32)(w + 1) & 15), q0 = *q++, q1; vu dm = spu_splats(0u), dc = dm;
    if (r >= 21 || r + (int)((n + 3) >> 2) <= 0) return; if (n & 3) { S_dead = S_chk = 1; return; }
    for (k = 0; k < n; k += 4, r++) { q1 = *q++; if ((u32)r < 21) { vu z = (vu)SH(q0, q1, al), x = spu_xor(z, (vu)C[r]); C[r] = (vf)z; if (r < 4) dc = spu_or(dc, x); else dm = spu_or(dm, x); if (!(S_valid >> r & 1)) { S_valid |= 1u << r; S_chk = 1; } } q0 = q1; }
    if (spu_extract(spu_orx(dm), 0)) S_dirty = 1; if (spu_extract(spu_orx(dc), 0)) S_camd = 1;
}
static COLD void state(void) {                                                  /* is everything known and as expected? */
    const vu *s = (const vu *)S_w; u32 f = S_w[W_FMT]; vu o = spu_or(spu_and(s[0], ((vu){ 0xf000, 0, 0, 0 })), spu_or(spu_and(s[1], ((vu){ 0, 0, 0, ~0u })), spu_or(s[2], spu_xor(s[3], ((vu){ 0x1b02, 0x1b02, 0, 0 })))));
    S_chk = 0; S_sz = f == 0x10845 ? 8 : f == 0x11042 ? 16 : 0; S_ok = S_prog && !S_dead && !(~S_valid & 0x401000ffu) && S_w[W_SY] && S_sz && !spu_extract(spu_orx(o), 0);
    S_fl = S_sz >> 4 | (!spu_extract(spu_orx(spu_and(spu_xor(s[1], ((vu){ 1, 0x405, 0x900, 0 })), ((vu){ ~0u, ~0u, ~0u, 0 }))), 0) && S_v[4] > 0 && S_v[5] < 0 ? 4 : 0);
}
static u32 *draw(u32 *w, u32 *end) {                                                      /* the words of a draw as the game writes them; returns the next command */
    const vb al = SHIFT((u32)w & 15); const vb *q = (const vb *)((u32)w & ~15u); vu a = (vu)SH(q[0], q[1], al), b = (vu)SH(q[1], q[2], al); u32 h = spu_extract(b, 3), nw = h >> 18 & 0x7ff, n, x, ea, vb_; struct draw *d; u32 *z = w + 10 + nw;
    if (spu_extract(spu_orx(spu_or(spu_and(spu_xor(a, ((vu){ 0x41714, 0, 0x8181c, 0 })), ((vu){ ~0u, ~0u, ~0u, 1 })), spu_and(spu_xor(b, ((vu){ 0x11, 0x41808, 5, 0x40001824 })), ((vu){ ~0u, ~0u, ~0u, ~(0x7ffu << 18) })))), 0)) return w + 2;
    if (z > end) return z; x = w[8]; if (x & 0xffffff) return z - 2; n = (x >> 24) + 1; if (__builtin_expect(nw > 1, 0)) { u32 k; for (k = 1; k < nw; k++) { x = w[8 + k]; if ((x & 0xffffff) != n) return z - 2; n += (x >> 24) + 1; } }
    if (z[-2] != 0x41808 || z[-1]) return z - 2;
    st[0]++; if (__builtin_expect(S_chk, 0)) state();
    if (!S_ok || n < head[2] || S_full || n > 65000 || (int)S_pos >= 0 || (S_pos & (S_sz - 1)) || spu_extract(a, 3) > TOP - IO - 2 * n) return z;
    x = n * 43691u >> 17; if (x * 3 != n) return z;
    if (__builtin_expect(S_nd == ND || S_camd || (S_dirty && S_nm == NM), 0)) run();                       /* draws that wait belong to the old camera (window, scissor) */
    if (__builtin_expect(S_camd, 0)) camera();
    d = &dt[S_nd]; ea = spu_extract(a, 3) + IO; vb_ = S_pos - 0x80000000u + IO; d->jn = !S_dirty && S_nd && d[-1].vb == vb_ && d[-1].fl == S_fl && d[-1].ea + 2 * d[-1].n == ea;
    if (S_dirty) { S_curm = S_nm++; matrix(&mt[S_curm]); S_dirty = 0; }
    d->c = w; d->ea = ea; d->n = n; d->t = x; d->vb = vb_; d->m = S_curm; d->nw = nw; d->fl = S_fl; S_nd++; st[1]++; return z;
}
static void call(u32 a);
static void walk(u32 *w, u32 *e) {
    while (w < e) {
        const vb *q = (const vb *)((u32)w & ~15u); vu v = (vu)SH(q[0], q[1], SHIFT((u32)w & 15)); u32 x = spu_extract(v, 0), n, m, k;
        if (x == 0x41714) { w = draw(w, e); continue; }
        if (!x) { w += spu_extract(spu_cntlz(spu_xor(spu_sl(spu_gather(spu_cmpeq(v, 0)), 28), spu_splats(0xf8000000u))), 0); if (w > e) w = e; continue; }          /* zero words: up to four at once */
        if (x == 0x41680) { S_pos = w[1]; w += 2; continue; }
        if (x & 0xa003e003) { w++; if (!(x & 0xa0030003)) w += x >> 18 & 0x7ff; else if ((x & 3) == 2) call((x & 0x1ffffffc) + IO); else if (x >> 29 != 1 && (x & 3) != 1) S_dead = S_chk = 1; continue; }
        n = x >> 18 & 0x7ff; m = x & 0x1ffc; w++;
        if (m == 0x1efc) constants(w, n - 1);
        else if (x >> 30 & 1) { if (regs[m >> 7] << (m >> 2 & 31) >> 31) for (k = 0; k < n; k++) set(m, w[k]); }
        else for (k = 0; k < n; k++) { u32 r = m + 4 * k; if (regs[r >> 7 & 63] << (r >> 2 & 31) >> 31) set(r, w[k]); }
        w += n;
    }
    if (w > e) S_dead = S_chk = 1;                                              /* a command goes on behind the end of the piece (never seen): the next piece begins in the middle of it, nothing is known any more */
}
/* ---- does a vertex program calculate the usual position? It is loaded and calculated with fixed numbers for corner 0 (x y z), c372..c379 and c392; every other number counts as unknown.
 * usual: p = v0.xyz * c392.w + c392.xyz; e = p.x * c376 + p.y * c377 + p.z * c378 + c379; position = e.x * c372 + e.y * c373 + e.z * c374 + e.w * c375 (x, y and w are compared) */
static u32 ca, cg, cend;
static COLD int need(u32 end) { while (cg < end) { u32 k = 65536 - ((ca + cg) & 0xffff); if (k > 2048) k = 2048; if (cg + k > IBS) return 0; dma(ib + cg, ca + cg, k, T_CMD, GET); done(1 << T_CMD); cg += k; } return 1; }
static COLD vf splat3(vf v, int k) { return spu_splats(spu_extract(v, k)); }
#define PR(i) ((u32 *)(ring + 256 + (i)))                                       /* the instructions, 4 words each */
#define SRC(w, k) ((k) == 0 ? ((w)[1] & 255) << 9 | (w)[2] >> 23 : (k) == 1 ? (w)[2] >> 6 & 0x1ffff : ((w)[2] & 63) << 11 | (w)[3] >> 21)
static COLD int check(u32 ea) {                                                 /* 1 usual, 0 anything else, 2 no program inside: commands from ib + (ea & 127) to ib + cend */
    static const vu xyz = { ~0u, ~0u, ~0u, 0 }; const vu all = spu_splats(~0u), no = spu_splats(0u); vf *t = ring, *tc = ring + 48, o = spu_splats(0.f), v0, p, e, x; vu *kt = (vu *)(ring + 80), ko = no; u8 *use = (u8 *)(ring + 128), *mark = (u8 *)(ring + 132); u32 pos, i, k, np = 0, seed = 0x2545f491, got = 0, other = 0;
    ca = ea & ~127u; cg = 0; pos = ea - ca;
    for (;;) {
        u32 h, n, m; if (!need(pos + 4)) goto dead; h = *(u32 *)(ib + pos); pos += 4; if (h == 0x20000) { if (other && got) goto dead; if (other) { cend = pos - 4; return 2; } break; } if (!h) continue; if (h & 0xa003e003) goto dead;
        n = h >> 18 & 0x7ff; m = h & 0x1ffc; if (!need(pos + 4 * n)) goto dead;
        if (m == 0x1e9c) { if (n != 2 || got || *(u32 *)(ib + pos) != *(u32 *)(ib + pos + 4)) goto dead; got = 1; }
        else if (m == 0x1efc && got) { int r = *(u32 *)(ib + pos) - 372; if (r < 21 && r + (int)(n + 2) / 4 > 0) S_dead = 1; }
        else if (m == 0xb80) { if (!got || n & 3 || n > 32 || np + n / 4 > 512) goto dead; for (i = 0; i < n; i++) PR(np)[i] = *(u32 *)(ib + pos + 4 * i); np += n / 4; }
        else if (got ? m != 0x1ff0 && m != 0x1ff4 && m != 0x1ef8 : (other = 1, m == 0x1ea0)) {
dead:       S_dead = 1; return 0; }                                             /* a block that is not understood completely: from here on the state is not known any more */
        pos += 4 * n;
    }
    for (i = 0; i < np; i++) { u32 y = PR(i)[1] >> 27; if ((y >= 8 && y <= 12) || y >= 17) return 0; if (PR(i)[3] & 1) break; }       /* jumps */
    if (i >= np) return 0; np = i + 1;
    /* backwards: which instructions lead to the position (use = needed components of the registers) */
    for (i = 0; i < 48; i++) { kt[i] = no; use[i] = 0; }
    for (i = np; i--; ) {
        const u32 *w = PR(i); u32 d0 = w[0], d3 = w[3], vop = w[1] >> 22 & 31, sop = w[1] >> 27, vd = d0 >> 15 & 63, sd = d3 >> 7 & 63, vm = d3 >> 13 & 15, sm = d3 >> 17 & 15, c = 0;
        if ((d3 >> 2 & 31) == 0 && (d0 >> 30 & 1 ? vop : sop)) c = 1; if (vop && vd < 48 && use[vd] & vm) c = 1; if (sop && sd < 48 && use[sd] & sm) c = 1;
        mark[i] = c; if (!c) continue; if (!(d0 >> 13 & 1)) { if (vop && vd < 48) use[vd] &= ~vm; if (sop && sd < 48) use[sd] &= ~sm; }
        for (k = 0; k < 3; k++) { u32 y = SRC(w, k); if ((y & 3) == 1 && (y >> 2 & 63) < 48) use[y >> 2 & 63] |= 8 >> (y >> 14 & 3) | 8 >> (y >> 12 & 3) | 8 >> (y >> 10 & 3) | 8 >> (y >> 8 & 3); }
    }
    for (i = 0; i < 22; i++) { vu z = no; for (k = 0; k < 4; k++) { seed = seed * 1103515245 + 12345; z = spu_insert(seed & 0xfffffff0u, z, k); } tc[i] = spu_convtf((vi)z, 30); if (i >= 4 && i < 8) tc[i] = spu_insert(i == 7 ? 1.f : 0.f, tc[i], 3); }     /* c376..c379 have 0 0 0 1 in w (matrix() looks at that) */
    v0 = tc[21];
    for (i = 0; i < np; i++) if (mark[i]) {
        const u32 *w = PR(i); u32 d0 = w[0], d1 = w[1], d3 = w[3], vop = d1 >> 22 & 31, sop = d1 >> 27, dst = d3 >> 2 & 31, vm = d3 >> 13 & 15, sm = d3 >> 17 & 15; vf s[3], v; vu u[3], kv, mk_;
        for (k = 0; k < 3; k++) { u32 y = SRC(w, k), r = y >> 2 & 63, c = d1 >> 12 & 1023; vu pt_; vf z = spu_splats(0.f); vu kz = no; int j;
            if ((y & 3) == 1) { if (r < 48) { z = t[r]; kz = kt[r]; } } else if ((y & 3) == 2) { if (!(d1 >> 8 & 15) && !(d0 >> 27 & 1)) { z = v0; kz = xyz; } } else if ((y & 3) == 3) { if (!(d3 >> 1 & 1) && (c - 372 < 8 || c == 392)) { z = tc[c - 372]; kz = all; } }
            pt_ = no; for (j = 0; j < 4; j++) pt_ = spu_insert(0x00010203 + (y >> (14 - 2 * j) & 3) * 0x04040404, pt_, j); z = SH(z, z, (vb)pt_); kz = SH(kz, kz, (vb)pt_);
            if (d0 >> (21 + k) & 1) kz = no; if (y >> 16 & 1) z = spu_xor(z, (vf)spu_splats(0x80000000u)); s[k] = z; u[k] = kz; }
        v = spu_splats(0.f); kv = no;
        switch (vop) { case 1: v = s[0]; kv = u[0]; break; case 2: v = spu_mul(s[0], s[1]); kv = spu_and(u[0], u[1]); break; case 3: v = spu_add(s[0], s[2]); kv = spu_and(u[0], u[2]); break; case 4: v = spu_madd(s[0], s[1], s[2]); kv = spu_and(spu_and(u[0], u[1]), u[2]); break;
            case 5: case 6: case 7: { vu g = spu_and(u[0], u[1]); x = spu_mul(s[0], s[1]); v = spu_add(spu_add(splat3(x, 0), splat3(x, 1)), splat3(x, 2)); g = spu_and(spu_and(spu_splats(spu_extract(g, 0)), spu_splats(spu_extract(g, 1))), spu_splats(spu_extract(g, 2)));
                if (vop == 6) { v = spu_add(v, splat3(s[1], 3)); g = spu_and(g, spu_splats(spu_extract(u[1], 3))); } if (vop == 7) { v = spu_add(v, splat3(x, 3)); g = spu_and(g, spu_splats(spu_extract(spu_and(u[0], u[1]), 3))); } kv = g; } }
        if (d0 >> 26 & 1) kv = no; mk_ = (d0 >> 13 & 1) && (d0 >> 10 & 7) != 7 ? no : all;           /* a condition: unknown */
        kv = spu_and(kv, mk_); u[2] = sop == 1 && !(d0 >> 26 & 1) ? spu_and(u[2], mk_) : no;
        if (vop && vop != 13) { vu w_ = spu_maskw(vm); k = d0 >> 15 & 63; if (k < 48) { t[k] = spu_sel(t[k], v, w_); kt[k] = spu_sel(kt[k], kv, w_); } if ((d0 >> 30 & 1) && dst == 0) { o = spu_sel(o, v, w_); ko = spu_sel(ko, kv, w_); } }
        if (sop) { vu w_ = spu_maskw(sm); k = d3 >> 7 & 63; if (k < 48) { t[k] = spu_sel(t[k], s[2], w_); kt[k] = spu_sel(kt[k], u[2], w_); } if (!(d0 >> 30 & 1) && dst == 0) { o = spu_sel(o, s[2], w_); ko = spu_sel(ko, u[2], w_); } }
    }
    p = spu_madd(v0, splat3(tc[20], 3), tc[20]); e = spu_madd(splat3(p, 0), tc[4], spu_madd(splat3(p, 1), tc[5], spu_madd(splat3(p, 2), tc[6], tc[7])));
    x = spu_madd(splat3(e, 0), tc[0], spu_madd(splat3(e, 1), tc[1], spu_madd(splat3(e, 2), tc[2], tc[3]))); x = ABS(spu_sub(x, o));
    return (spu_extract(spu_gather(spu_and(ko, spu_cmpgt(spu_splats(.002f), x))), 0) & 13) == 13;
}
static COLD void call(u32 a) {                                                  /* a block somewhere else: a vertex program (remembered) or a few state commands */
    u32 k; S_chk = 1; if (S_dead || a > TOP - IBS) { S_dead = 1; return; }          /* nothing is known any more (maybe these words are no commands at all), or no mapped memory: do not read there */
    for (k = 0; k < S_npg; k++) if (pg[k].ea == a) { S_prog = pg[k].ok; return; }
    k = check(a); if (k == 2) { u32 f = S_full; S_full = 1; walk((u32 *)(ib + (a & 127)), (u32 *)(ib + cend)); S_full = f; return; }        /* a draw in there (never seen) stays as it is: this copy lies in the buffer for the indices, nobody writes it back */ S_prog = k; if (S_npg < 32) { pg[S_npg].ea = a; pg[S_npg++].ok = k; }
}
static COLD u32 clock_(void) { u32 a = spu_readch(SPU_RdDec), k; for (k = 0; k < 40; k++) if (spu_readch(SPU_RdDec) != a) return a; spu_writech(SPU_WrDec, 0x7fffffff); return 0x7fffffff; }     /* counts down with 79.8 MHz; started when it stands still */
static COLD void add(u32 t0) {                                                  /* numbers of this call -> counters in main memory (only with switch bit 2) */
    volatile u32 *p = (volatile u32 *)line; u32 k; st[14] = t0 - spu_readch(SPU_RdDec); st[15] = 1;
    do { dma(line, head[4], 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); for (k = 0; k < 16; k++) p[k] += st[k]; spu_dsync(); dma(line, head[4], 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat) & 1);
    for (k = 0; k < 16; k++) st[k] = 0;
}
__attribute__((noinline, used, optimize("Os"))) void go(u32 *A, u32 *B) {
    u32 b = A[0], e = A[2], n, t0 = 0, k; if (head[1] & 2) t0 = clock_();
    if (S_fresh) {
        S_fresh = 0; S_fd = *(u32 *)(JOB + 48); S_o = (u32)out[0]; for (k = 0; k < 16; k++) st[k] = 0;
        k = kind(); S_on = head[1] & (k >= 29 ? 1 : k == 0 || k == 7 ? 8 : 4); if (S_on && (head[1] & 64) && idle()) S_on = 0;
        st[13] = !!S_on;                                                          /* counts the lists, so the numbers can be given per picture */
    }
    { register u32 sp asm("$sp"); if (sp < 0x3b900) S_on = 0; }                   /* the stack of the job is much deeper here than ever seen (another kind of draw on another map?): it would meet the end of ring, so the rest of this list stays as it is. What must live between two pieces lies far below */
    if (S_on) { walk((u32 *)b, (u32 *)e); run(); if (S_oe) swap(1); }
    while (e & 15) { *(u32 *)e = 0; e += 4; } A[2] = e; n = e - b;                                      /* the work of the game's own function */
    /* the commands go behind the last index lists (same group, PUTF; the part before it has been waited for in swap), so nobody can ever see a command whose list is not complete */
    if (n) { dma((void *)b, B[2], n, T_OUT + (S_half ^ 1), PUTF); B[2] += n; }
    done(3 << T_OUT);
    if ((head[1] & 2) && head[4]) add(t0);
}
/* The hook in the job (hook/hook.s) comes here with the first 16 KB of this program: start(A = $3, B = $4, -, place of this program in main memory = $6). The first time the rest is loaded.
   Written by hand, because nothing of the second part may be fetched before it is there (the compiler puts a branch hint for go() in front of the transfer). */
void go(u32 *A, u32 *B);
asm("   .section .start, \"ax\", @progbits\n   .global start\nstart:\n"
    "   lqr    $2, head + 16\n   rotqbyi $9, $2, 12\n   brnz   $9, 1f\n"                              /* head[7]: the rest is there */
    "   ila    $10, 0x2b000\n   il     $11, 0x4000\n   a      $6, $6, $11\n   ila    $12, _fend - 0x2b000\n   il     $13, 6\n   il     $14, 0x40\n   il     $16, 2\n"
    "   wrch   $ch16, $10\n   wrch   $ch17, $9\n   wrch   $ch18, $6\n   wrch   $ch19, $12\n   wrch   $ch20, $13\n   wrch   $ch21, $14\n   wrch   $ch22, $14\n   wrch   $ch23, $16\n   rdch   $17, $ch24\n"
    "   fsmbi  $19, 0x000f\n   selb   $2, $2, $16, $19\n   stqr   $2, head + 16\n"   /* head[7] = 2 */
    "   sync\n"
    "1: br     go\n   .text\n");
