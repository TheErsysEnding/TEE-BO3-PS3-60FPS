/* asim.c: runs the shadow map jobs (r_draw_depth, translated to C) picture after picture on the main memory of a snapshot and checks EVERY picture (checker "attack_shadow").
 *   asim mem.bin lists pictures          lists = 23,24,25,26,27,28
 * What is different from the author's sim2.c: (1) the jobs of one picture can run AT THE SAME TIME (PAR=1: every SPE is a thread, only one runs at a moment, at every transfer the baton may go to another one: repeatable by SEED),
 * (2) every transfer waits and is carried out in any order that the MFC allows (LATE=1: only fence, barrier and waiting for the tag give an order; the bytes are taken at the moment of the transfer), (3) real reservations,
 * (4) after every picture all commands are walked like the chip does and compared draw by draw with the picture without the part; the lists of the last pictures are looked at again after each of the next two pictures (the chip may read that late),
 * (5) every missing triangle: smallest distance (texels) by which its corners would have to move to give a texel, (6) SPE float arithmetic cuts off like the real one, 1/x estimate with an error of 12 bits (RECIP=0: exact).
 * environment: BLOB=cut.bin SWITCH=pictures where the switch changes, GAPAT=pictures where the time jumps, WIPE=, SHIFT/SHIFTAT, FAIL=n (1 of n atomic writes fails), HOLD=1 (the game stops for pictures: only time), VERB=1, TWICE=1 (every list twice in a picture, second time with other matrices: split screen),
 * SPOIL=picture (one index of a finished list becomes wrong: how long does it stay?), MAXBAD=n (stop after so many mistakes) */
#define _GNU_SOURCE
#include "spusim.h"
#include <stdlib.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <pthread.h>
#include <semaphore.h>
#include <unistd.h>
#include "cut.h"
int run(u32 pc);
__thread Q R[128]; __thread u8 LS[0x40000] __attribute__((aligned(128))); __thread u64 cyc, ninst, taken; __thread int lastpipe = 1, stopat; __thread u32 lastpc;
static u8 *m1, *m3, *jr; static u32 jlen; static int fail, late, par, verb, spoil; double recip_err = 1. / 4096;
static __thread u32 mfc[8], atom, me; static u32 poolA, poolB;
static u32 seed = 1; static u32 rnd(void) { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return seed; }
u32 rnd_(void) { return rnd(); }
static u8 *ea(u32 a) { if (a >= 0x10000 && a < 0x10000 + 51118080u) return m1 + a - 0x10000; if (a >= 0x30000000u && a < 0x30000000u + 166723584u) return m3 + a - 0x30000000u; printf("address %x at %#x\n", a, lastpc - 0x4000); exit(1); }
static int okea(u32 a, u32 n) { return (a >= 0x10000 && a + n <= 0x10000 + 51118080u) || (a >= 0x30000000u && a + n <= 0x30000000u + 166723584u); }
static u32 m32(u32 a) { u32 v; memcpy(&v, ea(a), 4); return __builtin_bswap32(v); }
static void s32(u32 a, u32 v) { v = __builtin_bswap32(v); memcpy(ea(a), &v, 4); }
static float mf(u32 a) { u32 v = m32(a); float f; memcpy(&f, &v, 4); return f; }
static void sf(u32 a, float f) { u32 v; memcpy(&v, &f, 4); s32(a, v); }
static int own(u32 e, u32 n) { return (e >= HEAD_EA && e + n <= HEAD_EA + 128) || (e >= poolA && e + n <= poolA + START) || (e >= poolB && e + n <= poolB + START); }

/* ---- transfers ---- */
#define NT 16
static struct { u32 line; int ok; } resv[NT];
static void touch(u32 e, u32 n) { int i; for (i = 0; i < NT; i++) if (resv[i].ok && e < resv[i].line + 128 && e + n > resv[i].line) resv[i].ok = 0; }
static u64 nput, nget, ownput;
static void put(u8 *ls, u32 e, u32 l, u32 n) {
    u8 *p = ea(e); touch(e, n); nput++;
    if (!own(e, n)) { if (jlen > 60000000) { printf("journal\n"); exit(1); } memcpy(jr + jlen, &e, 4); memcpy(jr + jlen + 4, &n, 4); memcpy(jr + jlen + 8, p, n); jlen += 8 + n; memcpy(jr + jlen, &n, 4); jlen += 4; } else ownput += n;
    memcpy(p, ls + (l & 0x3ffff), n); }
static void undo(void) { while (jlen) { u32 n, e; memcpy(&n, jr + jlen - 4, 4); jlen -= n + 12; memcpy(&e, jr + jlen, 4); memcpy(ea(e), jr + jlen + 8, n); } }
struct op { u32 k, l, e, n, t, who; u8 *ls; }; static struct op W[60000]; static int nw, maxw, bad, incomplete;
static int inring(u32 e) { return (e >= poolA + OFF_LIST && e < poolA + START) || (e >= poolB + 0x80 && e < poolB + START); }
static int intab(u32 e) { return e >= poolA + OFF_TAB && e < poolA + OFF_SEEN; }
static void doit(struct op *o) { if ((o->k & 0xf0) == 0x40) { memcpy(o->ls + (o->l & 0x3ffff), ea(o->e), o->n); nget++; } else { int j; if (inring(o->e)) ; else if (intab(o->e) || !own(o->e, o->n)) for (j = 0; j < nw; j++) if (W[j].who == o->who && (W[j].k & 0xf0) == 0x20 && inring(W[j].e)) { if (incomplete++ < 5) printf("LIST NOT COMPLETE: %s goes out while %u bytes of a list for %x still wait\n", intab(o->e) ? "the entry" : "a command", W[j].n, W[j].e); bad++; break; } put(o->ls, o->e, o->l, o->n); } }
static int free_(int i) { int j; for (j = 0; j < i; j++) if (W[j].who == W[i].who && W[j].t == W[i].t && ((W[i].k & 3) || (W[j].k & 1))) return 0; return 1; }        /* 2 = fence (behind all earlier ones of the tag), 1 = barrier (also in front of all later ones) */
static void drop(int i) { nw--; memmove(W + i, W + i + 1, (nw - i) * sizeof *W); }
static void some(void) { int k = rnd() % 3; while (k-- && nw) { int i = rnd() % nw; if (free_(i)) { struct op o = W[i]; drop(i); doit(&o); } } }
static void waittag(u32 mask) {
    for (;;) { int i, c = 0, p = -1; for (i = 0; i < nw; i++) if (W[i].who == me && (mask >> W[i].t & 1) && free_(i)) { c++; if (rnd() % c == 0) p = i; }
        if (p < 0) break; struct op o = W[p]; drop(p); doit(&o); }
    { int i; for (i = 0; i < nw; i++) if (W[i].who == me && (mask >> W[i].t & 1)) { printf("blocked transfers\n"); exit(1); } } }
static void addop(u32 k, u32 l, u32 e, u32 n, u32 t) { u32 i; if (nw >= 60000) { printf("too many waiting transfers\n"); exit(1); } if ((k & 0xf0) == 0x40) for (i = 0; i < n; i++) LS[(l + i) & 0x3ffff] = rnd(); W[nw++] = (struct op){ k, l, e, n, t, me, LS }; if (nw > maxw) maxw = nw; }

