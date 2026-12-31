/* spu.h - my own interpreter of SPE machine code. It decodes what really lies in the local store at the moment of the fetch (code that has been loaded too late or was written over is seen),
 * with a queue of transfers that are done at once, as late as allowed or at random moments, and a map of all quadwords with a transfer nobody has waited for yet. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <unistd.h>
#include <smmintrin.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64; typedef int32_t s32;
typedef union { u32 w[4]; s32 s[4]; u16 h[8]; u8 b[16]; __m128i v; } Q;                /* words in the order of the PC inside, word 0 = preferred slot; byte i of the SPE = b[i ^ 3], half i = h[i ^ 1] */
#include "ops.h"
#define LIKELY(x) __builtin_expect(!!(x), 1)
#define UNLIKELY(x) __builtin_expect(!!(x), 0)
#define BE(x) __builtin_bswap32(x)
static Q R[128]; static u8 LS[0x40000 + 64] __attribute__((aligned(64)));
typedef struct { u8 ok, id, rt, ra, rb, rc, pipe, lat; short s0, s1, s2, d; s32 i; } Dec; static Dec dec[0x10000];
static u64 cyc, ninst, rdy[130], lastcyc, hintt, waitcyc; static u32 hintat, hintto, lastpc, stopat, syncep = 1; static int lastpipe;
static u8 getn[0x4000], putn[0x4000]; static u32 wep[0x4000];                         /* per quadword: open transfers into / out of it; sync number at the last change */
static u8 tg[0x4000];                                                                  /* 1 = read / 2 = written by the program below FILT, 4 / 8 = by the program from FILT on, 16 / 32 = transfer started below FILT / from FILT on */
static u32 FILT = 0x27000, FEND = 0x3b000; static u32 minsp = 0x40000, minsppc, mingame = 0x40000, mingamepc;
static u32 rs = 1; static inline u32 rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
/* ---- errors ---- */
enum { E_LD, E_ST, E_IF, E_DMA, E_EA, E_SYNC, E_END, E_FOREIGN, E_SEQ, E_CMD, E_SUB, E_PARTS, E_MAP, E_ALIGN, E_STOP, E_OPEN, E_STACK, E_MASK, E_UNDEF, E_SENT, E_OTHER, NE };
static const char *const EN[] = { "load from an open transfer", "store into an open transfer", "code from an open transfer", "two open transfers over each other in the local store", "two open transfers over each other in main memory", "changed code without sync", "open transfer at the end", "write outside of own blocks", "command before its list", "other command", "list is no part of the old one", "ranges of a draw", "address not mapped", "bad transfer", "stopped", "list opened too early", "stack", "tag wait without a mask of its own", "depends on unknown data", "unknown data sent", "other" };
static u32 errs[NE][3]; static int errpr = 6; static u32 errpc[NE][64], errpcn[NE][64];
static int isfilt(u32 pc);
static void err(int k, u32 pc, u32 a, u32 b, const char *t) {
    int c = isfilt(pc), i; errs[k][c]++; for (i = 0; i < 64 && errpcn[k][i] && errpc[k][i] != pc; i++) ; if (i < 64) { if (!errpcn[k][i] && errpr > 0) { printf("    ! %s at %05x (%s) %08x %08x %s\n", EN[k], pc, c == 0 ? "game" : c == 1 ? "filter" : "hook", a, b, t ? t : ""); errpr--; } errpc[k][i] = pc; errpcn[k][i]++; } }
/* ---- registers of the program below: hooks of the main program ---- */
static u8 *mem(u32 ea, u32 n); static void onput(u32 ea, u32 n, u32 pc); static void onget(u32 ea, u32 n, u32 pc, u32 tag); static int onatomic(int put, u32 ea, u32 pc);
/* ---- transfers ---- */
struct tr { u32 cmd, tag, l, ea, n, pc, nel, lst; u64 t; u32 no; }; static struct tr P[17]; static int np;          /* waiting, in the order of their start */
static struct tr O_[4096]; static int no_; static u32 trno;                            /* started and not waited for */
static u8 *vlsp; static u32 vfirst(u32 l, u32 n); static void vfill(u32 l, u32 n, int v); static int von(void);
static int late; static u64 busfree, dn, db; static double LAT = 0, BW = 1e9; static u32 atomlat; static int poison;
static u8 gll[128]; static u32 gllat = ~0u; static u32 mfc[8]; static u32 atomstat, maskpc; static struct { u32 line; int ok; } resv; static u32 failp;
static void lsw(u32 l, u32 n) { u32 i; for (i = l >> 4; i <= (l + n - 1) >> 4; i++) wep[i] = syncep; for (i = l >> 2; i <= (l + n - 1) >> 2; i++) dec[i].ok = 0; }
static void elem(u32 cmd, u32 l, u32 ea, u32 n, u32 pc) { if (!n) return; u8 *m = mem(ea, n); if (!m) { err(E_MAP, pc, ea, n, ""); return; } dn++; db += n; if (cmd & 0x40) { memcpy(LS + l, m, n); lsw(l, n); } else { onput(ea, n, pc); memcpy(m, LS + l, n); } }
static void doit(struct tr *t) {
    if (t->cmd & 4) { u32 a = t->lst, to = t->l; for (; a < t->lst + t->nel; a += 8) { u32 s = BE(*(u32 *)(LS + a)) & 0x7fff, x = BE(*(u32 *)(LS + a + 4)); to = (to & ~15u) | (x & 15); elem(t->cmd, to, x, s, t->pc); to = (to + s + 15) & ~15u; } }
    else elem(t->cmd, t->l, t->ea, t->n, t->pc); }
