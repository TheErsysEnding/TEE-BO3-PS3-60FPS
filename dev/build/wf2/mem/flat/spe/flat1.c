/* flat.c - runs at the end of the game's own drawing jobs (r_draw_depth, r_draw_lit, r_draw_lit_bsp, r_draw_lit_static_model) in place of the function that closes a finished list of drawing commands.
 * It writes the list again IN ITS OWN MEMORY as one piece for the reader of the chip: blocks that the list calls stand in the stream itself, empty words are gone, and commands that write a value
 * which is there already since the beginning of the same list are gone.  Then it closes the list like the game's function (counter in the head of the list).
 * The place comes from the words that were saved; pieces of the list that are read already are used again; at most MAXG new pieces of 16 KB per list from the command memory of the picture.
 * Whatever is not known: the rest of the list stays as it is behind a jump. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned char u8; typedef vector unsigned int vu; typedef vector unsigned char vb;
#define IO 0x30000000u                       /* main memory the chip can read starts here */
#define JOB 0x3f80                           /* 128 bytes that describe the job; +48 = data of this picture, +60 kind of a depth list (byte), +67 number of a light list (byte) */
#define JMP 0x20000000u
#define POISON 0x5ee5a11du                   /* value of a register nobody has written yet; a real value that looks like this is always written */
#define SEND 0x800                           /* a half of the output buffer goes to the main memory from this size on */
#define RUN 0x800                            /* longest row of words that waits to be copied */
#define BIG 0x1000                           /* longest command */
#ifndef ON
#define ON 1
#endif
/* mark; switch (1 = on, 2 = count); depth lists (bit = kind); light lists (bit = number); end of the command memory for new pieces; new pieces per list; address of the counters (128 bytes) or 0 */
volatile u32 head[8] __attribute__((section(".head"), aligned(16))) = { 0xf1a70001, ON, 0x61ffffff, 0xffffffff, 0x300000, 12, 0, 0 };
enum { GET = 0x40, PUT = 0x20, GETLLAR = 0xd0, PUTLLC = 0xb4 };
enum { T_OUT = 1, T_IN = 3, T_BLK = 4 };     /* transfer groups; T_OUT + 0 and + 1 */
#include "tab.h"
static vu rg[512] __attribute__((aligned(128))), cs[512], vp[512];                /* what the chip has: registers, constants, vertex program */
static u8 ip_[BIG + 0x4000 + 128] __attribute__((aligned(128)));                  /* the piece of the list that is read; in front of it the rest of the piece before when a command goes on in the next one */
#define ib (ip_ + BIG)
#define IE ((u32)ib + 0x4000)
static u8 bb[BIG + 256] __attribute__((aligned(128)));                            /* the called block */
static u8 ob[2][SEND + RUN + BIG + 128] __attribute__((aligned(128)));
static u8 line[128] __attribute__((aligned(128)));
static struct { u32 h, o, oe, op, os, half, live, lfree, eo, fh, ft, grabs, maxg, lim, cnt, pool, in, out, blocks, kept; } S;
static u32 fs[32], fe[32];

