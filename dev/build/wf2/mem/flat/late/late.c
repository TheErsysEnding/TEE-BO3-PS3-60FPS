/* late.c - own SPE program (own job kind), started by the main processor at the end of a picture's preparation, when all drawing jobs are finished.
 * It writes the finished lists of drawing commands again, BESIDE the old ones, as the chip can read them fast: blocks that a list calls stand in the stream itself, the pieces follow each other
 * without jumps, empty words are gone, commands that write a value which is there already since the beginning of the same list are gone, and a 'condition off' directly before the next condition is gone.
 * Only when a new list is complete in the main memory, the first word in the head of the old list (a jump to its first command) is changed to a jump to the new one.
 * When the chip was there before, it has taken the old list, which nobody touches: both are right, nobody waits for this job.
 * Whatever is not known in a list: this list stays as it is. Command (5 words at 3fb0): see CMD.
 * Second form of the main loop: every command jumps directly to the way for its register (table H), empty words are skipped while the next command is read, short commands are always written and only counted when they are needed. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned char u8; typedef vector unsigned int vu; typedef vector unsigned char vb;
#define IO 0x30000000u                       /* main memory the chip can read starts here */
#define CMD ((u32 *)0x3fb0)                  /* command of this job: data of the picture (fd); mask of the lists (bit = number of the list); end of the command memory; switches (4 = keep the useless 'condition off'); address of 128 bytes: word 0 = next place in ORDER, words 1.. counters */
#define JMP 0x20000000u
#define POISON 0x5ee5a11du                   /* value of a register nobody has written yet; a real value that looks like this is always written */
#define SENT 0xe003e003u                     /* stands behind the words that are loaded */
#define SEND 0x1000                          /* so much output is collected before it goes to the main memory */
#define RUN 0x800                            /* longest command */
#define BIG 0x2000                           /* longest block (matrices of a figure: 6.7 KB) */
#define CHUNK 0x10000                        /* so much of the command memory is taken at once */
enum { GET = 0x40, PUT = 0x20, GETLLAR = 0xd0, PUTLLC = 0xb4 };
enum { T_OUT = 1, T_BLK = 3, T_IN = 4 };     /* transfer groups; T_OUT + 0, + 1 */
#include "tab2.h"
static vu rg[512] __attribute__((aligned(128))), cs[512], vp[512];                /* what the chip has: registers, constants, vertex program */
static u8 ip_[RUN + 0x4000 + 128] __attribute__((aligned(128)));                  /* the piece of the list that is read; in front of it the rest of the piece before when a command goes on in the next one */
#define ib (ip_ + RUN)
#define IE ((u32)ib + 0x4000)
static u8 bb[BIG + 1024 + 256] __attribute__((aligned(128)));                     /* the called block */
static u8 ob[2][SEND + RUN + 512] __attribute__((aligned(128)));
static u8 line[128] __attribute__((aligned(128)));
static struct { u32 h, d, oe, op, os, half, eo, lim, cnt, pool, num, fd, full, begin, why; } S;      /* d = address in the main memory - address in the buffer of the output */
#define LIKE(x) __builtin_expect(!!(x), 1)
#define RARE(x) __builtin_expect(!!(x), 0)