/* ---- the jobs of a picture as threads, only one runs at a time ---- */
static sem_t go[NT], fin; static int live[NT], nlive; static u32 jobtype[NT]; static u32 swp = 6;
static void pass(int must) { int k, i, c = 0, p = -1; if (!must && rnd() % swp) return; for (i = 0; i < NT; i++) if (live[i] && i != (int)me) { c++; if (rnd() % c == 0) p = i; } if (p < 0) return; k = me; sem_post(&go[p]); if (!must) sem_wait(&go[k]); }
static void point(void) { if (late) some(); if (par) pass(0); }
void wrch(int c, Q v) {
    if (c >= 16 && c <= 23) mfc[c - 16] = v.w[0];
    if (c != 21) return;
    u32 l = mfc[0], e = mfc[2], n = mfc[3], t = mfc[4] & 31, k = v.w[0] & 0xff, i; point();
    if ((k & 0x90) == 0 && !(k & 4)) { if (n > 0x4000 || ((l ^ e) & 15) || (n >= 16 && ((l | n) & 15)) || (n < 16 && n != 1 && n != 2 && n != 4 && n != 8) || (n < 16 && n && (e & (n - 1)))) { printf("bad transfer ls %x ea %x n %x cmd %x at %#x\n", l, e, n, k, lastpc - 0x4000); exit(1); } if (n && !okea(e, n)) { printf("bad address ls %x ea %x n %x cmd %x at %#x\n", l, e, n, k, lastpc - 0x4000); exit(1); } }
    if (k == 0xd0) { memcpy(LS + (l & 0x3ff80), ea(e & ~127), 128); resv[me].line = e & ~127; resv[me].ok = 1; atom = 4; }
    else if (k == 0xb4) { if (!resv[me].ok || resv[me].line != (e & ~127) || (fail && rnd() % fail == 0)) atom = 1; else { put(LS, e & ~127, l & 0x3ff80, 128); atom = 0; } resv[me].ok = 0; }
    else if (k == 0xb0) { put(LS, e & ~127, l & 0x3ff80, 128); atom = 2; }
    else if (k & 0x80) { printf("MFC %x at %#x\n", k, lastpc - 0x4000); exit(1); }
    else if (k & 4) { u32 la = e, f = k & 0xf3; for (i = 0; i < n; i += 8, la += 8) { u32 s = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff))) & 0x7fff, x = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff) + 4)); if (s) { if (late) addop(f, l, x, s, t); else { struct op o = { f, l, x, s, t, me, LS }; doit(&o); } } l += (s + 15) & ~15; } }
    else if (n) { if (late) addop(k, l, e, n, t); else { struct op o = { k, l, e, n, t, me, LS }; doit(&o); } } }
Q rdch(int c) { Q q = {{ 0 }}; if (c == 24) { point(); if (late) waittag(mfc[6]); q.w[0] = mfc[6]; } else if (c == 27) { point(); q.w[0] = atom; } else if (c == 8) q.w[0] = ~(u32)(ninst / 60); else if (c == 22) q.w[0] = mfc[6]; return q; }
Q rchcnt(int c) { Q q = {{ 1 }}; (void)c; return q; }
void poison(u32 from, u32 to) { int i, j, keep = to == 0x8428 ? 10 : to == 0x7af8 || to == 0x13b98 ? 5 : 1; (void)from; if (!late) return; for (i = 2; i < 80; i++) if (!(i >= 3 && i <= keep)) for (j = 0; j < 4; j++) R[i].w[j] = rnd(); }
static int skip; u32 way(u32 pc) { if (me >= 8 && skip && (int)(rnd() % 100) < skip) return pc == 0x27004 ? 0x6f78 : 0x8428; return pc; }      /* the second player does not see everything (SKIP=percent): for him some things do not come to our code */
static void w32(u32 a, u32 v) { v = __builtin_bswap32(v); memcpy(LS + a, &v, 4); }
static u8 img[0x20000]; static int ilen; static u32 lsmin[NT];
#define VIEW1 0xd4c000      /* second player: copy of the view */
#define RECS1 0xd4e000      /* and of its list records */
/* KEEP=1: like the job kernel of the console: when the last job on this SPE had the same program, nothing is loaded; the job starts at 4000 (its own start code clears 26800..26d00) with everything the last one left behind.
 * BREAK=n: deliberate mistake: the n-th shadow job leaves junk in the code of the job (what the second part of 'models' did) */
static u8 spes[8][0x40000]; static int speful[8]; static int keepm = -1, breakat, nkept, nloaded, njobs, codebad;
static int takeover(void) { int i, k = 0, c[8]; for (i = 0; i < 8; i++) if (speful[i]) c[k++] = i; if (!k || rnd() % 6 == 0) { nloaded++; return 0; } i = c[rnd() % k]; memcpy(LS, spes[i], 0x40000); speful[i] = 0; nkept++; return 1; }
static void leave(u32 type) { int i, k; njobs++; if (breakat && type < 29 && njobs == breakat) for (i = 0x6000; i < 0x6800; i++) LS[i] = rnd();
    for (i = 0, k = 0; i < 0x15d80; i += 4) if (memcmp(LS + 0x4000 + i, img + i, 4)) { if (!k++) printf("list %u: PROGRAM OF THE JOB CHANGED at %x\n", type, i); } codebad += k != 0;
    for (i = 0; i < 8 && speful[i]; i++); if (i == 8) i = rnd() & 7; memcpy(spes[i], LS, 0x40000); speful[i] = 1; }
static void job(u32 type) {
    int i, j, r; if (keepm < 0) { keepm = getenv("KEEP") != 0; breakat = getenv("BREAK") ? atoi(getenv("BREAK")) : 0; }
    if (!(keepm && takeover())) { for (i = 0; i < 0x40000; i += 4) { u32 v = rnd(); memcpy(LS + i, &v, 4); } memcpy(LS + 0x4000, img, ilen); if (!keepm) memset(LS + 0x26800, 0, 0x500); }
    for (i = 0x3a000; i < 0x3f000; i += 4) w32(i, 0x5AFE0000 + (i & 0xffff));                                     /* mark for the depth of the stack */
    for (j = 0; j < 128; j++) for (i = 0; i < 4; i++) R[j].w[i] = rnd();
    { u32 fb = m32(0xe0be58), view = 0x1b7e510, J = keepm ? 0x3f80 : 0x3fd00; memset(LS + J, 0, keepm ? 128 : 256); w32(J + 4, 0); w32(J + 28, 0xe0cdf0); w32(J + 36, 0x2552200); w32(J + 40, 0xe13740); w32(J + 44, 0xe137c0); w32(J + 48, fb); w32(J + 52, me >= 8 ? RECS1 : fb + 0xda2d0 + 1872 * m32(view + 388)); w32(J + 56, me >= 8 ? VIEW1 : view); w32(J + 60, type << 24);
      memset(&R[1], 0, 16); R[1].w[0] = keepm ? 0x3fdc0 : 0x3fc00; R[1].w[1] = R[1].w[0] - 0x28000; R[0].w[0] = 0x3fffc; for (i = 0; i < 4; i++) R[3].w[i] = J; w32(0x3e00, 0); }
    cyc = ninst = 0; lastpipe = 1; stopat = 0; if (type >= 29 && keepm && getenv("FLAGON")) { w32(0x268c0, ~63u); w32(0x268c4, ~63u); w32(0x268c8, ~63u); w32(0x268cc, ~63u); r = run(0x4000 + 0x12028); } else r = run(keepm ? 0x4000 : 0x4000 + 0x12028);
    { int n = 0; for (i = 0; i < nw; i++) if (W[i].who == me) n++; if (n) { if (verb) printf("list %u: %d transfers never waited for\n", type, n); waittag(~0u); } }
    if (!(r == 1 && stopat == 0x3fffc)) { printf("list %u: WRONG END at %#x (last %#x)\n", type, stopat, lastpc - 0x4000); bad++; }
    for (i = 0x3a000; i < 0x3f000; i += 4) { u32 v; memcpy(&v, LS + i, 4); if (__builtin_bswap32(v) != 0x5AFE0000u + (i & 0xffff) && i >= LS_END) { if ((u32)i < lsmin[type - 23]) lsmin[type - 23] = i; break; } }
    if (keepm) leave(type); }