static inline void dma(const void *ls, u32 ea, u32 n, u32 tag, u32 c) { spu_writech(MFC_LSA, (u32)ls); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, ea); spu_writech(MFC_Size, n); spu_writech(MFC_TagID, tag); spu_writech(MFC_Cmd, c); }
static inline void done(u32 m) { spu_writech(MFC_WrTagMask, m); spu_writech(MFC_WrTagUpdate, 2); (void)spu_readch(MFC_RdTagStat); }
#define U(a) (*(u32 *)(a))
/* the words of one draw: 41714 0 8181c a t 41808 kind (n words) 1824 .. 41808 0 */
static const vb pick = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 20, 21, 22, 23 };
static const vu draw = { 0x41714, 0, 0x8181c, 0x41808 }, lenm = { 0, 0, 0, 0xe003ffff }, lenv = { 0, 0, 0, 0x40001824 };
static inline vu lq(u32 a) { return *(vu *)a; }                                     /* the machine ignores the last four bits of the address */
static const vb ident = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 };
static inline vb turn(u32 s) { return (vb)spu_add((vu)ident, spu_splats((s & 15) * 0x01010101u)); }        /* bytes from place s on out of two neighbouring quadwords (no carry: at most 27) */
/* n bytes (words) from s to d, both at any word */
static inline void copy(u32 d, u32 s, u32 n) {
    u32 k = d & 15, e = d + n; s -= k; { vb p = turn(s); vu a = lq(s), b = lq(s + 16), q = spu_shuffle(a, b, p); vu keep = spu_rlmaskqwbyte(spu_splats(~0u), -(int)k);         /* keep: 0 in the first k bytes */
        q = spu_sel(lq(d), q, keep); d &= ~15u; *(vu *)d = q; d += 16;
        while (d < e) { s += 16; a = b; b = lq(s + 16); *(vu *)d = spu_shuffle(a, b, p); d += 16; } }
}
/* the filled part of the output buffer goes away; all != 0: with the last, not full quadword */
static void send(u32 all) {
    u32 n = S.op - S.os, l = all ? (n + 15) & ~15u : n & ~15u, h = S.half, no; if (l) dma((void *)S.os, S.o - n, l, T_OUT + h, PUT);
    h ^= 1; done(1 << (T_OUT + h)); no = (u32)ob[h] + ((S.o - n + l) & 127); *(vu *)no = lq(S.op); S.os = no; S.op = no + (n - l); S.half = h; if (all) S.op = no;
}
static void word(u32 w) { U(S.op) = w; S.op += 4; S.o += 4; }
/* the output leaves its place: words behind it in the same quadword stay as they are in the main memory (only if they can still be needed) */
static void tail(void) { if (S.o & 15) { if (S.live) copy(S.op, S.o - S.eo, 16 - (S.o & 15)); send(1); } else send(1); }
static void start(u32 a) { S.o = a; S.os = S.op = (u32)ob[S.half] + (a & 127); }
static u32 atomic_add(u32 ea, u32 n, u32 lim) {                                     /* old value or ~0 */
    u32 *p = (u32 *)(line + (ea & 127)), v; do { dma(line, ea & ~127u, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); spu_dsync(); v = *p; if (v + n > lim) return ~0u; *p = v + n; spu_dsync(); dma(line, ea & ~127u, 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat)); return v;
}
static void push(u32 a, u32 e) { a = (a + 15) & ~15u; e &= ~15u; if ((int)(e - a) >= 256 && S.ft - S.fh < 32) { fs[S.ft & 31] = a; fe[S.ft++ & 31] = e; } }
/* another place for the output with n bytes in a row; at = end of what has been read of the piece; opt: only if it is easy */
static int next(u32 n, u32 at, u32 opt) {
    u32 i, a = 0, e = 0, lv = 0; (void)opt;
    for (i = S.fh; i != S.ft; i++) if (fe[i & 31] - fs[i & 31] >= n + 4) { a = fs[i & 31]; e = fe[i & 31] - 4; for (; i != S.fh; i--) { fs[i & 31] = fs[(i - 1) & 31]; fe[i & 31] = fe[(i - 1) & 31]; } S.fh++; break; }
    if (!a && !S.live && (int)(at - S.lfree) >= (int)n) { a = S.lfree; e = ~0u; lv = 1; }
    if (!a && S.grabs < S.maxg) { u32 v; if (!S.pool) { u32 q = S.cnt - 0xda268 + 0xca508; dma(line, q & ~15u, 16, T_BLK, GET); done(1 << T_BLK); S.pool = U(line + (q & 15)); } v = atomic_add(S.cnt, 0x4000, S.lim); if (v != ~0u) { a = S.pool + v; e = a + 0x3ffc; S.grabs++; } else S.grabs = S.maxg; }
    if (!a) return 0;
    word(JMP | (a - IO)); { u32 o = S.o, oe = S.oe, l = S.live; tail(); if (l) S.lfree = (o + 15) & ~15u; else push(o, oe + 4); }
    S.live = lv; S.oe = e; start(a); return 1;
}
/* loads the block at t; returns its words without the return, or ~0 when it is not usable; ip = its first word in the local store */
static u32 block(u32 t, u32 *ip) {
    u32 off = t & 127, have, p, n = 0, pl = ~0u; dma(bb, t - off, 1024, T_BLK, GET); done(1 << T_BLK); have = (u32)bb + 1024; p = (u32)bb + off; *ip = p;
    for (;;) {
        u32 w; if (p >= have) { if (have >= (u32)bb + BIG) return ~0u; dma((void *)have, t - off + have - (u32)bb, 1024, T_BLK, GET); done(1 << T_BLK); have += 1024; continue; }
        w = U(p); if (w == 0x20000) return n; if (w & 0xa0030003) return ~0u; { u32 k = w >> 18 & 0x7ff, m = w & 0xfffc; p += 4;
            if (k > BIG / 8 || w & 0x40000000) return ~0u; if (m == 0x1e9c && k) { if (k > 2) return ~0u; pl = U(p); } if (m >= 0xb80 && m < 0xc00 && k) { if (m != 0xb80 || k & 3 || pl + (k >> 2) > 512) return ~0u; pl += k >> 2; } p += 4 * k; n += 1 + k; }
    }
}
static void forget(void) { u32 i; vu p = spu_splats(POISON), q = { POISON, 0xa30c97f1, 0x1b7d4e63, 0xc8f2059b }; for (i = 0; i < 512; i++) { rg[i] = p; cs[i] = q; vp[i] = q; } }
static u32 fetch(u32 a) {                                                           /* loads the rest of the piece from a on, its end always comes to IE; returns the place of a */
    u32 e = S.h + ((a - S.h) & ~0x3fffu) + 0x4000, f = a & ~127u; S.eo = e - IE; dma((void *)(f - S.eo), f, e - f, T_IN, GET); done(1 << T_IN); return a - S.eo;
}
#define REG(x) (((u32 *)rg)[x])

