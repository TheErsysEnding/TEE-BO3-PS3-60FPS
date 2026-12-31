/* cull.c - runs inside the game's own job r_model_skin, after the job has computed the bone matrices of one figure (called by skin.S).
 * For every skinned surface of the figure it transforms the corners like the vertex programs do and writes a new index list
 * without the triangles that cannot show a single pixel: all three corners outside of the same edge of the picture, or the back side.
 * The order of the other triangles stays. The list and the ready drawing commands go into the command memory of the picture,
 * one word per surface ("jump to these commands", or "jump to the word NONE" = a return, when nothing is left) goes into a table. The drawing job reads that word: a surface with nothing left is not drawn at all,
 * for the others it takes address and length of the new list out of the 32 bytes where the commands begin and writes them itself; if the word is not there yet ("return"), the drawing job writes a call of the word, the chip reads it later.
 * The bone jobs run before the camera of the picture is finished. So a bone job only notes its figure in a list of the picture
 * (line HEAD: picture of the list, picture with finished camera, state, number of notes, next note, place and length of the rest of the shared piece of command memory, bytes taken so far, bits of the finished notes).
 * When the camera is finished the main program copies it to CAMERA, writes the number of the picture into the second word and starts extra jobs
 * (no surfaces, mark at +52 of the command) which work through the list. Bone jobs that come later do the work at once.
 * The drawing job uses the table only when the second word is the number of the picture and CAMERA is exactly its own camera. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
typedef vector float vf; typedef vector unsigned int vu; typedef vector signed int vi; typedef vector unsigned char vb;
#define U(a) (*(const u32 *)(a))
#define H(a) (*(const u16 *)(a))
#define B(a) (*(const u8 *)(a))
#define IO 0x30000000u                       /* main memory the graphics chip can read starts here */
#define ARENA 0x7180                         /* 64 KB work memory of the job, free at this moment */
#define MAXV 4096
#define NB 24                                /* surfaces per round */
#define OUTSZ 0x7800
#define LIMIT 0x36fb00                       /* end of the command memory of a picture = line HEAD */
#define CAMERA (LIMIT + 0x80)                 /* 4 rows of the matrix and the eye, copied by the main program */
#define ITEMS (LIMIT + 0x100)                /* notes of 32 bytes: { surfaces, their number, matrices, first offset, length, origin x, y, z } */
#define MAXI 248
#define SMALL __attribute__((noinline, optimize("Os")))
#define MOST 0x80000                         /* this part takes at most 512 KB of the command memory for shortened lists (the two recorded pictures: 96 KB calm, 48 KB in the fire), then it writes commands with the whole lists of the game: the drawing jobs need the rest */
#define TABLE (LIMIT + 0x2000)               /* one word per place for a surface (32 bytes of the 256 KB behind fd): 32 KB */
#define NONE (TABLE + 0x7ffc)                /* last word of the table: always "return", because a surface (36 bytes) cannot begin in the last 32 bytes of the 256 KB; the first job of every picture writes it with the rest of the table. The low 4 bits of a word of
                                              * the table tell the drawing job what it is: 0 = not known yet (20000), or a word of an older version of this program (then the chip follows it), 8 = ready commands (they begin 8 behind a multiple of 16), c = this place: nothing left */