static void *worker(void *p) { me = (int)(long)p; for (;;) { sem_wait(&go[me]); job(jobtype[me]); live[me] = 0; if (--nlive) pass(1); else sem_post(&fin); } return 0; }

/* ---- the chip: walks the commands and collects the draws ---- */
struct draw { u64 h; u32 ia, n, va, base, cull, cf, ff, vp, prim, fmt, call; float view[4], C[9][4]; };
#define MAXD 6000
struct pic { int n; struct draw d[MAXD]; u32 words; int end; };
static u64 mixh(u64 k, u64 v) { u64 x = (k * 0x9e3779b97f4a7c15ull) ^ (v + 0x517cc1b727220a95ull); x ^= x >> 31; x *= 0xbf58476d1ce4e5b9ull; x ^= x >> 29; x *= 0x94d049bb133111ebull; return x ^ x >> 32; }
static u32 st_[64], first_[64], vw; static u32 lstart(u32 t) { return st_[t + 32 * vw]; }        /* the job moves the word in main memory: taken before */
static void walk(u32 t, struct pic *p) {
    static u32 G[0x4000 / 4 + 1]; static u8 S[0x4000 / 4 + 1]; static u32 K[2048]; static u8 KS[2048]; u64 H = 0; u32 a = lstart(t), start = a, ret[16], nr = 0, prim = 0, seen = 0, i, call = 0, bx = 0, bn = 0, have = 0; int guard = 3000000;
    memset(S, 0, sizeof S); memset(KS, 0, sizeof KS); memset(G, 0, sizeof G); memset(K, 0, sizeof K); p->n = 0; p->words = 0; p->end = 0;
    while (guard--) {
        u32 w; if (!okea(a, 4)) { p->end = 1; return; } if (a == start && ++seen > 1) { p->end = 2; return; } w = m32(a); p->words++;
        if ((w & 0xe0000003) == 0x20000000) { u32 x = 0x30000000 + (w & 0x1ffffffc); if (x == a) { p->end = 3; return; } if (x == first_[t + 32 * vw] + 16) { p->end = 2; return; } a = x; continue; }        /* in the snapshot the list is complete, the job adds its commands behind it: the end leads back to the first piece */
        if ((w & 3) == 1) { a = 0x30000000 + (w & ~3u); continue; }
        if ((w & 3) == 2) { if (nr < 16) ret[nr++] = a + 4; call = 0x30000000 + (w & 0x1ffffffc); a = call; continue; }
        if (w == 0x20000) { if (!nr) { p->end = 4; return; } a = ret[--nr]; continue; }
        u32 c = w >> 18 & 0x7ff, m = w & 0xfffc, ni = w >> 30 & 1; if (!c) { a += 4; continue; }
        if (!okea(a + 4, 4 * c)) { p->end = 1; return; }
        if (m == 0x1efc) { u32 k = m32(a + 4); for (i = 1; i < c; i++) { u32 j = 4 * k + i - 1, v = m32(a + 4 + 4 * i); if (j < 2048) { if (KS[j]) H -= mixh(j + 0x10000, K[j]); K[j] = v; KS[j] = 1; H += mixh(j + 0x10000, v); } } a += 4 + 4 * c; continue; }
        for (i = 0; i < c; i++) { u32 r = m + (ni ? 0 : 4 * i), v = m32(a + 4 + 4 * i);
            if (r == 0x1824) { u32 f = v & 0xffffff, n = (v >> 24) + 1, x = G[0x181c / 4] + 2 * f; if (!have) { bx = x; bn = 0; have = 1; } else if (x != bx + 2 * bn) { printf("batches do not follow each other\n"); bad++; } bn += n; continue; }
            if (r == 0x1808) { if (v) { prim = v; have = 0; } else if (have) { struct draw *d = &p->d[p->n++]; if (p->n >= MAXD) { printf("too many draws\n"); exit(1); } static const int ck[9] = { 372, 373, 374, 375, 376, 377, 378, 379, 392 }; int q, z;
                    d->h = H + mixh(0x30000, call) + mixh(0x30001, prim); d->ia = bx; d->n = bn; d->va = G[0x1680 / 4]; d->base = G[0x173c / 4]; d->cull = G[0x183c / 4]; d->cf = G[0x1830 / 4]; d->ff = G[0x1834 / 4]; d->vp = call; d->prim = prim; d->fmt = G[0x1820 / 4] | G[0x1740 / 4] << 16;
                    memcpy(&d->view[0], &G[0xa30 / 4], 8); memcpy(&d->view[2], &G[0xa20 / 4], 8); for (q = 0; q < 9; q++) for (z = 0; z < 4; z++) memcpy(&d->C[q][z], &K[4 * ck[q] + z], 4); have = 0; }
                continue; }
            if (r == 0x181c || r == 0x1714 || r == 0x100) { G[r / 4] = v; continue; }
            if (r < 0x4000) { if (S[r / 4]) H -= mixh(r, G[r / 4]); G[r / 4] = v; S[r / 4] = 1; H += mixh(r, v); } }
        a += 4 + 4 * c; }
    p->end = 5; }

/* ---- how far would the corners of a triangle have to move before it can give a texel? (positions as doubles; also with the arithmetic of the chip in 32 bit and rounded to 1/4096) ---- */
static u16 ix(u32 a) { u8 *p = ea(a); return p[0] << 8 | p[1]; }
static void corner(const struct draw *d, u32 i, int mode, double *o) {      /* mode 0 exact, 1 = 32 bit steps rounded to nearest, 2 = 32 bit steps cut off */
    u32 a = 0x30000000 + (d->va & 0x7fffffff) + 8 * (i + d->base); int k; double P[3], W_[3], H[4]; for (k = 0; k < 3; k++) { u8 *q = ea(a + 2 * k); P[k] = (short)(q[0] << 8 | q[1]); }
#define RO(x) (mode == 0 ? (double)(x) : mode == 1 ? (double)(float)(x) : ({ double x_ = (x); float f_ = (float)x_; if (fabs(f_) > fabs(x_)) f_ = nextafterf(f_, 0); (double)f_; }))
    for (k = 0; k < 3; k++) P[k] = RO(RO(P[k] * d->C[8][3]) + d->C[8][k]);
    for (k = 0; k < 3; k++) { W_[k] = RO(RO(P[0] * d->C[4][k]) + d->C[7][k]); W_[k] = RO(RO(P[1] * d->C[5][k]) + W_[k]); W_[k] = RO(RO(P[2] * d->C[6][k]) + W_[k]); }
    for (k = 0; k < 4; k++) { H[k] = RO(RO(W_[0] * d->C[0][k]) + d->C[3][k]); H[k] = RO(RO(W_[1] * d->C[1][k]) + H[k]); H[k] = RO(RO(W_[2] * d->C[2][k]) + H[k]); }
    o[0] = H[0]; o[1] = H[1]; o[2] = H[3]; }