static int needs(int j, int i) { return P[j].tag == P[i].tag && ((P[i].cmd & 3) || (P[j].cmd & 1)); }        /* i must wait for the earlier j: fence or barrier of i, barrier of j */
static void finish(int i) { int j; for (;;) { for (j = 0; j < i; j++) if (needs(j, i)) break; if (j == i) break; finish(j); i--; } { struct tr t = P[i]; np--; for (j = i; j < np; j++) P[j] = P[j + 1]; doit(&t); } }
static void some(void) { while (np && rnd() % 4 == 0) finish(rnd() % np); }
static void finmask(u32 m) { int i, L[17], k; for (;;) { for (i = k = 0; i < np; i++) if (m >> P[i].tag & 1) L[k++] = i; if (!k) return; finish(L[late == 1 ? k - 1 : rnd() % k]); } }
static void mark(struct tr *t, int d) { if (von() && t->cmd & 0x40 && t->n) vfill(t->l, t->n, d > 0 ? 255 : 0); u32 i; u8 *z = t->cmd & 0x40 ? getn : putn; if (t->n) for (i = t->l >> 4; i <= (t->l + t->n - 1) >> 4; i++) z[i] += d; if (t->cmd & 4) for (i = t->lst >> 4; i <= (t->lst + t->nel - 1) >> 4; i++) putn[i] += d; }
static void close_(u32 m) { int i, j; for (i = j = 0; i < no_; i++) if (m >> O_[i].tag & 1) mark(&O_[i], -1); else O_[j++] = O_[i]; no_ = j; }
static void command(u32 pc, u32 cmdw) {
    struct tr t = { 0 }; u32 cmd = cmdw & 0xff; int i; t.cmd = cmd; t.l = mfc[0] & 0x3ffff; t.ea = mfc[2]; t.n = mfc[3]; t.tag = mfc[4] & 31; t.pc = pc; t.no = trno++; int cl = isfilt(pc) == 1;
    if (mfc[1]) err(E_ALIGN, pc, mfc[1], 0, "upper half of the address");
    if (cmd == 0xd0 || cmd == 0xb4 || cmd == 0xb0) {
        u32 l = t.l & ~127u, ea = t.ea & ~127u; u8 *m = mem(ea, 128); if (!m) { err(E_MAP, pc, ea, 128, "atomic"); return; } cyc += atomlat; waitcyc += atomlat;
        for (i = 0; i < 8; i++) { if (getn[(l >> 4) + i] || (cmd == 0xd0 && putn[(l >> 4) + i])) err(E_DMA, pc, l, ea, "atomic"); tg[(l >> 4) + i] |= cl ? 32 : 16; }
        if (cmd == 0xd0) { onatomic(0, ea, pc); memcpy(LS + l, m, 128); if (late) { memcpy(gll, m, 128); for (i = 0; i < 32; i++) *(u32 *)(LS + l + 4 * i) = rnd(); gllat = l; } lsw(l, 128); if (von()) vfill(l, 128, 0); resv.line = ea; resv.ok = 1; atomstat = 4; }
        else if (cmd == 0xb4) { if (!resv.ok || resv.line != ea) { atomstat = 1; return; } resv.ok = 0; if (failp && rnd() % 100 < failp) { onatomic(2, ea, pc); atomstat = 1; return; } onatomic(1, ea, pc); atomstat = 0; }
        else { onatomic(1, ea, pc); atomstat = 2; } return; }
    if (cmd == 0xc0 || cmd == 0xc8 || cmd == 0xcc) { finmask(~0u); return; }
    if ((cmd & 0xd8) != 0x40 && (cmd & 0xf8) != 0x20) { err(E_ALIGN, pc, cmdw, 0, "unknown command"); stopat = pc; return; }
    if (cmd & 4) { t.lst = t.ea & 0x3ffff; t.nel = t.n; t.n = 0; { u32 a, to = t.l; for (a = t.lst; a < t.lst + t.nel; a += 8) { u32 s = BE(*(u32 *)(LS + a)), x = BE(*(u32 *)(LS + a + 4)); if (s >> 31) err(E_ALIGN, pc, s, x, "stall and notify"); s &= 0x7fff; to = (to & ~15u) | (x & 15); to = (to + s + 15) & ~15u; } t.n = to - t.l; if (to > 0x40000) err(E_ALIGN, pc, t.l, t.n, "behind the local store"); } }
    else { if (t.n > 0x4000 || t.l + t.n > 0x40000 || (t.n > 15 ? ((t.l | t.ea | t.n) & 15) : t.n && ((t.l ^ t.ea) & 15 || (t.n & (t.n - 1)) || (t.ea & (t.n - 1))))) { err(E_ALIGN, pc, t.ea, t.n, "size or alignment"); return; } if (!t.n) return; if (!mem(t.ea, t.n)) { err(E_MAP, pc, t.ea, t.n, "transfer"); return; } }
    /* against all others that are open */
    { u32 q, a = t.l >> 4, e = t.n ? (t.l + t.n - 1) >> 4 : a; int hit = 0; for (q = a; q <= e && t.n; q++) { if (getn[q] || ((cmd & 0x40) && putn[q])) hit = 1; tg[q] |= cl ? 32 : 16; }
      if (hit) for (i = 0; i < no_; i++) { struct tr *o = &O_[i]; if (o->l < t.l + t.n && t.l < o->l + o->n && ((o->cmd | cmd) & 0x40) && !(o->tag == t.tag && ((cmd & 3) || (o->cmd & 1)))) { char s[80]; snprintf(s, 80, "started at %05x, ls %05x + %x, here ls %05x + %x", o->pc, o->l, o->n, t.l, t.n); err(E_DMA, pc, o->ea, t.ea, s); break; } }
      if (!(cmd & 4)) for (i = 0; i < no_; i++) { struct tr *o = &O_[i]; if (!(o->cmd & 4) && o->ea < t.ea + t.n && t.ea < o->ea + o->n && (!(o->cmd & 0x40) || !(cmd & 0x40)) && !(o->tag == t.tag && ((cmd & 3) || (o->cmd & 1)))) { char s[80]; snprintf(s, 80, "started at %05x", o->pc); err(E_EA, pc, o->ea, t.ea, s); break; } } }
    if (no_ == 4096) { printf("too many open transfers\n"); exit(2); }
    if (von() && !(cmd & 0x40) && t.n && !(cmd & 4)) { u32 x = vfirst(t.l, t.n); if (x != ~0u) err(E_SENT, pc, x, t.ea + (x - t.l), "first unknown byte, its target"); }
    if (cmd & 0x40 && poison && late) { u32 k; for (k = 0; k < t.n; k++) LS[t.l + k] = rnd() >> 11; if (t.n) lsw(t.l, t.n); }
    { u64 b = cyc > busfree ? cyc : busfree; busfree = b + (u64)(t.n / BW); t.t = busfree + (u64)LAT; }
    mark(&t, 1); O_[no_++] = t;
    if (cmd & 0x40 && !(cmd & 4)) onget(t.ea, t.n, pc, t.tag); if (np == 16) { if (late == 1) finish(15); else finish(rnd() % 16); }          /* the queue is full: the SPE stands still until one is through */
    P[np++] = t; if (!late) finish(np - 1); else if (late == 2) some();
}
static u32 tagstat(u32 pc) {
    u32 m = mfc[6], open = 0, r; int i; u64 t = 0; if ((isfilt(maskpc) == 1) != (isfilt(pc) == 1)) err(E_MASK, pc, m, maskpc, "the mask was written by the other program");
    if (mfc[7] == 2) { finmask(m); r = m; }
    else { if (late == 2) some(); for (i = 0; i < np; i++) open |= 1u << P[i].tag; if (mfc[7] == 1 && !(m & ~open) && m) { finish(rnd() % np); for (open = i = 0; i < np; i++) open |= 1u << P[i].tag; while (!(m & ~open)) { finish(rnd() % np); for (open = i = 0; i < np; i++) open |= 1u << P[i].tag; } } r = m & ~open; }
    for (i = 0; i < no_; i++) if (r >> O_[i].tag & 1 && O_[i].t > t) t = O_[i].t; if (t > cyc) { waitcyc += t - cyc; cyc = t; }
    close_(r); return r; }