#define ROOM (LIMIT + 0xa000)                /* the lead's bone commands: pieces of 144 bytes = 16 bytes command + 128 bytes of the matrices (skin.S); the matrices themselves lie in the chip's memory, too slow to read */
#define MATS 0x17700                         /* matrices of the job in the local store */
#define PIECES 0x1a000                       /* the lead's buffer for the bone commands, 12 KB */
#define MARK 0x0c0a11edu
#ifndef SMALL
#define SMALL __attribute__((noinline, optimize("Os")))
#endif
/* mark, switches (1 leave triangles out, 2 count), address of the counters (128 bytes, multiple of 128) */
const volatile u32 head[8] __attribute__((section(".head"), aligned(16))) = { MARK, 1, 0, LIMIT, 0, 0, 0, 0 };
struct surf { u32 idx, nt, nv, pos, wts, mat, slot, nb; vf org; u32 on, list, block, e[3]; };     /* e = ends of the groups of corners with 1, 2, 3 weights */
static vf PM[224 * 4] __attribute__((aligned(128)));             /* bones: matrix times camera, columns x*480, y*-360, w */
static u8 pbuf[2][4096 + 128] __attribute__((aligned(128))), wbuf[2][2048 + 256] __attribute__((aligned(128))), ibuf[2][3072 + 256] __attribute__((aligned(128)));
static u8 out[OUTSZ] __attribute__((aligned(128)));
static u8 ebuf[1024] __attribute__((aligned(128))), sbuf[NB][128] __attribute__((aligned(128))), bbuf[NB][128] __attribute__((aligned(128))), line[128] __attribute__((aligned(128)));
static vf cam[5], lim; static vu allout; static vu pic[1], pool[1], word[NB]; static struct surf sf[NB];
static u32 fd, base0, opos, first, st[12] __attribute__((aligned(16)));
struct item { u32 ents, n, mat, off0, len; float org[3]; } __attribute__((aligned(16)));
enum { GET = 0x40, PUT = 0x20, PUTB = 0x21, GETLLAR = 0xd0, PUTLLC = 0xb4 };
static inline void dma(const void *ls, u32 ea, u32 n, u32 tag, u32 c) { spu_writech(MFC_LSA, (u32)ls); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, ea); spu_writech(MFC_Size, n); spu_writech(MFC_TagID, tag); spu_writech(MFC_Cmd, c); }
static inline void done(u32 m) { spu_writech(MFC_WrTagMask, m); spu_writech(MFC_WrTagUpdate, 2); (void)spu_readch(MFC_RdTagStat); }
static void getl(u32 ea) { dma(line, ea, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); }
static u32 putl(u32 ea) { spu_dsync(); dma(line, ea, 128, 0, PUTLLC); return !(spu_readch(MFC_RdAtomicStat) & 1); }
/* takes n bytes (multiple of 128) of the command memory, returns their position or ~0. All jobs of the picture share one piece (HEAD: h[5] place and h[6] length of its rest), a new piece comes from the counter of the game,
 * which must always grow by steps of 16 KB (the writers of the game see from the rounded end whether their next piece follows directly). h[7] = bytes taken in this picture, not more than most */
