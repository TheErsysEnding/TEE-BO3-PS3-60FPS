/* flat.c - runs at the end of the game's own drawing jobs (r_draw_depth, r_draw_lit, r_draw_lit_bsp, r_draw_lit_static_model) in place of the function that closes a finished list of drawing commands.
 * It writes the list again IN ITS OWN MEMORY as one piece for the reader of the chip: blocks that the list calls stand in the stream itself, empty words are gone, and commands that write a value
 * which is there already since the beginning of the same list are gone.  Then it closes the list like the game's function (counter in the head of the list).
 * The place comes from the words that were saved; pieces of the list that are read already are used again; at most some new pieces of 16 KB per list from the command memory of the picture.
 * Whatever is not known: the rest of the list stays as it is behind a jump. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned char u8; typedef vector unsigned int vu; typedef vector unsigned char vb;
#define IO 0x30000000u                       /* main memory the chip can read starts here */
#define JOB 0x3f80                           /* 128 bytes that describe the job; +48 = data of this picture, +60 kind of a depth list (byte), +67 number of a light list (byte) */
#define JMP 0x20000000u
#define POISON 0x5ee5a11du                   /* value of a register nobody has written yet; a real value that looks like this is always written */
#define SEND 0x800                           /* a half of the output buffer goes to the main memory from this size on */
#define RUN 0x800                            /* longest row of words that is copied at once, also the longest command */
#define BIG 0x1000                           /* longest block */
#define LIVE 0x7fffffffu                     /* 'end' of the output while it runs behind the input in the same piece */
#define PART 0x1000                          /* a piece comes in parts of this size */
#ifndef ON
#define ON 1
#endif
/* mark; switch (1 = on, 2 = count, 4 = without the 'condition off' that stands directly before the next condition); depth lists (bit = kind); light lists (bit = number); end of the command memory for new pieces; new pieces per list; address of the counters (128 bytes) or 0 */
volatile u32 head[8] __attribute__((section(".head"), aligned(16))) = { 0xf1a70001, ON, 0x61ffffff, 0xffffffff, 0x300000, 12, 0, 0 };
enum { GET = 0x40, PUT = 0x20, GETLLAR = 0xd0, PUTLLC = 0xb4 };
enum { T_OUT = 1, T_BLK = 3, T_IN = 4 };     /* transfer groups; T_OUT + 0, + 1; T_IN + 0 .. 3 */
#include "tab.h"
static vu rg[512] __attribute__((aligned(128))), cs[512], vp[512];                /* what the chip has: registers, constants, vertex program */
static u8 ip_[RUN + 0x4000 + 128] __attribute__((aligned(128)));                  /* the piece of the list that is read; in front of it the rest of the piece before when a command goes on in the next one */
#define ib (ip_ + RUN)
#define IE ((u32)ib + 0x4000)
static u8 bb[BIG + 256] __attribute__((aligned(128)));                            /* the called block */
static u8 ob[2][SEND + RUN + 384] __attribute__((aligned(128)));
static u8 line[128] __attribute__((aligned(128)));
static struct { u32 h, o, oe, op, os, half, live, lfree, eo, fh, ft, grabs, maxg, lim, cnt, pool, stop, out, blocks, kept; } S;
static u32 fs[32], fe[32];
#define LIKE(x) __builtin_expect(!!(x), 1)
#define RARE(x) __builtin_expect(!!(x), 0)