static inline void dma(const void *ls, u32 ea, u32 n, u32 tag, u32 c) { spu_writech(MFC_LSA, (u32)ls); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, ea); spu_writech(MFC_Size, n); spu_writech(MFC_TagID, tag); spu_writech(MFC_Cmd, c); }
static inline void done(u32 m) { spu_writech(MFC_WrTagMask, m); spu_writech(MFC_WrTagUpdate, 2); (void)spu_readch(MFC_RdTagStat); }
#define U(a) (*(u32 *)(a))
static const vb ident = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 }, low = { 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3 };
/* the words of one draw: 41714 0 8181c a t 41808 kind (n words) 1824 .. 41808 0 */
static const vb pick = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 20, 21, 22, 23 };
static const vu draw = { 0x41714, 0, 0x8181c, 0x41808 }, lenm = { 0, 0, 0, 0xe003ffff }, lenv = { 0, 0, 0, 0x40001824 }, endm = { ~0u, ~0u, 0, 0 }, endv = { 0x41808, 0, 0, 0 };
static const vb two = { 0, 1, 2, 3, 16, 17, 18, 19, 0, 1, 2, 3, 16, 17, 18, 19 }, four = { 0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19, 20, 21, 22, 23 };
static const vu count = { 0, 1, 2, 3 }, nobody = { POISON, 0xa30c97f1, 0x1b7d4e63, 0xc8f2059b };
static inline vu lq(u32 a) { return *(vu *)a; }                                     /* the machine ignores the last four bits of the address */
static inline vb turn(u32 s) { return (vb)spu_add((vu)ident, (vu)spu_shuffle(spu_promote(s & 15, 0), spu_promote(s & 15, 0), low)); }        /* bytes from place s on out of two neighbouring quadwords */
static inline vu ld4(u32 a) { return spu_shuffle(lq(a), lq(a + 16), turn(a)); }     /* four words from a on */
#define ONES spu_splats(~0u)
/* n bytes (words) from s to d, both at any word; writes up to 95 bytes more behind the end */
static inline void copy(u32 d, u32 s, u32 n) {
    u32 k = d & 15, e = d + n; s -= k; d &= ~15u; { vb p = turn(s); vu a = lq(s), b = lq(s + 16), c = lq(s + 32), f = lq(s + 48), g = lq(s + 64), h = lq(s + 80), keep = spu_rlmaskqwbyte(ONES, -(int)k);         /* keep: 0 in the first k bytes */
        *(vu *)d = spu_sel(lq(d), spu_shuffle(a, b, p), keep); *(vu *)(d + 16) = spu_shuffle(b, c, p); *(vu *)(d + 32) = spu_shuffle(c, f, p); *(vu *)(d + 48) = spu_shuffle(f, g, p); *(vu *)(d + 64) = spu_shuffle(g, h, p); d += 80;
        while (RARE(d < e)) { b = lq(s + 96); c = lq(s + 112); f = lq(s + 128); g = lq(s + 144); *(vu *)d = spu_shuffle(h, b, p); *(vu *)(d + 16) = spu_shuffle(b, c, p); *(vu *)(d + 32) = spu_shuffle(c, f, p); *(vu *)(d + 48) = spu_shuffle(f, g, p); h = g; s += 64; d += 64; } }
}
/* the filled part of the output buffer goes away; all != 0: with the last, not full quadword */
static void send(u32 all) {
    u32 n = S.op - S.os, l = all ? (n + 15) & ~15u : n & ~15u, h = S.half, no, o = S.op + S.d; if (l) dma((void *)S.os, S.os + S.d, l, T_OUT + h, PUT);
    h ^= 1; done(1 << (T_OUT + h)); no = (u32)ob[h] + ((S.os + S.d + l) & 127); *(vu *)no = lq(S.op); S.os = no; S.op = no + (n - l); S.half = h; if (all) S.op = no; S.d = (all ? (o + 15) & ~15u : o) - S.op;
}
static void start(u32 a) { S.os = S.op = (u32)ob[S.half] + (a & 127); S.d = a - S.op; }
static u32 atomic_add(u32 ea, u32 n, u32 lim) {                                     /* old value or ~0 */
    u32 *p = (u32 *)(line + (ea & 127)), v; do { dma(line, ea & ~127u, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); spu_dsync(); v = *p; if (v + n > lim) return ~0u; *p = v + n; spu_dsync(); dma(line, ea & ~127u, 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat)); return v;
}
/* another place for the output; one word is always free behind the end */
static int next(void) {
    u32 v, a, c = CHUNK; v = atomic_add(S.cnt, c, S.lim); if (v == ~0u) { c = 0x4000; v = atomic_add(S.cnt, c, S.lim); if (v == ~0u) { S.full = 1; return 0; } }
    a = S.pool + v; if (a == S.oe + 4) { S.oe = a + c - 4; return 1; }                         /* goes on directly behind the old place */
    if (S.oe) { U(S.op) = JMP | (a - IO); S.op += 4; send(1); } S.oe = a + c - 4; start(a); return 1;
}
static void forget(void) { u32 i; vu p = spu_splats(POISON), q = nobody; for (i = 0; i < 512; i++) { rg[i] = p; cs[i] = q; vp[i] = q; } }
/* loads the piece of the list from a on, its end always comes to IE; returns the place of a */
static u32 fetch(u32 a) { u32 e = S.h + ((a - S.h) & ~0x3fffu) + 0x4000, f = a & ~127u; S.eo = e - IE; dma((void *)(f - S.eo), f, e - f, T_IN, GET); done(1 << T_IN); return a - S.eo; }
#define REG(x) (((u32 *)rg)[x])