static SMALL u32 grab(u32 n, u32 most) {
    volatile vu *v = (volatile vu *)line; u32 hd = base0 + LIMIT, ct = fd + 0xda200, g = (n + 16383) & ~16383u, o; vu q;          /* fd is a multiple of 128, the counter fd + da268 is word 2 of piece 6 of its line */
    for (;;) {
        getl(hd); q = v[1]; o = spu_extract(q, 1);
        if (spu_extract(q, 2) >= n) { v[1] = q + (vu){ 0, n, 0u - n, 0 }; if (putl(hd)) return o; continue; }
        if (spu_extract(q, 3) + g > most) return ~0u;
        v[1] = q + (vu){ 0, 0, 0, g }; if (putl(hd)) break;
    }
    do { getl(ct); q = v[6]; o = spu_extract(q, 2); if (o + g > LIMIT) return ~0u; v[6] = spu_insert(o + g, q, 2); } while (!putl(ct));
    do { getl(hd); q = v[1]; if (spu_extract(q, 2) >= g - n) break; v[1] = (vu){ spu_extract(q, 0), o + n, g - n, spu_extract(q, 3) }; } while (!putl(hd));      /* the longer rest stays */
    return o;
}
static void block(struct surf *s, u32 a, u32 t, u32 n, u32 list);
/* sends the finished lists and commands of the surfaces sf[first..last) to the main memory, then the words of the table */
static SMALL void flush(u32 last) {
    u32 n = opos, base, k, a, ok = 1, o = n ? grab(n, MOST) : 0;
    if (o == ~0u) {                                                             /* no memory for lists: only the commands, with the whole lists of the game */
        st[8]++; opos = 0; for (k = first; k < last; k++) { struct surf *s = &sf[k]; if (s->block) { if (s->on) block(s, s->idx - IO, 0x11, 3 * s->nt, 0); else block(s, s->idx & 0x7fffffff, 0x10 | s->idx >> 31, 3 * s->nt, 0); } }
        n = opos; o = grab(n, MOST + 0x10000); if (o == ~0u) ok = 0;
    }
    base = base0 + o - IO;
    for (k = first; k < last; k++) {
        struct surf *s = &sf[k]; u32 w = ok ? base0 + NONE - 0x10000000 : 0x20000;     /* jump to a return: nothing left to draw; return: no memory */
        if (s->block && ok) { u32 *c = (u32 *)s->block; if (s->list) c[5] = base + s->list - (u32)out; w = 0x20000000 | (base + s->block + 8 - (u32)out); }    /* behind the two words that only the drawing job reads */
        word[k] = spu_splats(w);
    }
    if (ok) { for (a = 0; a < n; a += 16384) dma(out + a, base + IO + a, n - a > 16384 ? 16384 : n - a, 3, PUT); }
    for (k = first, a = PUTB; k < last; k++, a = PUT) dma((u8 *)&word[k] + (sf[k].slot & 12), sf[k].slot, 4, 3, a);      /* the first one with a barrier: whoever reads a word finds the commands and the list complete */
    st[9] += n; first = last; opos = 0; done(1 << 3);
}
/* the commands of a draw, exactly like the drawing job writes them: list at offset a (type t), n indices. In front two words that the chip never sees (the word in the table leads behind them), only for the drawing job: triangles of the own list (0 = whole list of the game), first index 0 */
static SMALL void block(struct surf *s, u32 a, u32 t, u32 n, u32 list) {
    u32 *c = (u32 *)(out + ((opos + 15) & ~15u)), *h, f = 0, r = ((0u - a) & 127) >> 1, m = 0;
    s->block = (u32)c; s->list = list; *(vu *)c = (vu){ list ? n / 3 : 0, 0, 0x41714, 0 }; *(vu *)(c + 4) = (vu){ 0x8181c, a, t, 0x41808 }; c[8] = 5; h = c + 9; c += 10;
    if (!r || r >= n) r = 256;
    while (n) { if (r > n) r = n; *c++ = (r - 1) << 24 | f; f += r; n -= r; r = 256; m++; }
    *h = 0x40001824 | m << 18; c[0] = 0x41808; c[1] = 0; c[2] = 0x20000; opos = ((u32)(c + 3) - (u32)out + 127) & ~127u;
}
#define P(a, b, c, d) (vb){ a, a + 1, a + 2, a + 3, b, b + 1, b + 2, b + 3, c, c + 1, c + 2, c + 3, d, d + 1, d + 2, d + 3 }
#define SPL(k) P(4 * k, 4 * k, 4 * k, 4 * k)
#define S(a, b, p) spu_shuffle(a, b, p)
static const vb count16 = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 };
#define SHIFT(n) (vb)spu_add((vu)count16, spu_splats((u32)(n) * 0x01010101u))              /* pattern: 16 bytes from place n of two pieces */
/* matrices of one model: n bones of 48 bytes (three rows, relative to the origin of the job); ox, oy, oz = { 0, 0, 0, origin - eye } */
static void bones(const vf *m, int n, vf ox, vf oy, vf oz) {
    const vb perm = { 0, 1, 2, 3, 4, 5, 6, 7, 12, 13, 14, 15, 0x80, 0x80, 0x80, 0x80 }; const vf sc = { 480.f, -360.f, 1.f, 0.f };
    vf a = spu_mul(S(cam[0], cam[0], perm), sc), b = spu_mul(S(cam[1], cam[1], perm), sc), c = spu_mul(S(cam[2], cam[2], perm), sc), t = spu_mul(S(cam[3], cam[3], perm), sc); vf *o = PM;
    const vb s0 = SPL(0), s1 = SPL(1), s2 = SPL(2), s3 = SPL(3);
    for (; n > 0; n--, m += 3, o += 4) {
        vf x = spu_add(m[0], ox), y = spu_add(m[1], oy), z = spu_add(m[2], oz);
        o[0] = spu_madd(c, S(z, z, s0), spu_madd(b, S(y, y, s0), spu_mul(a, S(x, x, s0))));
        o[1] = spu_madd(c, S(z, z, s1), spu_madd(b, S(y, y, s1), spu_mul(a, S(x, x, s1))));
        o[2] = spu_madd(c, S(z, z, s2), spu_madd(b, S(y, y, s2), spu_mul(a, S(x, x, s2))));
        o[3] = spu_add(spu_madd(c, S(z, z, s3), spu_madd(b, S(y, y, s3), spu_mul(a, S(x, x, s3)))), t);
    }
}
#define T(o, k) ({ const vf *m_ = (const vf *)spu_extract(o, k); spu_madd(pz, m_[2], spu_madd(py, m_[1], spu_madd(px, m_[0], m_[3]))); })
/* one corner with K weights: q = 16 bytes with weights and bone numbers, W and N = where they lie in it */
#define CORNER(r, v, q, W, N, K) { vf p = spu_madd(spu_convtf((vi)S(v, v, unp), 16), scale, org), px = S(p, p, s0), py = S(p, p, s1), pz = S(p, p, s2); \
    vu o = spu_add(spu_rlmask((vu)S(q, q, N), -2), pm); \
    if (K == 1) r = T(o, 0); else { vf w = spu_convtf((vu)S(q, q, W), 0); r = spu_mul(T(o, 0), S(w, w, s0)); r = spu_madd(T(o, 1), S(w, w, s1), r); if (K > 2) r = spu_madd(T(o, 2), S(w, w, s2), r); if (K > 3) r = spu_madd(T(o, 3), S(w, w, s3), r); } }