static inline void dma(const void *ls, u32 ea, u32 n, u32 tag, u32 c) { spu_writech(MFC_LSA, (u32)ls); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, ea); spu_writech(MFC_Size, n); spu_writech(MFC_TagID, tag); spu_writech(MFC_Cmd, c); }
static inline void done(u32 m) { spu_writech(MFC_WrTagMask, m); spu_writech(MFC_WrTagUpdate, 2); (void)spu_readch(MFC_RdTagStat); }
#define U(a) (*(u32 *)(a))
static const vb ident = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 };
/* the words of one draw: 41714 0 8181c a t 41808 kind (n words) 1824 .. 41808 0 */
static const vb pick = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 20, 21, 22, 23 };
static const vu draw = { 0x41714, 0, 0x8181c, 0x41808 }, lenm = { 0, 0, 0, 0xe003ffff }, lenv = { 0, 0, 0, 0x40001824 };
static const vb two = { 0, 1, 2, 3, 16, 17, 18, 19, 0, 1, 2, 3, 16, 17, 18, 19 }, four = { 0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19, 20, 21, 22, 23 };
static const vu count = { 0, 1, 2, 3 };
static inline vu lq(u32 a) { return *(vu *)a; }                                     /* the machine ignores the last four bits of the address */
static inline vb turn(u32 s) { return (vb)spu_add((vu)ident, spu_splats((s & 15) * 0x01010101u)); }        /* bytes from place s on out of two neighbouring quadwords */
/* n bytes (words) from s to d, both at any word; writes up to 95 bytes more behind the end */
static inline void copy(u32 d, u32 s, u32 n) {
    u32 k = d & 15, e = d + n; s -= k; d &= ~15u; { vb p = turn(s); vu a = lq(s), b = lq(s + 16), c = lq(s + 32), f = lq(s + 48), g = lq(s + 64), h = lq(s + 80), keep = spu_rlmaskqwbyte(spu_splats(~0u), -(int)k);         /* keep: 0 in the first k bytes */
        *(vu *)d = spu_sel(lq(d), spu_shuffle(a, b, p), keep); *(vu *)(d + 16) = spu_shuffle(b, c, p); *(vu *)(d + 32) = spu_shuffle(c, f, p); *(vu *)(d + 48) = spu_shuffle(f, g, p); *(vu *)(d + 64) = spu_shuffle(g, h, p); d += 80;
        while (RARE(d < e)) { b = lq(s + 96); c = lq(s + 112); f = lq(s + 128); g = lq(s + 144); *(vu *)d = spu_shuffle(h, b, p); *(vu *)(d + 16) = spu_shuffle(b, c, p); *(vu *)(d + 32) = spu_shuffle(c, f, p); *(vu *)(d + 48) = spu_shuffle(f, g, p); h = g; s += 64; d += 64; } }
}
/* the filled part of the output buffer goes away; all != 0: with the last, not full quadword */
static void send(u32 all) {
    u32 n = S.op - S.os, l = all ? (n + 15) & ~15u : n & ~15u, h = S.half, no; if (l) dma((void *)S.os, S.o - n, l, T_OUT + h, PUT);
    h ^= 1; done(1 << (T_OUT + h)); no = (u32)ob[h] + ((S.o - n + l) & 127); *(vu *)no = lq(S.op); S.os = no; S.op = no + (n - l); S.half = h; if (all) S.op = no;
}
static void word(u32 w) { U(S.op) = w; S.op += 4; S.o += 4; }
/* the output leaves its place: words behind it in the same quadword stay as they are in the main memory (only if they can still be needed) */
static void tail(void) { if (S.live && S.o & 15) copy(S.op, S.o - S.eo, 16 - (S.o & 15)); send(1); }
static void start(u32 a) { S.o = a; S.os = S.op = (u32)ob[S.half] + (a & 127); }
static u32 atomic_add(u32 ea, u32 n, u32 lim) {                                     /* old value or ~0 */
    u32 *p = (u32 *)(line + (ea & 127)), v; do { dma(line, ea & ~127u, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); spu_dsync(); v = *p; if (v + n > lim) return ~0u; *p = v + n; spu_dsync(); dma(line, ea & ~127u, 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat)); return v;
}
static void push(u32 a, u32 e) { a = (a + 15) & ~15u; e &= ~15u; if ((int)(e - a) >= 256 && S.ft - S.fh < 32) { fs[S.ft & 31] = a; fe[S.ft++ & 31] = e; } }
/* another place for the output with n bytes in a row; at = end of what has been read of the piece */
static int next(u32 n, u32 at) {
    u32 i, a = 0, e = 0, lv = 0;
    for (i = S.fh; i != S.ft; i++) if (fe[i & 31] - fs[i & 31] >= n + 4) { a = fs[i & 31]; e = fe[i & 31] - 4; for (; i != S.fh; i--) { fs[i & 31] = fs[(i - 1) & 31]; fe[i & 31] = fe[(i - 1) & 31]; } S.fh++; break; }
    if (!a && !S.live && (int)(at - S.lfree) >= (int)n) { a = S.lfree; e = LIVE; lv = 1; }
    if (!a && S.grabs < S.maxg) { u32 v; v = atomic_add(S.cnt, 0x4000, S.lim); if (v != ~0u) { a = S.pool + v; e = a + 0x3ffc; S.grabs++; } else S.grabs = S.maxg; }
    if (!a) return 0;
    word(JMP | (a - IO)); { u32 o = S.o, oe = S.oe, l = S.live; tail(); if (l) S.lfree = (o + 15) & ~15u; else push(o, oe + 4); }
    S.live = lv; S.oe = e; start(a); return 1;
}
/* loads the block at t; returns its words without the return, or ~0 when it is not usable; ip = its first word in the local store */
static u32 block(u32 t, u32 *ip) {
    u32 off = t & 127, have, p, pl = ~0u; dma(bb, t - off, 1024, T_BLK, GET); done(1 << T_BLK); have = (u32)bb + 1024; p = (u32)bb + off; *ip = p;
    for (;;) {
        u32 w, k, m; while (RARE(p >= have)) { if (have >= (u32)bb + BIG) return ~0u; dma((void *)have, t - off + have - (u32)bb, 1024, T_BLK, GET); done(1 << T_BLK); have += 1024; }
        w = U(p); if (RARE(w & 0xe003e003)) return w == 0x20000 ? (p - *ip) >> 2 : ~0u; k = w >> 18; m = w & 0x1ffc; p += 4 + 4 * k; if (k > RUN / 4 - 2) return ~0u;
        if (m == 0x1e9c && k) { if (k > 2) return ~0u; pl = p > have ? ~0u : U(p - 4 * k); } if (m >= 0xb80 && m < 0xc00 && k) { if (m != 0xb80 || k & 3 || pl + (k >> 2) > 512) return ~0u; pl += k >> 2; }
    }
}
static void forget(void) { u32 i; vu p = spu_splats(POISON), q = { POISON, 0xa30c97f1, 0x1b7d4e63, 0xc8f2059b }; for (i = 0; i < 512; i++) { rg[i] = p; cs[i] = q; vp[i] = q; } }
#define PS(a) (((a) + PART) & -PART)
/* loads the rest of the piece from a on in parts, its end always comes to IE; returns the place of a; the first part is there, ie = its end */
static u32 fetch(u32 a, u32 *ie) {
    u32 e = S.h + ((a - S.h) & ~0x3fffu) + 0x4000, f = a & ~127u, p, q; S.eo = e - IE; p = f - S.eo;
    for (q = (u32)ib + PART; q <= IE; q += PART) if (p < q) { dma((void *)p, p + S.eo, q - p, T_IN + ((q - (u32)ib) / PART - 1), GET); if (p == f - S.eo) *ie = q; p = q; }
    done(1 << (T_IN + ((*ie - (u32)ib) / PART - 1))); return a - S.eo;
}
#define REG(x) (((u32 *)rg)[x])
static inline u32 least(u32 a, u32 b) { return a < b ? a : b; }