static double clear3(const struct draw *d, const u32 *t, int lamp, double *aw) {      /* > 0: distance in texels, <= 0: gives a texel */
    double worst = 1e9; int mode, k; *aw = 0;
    for (mode = 0; mode < 3; mode++) {
        double H[3][3], px[6], py[6], ar = 0, per = 0, away, none = 1e9, sg; int n = 0, i, j, x, y, i0, i1, j0, j1; double sx = d->view[0], sy = d->view[1], ox = d->view[2], oy = d->view[3], lox, hix, loy, hiy;
        for (k = 0; k < 3; k++) corner(d, t[k], mode, H[k]);
        for (k = 0; k < 3; k++) { double *a = H[k], *b = H[(k + 1) % 3], e = lamp ? .01 : -1e30; if (a[2] >= e) { px[n] = a[0] / a[2] * sx + ox; py[n] = a[1] / a[2] * sy + oy; n++; } if ((a[2] >= e) != (b[2] >= e)) { double f = (e - a[2]) / (b[2] - a[2]); px[n] = (a[0] + f * (b[0] - a[0])) / e * sx + ox; py[n] = (a[1] + f * (b[1] - a[1])) / e * sy + oy; n++; } }
        if (n < 3) continue;                                                                   /* completely behind the lamp */
        if (mode) for (k = 0; k < n; k++) { px[k] = floor(px[k] * 4096 + .5) / 4096; py[k] = floor(py[k] * 4096 + .5) / 4096; }
        lox = hix = px[0]; loy = hiy = py[0]; for (k = 0; k < n; k++) { j = (k + 1) % n; ar += px[k] * py[j] - px[j] * py[k]; per += fabs(px[j] - px[k]) + fabs(py[j] - py[k]); if (px[k] < lox) lox = px[k]; if (px[k] > hix) hix = px[k]; if (py[k] < loy) loy = py[k]; if (py[k] > hiy) hiy = py[k]; }
        away = d->cull && per > 0 ? -ar / (2 * per) : -1; if (away > 0) *aw = 1;               /* turned away by so much */
        if (away > .02) { if (away < worst) worst = away; continue; }
        sg = ar >= 0 ? 1 : -1; i0 = (int)floor((lox < -5 ? -5 : lox) - 1); i1 = (int)ceil((hix > 1100 ? 1100 : hix) + 1); j0 = (int)floor((loy < -5 ? -5 : loy) - 1); j1 = (int)ceil((hiy > 1100 ? 1100 : hiy) + 1);
        if (lamp) { int m = (int)(2 * fabs(sx) + .5); int lx = (int)(ox - fabs(sx) + .5), ly = (int)(oy - fabs(sy) + .5); if (i0 < lx) i0 = lx; if (j0 < ly) j0 = ly; if (i1 > lx + m - 1) i1 = lx + m - 1; if (j1 > ly + m - 1) j1 = ly + m - 1; }
        else { if (i0 < 0) i0 = 0; if (j0 < 0) j0 = 0; if (i1 > 1023) i1 = 1023; if (j1 > 1023) j1 = 1023; }     /* outside of the map: cannot give a texel (the sun map rule of the author does not use this) */
        for (y = j0; y <= j1; y++) for (x = i0; x <= i1; x++) { double m = -1e9; for (i = 0; i < n; i++) { j = (i + 1) % n; double ux = sg * (px[j] - px[i]), uy = sg * (py[j] - py[i]), l = fabs(ux) + fabs(uy); if (l == 0) continue; double e = -(ux * (y + .5 - py[i]) - uy * (x + .5 - px[i])) / l; if (e > m) m = e; }
            { double bx = fmax(lox - (x + .5), (x + .5) - hix), by = fmax(loy - (y + .5), (y + .5) - hiy); if (bx > m) m = bx; if (by > m) m = by; } if (m < none) none = m; }
        if (away > none) none = away;
        if (none < worst) worst = none; }
    return worst; }

/* ---- comparison of a picture with the one without the part ---- */
static struct pic ref[6][2], new_; static u64 *seenh; static double minclear = 1e9; static u64 nlost, naway, nshort, ngone, nchecked; static double cmin[3] = { 1e9, 1e9, 1e9 };
#define SH_ (1u << 20)
static int known(u64 h) { u32 i = h & (SH_ - 1); if (!h) h = 1; while (seenh[i]) { if (seenh[i] == h) return 1; i = (i + 1) & (SH_ - 1); } seenh[i] = h; return 0; }
struct use { u32 a, n; u64 h; u32 t; }; static struct use U[3][20000]; static int nu[3];
static u64 content(u32 a, u32 n) { u64 h = 1469598103934665603ull; u8 *p = ea(a); u32 i; for (i = 0; i < 2 * n; i++) h = (h ^ p[i]) * 1099511628211ull; return h; }
static void lost(const struct draw *d, u32 k, u32 t, int r) { if (d->cull && (d->cf != 0x405 || d->ff != 0x900)) { printf("another culling: face %x front %x\n", d->cf, d->ff); bad++; } u32 v[3]; double c, a; int lamp = t > 24; v[0] = ix(0x30000000 + (d->ia & 0x7fffffff) + 6 * k); v[1] = ix(0x30000000 + (d->ia & 0x7fffffff) + 6 * k + 2); v[2] = ix(0x30000000 + (d->ia & 0x7fffffff) + 6 * k + 4);
    c = clear3(d, v, lamp, &a); nlost++; naway += a != 0; if (c < minclear) minclear = c; { int m = t == 23 ? 0 : t == 24 ? 1 : 2; if (c < cmin[m]) cmin[m] = c; } if (c <= 0) { if (bad < 20) printf("VIOLATION: picture %d list %u draw ia %x n %u triangle %u (%u %u %u) clear %g vp %x\n", r, t, d->ia, d->n, k, v[0], v[1], v[2], c, d->vp); bad++; } }