static void flat(void) {
    u32 ip, ie, np, rs = 0, rn = 0, w, k, me, ds, de, npre, h0, h1, inblk = 0, quiet = 0, ret = 0, lie = 0, fin = 0, pend = ~0u, at = ~0u, x, i;
    forget(); S.live = 1; S.oe = ~0u; ip = fetch(S.h); ie = IE; { u32 hw = U(ip + 16); h0 = 0; S.lfree = 0; start(S.h + 0x80); ip += 0x80; h1 = hw; }
    { u32 callw = h1; h1 = 0;
    for (;;) {
        if (__builtin_expect(ip >= ie, 0)) goto more;
        w = U(ip); npre = 0;
        if (w == 0x41714) {
            vb t = turn(ip); vu a = lq(ip), b = lq(ip + 16), c = lq(ip + 32), q0 = spu_shuffle(a, b, t), q1 = spu_shuffle(b, c, t); u32 g; k = spu_extract(q1, 3); k = k >> 18 & 0x7ff; np = ip + 32 + 4 * k;
            g = spu_extract(spu_gather(spu_and(spu_cmpeq(spu_shuffle(q0, q1, pick), draw), spu_cmpeq(spu_and(q1, lenm), lenv))), 0);
            if (g == 15 && k && k < 64 && np + 8 <= ie && !quiet) {
                a = lq(np); b = lq(np + 16); q0 = spu_shuffle(a, b, turn(np)); if (spu_extract(q0, 0) == 0x41808 && spu_extract(q0, 1) == 0) np += 8;
                ds = ip; de = np; goto emit;
            }
        }
        if (__builtin_expect(w & 0xa0030003, 0)) goto special;
        k = w >> 18 & 0x7ff; np = ip + 4 + 4 * k; ds = ip; de = np;
        if (!k) { ip = np; S.in++; continue; }
        if (__builtin_expect(np > ie, 0)) { if (k > BIG / 4 - 1) goto stop; goto more; }
        if (k > BIG / 4 - 1) goto stop;
        me = w & 0xfffc; x = me >> 2;
        if (__builtin_expect(w & 0x4000e000, 0)) { if (me < 0x2000) { if (me == 0x1efc || me == 0x1e9c || me >= 0xb80 && me < 0xc00) goto stop; REG(x) = POISON; } goto emit; }
        if (k <= plain[x]) {
            if (k == 1) { u32 v = U(ip + 4); if (REG(x) == v && v != POISON) { ip = np; continue; } REG(x) = v; goto emit; }
            { u32 lo = k, hi = 0; for (i = 0; i < k; i++) { u32 v = U(ip + 4 + 4 * i); if (REG(x + i) == v && v != POISON) continue; REG(x + i) = v; if (lo == k) lo = i; hi = i + 1; }
              if (lo == k) { ip = np; continue; }
              if (k - (hi - lo) > 1) { npre = 1; h0 = (hi - lo) << 18 | (me + 4 * lo); ds = ip + 4 + 4 * lo; de = ip + 4 + 4 * hi; } }
            goto emit;
        }
        if (me == 0x1efc) {
            u32 p = U(ip + 4), n = (k - 1) >> 2, lo, hi; if (((k - 1) & 3) || !n || p + n > 512) { for (i = 0; i < 512; i++) cs[i] = (vu){ POISON, 0xa30c97f1, 0x1b7d4e63, 0xc8f2059b }; goto emit; }
            { vu *q = cs + p, a, b; u32 s = ip + 8; vb t = turn(s); lo = n; hi = 0; a = lq(s);
              for (i = 0; i < n; i++) { vu v, o = q[i]; u32 e; s += 16; b = lq(s); v = spu_shuffle(a, b, t); a = b; q[i] = v; e = spu_extract(spu_gather(spu_cmpeq(o, v)), 0) == 15; hi = e ? hi : i + 1; lo = e || lo != n ? lo : i; } }
            if (lo == n) { ip = np; continue; }
            if (hi - lo != n) { npre = 2; h0 = (1 + 4 * (hi - lo)) << 18 | 0x1efc; h1 = p + lo; ds = ip + 8 + 16 * lo; de = ip + 8 + 16 * hi; }
            goto emit;
        }
        if (me == 0x1e9c) {
            if (k > 2) goto stop; pend = U(ip + 4); if (k == 2) { u32 v = U(ip + 8); if (REG(0x1ea0 >> 2) != v || v == POISON) { REG(0x1ea0 >> 2) = v; npre = 2; h0 = 0x41ea0; h1 = v; ds = de = np; goto emit; } } ip = np; continue;
        }
        if (me >= 0xb80 && me < 0xc00) {
            u32 n = k >> 2, all = 15; if (me != 0xb80 || (k & 3) || pend + n > 512) goto stop;
            { vu *q = vp + pend, a, b; u32 s = ip + 4; vb t = turn(s); a = lq(s); for (i = 0; i < n; i++) { vu v, o = q[i]; s += 16; b = lq(s); v = spu_shuffle(a, b, t); a = b; q[i] = v; all &= spu_extract(spu_gather(spu_cmpeq(o, v)), 0); } }
            if (all == 15) { pend += n; ip = np; continue; }
            if (at != pend) { npre = 2; h0 = 0x41e9c; h1 = pend; } at = pend = pend + n; goto emit;
        }
        if (k > 1) for (i = 0; i < k && x + i < 2048; i++) REG(x + i) = POISON;       /* a command with an effect of its own */
    emit:
        if (quiet) { ip = np; continue; }
        if (!npre && ds == rn && de - rs <= RUN && S.o + (de - rs) <= S.oe) { rn = de; ip = np; continue; }
        if (rn != rs) { u32 n = rn - rs; copy(S.op, rs, n); S.op += n; S.o += n; if (S.op - S.os >= SEND) send(0); }
        rs = rn = 0; i = de - ds + 4 * npre;
        if (S.o + i > S.oe && !next(i, np + S.eo, 0)) { if (inblk) spu_stop(0x101); goto stop; }
        if (npre) { word(h0); if (npre > 1) word(h1); }
        rs = ds; rn = de; ip = np; continue;
    more:                                                                                /* the next piece lies directly behind this one: no jump, the commands go on */
        if (rn != rs) { u32 n = rn - rs; copy(S.op, rs, n); S.op += n; S.o += n; if (S.op - S.os >= SEND) send(0); } rs = rn = 0;
        { u32 n = ie - ip, a = IE + S.eo; if (inblk) spu_stop(0x103); for (i = 0; i < n; i += 4) U(ip - 0x4000 + i) = U(ip + i); ip -= 0x4000; S.eo += 0x4000; dma(ib, a, 0x4000, T_IN, GET); done(1 << T_IN); continue; }
    special:
        if (w == 0x20000) {                                                              /* end of a block */
            if (!inblk) goto stop; inblk = 0; quiet = 0; ip = ret; ie = lie; if (fin) { fin = 2; goto end; } continue;
        }
        if (inblk) spu_stop(0x102);
        if (rn != rs) { u32 n = rn - rs; copy(S.op, rs, n); S.op += n; S.o += n; if (S.op - S.os >= SEND) send(0); } rs = rn = 0;
        if ((w & 0xe0000003) == JMP) {
            u32 t = IO + (w & 0x1ffffffc), a = ip + S.eo;
            if (t == S.h + 0x10) { fin = 1; w = callw; if ((w & 3) != 2) { fin = 3; goto end; } }          /* the end of the list: the block that stands at the head, then the jump back */
            else {
                if (t == a + 4) { ip += 4; continue; }
                if (((t - S.h) ^ (a - S.h)) < 0x4000 || t < IO + 0x1000) goto stop;                          /* data between the commands: not seen so far */
                if (S.live) { S.live = 0; S.oe = a; } else push(S.lfree, a + 4);
                ip = fetch(t); S.lfree = t; continue;
            }
        }
        if ((w & 3) == 2) {
            u32 t = IO + (w & 0x1ffffffc), a = ip + S.eo, q, n = block(t, &q), lim = S.live ? (fin ? S.h + ((a - S.h) | 0x3fff) - 3 : a + 4) : S.oe; S.blocks++;
            ret = ip + 4; lie = ie;
            if (n != ~0u && (S.o + 4 * n + 16 <= lim || next(4 * n + 16, a + 4, 1))) { inblk = 1; ip = q; ie = (u32)bb + sizeof bb; continue; }
            if (fin) { fin = 3; goto end; }
            S.kept++; if (S.o + 4 > S.oe && !next(4, a + 4, 0)) goto stop; word(w); if (S.op - S.os >= SEND) send(0);
            if (n == ~0u) { forget(); pend = at = ~0u; ip = ret; continue; }
            inblk = quiet = 1; at = ~0u; ip = q; ie = (u32)bb + sizeof bb; continue;
        }
        goto stop;
    }
    }
end:
    if (rn != rs) { u32 n = rn - rs; copy(S.op, rs, n); S.op += n; S.o += n; }
    word(JMP | (S.h + (fin == 2 ? 0x14 : 0x10) - IO)); S.live = 0; tail(); return;
stop:
    { u32 a = ip + S.eo; S.in = a; if (rn != rs) { u32 n = rn - rs; copy(S.op, rs, n); S.op += n; S.o += n; } if (!(S.live && S.o == a)) word(JMP | (a - IO)); tail(); S.kept |= 0x10000; }
}
void go(u32 h, u32 light) __attribute__((section(".go")));
void go(u32 h, u32 light) {
    u32 t0 = spu_readch(SPU_RdDec), on = head[1], kind = light ? U(JOB + 64) & 31 : U(JOB + 60) >> 24 & 31;
    S.h = h; if (on & 1 && head[light ? 3 : 2] >> kind & 1) {
        S.half = S.fh = S.ft = S.grabs = S.pool = S.in = S.out = S.blocks = S.kept = 0; S.maxg = head[5]; S.lim = head[4]; S.cnt = U(JOB + 48) + 0xda268; flat();
    }
    done(~0u);
    { u32 *p = (u32 *)line; do { dma(line, h, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); spu_dsync(); if (!--p[1]) p[0] += 0x80; spu_dsync(); dma(line, h, 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat)); }
    if (on & 2 && head[6]) { u32 *p = (u32 *)line; t0 -= spu_readch(SPU_RdDec); do { dma(line, head[6], 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); spu_dsync(); p[0]++; p[1] += t0; if (t0 > p[2]) p[2] = t0; p[3] += S.blocks; p[4] += S.kept & 0xffff; p[5] += S.kept >> 16; p[6] += S.grabs; p[8 + kind % 24] = t0; spu_dsync(); dma(line, head[6], 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat)); }
}