static u32 evout[4]; static u64 decoff;
static void wrch(u32 pc, int c, Q v) {
    switch (c) { case 16: case 17: case 18: case 19: case 20: mfc[c - 16] = v.w[0]; break; case 21: command(pc, v.w[0]); break;
    case 22: mfc[6] = v.w[0]; maskpc = pc; break; case 23: mfc[7] = v.w[0]; break;
    case 28: evout[0] = v.w[0]; break; case 30: evout[1] = v.w[0]; evout[2]++; { int i; for (i = 0; i < np; i++) if (!(P[i].cmd & 0x40)) { err(E_END, pc, np, no_, "transfers not through when the processor is told"); break; } } break;
    case 7: decoff = 1; break; case 1: case 2: break;
    default: err(E_OTHER, pc, c, v.w[0], "channel write"); } }
static Q rdch(u32 pc, int c) { Q q = {{ 0 }};
    switch (c) { case 24: q.w[0] = tagstat(pc); break; case 27: q.w[0] = atomstat; if (gllat != ~0u) { memcpy(LS + gllat, gll, 128); gllat = ~0u; } break; case 8: q.w[0] = ~(u32)(cyc / 40); break; case 29: q.w[0] = 0; break; case 11: case 0: break; default: err(E_OTHER, pc, c, 0, "channel read"); } return q; }