/* ---- picture of a map: which draw is seen in which texel (THINGS=1: prints how many texels every thing owns in the maps) ---- */
struct own_ { float z; int id; }; static struct own_ *zb[6];
static void raster(const struct pic *p, int m) {
    int i; u32 k; struct own_ *z = zb[m]; for (i = 0; i < 1024 * 1024; i++) z[i] = (struct own_){ 2.f, -1 };
    for (i = 0; i < p->n; i++) { const struct draw *d = &p->d[i]; if (d->prim != 5 || !(d->va >> 31) || (d->fmt & 15) != 1) continue;
        for (k = 0; k < d->n / 3; k++) { double H[3][4], px[3], py[3], pz[3], ar; int q, x, y, sg, bad_ = 0; for (q = 0; q < 3; q++) { double P[3], W_[3]; int c_; u32 a = 0x30000000 + (d->va & 0x7fffffff) + 8 * (ix(0x30000000 + (d->ia & 0x7fffffff) + 6 * k + 2 * q) + d->base); if (!okea(a, 8)) { bad_ = 1; break; }
                for (c_ = 0; c_ < 3; c_++) { u8 *b = ea(a + 2 * c_); P[c_] = (short)(b[0] << 8 | b[1]) * (double)d->C[8][3] + d->C[8][c_]; }
                for (c_ = 0; c_ < 3; c_++) W_[c_] = P[0] * d->C[4][c_] + P[1] * d->C[5][c_] + P[2] * d->C[6][c_] + d->C[7][c_]; for (c_ = 0; c_ < 4; c_++) H[q][c_] = W_[0] * d->C[0][c_] + W_[1] * d->C[1][c_] + W_[2] * d->C[2][c_] + d->C[3][c_];
                if (H[q][3] < 1e-3) bad_ = 1; else { px[q] = floor((H[q][0] / H[q][3] * d->view[0] + d->view[2]) * 4096 + .5) / 4096; py[q] = floor((H[q][1] / H[q][3] * d->view[1] + d->view[3]) * 4096 + .5) / 4096; pz[q] = H[q][2] / H[q][3]; } }
            if (bad_) continue; ar = (px[1] - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (py[1] - py[0]); if (ar == 0 || (d->cull && ar < 0)) continue; sg = ar > 0 ? 1 : -1;
            { double lx = fmin(px[0], fmin(px[1], px[2])), hx = fmax(px[0], fmax(px[1], px[2])), ly = fmin(py[0], fmin(py[1], py[2])), hy = fmax(py[0], fmax(py[1], py[2])); int x0 = lx < 0 ? 0 : (int)lx, x1 = hx > 1023 ? 1023 : (int)hx, y0 = ly < 0 ? 0 : (int)ly, y1 = hy > 1023 ? 1023 : (int)hy; if (m > 1) { int bx = (int)(d->view[2] - fabs(d->view[0]) + .5), by = (int)(d->view[3] - fabs(d->view[1]) + .5), s_ = (int)(2 * fabs(d->view[0]) + .5); if (x0 < bx) x0 = bx; if (y0 < by) y0 = by; if (x1 > bx + s_ - 1) x1 = bx + s_ - 1; if (y1 > by + s_ - 1) y1 = by + s_ - 1; }
              for (y = y0; y <= y1; y++) for (x = x0; x <= x1; x++) { double cx_ = x + .5, cy_ = y + .5, e0 = sg * ((px[1] - px[0]) * (cy_ - py[0]) - (py[1] - py[0]) * (cx_ - px[0])), e1 = sg * ((px[2] - px[1]) * (cy_ - py[1]) - (py[2] - py[1]) * (cx_ - px[1])), e2 = sg * ((px[0] - px[2]) * (cy_ - py[2]) - (py[0] - py[2]) * (cx_ - px[2])); if (e0 < 0 || e1 < 0 || e2 < 0) continue; { double zz = (e1 * pz[0] + e2 * pz[1] + e0 * pz[2]) / (e0 + e1 + e2); if (zz < 0) zz = 0; if (zz < z[y * 1024 + x].z) z[y * 1024 + x] = (struct own_){ zz, i }; } } } } } }
static void things(void) {
    int m, i; struct th { u64 key; int n[6], tri; float x, y, z; u32 vp, ia; } *T = calloc(8000, sizeof *T); int nt = 0;
    for (m = 0; m < 6; m++) { zb[m] = malloc(1024 * 1024 * sizeof **zb); raster(&ref[m][0], m); int *cn = calloc(MAXD, 4); for (i = 0; i < 1024 * 1024; i++) if (zb[m][i].id >= 0) cn[zb[m][i].id]++; free(zb[m]);
        for (i = 0; i < ref[m][0].n; i++) { struct draw *d = &ref[m][0].d[i]; u64 k = 0; int j; u32 v; for (j = 0; j < 16; j++) { memcpy(&v, &d->C[4 + j / 4][j % 4], 4); k = mixh(k, v); } for (j = 0; j < nt; j++) if (T[j].key == k) break; if (j == nt) { T[nt].key = k; T[nt].x = d->C[7][0]; T[nt].y = d->C[7][1]; T[nt].z = d->C[7][2]; T[nt].vp = d->vp; T[nt].ia = d->ia; nt++; } T[j].n[m] += cn[i]; T[j].tri += d->n / 3; } free(cn); }
    for (i = 0; i < nt; i++) printf("thing %8.1f %8.1f %8.1f vp %x ia %x tri %5d texels near %6d far %6d lamps %6d %6d %6d %6d\n", T[i].x, T[i].y, T[i].z, T[i].vp, T[i].ia, T[i].tri, T[i].n[0], T[i].n[1], T[i].n[2], T[i].n[3], T[i].n[4], T[i].n[5]); }
/* SCR=seed: all meshes that the shadow maps use get random corners and random triangles (tiny, thin, huge, turned over, flat ones, one corner twice); LMOVE=seed: the lamps move to random places between the things (corners behind the lamp, beside it, very near) */
static u32 r2 = 1; static u32 rn(void) { r2 ^= r2 << 13; r2 ^= r2 >> 17; r2 ^= r2 << 5; return r2; }
static void w16(u32 a, int v) { u8 *p = ea(a); p[0] = v >> 8; p[1] = v; }
static int step(void) { int k = rn() % 15; int v = (int)(rn() % (2u << k)) - (1 << k); return v; }
static int clampi(int v) { return v > 32767 ? 32767 : v < -32768 ? -32768 : v; }
static void scramble(int nl, const u32 *L) {
    int m, i, nd = 0; u32 k, nt = 0; u64 *done = calloc(1 << 16, 8);
    for (m = 0; m < nl; m++) for (i = 0; i < ref[L[m] - 23][0].n; i++) { struct draw *d = &ref[L[m] - 23][0].d[i]; u32 lo = 65535, hi = 0, a, va = 0x30000000 + (d->va & 0x7fffffff), ia = 0x30000000 + (d->ia & 0x7fffffff); u64 h = mixh(d->ia, d->va), j = h & 65535;
        if (d->prim != 5 || !(d->va >> 31) || d->fmt >> 16 != 0x845 || d->n < 12) continue; while (done[j] && done[j] != h) j = (j + 1) & 65535; if (done[j]) continue; done[j] = h; nd++;
        for (k = 0; k < d->n; k++) { a = ix(ia + 2 * k); if (a < lo) lo = a; if (a > hi) hi = a; } if (hi - lo < 8) continue;
        for (k = lo; k <= hi; ) { int c[3], q, z, g = 3 + rn() % 6, f = rn() % 4 ? 32767 : 4000; for (q = 0; q < 3; q++) c[q] = (int)(rn() % (2u * f + 1)) - f; for (z = 0; z < g && k <= hi; z++, k++) for (q = 0; q < 3; q++) w16(va + 8 * k + 2 * q, clampi(c[q] + (rn() % 9 ? step() : 0))); }
        for (k = 0; k + 3 <= d->n; k += 3) { u32 b = lo + rn() % (hi - lo - 4), t[3], z; int w = rn() % 16; if (w < 11) t[0] = b + rn() % 3, t[1] = b + rn() % 4, t[2] = b + rn() % 5; else if (w < 14) for (z = 0; z < 3; z++) t[z] = lo + rn() % (hi - lo + 1); else t[0] = b, t[1] = b, t[2] = b + 1; for (z = 0; z < 3; z++) w16(ia + 2 * (k + z), t[z]); nt++; } }
    free(done); printf("random meshes: %d index lists, %u triangles\n", nd, nt); }
static void lampmove(void) {
    int i, k, c, r; static const u32 m_[2] = { 0x1a885c0, 0x1b7be40 };
    for (k = 0; k < 4; k++) { double d[3]; struct pic *p = &ref[2 + k][0]; if (!p->n) continue; struct draw *t = &p->d[rn() % p->n]; for (r = 0; r < 3; r++) d[r] = t->C[7][r] + (int)(rn() % 161) - 80; printf("lamp %d now at the thing %.1f %.1f %.1f\n", k, d[0], d[1], d[2]);
        for (i = 0; i < 2; i++) { u32 a = m_[i] + 0x1d0 * k; float M[4][4]; for (r = 0; r < 4; r++) for (c = 0; c < 4; c++) M[r][c] = mf(a + 16 * r + 4 * c); for (c = 0; c < 4; c++) { double h = 0; for (r = 0; r < 3; r++) h += d[r] * M[r][c]; h = (double)mf(a + 48 + 4 * c) - h; sf(a + 48 + 4 * c, (float)h); } } } }
static void lampstat(void) { int m, i, k, j; for (m = 2; m < 6; m++) { struct pic *p = &ref[m][0]; u32 all = 0, be = 0, cr = 0, near = 0, big = 0; for (i = 0; i < p->n; i++) { struct draw *d = &p->d[i]; if (d->n < 64 || !(d->va >> 31) || d->fmt >> 16 != 0x845) continue; big++; for (k = 0; k + 3 <= d->n; k += 3) { double H[3], lo = 1e30, hi = -1e30; for (j = 0; j < 3; j++) { corner(d, ix(0x30000000 + (d->ia & 0x7fffffff) + 2 * (k + j)), 0, H); if (H[2] < lo) lo = H[2]; if (H[2] > hi) hi = H[2]; } all++; be += hi < 0; cr += lo < 0 && hi >= 0; near += lo >= 0 && lo < 8; } }
    printf("lamp list %d: %d draws, %u with 64 and more indices and 16 bit corners, %u triangles: %u behind the lamp, %u cross its plane, %u nearer than 8; matrix row 3: %g %g %g %g\n", 23 + m, p->n, big, all, be, cr, near, p->n ? p->d[0].C[3][0] : 0, p->n ? p->d[0].C[3][1] : 0, p->n ? p->d[0].C[3][2] : 0, p->n ? p->d[0].C[3][3] : 0); } }
static u64 tri0, tri1; static u32 maxunits; static int badfirst = -1, badlast = -1, badn;
static void compare(struct pic *A, struct pic *B, u32 t, int r) {
    int i, j = 0; u32 k, q; for (i = 0; i < A->n; i++) { struct draw *a = &A->d[i], *b = j < B->n ? &B->d[j] : 0; tri0 += a->n / 3;
        if (b && b->h == a->h) {
            if (b->ia == a->ia && b->n == a->n) { j++; tri1 += a->n / 3; continue; }
            { u32 ea0 = 0x30000000 + (a->ia & 0x7fffffff), eb = 0x30000000 + (b->ia & 0x7fffffff); static u8 miss[70000];
              if (own(eb, 2 * b->n) && b->n < a->n && b->n % 3 == 0 && a->prim == 5) {
                  for (k = 0, q = 0; k < a->n / 3; k++) { if (q < b->n / 3 && !memcmp(ea(ea0 + 6 * k), ea(eb + 6 * q), 6)) q++, miss[k] = 0; else miss[k] = 1; }
                  if (q == b->n / 3) {                                                          /* otherwise: this draw is gone completely and the new one belongs to a later draw with the same state */
                      if (!known(mixh(a->h, a->ia) ^ mixh(a->n, content(eb, b->n)) ^ mixh(77, b->n))) { nchecked++; for (k = 0; k < a->n / 3; k++) if (miss[k]) lost(a, k, t, r); }
                      j++; tri1 += b->n / 3; nshort++; if (nu[0] < 20000) U[0][nu[0]++] = (struct use){ eb, b->n, content(eb, b->n), t }; continue; } } } }
        ngone++; if (!known(mixh(a->h, a->ia) ^ mixh(a->n, 12345))) { nchecked++; if (a->prim != 5) { printf("a draw that is no triangle list is gone: picture %d list %u\n", r, t); bad++; } else for (k = 0; k < a->n / 3; k++) lost(a, k, t, r); } }
    if (j != B->n || A->end != B->end) { struct draw *x = &B->d[j < B->n ? j : 0]; printf("NOT EQUAL: picture %d list %u: draw %d of %d of the new commands fits nothing (ia %x n %u vp %x), end %d %d\n", r, t, j, B->n, x->ia, x->n, x->vp, A->end, B->end); bad++; } }
/* the chip is still behind: are the lists of the last pictures as they were? */
static void again(int r) { int k, i; for (k = 1; k < 3; k++) for (i = 0; i < nu[k]; i++) if (content(U[k][i].a, U[k][i].n) != U[k][i].h) { if (bad < 20) printf("OVERWRITTEN: picture %d, a list of the picture %d before (%x, %u indices, list %u) has changed\n", r, k, U[k][i].a, U[k][i].n, U[k][i].t); bad++; } }
static void next(void) { memcpy(U[2], U[1], nu[1] * sizeof **U); nu[2] = nu[1]; memcpy(U[1], U[0], nu[0] * sizeof **U); nu[1] = nu[0]; nu[0] = 0; }

static const u32 mt[4] = { 0x1a881e0, 0x1b7ba60, 0x1a883c0, 0x1b7bc40 }, ml[2] = { 0x1a885c0, 0x1b7be40 };
static void turn(float f) {          /* the second player has other maps: matrices of both sun maps and all lamps a little larger; 1 = back to the saved ones, exactly */
    static u32 sv[4 + 8]; static int have; int i, k; if (!have) { have = 1; for (i = 0; i < 4; i++) sv[i] = m32(mt[i]); for (i = 0; i < 2; i++) for (k = 0; k < 4; k++) sv[4 + 4 * i + k] = m32(ml[i] + 0x1d0 * k); }
    for (i = 0; i < 4; i++) { s32(mt[i], sv[i]); if (f != 1) sf(mt[i], mf(mt[i]) * f); } for (i = 0; i < 2; i++) for (k = 0; k < 4; k++) { s32(ml[i] + 0x1d0 * k, sv[4 + 4 * i + k]); if (f != 1) sf(ml[i] + 0x1d0 * k, mf(ml[i] + 0x1d0 * k) * f); } }
static int inlist(const char *e, int r) { const char *k = getenv(e); while (k && *k) { if ((int)strtol(k, (char **)&k, 10) == r) return 1; if (*k == ',') k++; else break; } return 0; }
static int views = 1;
static void runpic(const u32 *L, int n) {
    int i; if (!par) { for (i = 0; i < n; i++) { me = L[i] - 23; job(L[i]); if (views > 1) { me = 8 + L[i] - 23; job(L[i]); } } return; }
    for (i = 0; i < NT; i++) live[i] = 0; for (i = 0; i < n; i++) { live[i] = 1; jobtype[i] = L[i]; if (views > 1) live[8 + i] = 1, jobtype[8 + i] = L[i]; } nlive = n * views; me = 99; i = rnd() % n; sem_post(&go[i]); sem_wait(&fin); }
/* DEPTH=1 (with KEEP=1): after every picture the two lists of the depth pass (29, 30) run on the memory that a shadow job left behind, from the same main memory as the reference; everything they write must be the same byte for byte.
 * FLAGON=1: deliberate mistake: the flag of the part is still set when they start */
static int ndepth, ndbad; static u64 puthash(u32 *cnt) { u64 H = 0; u32 o = 0, k = 0; while (o < jlen) { u32 e, n, j; memcpy(&e, jr + o, 4); memcpy(&n, jr + o + 4, 4); u64 h = mixh(e, n); for (j = 0; j < n; j++) h = mixh(h, ((u8 *)ea(e))[j]); H += h; o += n + 12; k++; } *cnt = k; return H; }
static void depth(int ref_) { static u64 want[2]; static u32 wn[2]; int k, p0 = par, l0 = late, k0 = keepm, m0 = me; u32 n; par = 0; for (k = 0; k < 2; k++) { me = 6 + k; if (ref_) { late = 0; keepm = 0; } job(29 + k); u64 h = puthash(&n); undo(); if (ref_) { want[k] = h; wn[k] = n; if (!n) { printf("list %d writes nothing?\n", 29 + k); bad++; } } else { ndepth++; if (h != want[k] || n != wn[k]) { if (!ndbad++) printf("DEPTH LIST %d DIFFERENT: %u writes instead of %u\n", 29 + k, n, wn[k]); bad++; } } } par = p0; late = l0; keepm = k0; me = m0; }
int main(int c, char **v) {
    int f, i, r, rounds, nl = 0, on = 1, twice, k; u32 L[8]; long pg = 4096; char *q; if (c < 4) return 1; f = open(v[1], O_RDONLY); rounds = atoi(v[3]); if (f < 0) { perror(v[1]); return 1; } setvbuf(stdout, 0, _IOLBF, 0); for (q = v[2]; *q;) { L[nl++] = strtoul(q, &q, 10); if (*q == ',') q++; }
    { long o = 72, b = o / pg * pg; m1 = mmap(0, 51118080 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, f, b); if (m1 == MAP_FAILED) { perror("mmap"); return 1; } m1 += o - b; o = 52232288; b = o / pg * pg; m3 = mmap(0, 166723584 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, f, b); if (m3 == MAP_FAILED) { perror("mmap"); return 1; } m3 += o - b; }
    jr = malloc(62000000); seenh = calloc(SH_, 8); fail = getenv("FAIL") ? atoi(getenv("FAIL")) : 0; late = getenv("LATE") != 0; par = getenv("PAR") != 0; verb = getenv("VERB") ? atoi(getenv("VERB")) : 0; if (getenv("SEED")) seed = atoi(getenv("SEED")) * 7919 + 1; if (getenv("RECIP")) recip_err = atof(getenv("RECIP")); twice = getenv("TWICE") != 0; spoil = getenv("SPOIL") ? atoi(getenv("SPOIL")) : 0; skip = getenv("SKIP") ? atoi(getenv("SKIP")) : 0;
    for (i = 0; i < 8; i++) lsmin[i] = 0x40000;
    { FILE *g = fopen(IMG, "rb"); if (!g) { perror(IMG); return 1; } ilen = fread(img, 1, sizeof img, g); fclose(g); }
    poolA = m32(0x1997400 + 0xca508); poolB = m32(0x1a8ac80 + 0xca508);
    if (getenv("BLOB")) { FILE *g = fopen(getenv("BLOB"), "rb"); if (!g) { perror("BLOB"); return 1; } i = fread(ea(0xd42000), 1, 0x4000, g); fclose(g); }
    { u32 b = m32(0xe0be58) + 0xda2d0 + 1872 * m32(0x1b7e510 + 388) + 128, t, k_; for (t = 0; t < 32; t++) for (k_ = 0; k_ < 6; k_++) { u32 x = m32(b + 48 * t + 4 * k_); if ((x >= poolA && x < poolA + 0x80000) || (x >= poolB && x < poolB + 0x80000)) s32(b + 48 * t + 4 * k_, x + 0x200000); } for (t = 0; t < 32; t++) st_[t] = m32(b + 48 * t + 8), first_[t] = m32(b + 48 * t);
      if (getenv("VIEWS") && atoi(getenv("VIEWS")) == 2) { views = 2; memcpy(ea(VIEW1), ea(0x1b7e510), 0x1000); memcpy(ea(RECS1), ea(b - 128), 1872); for (t = 0; t < 32; t++) { for (k_ = 0; k_ < 6; k_++) { u32 a = RECS1 + 128 + 48 * t + 4 * k_, x = m32(a); if (x >= poolA && x < poolA + 0x3c0000) x -= poolA; else if (x >= poolB && x < poolB + 0x3c0000) x -= poolB; else continue; s32(a, m32(a) + (x >= 0x200000 && x < 0x280000 ? 0x80000 : 0x200000)); } st_[32 + t] = m32(RECS1 + 128 + 48 * t + 8); first_[32 + t] = m32(RECS1 + 128 + 48 * t); } } }
    if (par) { pthread_attr_t at; pthread_attr_init(&at); pthread_attr_setstacksize(&at, 4 << 20); sem_init(&fin, 0, 0); for (i = 0; i < NT; i++) { pthread_t th; if (!((i & 7) < nl && i < 8 * views)) continue; sem_init(&go[i], 0, 0); if (pthread_create(&th, &at, worker, (void *)(long)i)) { perror("thread"); return 1; } } }
    memset(ea(HEAD_EA), 0, 128); s32(HEAD_EA + 4, START); s32(HEAD_EA + 28, 100000);
    static struct pic tmp; int shifted = 0, lapped = 0; (void)tmp;
#define REFERENCE(z) do { int p0 = par, l0 = late; par = late = 0; u8 hd[128]; memcpy(hd, ea(HEAD_EA), 128); s32(HEAD_EA, 0); s32(HEAD_EA + 4, 0); for (i = 0; i < nl; i++) { me = L[i] - 23; job(L[i]); walk(L[i], &ref[L[i] - 23][z]); undo(); } memcpy(ea(HEAD_EA), hd, 128); par = p0; late = l0; } while (0)
    if (getenv("DEPTH")) depth(1);
    REFERENCE(0); if (getenv("SCR")) { r2 = atoi(getenv("SCR")) * 77777 + 1; scramble(nl, L); } if (getenv("LMOVE")) { r2 = atoi(getenv("LMOVE")) * 99991 + 7; lampstat(); lampmove(); REFERENCE(0); lampstat(); }
    if (twice) { turn(1.03f); REFERENCE(1); turn(1.f); }
    if (verb) for (i = 0; i < nl; i++) printf("list %u without the part: %d draws, %u words, end %d\n", L[i], ref[L[i] - 23][0].n, ref[L[i] - 23][0].words, ref[L[i] - 23][0].end);
    if (getenv("STATES")) { int m, j; for (m = 0; m < nl; m++) { struct { u32 k[6]; int n; u32 tri; int neg; } T[64]; int nt = 0; struct pic *p = &ref[L[m] - 23][0]; for (i = 0; i < p->n; i++) { struct draw *d = &p->d[i]; u32 kk[6] = { d->cull, d->cf, d->ff, d->prim, d->fmt, d->base != 0 }; double det = 0, M[3][3]; int x, y; for (x = 0; x < 3; x++) for (y = 0; y < 3; y++) M[x][y] = d->C[4 + x][y];
                det = M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0]) + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]); if (d->C[8][3] < 0) det = -det;
                for (j = 0; j < nt; j++) if (!memcmp(T[j].k, kk, 24)) break; if (j == nt) { memcpy(T[nt].k, kk, 24); T[nt].n = 0; T[nt].tri = 0; T[nt].neg = 0; nt++; } T[j].n++; T[j].tri += d->n / 3; T[j].neg += det < 0; }
            for (j = 0; j < nt; j++) printf("list %u: cull %x face %x front %x prim %x format %x base %u: %d draws, %u triangles, %d with a mirrored placement\n", L[m], T[j].k[0], T[j].k[1], T[j].k[2], T[j].k[3], T[j].k[4], T[j].k[5], T[j].n, T[j].tri, T[j].neg);
            { struct draw *d = &p->d[0]; printf("   viewport %g %g %g %g\n", d->view[0], d->view[1], d->view[2], d->view[3]); } } return 0; }
    if (getenv("THINGS")) { things(); return 0; }
    float x0[16]; for (i = 0; i < 4; i++) for (k = 0; k < 4; k++) x0[4 * i + k] = mf(mt[i] + 48 + 4 * k);
    for (r = 0; r < rounds; r++) { static u64 gsum; u64 gs = 0; int give = 0;
        if (inlist("SWITCH", r)) on ^= 1;
        s32(HEAD_EA + 100, m32(HEAD_EA + 100) + 1);
        s32(HEAD_EA, on); s32(HEAD_EA + 4, START); s32(HEAD_EA + 28, m32(HEAD_EA + 28) + 30 + (rnd() & 1) + (inlist("GAPAT", r) ? 5000 : 0));
        if (inlist("WIPE", r)) memset(ea(poolB), 0x55, 64);
        /* GIVE=a,b: like cut_pool at a full pool: START word 0 from picture a on, from a + 2 on the game writes its own things into the front part, at b everything begins again */
        if (getenv("GIVE")) { const char *g = getenv("GIVE"); int a = atoi(g), b = atoi(strchr(g, ',') + 1); if (r >= a && r < b) { s32(HEAD_EA + 4, 0); s32(HEAD_EA + 96, r - a < 2 ? r - a + 1 : 3); if (r >= a + 2) { u32 *q; int k, j; give = 1; for (k = 0; k < 2; k++) for (j = 0, q = (u32 *)ea(k ? poolB : poolA); j < START / 4; j++) q[j] = rnd(); } } if (r == b) { s32(HEAD_EA + 8, 0); s32(HEAD_EA + 96, 0); } }
        if (give) { int k, j; for (gsum = 0, k = 0; k < 2; k++) for (j = 0; j < START / 8; j++) gsum = gsum * 31 + ((u64 *)ea(k ? poolB : poolA))[j]; }
        if (getenv("SHIFT") && inlist("SHIFTAT", r)) { float s = atof(getenv("SHIFT")); shifted++; for (i = 0; i < 4; i++) { float g = i < 2 ? 4 : 1; sf(mt[i] + 48, x0[4 * i] + 3 * g * s * shifted / 512); sf(mt[i] + 52, x0[4 * i + 1] - 2 * g * s * shifted / 512); } REFERENCE(0); }     /* the window of the sun maps moves by whole texels */
        if (getenv("LAP") && !lapped && m32(HEAD_EA + 8) == 3) { lapped = 1; s32(HEAD_EA + 16, strtoul(getenv("LAP"), 0, 16)); memset(ea(poolA + OFF_TAB), 0, OFF_LIST - OFF_TAB); }        /* as if the ring had been written very often */
        tri0 = tri1 = 0; int b0 = bad; u64 o0 = ownput; u32 h8 = m32(HEAD_EA + 32), h4 = m32(HEAD_EA + 16);
        for (k = 0; k <= twice; k++) { if (k) turn(1.03f); runpic(L, nl);
            if (spoil && r == spoil) { u32 a = poolA + OFF_LIST + 64; ea(a)[1] ^= 1; }              /* deliberate mistake: one index of the first lists is wrong */
            for (vw = 0; vw < views; vw++) for (i = 0; i < nl; i++) { walk(L[i], &new_); if (getenv("WHERE") && r % 40 == 39) { int z, na = 0, nb = 0; for (z = 0; z < new_.n; z++) { u32 v = 0x30000000 + (new_.d[z].ia & 0x7fffffff); na += v - poolA < 0x402000; nb += v - poolB < 0x402000; } printf("WHERE picture %d list %u: %d draws, short lists in pool A %d, in pool B %d; marks %08x %08x %08x %08x / %08x\n", r, L[i], new_.n, na, nb, m32(poolA), m32(poolA + 4), m32(poolA + 8), m32(poolA + 12), m32(poolB)); } compare(&ref[L[i] - 23][k], &new_, L[i], r); } vw = 0; undo(); if (k) turn(1.f); }
        if (getenv("DEPTH")) depth(0);
        again(r); next(); { u32 a = m32(HEAD_EA + 16), d = h4 ? ((a >> 16) - (h4 >> 16)) * (((START - OFF_LIST) + (START - 0x80)) / 16) + (a & 0xffff) - (h4 & 0xffff) : 0; if (d < 1000000 && d > maxunits && m32(HEAD_EA + 8) == 3) maxunits = d; }
        if (verb > 1 || (verb && (r % 20 == 0 || r == rounds - 1)) || bad != b0) { u32 h = HEAD_EA; printf("picture %3d: switch %d state %u, triangles %llu -> %llu, lists %u (+%u), ring %x (+%u units), written %llu; jobs/hits far %u/%u near %u/%u lamps %u/%u%s\n", r, on, m32(h + 8), tri0, tri1, m32(h + 32), m32(h + 32) - h8, m32(h + 16), ((m32(h + 16) - h4) & 0xffff), ownput - o0, m32(h + 48), m32(h + 52), m32(h + 64), m32(h + 68), m32(h + 80), m32(h + 84), bad != b0 ? "   <--- BAD" : ""); if (getenv("HDR")) printf("   header 25.. %u %u %u %u, 7 %u 11 %u 3 %u\n", m32(h + 100), m32(h + 104), m32(h + 108), m32(h + 112), m32(h + 28), m32(h + 44), m32(h + 12)); }
        if (give) { int k, j; for (gs = 0, k = 0; k < 2; k++) for (j = 0; j < START / 8; j++) gs = gs * 31 + ((u64 *)ea(k ? poolB : poolA))[j]; if (gs != gsum) { printf("WRITTEN INTO THE GAME'S MEMORY: picture %d\n", r); bad++; } }
        { static int ob; if (bad != ob) { if (badfirst < 0) badfirst = r; badlast = r; badn++; ob = bad; } }
        if (bad > (getenv("MAXBAD") ? atoi(getenv("MAXBAD")) : 200)) { printf("too many mistakes, stop\n"); break; } }
    printf("RESULT %s: %d mistakes; %llu short lists used, %llu draws gone, %llu different ones checked, %llu triangles left out (%llu turned away), smallest clearance far %.4f near %.4f lamps %.4f texels; stack down to", bad ? "WRONG" : "all right", bad, nshort, ngone, nchecked, nlost, naway, cmin[0], cmin[1], cmin[2]); for (i = 0; i < nl; i++) printf(" %x", lsmin[L[i] - 23]); if (keepm > 0) printf("; jobs %d, of them %d without loading, %d loaded, %d that changed the program; depth lists compared %d, different %d", njobs, nkept, nloaded, codebad, ndepth, ndbad); printf("; most waiting transfers %d; most units of the ring in one picture %u; wrong pictures %d (first %d last %d)\n", maxw, maxunits, badn, badfirst, badlast);
    return bad != 0 || codebad; }