/* corners in groups of 4: g[k] groups with k + 1 weights. Result per corner: { x, y, code, - } = window position (from the middle, 960 x 720) and code: byte 0 right, 1 left, 2 below, 3 above the picture, bit 0 = in front of the near plane (w > 4) */
static __attribute__((noinline)) vf *corners(vf *o, const vb *v, const u8 *wp, const int *g, vf org, vf scale) {
    const vb s0 = SPL(0), s1 = SPL(1), s2 = SPL(2), s3 = SPL(3), unp = { 0, 1, 128, 128, 2, 3, 128, 128, 4, 5, 128, 128, 128, 128, 128, 128 };
    const vb wA = { 128, 128, 128, 0, 128, 128, 128, 1, 128, 128, 128, 2, 128, 128, 128, 3 }, wB = { 128, 128, 128, 8, 128, 128, 128, 9, 128, 128, 128, 10, 128, 128, 128, 11 };
    const vb nA = { 128, 128, 4, 128, 128, 128, 5, 128, 128, 128, 6, 128, 128, 128, 7, 128 }, nB = { 128, 128, 12, 128, 128, 128, 13, 128, 128, 128, 14, 128, 128, 128, 15, 128 };
    const vb x01 = P(0, 16, 4, 20), lo = P(0, 4, 16, 20), hi = P(8, 12, 24, 28), w01 = P(8, 24, 8, 24), c2 = { 0, 16, 0, 16, 4, 20, 4, 20, 8, 24, 8, 24, 12, 28, 12, 28 }, c4 = { 0, 1, 16, 17, 4, 5, 20, 21, 8, 9, 24, 25, 12, 13, 28, 29 };
    const vb o23 = P(8, 24, 12, 28), e0 = P(0, 4, 16, 16), e1 = P(8, 12, 20, 20), e2 = P(0, 4, 24, 24), e3 = P(8, 12, 28, 28);
    const vu pm = spu_splats((u32)PM); const vf one = spu_splats(1.f), kx = spu_splats(481.f), ky = spu_splats(361.f); const vf sign = (vf)spu_splats(0x80000000u);
    vu ao = allout; const vb *w = (const vb *)((u32)wp & ~15u); const vb al = SHIFT((u32)wp & 15); vb wc = w[0]; int n;
#define LOOP(K) if ((n = g[K - 1]) > 0) { const vf l_ = K == 1 ? lim : spu_mul(lim, spu_splats(255.f)), tx = S(l_, l_, s0), ty = S(l_, l_, s1), nr = S(l_, l_, s2); \
    do { vb q1 = w[1], q2 = w[2], qa = S(wc, q1, al), qb = S(q1, q2, al); vf r0, r1, r2, r3, X, Y, W, rc, a0, a1, b0, b1, lx, ly; vu c; wc = q2; w += 2; \
        CORNER(r0, v[0], qa, wA, nA, K) CORNER(r1, v[1], qa, wB, nB, K) CORNER(r2, v[2], qb, wA, nA, K) CORNER(r3, v[3], qb, wB, nB, K) \
        a0 = S(r0, r1, x01); a1 = S(r2, r3, x01); b0 = S(r0, r1, w01); b1 = S(r2, r3, w01); X = S(a0, a1, lo); Y = S(a0, a1, hi); W = S(b0, b1, lo); \
        rc = spu_re(W); rc = spu_madd(spu_nmsub(W, rc, one), rc, rc); lx = spu_madd(W, kx, tx); ly = spu_madd(W, ky, ty); \
        c = (vu)S((vb)S((vb)spu_cmpgt(X, lx), (vb)spu_cmpgt(spu_xor(lx, sign), X), c2), (vb)S((vb)spu_cmpgt(Y, ly), (vb)spu_cmpgt(spu_xor(ly, sign), Y), c2), c4); \
        ao = spu_and(ao, c); c = spu_sel(c, spu_cmpgt(W, nr), spu_splats(1u)); X = spu_mul(X, rc); Y = spu_mul(Y, rc); a0 = S(X, Y, x01); a1 = S(X, Y, o23); \
        o[0] = S(a0, (vf)c, e0); o[1] = S(a0, (vf)c, e1); o[2] = S(a1, (vf)c, e2); o[3] = S(a1, (vf)c, e3); o += 4; v += 4; } while (--n); }
    LOOP(1) LOOP(2) LOOP(3) LOOP(4)
    allout = ao; return o;
}
/* n triangles from the list ip (any even address): appends the visible ones at byte position pos of out; returns the new position */
static __attribute__((noinline)) u32 triangles(const u8 *ip, int n, u32 pos) {
    const vf *V = (const vf *)ARENA; const vb al = SHIFT((u32)ip & 15);
    const vb u0 = { 128, 128, 0, 1, 128, 128, 2, 3, 128, 128, 4, 5, 128, 128, 6, 7 }, u1 = { 128, 128, 8, 9, 128, 128, 10, 11, 128, 128, 12, 13, 128, 128, 14, 15 };
    const vb x01 = P(0, 16, 4, 20), lo = P(0, 4, 16, 20), hi = P(8, 12, 24, 28), c01 = P(8, 24, 8, 24); const vb six = { 255, 255, 255, 255, 255, 255, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 };
    const vf ab = (vf)spu_splats(0x7fffffffu), mg = spu_splats(.25f), ad = spu_splats(.125f);      /* safety of the back side rule: every corner may lie 1/8 pixel (of 960 x 720) beside the calculated place. The chip rounds corners to 1/16 pixel of the real picture, so this is enough down to pictures of about 350 x 260 (split screen) */
    vb acc = (pos & 15) ? *(vb *)(out + (pos & ~15u)) : spu_splats((u8)0); const vb *q = (const vb *)((u32)ip & ~15u); vb qc = q[0];
    for (; n > 0; n -= 8, ip += 48) {
        vb q1 = q[1], q2 = q[2], q3 = q[3], a = S(qc, q1, al), b = S(q1, q2, al), c = S(q2, q3, al); q += 3; qc = q3; u32 m = 0; int g;
        vu i0 = spu_sl((vu)S(a, a, u0), 4), i1 = spu_sl((vu)S(a, a, u1), 4), i2 = spu_sl((vu)S(b, b, u0), 4), i3 = spu_sl((vu)S(b, b, u1), 4), i4 = spu_sl((vu)S(c, c, u0), 4), i5 = spu_sl((vu)S(c, c, u1), 4);
#define V_(i, k) (*(const vf *)((u32)V + spu_extract(i, k)))
#define FOUR(A, B_, C) { vf a0 = V_(A, 0), b0 = V_(A, 1), c0 = V_(A, 2), a1 = V_(A, 3), b1 = V_(B_, 0), c1 = V_(B_, 1), a2 = V_(B_, 2), b2 = V_(B_, 3), c2 = V_(C, 0), a3 = V_(C, 1), b3 = V_(C, 2), c3 = V_(C, 3); \
            vu k0 = spu_and(spu_and((vu)a0, (vu)b0), (vu)c0), k1 = spu_and(spu_and((vu)a1, (vu)b1), (vu)c1), k2 = spu_and(spu_and((vu)a2, (vu)b2), (vu)c2), k3 = spu_and(spu_and((vu)a3, (vu)b3), (vu)c3); \
            vu K = S(S(k0, k1, c01), S(k2, k3, c01), lo); vf p, r, ax, ay, bx, by, cx, cy, d; \
            p = S(a0, a1, x01); r = S(a2, a3, x01); ax = S(p, r, lo); ay = S(p, r, hi); p = S(b0, b1, x01); r = S(b2, b3, x01); bx = S(p, r, lo); by = S(p, r, hi); p = S(c0, c1, x01); r = S(c2, c3, x01); cx = S(p, r, lo); cy = S(p, r, hi); \
            bx = spu_sub(bx, ax); by = spu_sub(by, ay); cx = spu_sub(cx, ax); cy = spu_sub(cy, ay); d = spu_msub(bx, cy, spu_mul(by, cx)); \
            p = spu_add(spu_add(spu_and(bx, ab), spu_and(by, ab)), spu_add(spu_and(cx, ab), spu_and(cy, ab))); d = spu_madd(p, mg, spu_add(d, ad)); \
            vu D = spu_or((vu)spu_cmpgt(K, 1), spu_and((vu)d, spu_sl(K, 31))); m = m << 4 | spu_extract(spu_gather(spu_rlmask(D, -31)), 0); }
        FOUR(i0, i1, i2) FOUR(i3, i4, i5)
        m ^= 255; if (n < 8) m &= 0xff00u >> n;
        if (__builtin_expect(m != 0, 0)) for (g = 0; g < 8; g++) if (m & 128 >> g) {
            u32 s = (u32)ip + 6 * g, off = pos & 15; vb t = spu_and(spu_or(spu_slqwbyte(*(const vb *)(s & ~15u), s & 15), spu_rlmaskqwbyte(*(const vb *)((s & ~15u) + 16), (int)(s & 15) - 16)), six);
            acc = spu_or(acc, spu_rlmaskqwbyte(t, -(int)off)); *(vb *)(out + (pos & ~15u)) = acc; pos += 6; if (off + 6 >= 16) { acc = spu_slqwbyte(t, 16 - off); *(vb *)(out + (pos & ~15u)) = acc; }
        }
    }
    return pos;
}
static inline void getv(const struct surf *s, u32 c) {                          /* 256 corners */
    u32 l = s->nv - 256 * c, p = s->pos + 4096 * c, w = s->wts + 2048 * c, d = w & 15; if (l > 256) l = 256;
    dma(pbuf[c & 1] + (p & 112), p, 16 * l, 4 + (c & 1), GET); dma(wbuf[c & 1] + (w & 112), w - d, (8 * l + d + 15) & ~15u, 4 + (c & 1), GET);
}
static inline void geti(const struct surf *s, u32 c) {                          /* 512 triangles */
    u32 l = s->nt - 512 * c, p = s->idx + 3072 * c, d = p & 15; if (l > 512) l = 512;
    dma(ibuf[c & 1] + (p & 112), p - d, (6 * l + d + 15) & ~15u, 6 + (c & 1), GET);
}
/* all skinned surfaces of one bone job: n places from the address ents on; mat = its matrices in the local store (offset off0 at the first one, len bytes) */
static SMALL void model(u32 ents, u32 n, u32 mat, int off0, int len, vf org0) {
    u32 i, k, pos, wb, ns, haveb = ~0u, tab = base0 + TABLE; const vb x_ = { 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 0, 1, 2, 3 }, y_ = { 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 4, 5, 6, 7 }, z_ = { 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 128, 8, 9, 10, 11 };
    vf d = spu_sub(org0, cam[4]), ox = S(d, d, x_), oy = S(d, d, y_), oz = S(d, d, z_);
    wb = ents & ~127u; dma(ebuf, wb, 1024, 1, GET); done(1 << 1);
    for (i = 0, pos = ents; i < n; ) {
        for (ns = 0; i < n && ns < NB; i++) {
            u32 e; int w0; if (pos + 36 > wb + 1024) { wb = pos & ~127u; dma(ebuf, wb, 1024, 1, GET); done(1 << 1); }
            e = (u32)ebuf + pos - wb; w0 = (int)U(e);
            if (w0 == -2) { pos += 4; continue; } if (w0 <= -16) { pos += 36 + 36 * (-16 - w0); continue; }
            if (w0 >= 0) { struct surf *s = &sf[ns]; s->mat = mat + w0 - off0; s->nb = B(e + 13); s->slot = tab + (((pos - fd) >> 5) << 2); s->idx = U(e + 4); dma(sbuf[ns], s->idx & ~15u, 128, 1, GET); ns++; }
            pos += 36;
        }
        if (!ns) break; done(1 << 1);
        for (k = 0; k < ns; k++) dma(bbuf[k], U(sbuf[k] + 48) & ~15u, 96, 1, GET);
        done(1 << 1);
        for (k = 0; k < ns; k++) {
            struct surf *s = &sf[k]; const u8 *x = sbuf[k], *b = bbuf[k]; u32 a = U(x + 40), p = U(b + 52), w = U(b + 60);
            s->org = *(const vf *)x; s->nv = H(x + 24); s->nt = H(x + 26); s->block = s->list = 0; s->e[0] = H(x + 60); s->e[1] = s->e[0] + H(x + 62); s->e[2] = s->e[1] + H(x + 64);
            if (U(x + 20) & 0x400) a = a >> 30 == 3 ? a - 0xc0000000u : (a - IO) | 0x80000000u; else a += U(b + 64);
            s->idx = a; s->on = (a & p & w) >> 31 && (U(x + 20) & 0x183) == 0x83 && s->nv <= MAXV && s->nt && s->nt * 6 + 512 <= OUTSZ && s->nb <= 224 && s->mat + 48 * s->nb <= mat + (u32)len && !((p + U(x + 32)) & 15) && !(w & 7) && !(a & 1);
            s->pos = (p & 0x7fffffff) + IO + U(x + 32); s->wts = (w & 0x7fffffff) + IO + 8 * U(x + 68); if (s->on) s->idx = (a & 0x7fffffff) + IO;
        }
        first = 0; for (k = 0; k < ns && !sf[k].on; k++) ; if (k < ns) { getv(&sf[k], 0); if (sf[k].nv > 256) getv(&sf[k], 1); }
        for (k = 0; k < ns; k++) {
            struct surf *s = &sf[k]; u32 c, m; st[0]++; st[1] += s->nt;
            if (opos + (s->on ? 6 * s->nt : 3 * s->nt >> 6) + 512 > OUTSZ) flush(k);
            if (!s->on) { st[2]++; st[4] += s->nt; if (s->nt) block(s, s->idx & 0x7fffffff, 0x10 | s->idx >> 31, 3 * s->nt, 0); continue; }
            if (s->mat != haveb) { bones((const vf *)s->mat, s->nb, ox, oy, oz); haveb = s->mat; }
            geti(s, 0); if (s->nt > 512) geti(s, 1);
            allout = spu_splats(~0u);
            { vf *o = (vf *)ARENA, scale = spu_shuffle(s->org, s->org, SPL(3)), org = spu_shuffle(s->org, s->org, ((vb)P(0, 4, 8, 0x80))); m = (s->nv + 255) >> 8;
              for (c = 0; c < m; c++) { int g[4], z = 0, t = 64 * c, q, l = ((s->nv + 3) >> 2) - t; if (l > 64) l = 64; done(1 << (4 + (c & 1))); if (c + 1 < m && c) getv(s, c + 1);
                  for (q = 0; q < 3; q++) { int e = (int)(s->e[q] >> 2) - t; if (e > l) e = l; g[q] = e > z ? e - z : 0; if (e > z) z = e; } g[3] = l - z;     /* a group of 4 takes the way of its last corner */
                  o = corners(o, (const vb *)(pbuf[c & 1] + ((s->pos + 4096 * c) & 112)), wbuf[c & 1] + ((s->wts + 2048 * c) & 127), g, org, scale); } }
            st[5] += s->nv;
            for (c = k + 1; c < ns && !sf[c].on; c++) ; if (c < ns) { getv(&sf[c], 0); if (sf[c].nv > 256) getv(&sf[c], 1); }
            { vu a = spu_and(allout, spu_rlqwbyte(allout, 8)); a = spu_and(a, spu_rlqwbyte(a, 4)); if (spu_extract(a, 0)) { st[3]++; done(3 << 6); continue; } }      /* the whole surface lies outside of one edge */
            { u32 q = opos, l0 = opos; m = (s->nt + 511) >> 9;
              for (c = 0; c < m; c++) { u32 l = s->nt - 512 * c; if (l > 512) l = 512; done(1 << (6 + (c & 1))); if (c + 1 < m && c) geti(s, c + 1); q = triangles(ibuf[c & 1] + ((s->idx + 3072 * c) & 127), l, q); }
              if (q == l0) st[3]++; else { st[4] += (q - l0) / 6; opos = q; block(s, 0, 0x11, (q - l0) >> 1, (u32)out + l0); } }
        }
        flush(ns);
    }
}
/* The camera of the lists. (1) Its last row becomes the one the vertex programs get (c375): the drawing job calculates it as matrix times eye, in these steps, cut off after 24 bits. It should be 0, 0, near, 0, but it is wrong by some
 * units in the last place of numbers as large as the eye's coordinates, and the chip adds that to every corner (1 pixel * w at 8000 units from the middle of the world, 8 at 65000). The empty asm line keeps the compiler from
 * making one step out of two. (2) The arms and the weapon have a matrix of their own (same picture, other near plane), its last row is wrong by other units. So the limits grow with the size of the numbers:
 * lim = { 1.2 n, 0.9 n, n } with n = 4 or sum / 2^19: outside means 1 + lim / w pixels beside the picture, a back side counts only behind w = n (so the difference of two corners stays far below 1/8 pixel). */