/* ---- instructions ---- */
static __m128i BSW, X3, ROTL_[16], SHL_[32], SHR_[32];
static void init(void) { int n, p; Q a; for (p = 0; p < 16; p++) a.b[p] = p ^ 3; BSW = a.v; X3 = _mm_set1_epi8(3); for (n = 0; n < 32; n++) { for (p = 0; p < 16; p++) { int i = p ^ 3; a.b[p] = i + n < 16 ? (i + n) ^ 3 : 0x80; } SHL_[n] = a.v; for (p = 0; p < 16; p++) { int i = p ^ 3; a.b[p] = i >= n ? (i - n) ^ 3 : 0x80; } SHR_[n] = a.v; if (n < 16) { for (p = 0; p < 16; p++) a.b[p] = (((p ^ 3) + n) & 15) ^ 3; ROTL_[n] = a.v; } } }
static void decode(u32 pc) {
    Dec *d = &dec[pc >> 2]; u32 w = BE(*(u32 *)(LS + pc)); int id = OPT[w >> 21], f = FORM[id]; d->id = id; d->pipe = PIPE[id]; d->lat = ILAT[id]; d->rt = w & 127; d->ra = w >> 7 & 127; d->rb = w >> 14 & 127; d->rc = w & 127; d->i = 0; d->ok = 1; d->s0 = d->s1 = d->s2 = d->d = -1;
    switch (f) { case F_RR: d->s0 = d->ra; d->s1 = d->rb; d->d = d->rt; break; case F_RI7: d->i = (s32)(w << 11) >> 25; d->s0 = d->ra; d->d = d->rt; break; case F_RI8: d->i = w >> 14 & 255; d->s0 = d->ra; d->d = d->rt; break; case F_RI10: d->i = (s32)(w << 8) >> 22; d->s0 = d->ra; d->d = d->rt; break;
    case F_RI16: d->i = (s32)(w << 9) >> 16; d->d = d->rt; break; case F_RI18: d->i = w >> 7 & 0x3ffff; d->d = d->rt; break; case F_RRR: d->rt = w >> 21 & 127; d->s0 = d->ra; d->s1 = d->rb; d->s2 = d->rc; d->d = d->rt; break; }
    switch (id) { case I_stqd: case I_stqx: case I_stqa: case I_stqr: case I_brz: case I_brnz: case I_brhz: case I_brhnz: case I_biz: case I_binz: case I_bihz: case I_bihnz: case I_wrch: d->s2 = d->rt; d->d = -1; if (id == I_wrch) d->s0 = d->s1 = -1; break;
    case I_addx: case I_sfx: case I_cgx: case I_bgx: case I_iohl: case I_mpyhha: case I_mpyhhau: d->s2 = d->rt; break; case I_rdch: case I_rchcnt: d->s0 = d->s1 = -1; break;
    case I_nop: case I_lnop: case I_sync: case I_dsync: case I_br: case I_bra: case I_stop: case I_stopd: d->s0 = d->s1 = d->d = -1; break; case I_bi: d->s1 = d->d = -1; break; case I_bisl: d->s1 = -1; break; case I_heqi: case I_heq: d->d = -1; break;
    case I_hbrr: case I_hbra: { u32 o = (w >> 23 & 3) << 7 | (w & 127); d->rb = 0; d->s0 = (short)((s32)(o << 23) >> 23); d->i = (s32)(w << 9) >> 16; d->s1 = d->s2 = d->d = -1; break; }
    case I_hbr: { u32 o = (w >> 14 & 3) << 7 | (w & 127); d->rb = w >> 20 & 1; d->s1 = (short)((s32)(o << 23) >> 23); d->d = -1; d->s2 = -1; break; } }
    if (d->s0 >= 0 && 0) d->s0 = 0; }
static inline double gd(u32 x) { u32 e = x >> 23 & 255; float f; if (!e) return x >> 31 ? -0. : 0.; if (UNLIKELY(e == 255)) { double v = ldexp(1. + (x & 0x7fffff) / 8388608., 128); return x >> 31 ? -v : v; } memcpy(&f, &x, 4); return f; }
/* exact value v + e (e smaller than the last bit of v) -> cut towards zero, no numbers below the smallest normal one, largest exponent is a normal number */
static inline u32 cut(double v, double e) { u32 x; float f; double a = fabs(v); if (UNLIKELY(a >= 0x1p128)) { if (a >= 0x1p129) return (v < 0 ? 0x80000000u : 0) | 0x7fffffff; x = (u32)((a / 0x1p128 - 1) * 8388608.) | 0x7f800000; return x | (v < 0 ? 0x80000000u : 0); }
    f = (float)v; memcpy(&x, &f, 4); if (fabs((double)f) > a) x--; else if ((double)f == v && e != 0 && (e < 0) != (v < 0) && v != 0) x--; if (!(x & 0x7f800000)) x = 0; return x; }
static inline u32 sadd(double a, double b) { double s = a + b, z = s - a, e = (a - (s - z)) + (b - z); return cut(s, e); }
static inline u32 est(double v, u32 k) { u32 x = cut(v, 0); return (x & ~2047u) + (k * 2654435761u >> 21) - 1024; }
#define FW for (i = 0; i < 4; i++)
#define FH for (i = 0; i < 8; i++)
#define FB for (i = 0; i < 16; i++)
#define A R[d->ra]
#define B R[d->rb]
#define C R[d->rc]
#define T R[d->rt]
#define V(x) T.v = (x); break
#define W1(e) FW q.w[i] = (e); T = q; break
#define H1(e) FH q.h[i] = (e); T = q; break
#define B1(e) FB q.b[i] = (e); T = q; break
#define IMM _mm_set1_epi32(d->i)
#define IMH _mm_set1_epi16(d->i)
#define IMB _mm_set1_epi8(d->i)
#define SGN _mm_set1_epi32(0x80000000u)
#define SGH _mm_set1_epi16((short)0x8000)
#define SGB _mm_set1_epi8((char)0x80)
static inline void load(Dec *d, u32 a, u32 pc) { a &= 0x3fff0; if (UNLIKELY(getn[a >> 4]) && !von() && !(pc >= FILT && pc < FEND)) err(E_LD, pc, a, 0, ""); tg[a >> 4] |= pc >= FILT && pc < FEND ? 4 : 1; T.v = _mm_shuffle_epi8(_mm_load_si128((__m128i *)(LS + a)), BSW); }
static u32 wsv, wspc[64], wsn[64];
static inline void store(Dec *d, u32 a, u32 pc) { if (UNLIKELY(wsv)) { int i, j; for (i = 0; i < 4; i++) if (T.w[i] == wsv && BE(*(u32 *)(LS + (a & 0x3fff0) + 4 * i)) != wsv) { for (j = 0; j < 64 && wsn[j] && wspc[j] != pc; j++) ; if (j < 64) { wspc[j] = pc; wsn[j]++; } } } u32 k = a >> 4 & 0x3fff; a &= 0x3fff0; if (UNLIKELY(getn[k] | putn[k])) err(E_ST, pc, a, getn[k], ""); tg[k] |= pc >= FILT && pc < FEND ? 8 : 2; wep[k] = syncep; dec[a >> 2].ok = dec[(a >> 2) + 1].ok = dec[(a >> 2) + 2].ok = dec[(a >> 2) + 3].ok = 0;
    _mm_store_si128((__m128i *)(LS + a), _mm_shuffle_epi8(T.v, BSW)); if (a >= FEND) { if (a < minsp) { minsp = a; minsppc = pc; } if (!(pc >= FILT && pc < FEND) && a < mingame) { mingame = a; mingamepc = pc; } } }