/* the rare way of FLUSH: also sends */
static __attribute__((noinline)) void flushc(u32 ip, u32 rs) { u32 n = ip - rs; if (n) { copy(S.op, rs, n); S.op += n; S.o += n; } if (S.op - S.os >= SEND) send(0); }

static void flat(void) {
    u32 ip, ie, np, rs, w, k, x, t, lim, o, op, oe, inblk = 0, ret = 0, lie = 0, fin = 0, pend = ~0u, at = ~0u, i, callw, off = 0, drop = head[1] & 4;
/* the words rs .. ip wait to be copied; lim = end of what may wait: end of the input, of the output place (16 bytes stay free there for words of our own), or RUN; off: a 'condition off' that is not written yet */
#define OUT() (S.o = o, S.op = op)
#define IN() (o = S.o, op = S.op, oe = S.oe)
#define LIM() do { int r_ = (int)(oe - 16 - o), l_ = (int)(ie - rs); r_ = r_ > 0 ? r_ : 0; l_ = l_ < RUN ? l_ : RUN; lim = rs + (r_ < l_ ? r_ : l_); } while (0)
#define FLUSH() do { u32 n_ = ip - rs; copy(op, rs, n_); op += n_; o += n_; if (RARE(op - S.os >= SEND)) { OUT(); send(0); IN(); } } while (0)
#define FLUSHC() do { OUT(); flushc(ip, rs); IN(); rs = ip; } while (0)
#define PUTW(v) do { U(op) = (v); op += 4; o += 4; } while (0)
#define OFF() do { if (RARE(off)) goto emit; } while (0)
    forget(); S.live = 1; S.oe = LIVE; ip = fetch(S.h, &ie); { u32 q = S.cnt - 0xda268 + 0xca508; dma(line, q & ~15u, 16, T_BLK, GET); done(1 << T_BLK); S.pool = U(line + (q & 15)); }
    if (U(ip) != (JMP | (S.h - IO)) || U(ip + 4) != 1) { S.kept |= 0x10000; return; }
    callw = U(ip + 16); S.lfree = 0; start(S.h + 0x80); ip += 0x80; IN(); rs = ip; LIM();
    for (;;) {
        w = U(ip);
        if (w == 0x41714) {
            vb p = turn(ip); vu a = lq(ip), b = lq(ip + 16), c = lq(ip + 32), q0 = spu_shuffle(a, b, p), q1 = spu_shuffle(b, c, p); u32 g; np = ip + 32 + (spu_extract(q1, 3) >> 16 & 0x1ffc);
            g = spu_extract(spu_gather(spu_and(spu_cmpeq(spu_shuffle(q0, q1, pick), draw), spu_cmpeq(spu_and(q1, lenm), lenv))), 0);
            if (LIKE(g == 15 && np + 8 <= lim)) { OFF(); b = lq(np); c = lq(np + 4); if (LIKE(spu_extract(spu_rlqwbyte(b, np), 0) == 0x41808 && spu_extract(spu_rlqwbyte(c, np + 4), 0) == 0)) np += 8; ip = np; continue; }
        }
        if (RARE(w & 0xe003e003)) goto special;
        if (!w) {                                                                            /* empty words */
            u32 c; if (RARE(ip >= lim)) goto edge; if (ip != rs) FLUSH();
        empty:
            do { vu a = lq(ip), b = lq(ip + 16), q = spu_shuffle(a, b, turn(ip)); c = spu_extract(spu_cntlz(spu_xor(spu_gather(spu_cmpeq(q, 0)), 15)), 0) - 28; ip += 4 * c; } while (RARE(c == 4 && ip < ie));
            ip = least(ip, ie); rs = ip; LIM(); continue;
        }
        x = w >> 2 & 0x7ff; t = tab[x]; k = w >> 18; np = ip + 4 + 4 * k;
        if (RARE(np > lim)) goto edge;
        if (t > 5) {                                                                         /* plain registers */
            if (k == 1) { u32 v = U(ip + 4); if (REG(x) != v) { REG(x) = v; ip = np; continue; } if (RARE(v == POISON)) { ip = np; continue; } if (ip != rs) FLUSH(); rs = ip = np; LIM(); continue; }
            if (RARE(k > t - 5)) { for (i = 0; i < k && x + i < 2048; i++) REG(x + i) = POISON; ip = np; continue; }
            { u32 lo = k, hi = 0; for (i = 0; i < k; i++) { u32 v = U(ip + 4 + 4 * i); if (REG(x + i) == v && v != POISON) continue; REG(x + i) = v; if (lo == k) lo = i; hi = i + 1; }
              if (hi - lo == k || k - (hi - lo) < 2 && hi) { ip = np; continue; }
              FLUSHC(); if (hi) { PUTW((hi - lo) << 18 | (4 * x + 4 * lo)); do { PUTW(U(ip + 4 + 4 * lo)); } while (++lo < hi); } rs = ip = np; LIM(); continue; }
        }
        if (t == 5) {                                                                        /* condition */
            if (U(ip + 4) == 0x01000000 && drop && k == 1) { off = 1; if (ip != rs) FLUSH(); ip = np; goto empty; }
            off = 0; ip = np; continue;
        }
        if (t == 4 || !t) {                                                                  /* goes out as it is */
            if (!t) OFF(); if (k > 1 && (k > 64 || tab[x + k - 1] > 5)) for (i = 0; i < k && x + i < 2048; i++) REG(x + i) = POISON;
            ip = np; continue;
        }
        if (t == 1) {
            u32 p = U(ip + 4), n = (k - 1) >> 2, lo, hi; if (RARE((k - 1) & 3 || !n || p + n > 512)) { for (i = 0; i < 512; i++) cs[i] = (vu){ POISON, 0xa30c97f1, 0x1b7d4e63, 0xc8f2059b }; ip = np; continue; }
            if (LIKE(n <= 32)) {                                                             /* 4 at once; m: one bit per constant that changes, the first one is the highest */
                vu *q = cs + p; u32 s = ip + 8, m = 0; vb z = turn(s); vu a = lq(s), left = spu_splats(n); i = 0;
                do {
                    vu b = lq(s + 16), c = lq(s + 32), f = lq(s + 48), g = lq(s + 64), v0 = spu_shuffle(a, b, z), v1 = spu_shuffle(b, c, z), v2 = spu_shuffle(c, f, z), v3 = spu_shuffle(f, g, z), y0 = q[0], y1 = q[1], y2 = q[2], y3 = q[3], e, l;
                    e = spu_shuffle(spu_shuffle(spu_gather(spu_cmpeq(v0, y0)), spu_gather(spu_cmpeq(v1, y1)), two), spu_shuffle(spu_gather(spu_cmpeq(v2, y2)), spu_gather(spu_cmpeq(v3, y3)), two), four);
                    l = spu_cmpgt(left, count); m = m << 4 | spu_extract(spu_gather(spu_andc(l, spu_cmpeq(e, 15))), 0);
                    q[0] = v0; q[1] = spu_sel(y1, v1, spu_cmpgt(left, 1)); q[2] = spu_sel(y2, v2, spu_cmpgt(left, 2)); q[3] = spu_sel(y3, v3, spu_cmpgt(left, 3)); a = g; s += 64; q += 4; i += 4; left = spu_add(left, -4u);
                } while (RARE(i < n));
                if (m) { lo = spu_extract(spu_cntlz(spu_promote(m, 0)), 0) - (32 - i); hi = i - 31 + spu_extract(spu_cntlz(spu_promote(m & -m, 0)), 0); } else lo = n, hi = 0;
            } else { vu *q = cs + p, a, b; u32 s = ip + 8, all = 15; vb z = turn(s); a = lq(s); for (i = 0; i < n; i++) { vu v, y = q[i]; s += 16; b = lq(s); v = spu_shuffle(a, b, z); a = b; q[i] = v; all &= spu_extract(spu_gather(spu_cmpeq(y, v)), 0); } lo = all == 15 ? n : 0; hi = all == 15 ? 0 : n; }
            if (hi - lo == n) { ip = np; continue; }
            if (ip != rs) FLUSH(); if (!hi) { rs = ip = np; LIM(); continue; }
            PUTW((1 + 4 * (hi - lo)) << 18 | 0x1efc); PUTW(p + lo); rs = ip + 8 + 16 * lo; if (hi != n) { ip += 8 + 16 * hi; FLUSHC(); rs = np; } ip = np; LIM(); continue;
        }
        if (t == 2) {
            if (k > 2 || !k) goto stop; pend = U(ip + 4); FLUSHC(); if (k == 2) { u32 v = U(ip + 8); if (REG(0x1ea0 >> 2) != v || v == POISON) { REG(0x1ea0 >> 2) = v; PUTW(0x41ea0); PUTW(v); } } rs = ip = np; LIM(); continue;
        }
        {
            u32 n = k >> 2, all = 15; if (RARE(x != 0xb80 >> 2 || k & 3 || !k || pend + n > 512)) goto stop;
            { vu *q = vp + pend, a, b; u32 s = ip + 4; vb z = turn(s); a = lq(s); for (i = 0; i < n; i++) { vu v, y = q[i]; s += 16; b = lq(s); v = spu_shuffle(a, b, z); a = b; q[i] = v; all &= spu_extract(spu_gather(spu_cmpeq(y, v)), 0); } }
            if (all == 15) { pend += n; if (ip != rs) FLUSH(); rs = ip = np; LIM(); continue; }
            if (at != pend) { FLUSHC(); PUTW(0x41e9c); PUTW(pend); LIM(); if (np > lim) { at = pend; goto put; } }
            at = pend = pend + n; ip = np; continue;
        put:                                                                                 /* no room for the words any more: they go to the next place */
            for (i = 0; i < n; i++) vp[pend + i] = (vu){ POISON, 0xa30c97f1, 0x1b7d4e63, 0xc8f2059b }; goto edge;
        }
    emit:                                                                                /* the 'condition off' has a use after all */
        off = 0; FLUSHC(); PUTW(0x41e98); PUTW(0x01000000); LIM(); continue;
    edge:                                                                                /* this command does not fit any more: end of the input, of the place, or a long row is waiting */
        FLUSHC(); LIM();
        if (ip < ie) { w = U(ip); if (w & 0xa0030003) goto special; k = w >> 18 & 0x7ff; np = ip + 4 + 4 * k; if (k > RUN / 4 - 2) goto stop; if (np <= lim) continue; if (np <= ie) { OUT(); if (inblk) spu_stop(0x101); if (!next(np - ip + 16, np + S.eo)) goto stop; IN(); LIM(); continue; } }
        if (inblk) spu_stop(0x103);
        if (ie < IE) { done(1 << (T_IN + (ie - (u32)ib) / PART)); ie += PART; LIM(); continue; }
        /* the next piece lies directly behind this one: no jump, the commands go on */
        { u32 n = ie - ip, a = IE + S.eo; for (i = 0; i < n; i += 4) U(ip - 0x4000 + i) = U(ip + i); ip -= 0x4000; fetch(a, &ie); rs = ip; LIM(); continue; }
    special:
        if (RARE(ip >= ie)) goto edge;                                                    /* this word is not there yet */
        if (LIKE(w == 0x20000)) {                                                        /* end of a block */
            if (!inblk) goto stop; FLUSHC(); inblk = 0; ip = ret; ie = lie; if (fin) { fin = 2; OUT(); goto end; } rs = ip; LIM(); if (ip >= ie) goto edge; continue;
        }
        if (!(w & 0xa0030003)) {                                                           /* other unit, or all words into one register */
            k = w >> 18 & 0x7ff; np = ip + 4 + 4 * k; if (np > lim) goto edge; OFF(); x = w >> 2 & 0x7ff; if (!(w & 0xe000)) { if (tab[x] - 1u < 3) goto stop; REG(x) = POISON; } ip = np; continue;
        }
        if (inblk) spu_stop(0x102);
        FLUSHC(); LIM(); OUT();
        if ((w & 0xe0000003) == JMP) {
            u32 q = IO + (w & 0x1ffffffc), a = ip + S.eo;
            if (q == S.h + 0x10) { OFF(); fin = 1; w = callw; if ((w & 3) != 2) { fin = 3; goto end; } }          /* the end of the list: the block that stands at the head, then the jump back */
            else {
                if (q == a + 4) { ip += 4; rs = ip; LIM(); if (ip >= ie) goto edge; continue; }
                if (((q - S.h) ^ (a - S.h)) < 0x4000 || q < IO + 0x1000) goto stop;                         /* data between the commands: not seen so far */
                if (S.live) { S.live = 0; S.oe = a; } else push(S.lfree, a + 4);
                done(15 << T_IN); ip = fetch(q, &ie); S.lfree = q; IN(); rs = ip; LIM(); continue;
            }
        }
        if ((w & 3) == 2) {
            u32 a = ip + S.eo, q = 0, c = IO + (w & 0x1ffffffc), n = c - S.pool < 0x400000 ? ~0u : block(c, &q), room = S.live ? (fin ? S.h + ((a - S.h) | 0x3fff) - 3 : a + 4) : S.oe; S.blocks++;       /* blocks in the command memory are perhaps not finished yet */
            ret = ip + 4; lie = ie;
            if (n != ~0u && (S.o + 4 * n + 32 <= room || next(4 * n + 32, a + 4))) { IN(); inblk = 1; rs = ip = q; ie = (u32)bb + BIG + 256; LIM(); continue; }
            if (fin) { fin = 3; goto end; }
            OFF(); S.kept++; if (S.o + 4 > S.oe && !next(4, a + 4)) goto stop; word(w); if (S.op - S.os >= SEND) send(0);
            if (c - S.pool - 0x379b00 < 0x46500) for (i = 0; i < 372; i++) cs[i] = (vu){ POISON, 0xa30c97f1, 0x1b7d4e63, 0xc8f2059b };          /* matrices of a figure: constants 0 .. 371 */
            else { forget(); pend = at = ~0u; }
            IN(); rs = ip = ret; LIM(); if (ip >= ie) goto edge; continue;
        }
        goto stop;
    }
end:
    word(JMP | (S.h + (fin == 2 ? 0x14 : 0x10) - IO)); S.live = 0; tail(); return;
stop:                                                                                      /* not known: the rest stays as it is */
    FLUSHC(); OUT(); if (inblk) spu_stop(0x104);
    { u32 a = ip + S.eo; S.stop = a; if (off) { word(0x41e98); word(0x01000000); } if (!(S.live && S.o == a)) word(JMP | (a - IO)); tail(); S.kept |= 0x10000; }
}
void go(u32 h, u32 light) __attribute__((section(".go")));
void go(u32 h, u32 light) {
    u32 t0 = spu_readch(SPU_RdDec), on = head[1], kind = light ? U(JOB + 64) & 31 : U(JOB + 60) >> 24 & 31;
    S.h = h; if (on & 1 && head[light ? 3 : 2] >> kind & 1) {
        S.half = S.fh = S.ft = S.grabs = S.pool = S.stop = S.out = S.blocks = S.kept = 0; S.maxg = head[5]; S.lim = head[4]; S.cnt = U(JOB + 48) + 0xda268; flat();
    }
    done(~0u);
    { u32 *p = (u32 *)line; do { dma(line, h, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); spu_dsync(); if (!--p[1]) p[0] += 0x80; spu_dsync(); dma(line, h, 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat)); }
    if (on & 2 && head[6]) { u32 *p = (u32 *)line; t0 -= spu_readch(SPU_RdDec); do { dma(line, head[6], 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); spu_dsync(); p[0]++; p[1] += t0; if (t0 > p[2]) p[2] = t0; p[3] += S.blocks; p[4] += S.kept & 0xffff; p[5] += S.kept >> 16; p[6] += S.grabs; p[8 + kind % 24] = t0; spu_dsync(); dma(line, head[6], 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat)); }
}