static SMALL void camera(void) {
    const vf ab = (vf)spu_splats(0x7fffffffu), k1 = { 480.f / 524288, 360.f / 524288, 0.f, 0.f }, k2 = { 1.2f, .9f, 1.f, 0.f }, four = spu_splats(4.f); const vb s0 = SPL(0), s1 = SPL(1), s2 = SPL(2); vf e, z, p, q;
    dma(cam, base0 + CAMERA, 80, 1, GET); done(1 << 1); e = cam[4]; z = S(e, e, s2); p = spu_mul(S(e, e, s0), cam[0]); q = spu_mul(S(e, e, s1), cam[1]); __asm__("" : "+r"(q));
    cam[3] = spu_add(spu_madd(z, cam[2], p), spu_add(q, cam[3])); z = spu_mul(z, cam[2]); p = spu_mul(spu_add(spu_and(p, ab), spu_add(spu_and(q, ab), spu_and(z, ab))), k1);
    q = S(p, p, s1); p = S(p, p, s0); p = spu_sel(p, q, spu_cmpgt(q, p)); p = spu_sel(four, p, spu_cmpgt(p, four)); lim = spu_mul(p, k2);
}
/* notes a figure in the list of the picture; 0 = the camera is already finished, do the work now */
static SMALL int note(u32 hd, u32 p, const struct item *t) {
    volatile u32 *h = (volatile u32 *)line; volatile vu *v = (volatile vu *)line; u32 i;
    for (;;) {
        getl(hd);
        if (h[0] != p) {                                                        /* first one of this picture: empty list, no piece of memory, table = "return" = not known yet */
            v[0] = (vu){ p, spu_extract(v[0], 1), 1, 0 }; v[1] = v[2] = v[3] = (vu){ 0, 0, 0, 0 };
            if (!putl(hd)) continue;
            { vu *z = (vu *)ARENA; for (i = 0; i < 1024; i++) z[i] = spu_splats(0x20000u); } dma((void *)ARENA, base0 + TABLE, 16384, 1, PUT); dma((void *)ARENA, base0 + TABLE + 16384, 16384, 1, PUT); done(1 << 1);
            do { getl(hd); h[2] &= ~1u; } while (!putl(hd));
            continue;
        }
        if (h[2] & 1) continue;                                                 /* another job empties the table */
        if (h[1] == p) return 0;
        i = h[3]; if (i >= MAXI || t->len > 74 * 128) { h[2] |= 2; if (putl(hd)) return 1; continue; }      /* too many, or more matrices than the buffer of the job (17700..19c00) holds: this picture uses the game's own lists */
        h[3] = i + 1; if (putl(hd)) break;
    }
    dma(t, base0 + ITEMS + 32 * i, 32, 1, PUT); done(~0u);                      /* the matrices must have arrived, too */
    do { getl(hd); h[8 + (i >> 5)] |= 0x80000000u >> (i & 31); } while (!putl(hd));
    return 1;
}
/* takes the next note; 0 = no more */
static SMALL int take(u32 hd, u32 p, struct item *t) {
    volatile u32 *h = (volatile u32 *)line; u32 i;
    for (;;) {
        getl(hd); if (h[0] != p || h[2] & 2) return 0; i = h[4]; if (i >= h[3]) return 0;
        if (!(h[8 + (i >> 5)] << (i & 31) >> 31)) continue;                     /* its job is just writing it */
        h[4] = i + 1; if (putl(hd)) break;
    }
    dma(t, base0 + ITEMS + 32 * i, 32, 1, GET); done(1 << 1); return 1;
}
void start(u32 mat, int off0, int len) __attribute__((section(".start")));
SMALL void start(u32 mat, int off0, int len) {
    static struct item t; u32 cmd = U(0x19c00), info = U(0x19c50), k, p, hd, t0 = 0, sw = head[1];
    if (!(sw & 1)) return;
    if (sw & 2) t0 = spu_readch(SPU_RdDec);
    fd = U(info + 360); for (k = 0; k < 3; k++) ((vu *)st)[k] = (vu){ 0, 0, 0, 0 }; opos = 0;
    dma(pic, fd + 0xca600, 16, 1, GET); dma(pool, fd + 0xca500, 16, 1, GET); done(~0u); /* all tags: the job without surfaces has never waited for its own load to 7200 (tag 2, 32 bytes), that place is ARENA now */ p = spu_extract(pic[0], 3); base0 = spu_extract(pool[0], 2); hd = base0 + LIMIT;
    if (len) {
        const float *o = (const float *)(cmd + 32); t.ents = U(cmd); t.n = H(cmd + 44); t.mat = base0 + ROOM + 144 * ((u32)off0 >> 7); t.off0 = off0; t.len = len; t.org[0] = o[0]; t.org[1] = o[1]; t.org[2] = o[2]; st[10]++;
        if (!note(hd, p, &t)) { camera(); st[11]++; model(t.ents, t.n, mat, off0, len, *(const vf *)(cmd + 32)); }
    } else if (U(cmd + 52) == MARK) {
        camera();
        while (take(hd, p, &t)) { vf o = { t.org[0], t.org[1], t.org[2], 0.f }; const vu *q = (const vu *)PIECES; vu *z = (vu *)MATS; u32 n = (u32)(t.len + 127) >> 7;
            dma((void *)PIECES, t.mat, 144 * n, 1, GET); done(1 << 1); for (; n; n--, q += 9, z += 8) { z[0] = q[1]; z[1] = q[2]; z[2] = q[3]; z[3] = q[4]; z[4] = q[5]; z[5] = q[6]; z[6] = q[7]; z[7] = q[8]; }
            model(t.ents, t.n, MATS, t.off0, t.len, o); }
    }
    if ((sw & 2) && head[2]) { volatile vu *q = (volatile vu *)line; st[6] = t0 - spu_readch(SPU_RdDec); st[7] = 1; do { getl(head[2]); for (k = 0; k < 3; k++) q[k] += ((vu *)st)[k]; } while (!putl(head[2])); }
}