/* writes the list with the head S.h again; 1 = done, S.begin = its first command */
static int flat(u32 keep) {
    static const void *const H[2048] = {
#include "jump2.h"
    };
    u32 ip, w, lim, op, ie = IE, inblk = 0, ret = 0, fin = 0, pend = ~0u, at = ~0u, i, k, x, np, callw, off = 0, pieces = 0, oe0, bea = 0;
#define STOP(n) do { S.why = (n); goto stop; } while (0)
/* at most (input) bytes come out for (input) bytes that are read, 128 bytes are free for words of our own and for what the short ways write too much; so one limit for the place that is read is enough */
#define LIM() do { int r_ = (int)(S.oe - 128 - (op + S.d)), l_ = (int)((u32)ob[S.half] + SEND + RUN + 384 - op), m_ = (int)(ie - ip); r_ = r_ < l_ ? r_ : l_; r_ = r_ > 0 ? r_ : 0; lim = ip + (r_ < m_ ? r_ : m_); } while (0)
/* reads on at a: skips empty words, jumps to the way for the command */
#define GO(a) do { u32 a_ = (a); vu q_ = ld4(a_); u32 z_ = 4 * spu_extract(spu_cntlz(spu_xor(spu_gather(spu_cmpeq(q_, 0)), 15)), 0) - 112; ip = a_ + z_; w = spu_extract(spu_rlqwbyte(q_, z_), 0); if (RARE(w & 0xe003e003)) goto special; goto *H[w >> 2 & 0x7ff]; } while (0)
#define PUT4(v, n) do { vu r_ = spu_rlqwbyte((v), -(int)op); *(vu *)op = spu_sel(lq(op), r_, spu_rlmaskqwbyte(ONES, -(int)(op & 15))); *(vu *)(op + 16) = r_; op += (n); } while (0)       /* writes four words, n bytes of them count */
#define CHECK() do { if (RARE(np > lim)) goto edge; } while (0)
#define OFF() do { if (RARE(off)) goto emit; } while (0)
    forget(); U(IE) = SENT; ip = fetch(S.h);
    if (U(ip) != (JMP | (S.h + 0x80 - IO)) || U(ip + 4) || U(ip + 8) != S.fd || U(ip + 12) != S.num) { S.why = 1; return 0; }          /* not finished, or not of this picture */
    callw = U(ip + 16); if (!S.oe || S.op + S.d + 0x400 > S.oe) { if (!next()) { S.why = 2; return 0; } }
    S.begin = S.op + S.d; oe0 = S.oe; ip += 0x80; op = S.op; LIM(); GO(ip);
h_draw:
    {
        vb p = turn(ip); vu a = lq(ip), b = lq(ip + 16), c = lq(ip + 32), q0 = spu_shuffle(a, b, p), q1 = spu_shuffle(b, c, p), e; u32 g, o1; np = ip + 40 + (spu_extract(q1, 3) >> 16 & 0x1ffc); e = ld4(np - 8);
        g = spu_extract(spu_gather(spu_and(spu_and(spu_cmpeq(spu_shuffle(q0, q1, pick), draw), spu_cmpeq(spu_and(q1, lenm), lenv)), spu_cmpeq(spu_and(e, endm), endv))), 0);
        if (RARE(g != 15 || np > lim)) goto h_state; OFF();                 /* near the limit the commands of the draw go one by one */ o1 = op; op += np - ip; copy(o1, ip, np - ip); GO(np);
    }
h_plain:
    k = w >> 18; x = w >> 2 & 0x7ff; np = ip + 4 + 4 * k; CHECK();
    if (LIKE(k == 1)) {                                                                  /* one register: written in any case, counted only when it changes something */
        vu q = ld4(ip), *t = rg + (x >> 2), o = *t; u32 v = spu_extract(q, 1), y = spu_extract(spu_rlqwbyte(o, 4 * x), 0), n = (u32)spu_extract(spu_andc(spu_splats(8u), spu_andc(spu_cmpeq(spu_promote(y, 0), spu_promote(v, 0)), spu_cmpeq(spu_promote(v, 0), POISON))), 0);
        *t = spu_insert(v, o, x & 3); PUT4(q, n); GO(np);
    }
    if (RARE(k > tab[x] - 5u)) { for (i = 0; i < k && x + i < 2048; i++) REG(x + i) = POISON; goto whole; }
    { u32 lo = k, hi = 0; for (i = 0; i < k; i++) { u32 v = U(ip + 4 + 4 * i); if (REG(x + i) == v && v != POISON) continue; REG(x + i) = v; if (lo == k) lo = i; hi = i + 1; }
      if (!hi) GO(np); if (k - (hi - lo) < 2) goto whole; { vu q = spu_insert((hi - lo) << 18 | (4 * x + 4 * lo), spu_promote(0u, 0), 0); PUT4(q, 4); copy(op, ip + 4 + 4 * lo, 4 * (hi - lo)); op += 4 * (hi - lo); } GO(np); }
h_out:
    OFF();
h_state:
    k = w >> 18; np = ip + 4 + 4 * k; CHECK();
    if (LIKE(k == 1)) { vu q = ld4(ip); PUT4(q, 8); GO(np); }
    x = w >> 2 & 0x7ff; if (k && (k > 64 || tab[x + k - 1] > 5)) for (i = 0; i < k && x + i < 2048; i++) REG(x + i) = POISON;
whole:                                                                                       /* the whole command goes out */
    { u32 o1 = op; op += np - ip; copy(o1, ip, np - ip); GO(np); }
h_cond:
    k = w >> 18; np = ip + 4 + 4 * k; CHECK();
    { vu q = ld4(ip); u32 v = spu_extract(q, 1); if (RARE(k != 1)) { off = 0; goto whole; } off = v == 0x01000000 && !(keep & 4); PUT4(q, off ? 0 : 8); GO(np); }
h_const:
    k = w >> 18; np = ip + 4 + 4 * k; CHECK();
    {
        u32 p = U(ip + 4), n = (k - 1) >> 2, lo, hi;
        if (LIKE(k == 5 && p < 512)) { vu v = ld4(ip + 8), h = ld4(ip), y = cs[p]; u32 c = spu_extract(spu_andc(spu_splats(16u), spu_cmpeq(spu_gather(spu_cmpeq(v, y)), 15)), 0); cs[p] = v; PUT4(h, c >> 1); PUT4(v, c); GO(np); }
        if (RARE((k - 1) & 3 || !n || p + n > 512)) { for (i = 0; i < 512; i++) cs[i] = nobody; goto whole; }
        if (LIKE(n <= 32)) {                                                             /* 4 at once; m: one bit per constant that changes, the first one is the highest */
            vu *q = cs + p; u32 s = ip + 8, m = 0; vb z = turn(s); vu a = lq(s), left = spu_splats(n); i = 0;
            do {
                vu b = lq(s + 16), c = lq(s + 32), f = lq(s + 48), g = lq(s + 64), v0 = spu_shuffle(a, b, z), v1 = spu_shuffle(b, c, z), v2 = spu_shuffle(c, f, z), v3 = spu_shuffle(f, g, z), y0 = q[0], y1 = q[1], y2 = q[2], y3 = q[3], e, l;
                e = spu_shuffle(spu_shuffle(spu_gather(spu_cmpeq(v0, y0)), spu_gather(spu_cmpeq(v1, y1)), two), spu_shuffle(spu_gather(spu_cmpeq(v2, y2)), spu_gather(spu_cmpeq(v3, y3)), two), four);
                l = spu_cmpgt(left, count); m = m << 4 | spu_extract(spu_gather(spu_andc(l, spu_cmpeq(e, 15))), 0);
                q[0] = v0; q[1] = spu_sel(y1, v1, spu_cmpgt(left, 1)); q[2] = spu_sel(y2, v2, spu_cmpgt(left, 2)); q[3] = spu_sel(y3, v3, spu_cmpgt(left, 3)); a = g; s += 64; q += 4; i += 4; left = spu_add(left, -4u);
            } while (RARE(i < n));
            if (!m) GO(np); lo = spu_extract(spu_cntlz(spu_promote(m, 0)), 0) - (32 - i); hi = i - 31 + spu_extract(spu_cntlz(spu_promote(m & -m, 0)), 0);
        } else { vu *q = cs + p, a, b; u32 s = ip + 8, all = 15; vb z = turn(s); a = lq(s); for (i = 0; i < n; i++) { vu v, y = q[i]; s += 16; b = lq(s); v = spu_shuffle(a, b, z); a = b; q[i] = v; all &= spu_extract(spu_gather(spu_cmpeq(y, v)), 0); } if (all == 15) GO(np); lo = 0; hi = n; }
        if (hi - lo == n) goto whole;
        { vu q = spu_insert(p + lo, spu_promote((1 + 4 * (hi - lo)) << 18 | 0x1efc, 0), 1); u32 o1; PUT4(q, 8); o1 = op; op += 16 * (hi - lo); copy(o1, ip + 8 + 16 * lo, 16 * (hi - lo)); } GO(np);
    }
h_place:
    k = w >> 18; np = ip + 4 + 4 * k; CHECK(); if (k > 2 || !k) STOP(3); pend = U(ip + 4);
    if (k == 2) { u32 v = U(ip + 8); if (REG(0x1ea0 >> 2) != v || v == POISON) { vu q = spu_insert(v, spu_promote(0x41ea0u, 0), 1); REG(0x1ea0 >> 2) = v; PUT4(q, 8); } } GO(np);
h_prog:
    k = w >> 18; np = ip + 4 + 4 * k; CHECK();
    {
        u32 n = k >> 2; vu all = ONES; if (RARE((w & 0x1ffc) != 0xb80 || k & 3 || !k || pend + n > 512)) STOP(4);
        { vu *q = vp + pend, a, b; u32 s = ip + 4; vb z = turn(s); a = lq(s); i = n; do { vu v, y = *q; s += 16; b = lq(s); v = spu_shuffle(a, b, z); a = b; *q++ = v; all = spu_and(all, spu_cmpeq(y, v)); } while (--i); }
        if (spu_extract(spu_gather(all), 0) == 15) { pend += n; GO(np); }
        if (at != pend) { vu q = spu_insert(pend, spu_promote(0x41e9cu, 0), 1); PUT4(q, 8); } at = pend = pend + n; goto whole;
    }
h_zero:                                                                                    /* four empty words, or register 0 (not used by the game) */
    if (w) goto h_out; if (ip >= ie) goto edge; GO(ip);
emit:                                                                                      /* the 'condition off' has a use after all */
    { vu q = { 0x41e98, 0x01000000, 0, 0 }; off = 0; PUT4(q, 8); GO(ip); }
edge:                                                                                      /* the command at ip goes over the limit: the output goes away, more input comes, or another place for the output */
    S.op = op; if (op - S.os >= RUN) send(0); op = S.op;
    if (ip < ie) {
        u32 n; w = U(ip); if (!(w & 0xa0030003)) { k = w >> 18 & 0x7ff; if (k > RUN / 4 - 32) STOP(5); np = ip + 4 + 4 * k; if (np <= ie) { n = op + S.d + (np - ip) + 160 > S.oe; if (n) { if (!next()) STOP(2); op = S.op; } LIM(); if (np > lim) { S.op = op; send(0); op = S.op; LIM(); if (np > lim) STOP(6); } GO(ip); } }
        else { LIM(); GO(ip); }
    }
    if (inblk) { u32 o = ie - (u32)bb; if (o >= BIG) STOP(12); dma((void *)ie, bea + o, 1024, T_BLK, GET); done(1 << T_BLK); ie += 1024; U(ie) = SENT; }                                      /* the block is longer */
    else { u32 n = ie - ip, a = IE + S.eo; if (++pieces > 256) STOP(11); for (i = 0; i < n; i += 4) U(ip - 0x4000 + i) = U(ip + i); ip -= 0x4000; fetch(a); }                               /* the next piece lies directly behind this one: no jump, the commands go on */
    LIM(); GO(ip);
special:
    if (RARE(ip >= ie)) goto edge;
    if (LIKE(w == 0x20000)) {                                                            /* end of a block */
        if (!inblk) STOP(7); inblk = 0; ip = ret; ie = IE; if (fin) goto end; LIM(); GO(ip);
    }
    if (!(w & 0xa0030003)) {                                                               /* other unit, or all words into one register */
        k = w >> 18 & 0x7ff; np = ip + 4 + 4 * k; CHECK(); OFF(); x = w >> 2 & 0x7ff; if (!(w & 0xe000)) { if (tab[x] - 1u < 3) STOP(8); REG(x) = POISON; } goto whole;
    }
    if (inblk) STOP(9);
    if ((w & 0xe0000003) == JMP) {
        u32 q = IO + (w & 0x1ffffffc);
        if (q == S.h + 0x10) { OFF(); fin = 1; w = callw; if ((w & 3) != 2) STOP(10); }                /* the end of the list: the block that stands at the head, then the jump back */
        else { if (q - S.pool >= 0x400000 || ++pieces > 256 || q == ip + S.eo) STOP(11);                     /* a jump to itself: this list is not finished */
               ip = fetch(q); LIM(); GO(ip); }
    }
    if ((w & 3) != 2) STOP(13);
    { u32 t = IO + (w & 0x1ffffffc); ret = ip + 4; bea = t & ~127u; dma(bb, bea, 1024, T_BLK, GET); done(1 << T_BLK); ie = (u32)bb + 1024; U(ie) = SENT; ip = (u32)bb + (t & 127); inblk = 1; LIM(); GO(ip); }
end:
    U(op) = JMP | (S.h + 0x14 - IO); S.op = op + 4; send(1); done(3 << T_OUT); return 1;
stop:                                                                                      /* not known, or no memory: the old list stays; the place of the new one is used again */
    if (S.oe != oe0) { S.op = op; send(1); } done(3 << T_OUT); if (S.oe == oe0) start(S.begin); return 0;
}
/* the lists in the order in which the chip reads them (the ones with the most calls first when it is far away) */
static const u8 ORDER[32] = { 2, 0, 1, 7, 14, 8, 19, 13, 9, 17, 29, 30, 24, 23, 3, 4, 5, 6, 10, 11, 12, 15, 16, 18, 20, 21, 22, 255, 255, 255, 255, 255 };
static u8 rec[0x800] __attribute__((aligned(128)));
void go(void) {
    u32 fd = CMD[0], mask = CMD[1], keep = CMD[3], sh = CMD[4], t0 = spu_readch(SPU_RdDec), n = 0, bad = 0, why = 0, i, *p = (u32 *)line; static u32 us[31];
    S.half = S.op = S.os = S.d = S.oe = S.full = S.why = 0; S.fd = fd; S.lim = CMD[2]; S.cnt = fd + 0xda268; for (i = 0; i < 31; i++) us[i] = 0;
    dma(rec, fd + 0xda2d0, 0x650, T_BLK, GET); dma(line, fd + 0xca500, 16, T_BLK, GET); dma(line + 16, fd + 0xca600, 16, T_BLK, GET); done(1 << T_BLK); S.pool = U(line + 8); S.num = U(line + 28);
    while (!S.full) {
        u32 k, t1; i = atomic_add(sh, 1, ~0u - 1); if (i >= 27) break; k = ORDER[i]; if (!(mask >> k & 1) || U(rec + 4 * k) != 1) continue;
        S.h = U(rec + 0x94 + 0x30 * k); if (S.h - S.pool >= 0x400000 || (S.h - S.pool) & 0x3fff) continue;
        t1 = spu_readch(SPU_RdDec);
        if (flat(keep)) { u32 *q = (u32 *)(line + (S.h & 15)); *q = JMP | (S.begin - IO); dma(q, S.h, 4, T_BLK, PUT); done(1 << T_BLK); n++; } else { bad++; why |= 1u << S.why; }
        us[k] = t1 - spu_readch(SPU_RdDec);
    }
    t0 -= spu_readch(SPU_RdDec);
    do { dma(line, sh, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); spu_dsync(); p[1]++; p[2] += n; p[3] += bad; p[4] |= why; p[5] += t0; if (t0 > p[6]) p[6] = t0; for (i = 0; i < 24; i++) if (us[ORDER[i]]) p[8 + i] = us[ORDER[i]]; spu_dsync(); dma(line, sh, 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat));
}