#include "shadow.h"
static u64 *prof; static int trcalls;
static void oncall(u32 pc, u32 to);
#define BR(t) { nx = (t) & 0x3fffc; if (hintat == pc && hintto == nx) { if (cyc < hintt + 11) cyc = hintt + 11; } else cyc += 18; lastpipe = 1; break; }
static u32 trpc = ~0u; static void ontrace(u32 pc);
static int run(u32 pc, u64 maxinst) {                                                                         /* 0 = back at 3fffc */
    u64 end = ninst + maxinst;
    for (;;) {
        Dec *d = &dec[pc >> 2]; u32 nx = pc + 4; Q q; int i; u32 x; if (UNLIKELY(pc == trpc)) ontrace(pc);
        if (UNLIKELY(getn[pc >> 4])) err(E_IF, pc, pc, 0, ""); if (UNLIKELY(wep[pc >> 4] == syncep)) { err(E_SYNC, pc, pc, 0, ""); wep[pc >> 4] = 0; }
        if (UNLIKELY(!d->ok)) decode(pc);
        { u64 t = cyc; if (d->id != I_hbrr && d->id != I_hbra) { if (d->s0 >= 0 && rdy[d->s0] > t) t = rdy[d->s0]; if (d->s1 >= 0 && d->id != I_hbr && rdy[d->s1] > t) t = rdy[d->s1]; if (d->s2 >= 0 && rdy[d->s2] > t) t = rdy[d->s2]; }
          if (!(lastpipe == 0 && d->pipe == 1 && (pc & 7) == 4 && t <= lastcyc)) { if (t <= lastcyc) t = lastcyc + 1; } else t = lastcyc; if (prof) prof[pc >> 2] += t - cyc; cyc = t; lastcyc = t; lastpipe = d->pipe; if (d->d >= 0) rdy[d->d] = t + d->lat; }
        ninst++; lastpc = pc; if (UNLIKELY(ninst > end)) { stopat = pc; return 2; } Q vn; int vs = 0; if (vb) vs = shadow(d, pc, &vn);
        switch (d->id) {
        case I_nop: case I_lnop: case I_dsync: break; case I_sync: syncep++; break;
        case I_hbrr: hintat = (pc + 4 * d->s0) & 0x3fffc; hintto = (pc + 4 * d->i) & 0x3fffc; hintt = cyc; break; case I_hbra: hintat = (pc + 4 * d->s0) & 0x3fffc; hintto = (4 * d->i) & 0x3fffc; hintt = cyc; break;
        case I_hbr: if (!d->rb) { hintat = (pc + 4 * d->s1) & 0x3fffc; hintto = A.w[0] & 0x3fffc; hintt = cyc; } break;
        case I_lqd: load(d, A.w[0] + 16 * d->i, pc); break; case I_lqx: load(d, A.w[0] + B.w[0], pc); break; case I_lqa: load(d, 4 * d->i, pc); break; case I_lqr: load(d, pc + 4 * d->i, pc); break;
        case I_stqd: store(d, A.w[0] + 16 * d->i, pc); break; case I_stqx: store(d, A.w[0] + B.w[0], pc); break; case I_stqa: store(d, 4 * d->i, pc); break; case I_stqr: store(d, pc + 4 * d->i, pc); break;
        case I_cbd: case I_cbx: case I_chd: case I_chx: case I_cwd: case I_cwx: case I_cdd: case I_cdx: { static const u8 sz[] = { 1, 2, 4, 8 }, fr[] = { 3, 2, 0, 0 }; int k = d->id == I_cbd || d->id == I_cbx ? 0 : d->id == I_chd || d->id == I_chx ? 1 : d->id == I_cwd || d->id == I_cwx ? 2 : 3; x = A.w[0] + (FORM[d->id] == F_RI7 ? (u32)d->i : B.w[0]); x = x & 15 & ~(sz[k] - 1); FB q.b[i ^ 3] = 16 + i; for (i = 0; i < sz[k]; i++) q.b[(x + i) ^ 3] = fr[k] + i; T = q; break; }
        case I_il: V(IMM); case I_ila: V(IMM); case I_ilh: V(IMH); case I_ilhu: V(_mm_set1_epi32((u32)d->i << 16)); case I_iohl: V(_mm_or_si128(T.v, _mm_set1_epi32(d->i & 0xffff)));
        case I_fsmbi: FB q.b[i ^ 3] = d->i >> (15 - i) & 1 ? 255 : 0; T = q; break;
        case I_a: V(_mm_add_epi32(A.v, B.v)); case I_ai: V(_mm_add_epi32(A.v, IMM)); case I_sf: V(_mm_sub_epi32(B.v, A.v)); case I_sfi: V(_mm_sub_epi32(IMM, A.v)); case I_ah: V(_mm_add_epi16(A.v, B.v)); case I_ahi: V(_mm_add_epi16(A.v, IMH)); case I_sfh: V(_mm_sub_epi16(B.v, A.v)); case I_sfhi: V(_mm_sub_epi16(IMH, A.v));
        case I_cg: W1((u32)(((u64)A.w[i] + B.w[i]) >> 32)); case I_bg: W1(B.w[i] >= A.w[i]); case I_addx: W1(A.w[i] + B.w[i] + (T.w[i] & 1)); case I_sfx: W1(B.w[i] - A.w[i] - 1 + (T.w[i] & 1)); case I_cgx: W1((u32)(((u64)A.w[i] + B.w[i] + (T.w[i] & 1)) >> 32)); case I_bgx: W1((u64)B.w[i] + (T.w[i] & 1) > A.w[i]);
        case I_mpy: V(_mm_madd_epi16(_mm_and_si128(A.v, _mm_set1_epi32(0xffff)), _mm_and_si128(B.v, _mm_set1_epi32(0xffff)))); case I_mpyi: W1((u32)((s32)(short)A.w[i] * d->i)); case I_mpyu: V(_mm_mullo_epi32(_mm_and_si128(A.v, _mm_set1_epi32(0xffff)), _mm_and_si128(B.v, _mm_set1_epi32(0xffff)))); case I_mpyui: W1((A.w[i] & 0xffff) * ((u32)d->i & 0xffff));
        case I_mpyh: V(_mm_slli_epi32(_mm_mullo_epi32(_mm_srli_epi32(A.v, 16), _mm_and_si128(B.v, _mm_set1_epi32(0xffff))), 16)); case I_mpya: W1((u32)((s32)(short)A.w[i] * (short)B.w[i]) + C.w[i]); case I_mpyhh: W1((u32)((s32)(short)(A.w[i] >> 16) * (short)(B.w[i] >> 16))); case I_mpyhhu: W1((A.w[i] >> 16) * (B.w[i] >> 16)); case I_mpyhha: W1((u32)((s32)(short)(A.w[i] >> 16) * (short)(B.w[i] >> 16)) + T.w[i]); case I_mpyhhau: W1((A.w[i] >> 16) * (B.w[i] >> 16) + T.w[i]); case I_mpys: W1((u32)((s32)(short)A.w[i] * (short)B.w[i] >> 16));
        case I_clz: W1(A.w[i] ? __builtin_clz(A.w[i]) : 32); case I_cntb: B1(__builtin_popcount(A.b[i])); case I_sumb: FW { u32 p = 0, r = 0; int j; for (j = 0; j < 4; j++) p += A.b[4 * i + j], r += B.b[4 * i + j]; q.w[i] = r << 16 | p; } T = q; break; case I_avgb: B1((A.b[i] + B.b[i] + 1) >> 1); case I_absdb: B1(abs(A.b[i] - B.b[i]));
        case I_xsbh: H1((u16)(short)(signed char)A.h[i]); case I_xshw: W1((u32)(s32)(short)A.w[i]); case I_xswd: q.w[1] = A.w[1]; q.w[3] = A.w[3]; q.w[0] = (s32)A.w[1] < 0 ? ~0u : 0; q.w[2] = (s32)A.w[3] < 0 ? ~0u : 0; T = q; break;
        case I_fsm: x = A.w[0]; W1(x >> (3 - i) & 1 ? ~0u : 0); case I_fsmh: x = A.w[0]; FH q.h[i ^ 1] = x >> (7 - i) & 1 ? 65535 : 0; T = q; break; case I_fsmb: x = A.w[0]; FB q.b[i ^ 3] = x >> (15 - i) & 1 ? 255 : 0; T = q; break;
        case I_gb: x = 0; FW x |= (A.w[i] & 1) << (3 - i); T.v = _mm_setzero_si128(); T.w[0] = x; break; case I_gbh: x = 0; FH x |= (u32)(A.h[i ^ 1] & 1) << (7 - i); T.v = _mm_setzero_si128(); T.w[0] = x; break; case I_gbb: x = 0; FB x |= (u32)(A.b[i ^ 3] & 1) << (15 - i); T.v = _mm_setzero_si128(); T.w[0] = x; break;
        case I_and: V(_mm_and_si128(A.v, B.v)); case I_or: V(_mm_or_si128(A.v, B.v)); case I_xor: V(_mm_xor_si128(A.v, B.v)); case I_andc: V(_mm_andnot_si128(B.v, A.v)); case I_orc: V(_mm_or_si128(A.v, _mm_xor_si128(B.v, _mm_set1_epi32(-1)))); case I_nand: V(_mm_xor_si128(_mm_and_si128(A.v, B.v), _mm_set1_epi32(-1))); case I_nor: V(_mm_xor_si128(_mm_or_si128(A.v, B.v), _mm_set1_epi32(-1))); case I_eqv: V(_mm_xor_si128(_mm_xor_si128(A.v, B.v), _mm_set1_epi32(-1)));
        case I_andi: V(_mm_and_si128(A.v, IMM)); case I_ori: V(_mm_or_si128(A.v, IMM)); case I_xori: V(_mm_xor_si128(A.v, IMM)); case I_andhi: V(_mm_and_si128(A.v, IMH)); case I_orhi: V(_mm_or_si128(A.v, IMH)); case I_xorhi: V(_mm_xor_si128(A.v, IMH)); case I_andbi: V(_mm_and_si128(A.v, IMB)); case I_orbi: V(_mm_or_si128(A.v, IMB)); case I_xorbi: V(_mm_xor_si128(A.v, IMB));
        case I_orx: x = A.w[0] | A.w[1] | A.w[2] | A.w[3]; T.v = _mm_setzero_si128(); T.w[0] = x; break; case I_selb: V(_mm_or_si128(_mm_and_si128(C.v, B.v), _mm_andnot_si128(C.v, A.v)));
        case I_shufb: { __m128i c = _mm_xor_si128(C.v, X3), k = _mm_and_si128(c, _mm_set1_epi8(15)), s = _mm_cmpeq_epi8(_mm_and_si128(C.v, _mm_set1_epi8(16)), _mm_set1_epi8(16)), r = _mm_blendv_epi8(_mm_shuffle_epi8(A.v, k), _mm_shuffle_epi8(B.v, k), s); if (UNLIKELY(_mm_movemask_epi8(C.v))) { Q cc, rr; cc.v = C.v; rr.v = r; FB { x = cc.b[i]; if (x & 128) rr.b[i] = (x & 0xc0) == 0x80 ? 0 : (x & 0xe0) == 0xc0 ? 255 : 128; } r = rr.v; } T.v = r; break; }
        case I_shl: W1((B.w[i] & 63) > 31 ? 0 : A.w[i] << (B.w[i] & 63)); case I_shli: W1((d->i & 63) > 31 ? 0 : A.w[i] << (d->i & 63)); case I_shlh: H1((B.h[i] & 31) > 15 ? 0 : A.h[i] << (B.h[i] & 31)); case I_shlhi: H1((d->i & 31) > 15 ? 0 : A.h[i] << (d->i & 31));
        case I_rot: W1(A.w[i] << (B.w[i] & 31) | A.w[i] >> (-B.w[i] & 31)); case I_roti: W1(A.w[i] << (d->i & 31) | A.w[i] >> (-d->i & 31)); case I_roth: H1(A.h[i] << (B.h[i] & 15) | A.h[i] >> (-B.h[i] & 15)); case I_rothi: H1(A.h[i] << (d->i & 15) | A.h[i] >> (-d->i & 15));
        case I_rotm: W1((-B.w[i] & 63) > 31 ? 0 : A.w[i] >> (-B.w[i] & 63)); case I_rotmi: W1((-d->i & 63) > 31 ? 0 : A.w[i] >> (-d->i & 63)); case I_rotma: W1((u32)(A.s[i] >> ((-B.w[i] & 63) > 31 ? 31 : (-B.w[i] & 63)))); case I_rotmai: W1((u32)(A.s[i] >> ((-d->i & 63) > 31 ? 31 : (-d->i & 63)))); case I_rothm: H1((-B.h[i] & 31) > 15 ? 0 : A.h[i] >> (-B.h[i] & 31)); case I_rothmi: H1((-d->i & 31) > 15 ? 0 : A.h[i] >> (-d->i & 31)); case I_rotmah: H1((short)A.h[i] >> ((-B.h[i] & 31) > 15 ? 15 : (-B.h[i] & 31))); case I_rotmahi: H1((short)A.h[i] >> ((-d->i & 31) > 15 ? 15 : (-d->i & 31)));
        case I_shlqby: V(_mm_shuffle_epi8(A.v, SHL_[B.w[0] & 31])); case I_shlqbyi: V(_mm_shuffle_epi8(A.v, SHL_[d->i & 31])); case I_rotqby: V(_mm_shuffle_epi8(A.v, ROTL_[B.w[0] & 15])); case I_rotqbyi: V(_mm_shuffle_epi8(A.v, ROTL_[d->i & 15])); case I_rotqmby: V(_mm_shuffle_epi8(A.v, SHR_[-B.w[0] & 31])); case I_rotqmbyi: V(_mm_shuffle_epi8(A.v, SHR_[-d->i & 31]));
        case I_shlqbybi: V(_mm_shuffle_epi8(A.v, SHL_[B.w[0] >> 3 & 31])); case I_rotqbybi: V(_mm_shuffle_epi8(A.v, ROTL_[B.w[0] >> 3 & 15])); case I_rotqmbybi: V(_mm_shuffle_epi8(A.v, SHR_[-(B.w[0] >> 3) & 31]));
        case I_shlqbi: case I_shlqbii: x = (d->id == I_shlqbi ? B.w[0] : (u32)d->i) & 7; W1(x ? A.w[i] << x | (i < 3 ? A.w[i + 1] >> (32 - x) : 0) : A.w[i]); case I_rotqbi: case I_rotqbii: x = (d->id == I_rotqbi ? B.w[0] : (u32)d->i) & 7; W1(x ? A.w[i] << x | A.w[(i + 1) & 3] >> (32 - x) : A.w[i]); case I_rotqmbi: case I_rotqmbii: x = -(d->id == I_rotqmbi ? B.w[0] : (u32)d->i) & 7; W1(x ? A.w[i] >> x | (i ? A.w[i - 1] << (32 - x) : 0) : A.w[i]);
        case I_ceq: V(_mm_cmpeq_epi32(A.v, B.v)); case I_ceqi: V(_mm_cmpeq_epi32(A.v, IMM)); case I_ceqh: V(_mm_cmpeq_epi16(A.v, B.v)); case I_ceqhi: V(_mm_cmpeq_epi16(A.v, IMH)); case I_ceqb: V(_mm_cmpeq_epi8(A.v, B.v)); case I_ceqbi: V(_mm_cmpeq_epi8(A.v, IMB));
        case I_cgt: V(_mm_cmpgt_epi32(A.v, B.v)); case I_cgti: V(_mm_cmpgt_epi32(A.v, IMM)); case I_cgth: V(_mm_cmpgt_epi16(A.v, B.v)); case I_cgthi: V(_mm_cmpgt_epi16(A.v, IMH)); case I_cgtb: V(_mm_cmpgt_epi8(A.v, B.v)); case I_cgtbi: V(_mm_cmpgt_epi8(A.v, IMB));
#define X_(a, s) _mm_xor_si128(a, s)
        case I_clgt: V(_mm_cmpgt_epi32(X_(A.v, SGN), X_(B.v, SGN))); case I_clgti: V(_mm_cmpgt_epi32(X_(A.v, SGN), X_(IMM, SGN))); case I_clgth: V(_mm_cmpgt_epi16(X_(A.v, SGH), X_(B.v, SGH))); case I_clgthi: V(_mm_cmpgt_epi16(X_(A.v, SGH), X_(IMH, SGH))); case I_clgtb: V(_mm_cmpgt_epi8(X_(A.v, SGB), X_(B.v, SGB))); case I_clgtbi: V(_mm_cmpgt_epi8(X_(A.v, SGB), X_(IMB, SGB)));
        case I_fa: W1(sadd(gd(A.w[i]), gd(B.w[i]))); case I_fs: W1(sadd(gd(A.w[i]), -gd(B.w[i]))); case I_fm: W1(cut(gd(A.w[i]) * gd(B.w[i]), 0)); case I_fma: W1(sadd(gd(A.w[i]) * gd(B.w[i]), gd(C.w[i]))); case I_fnms: W1(sadd(gd(C.w[i]), -(gd(A.w[i]) * gd(B.w[i])))); case I_fms: W1(sadd(gd(A.w[i]) * gd(B.w[i]), -gd(C.w[i])));
        case I_frest: W1(gd(A.w[i]) != 0 ? est(1 / gd(A.w[i]), A.w[i]) : 0x7fffffff); case I_frsqest: W1(gd(A.w[i]) != 0 ? est(1 / sqrt(fabs(gd(A.w[i]))), A.w[i]) : 0x7fffffff); case I_fi: V(B.v);
        case I_fcgt: W1(gd(A.w[i]) > gd(B.w[i]) ? ~0u : 0); case I_fceq: W1(gd(A.w[i]) == gd(B.w[i]) ? ~0u : 0); case I_fcmgt: W1(fabs(gd(A.w[i])) > fabs(gd(B.w[i])) ? ~0u : 0); case I_fcmeq: W1(fabs(gd(A.w[i])) == fabs(gd(B.w[i])) ? ~0u : 0);
        case I_csflt: { double s = ldexp(1, d->i - 155); W1(cut(A.s[i] * s, 0)); } case I_cuflt: { double s = ldexp(1, d->i - 155); W1(cut(A.w[i] * s, 0)); } case I_cflts: { double s = ldexp(1, 173 - d->i); FW { double z = gd(A.w[i]) * s; q.w[i] = z >= 2147483648. ? 0x7fffffff : z < -2147483648. ? 0x80000000u : (u32)(s32)z; } T = q; break; } case I_cfltu: { double s = ldexp(1, 173 - d->i); FW { double z = gd(A.w[i]) * s; q.w[i] = z >= 4294967296. ? ~0u : z < 0 ? 0 : (u32)z; } T = q; break; }
        case I_br: BR(pc + 4 * d->i); case I_bra: BR(4 * d->i);
        case I_brsl: case I_brasl: q.v = _mm_setzero_si128(); q.w[0] = pc + 4; T = q; x = (d->id == I_brsl ? pc : 0) + 4 * d->i; if (UNLIKELY(trcalls)) oncall(pc, x & 0x3fffc); BR(x);
        case I_bisl: x = A.w[0]; q.v = _mm_setzero_si128(); q.w[0] = pc + 4; T = q; if (UNLIKELY(trcalls)) oncall(pc, x & 0x3fffc); BR(x);
        case I_brz: if (!T.w[0]) BR(pc + 4 * d->i); break; case I_brnz: if (T.w[0]) BR(pc + 4 * d->i); break; case I_brhz: if (!(T.w[0] & 0xffff)) BR(pc + 4 * d->i); break; case I_brhnz: if (T.w[0] & 0xffff) BR(pc + 4 * d->i); break;
        case I_bi: BR(A.w[0]); case I_biz: if (!T.w[0]) BR(A.w[0]); break; case I_binz: if (T.w[0]) BR(A.w[0]); break; case I_bihz: if (!(T.w[0] & 0xffff)) BR(A.w[0]); break; case I_bihnz: if (T.w[0] & 0xffff) BR(A.w[0]); break;
        case I_wrch: wrch(pc, d->ra, T); break; case I_rdch: { Q z = rdch(pc, d->ra); T = z; break; } case I_rchcnt: q.v = _mm_setzero_si128(); q.w[0] = d->ra != 29; T = q; break;
        case I_heqi: if (A.w[0] == (u32)d->i) { stopat = pc; return 1; } break; case I_heq: if (A.w[0] == B.w[0]) { stopat = pc; return 1; } break; case I_hgt: if (A.s[0] > B.s[0]) { stopat = pc; return 1; } break; case I_hgti: if (A.s[0] > d->i) { stopat = pc; return 1; } break; case I_hlgt: if (A.w[0] > B.w[0]) { stopat = pc; return 1; } break; case I_hlgti: if (A.w[0] > (u32)d->i) { stopat = pc; return 1; } break;
        default: printf("    instruction %s (%08x) at %05x is not built\n", NAME[d->id], BE(*(u32 *)(LS + pc)), pc); /* fall through */
        case I_stop: case I_stopd: stopat = pc; return 1; }
        if (vs) VR[d->rt] = vn;
        if (UNLIKELY(nx == 0x3fffc)) { stopat = nx; return 0; }
        pc = nx & 0x3fffc;
    } }
#undef A
#undef B
#undef C
#undef T
#undef V
