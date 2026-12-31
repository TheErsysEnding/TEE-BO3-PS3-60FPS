/* ppcrun.c - runs functions of the PS3's main processor (Cell PPE, 64 bit PowerPC with VMX) on the PC.
 *
 * This is the part in C: an interpreter with its own 32 bit address space, a small command loop on stdin/stdout and,
 * switchable, counters and a cost model.  The driver for people is ppcrun.py, how to use it stands in README.md.
 *
 * Structure of the file
 *   1 types, memory, registers         2 exact floating point helpers       3 decoder
 *   4 rare instructions as functions   5 counters and call stack            6 cost model
 *   7 command loop                     8 the interpreter loop itself (at the end; this file includes itself three times for it:
 *                                        plain, with counters, with the cost model)
 *
 * Build: gcc -O2 -march=x86-64-v3 -ffp-contract=off -fno-strict-aliasing -o ppcrun ppcrun.c -lm -ldl      (ppcrun.py does it)
 * With -DPLUGIN only the types and the small helpers are there: include it into your own handlers (see README.md).
 */
#ifndef CORE
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <errno.h>
#include <math.h>
#include <setjmp.h>
#include <signal.h>
#include <fcntl.h>
#include <unistd.h>
#include <dlfcn.h>
#include <sys/mman.h>
#include <immintrin.h>

/* ------------------------------------------------------------------------------------------------ 1 types, memory, registers */
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64; typedef unsigned __int128 u128;
typedef int8_t i8; typedef int16_t i16; typedef int32_t i32; typedef int64_t i64;
#define unlikely(x) __builtin_expect(!!(x), 0)
#define likely(x) __builtin_expect(!!(x), 1)
#define NOINL __attribute__((noinline))

/* A vector register is kept with its 16 bytes reversed: numbers inside the elements are then normal PC numbers,
   only the order of the elements is turned around.  EB/EH/EW give element i as the PowerPC counts it. */
typedef union { __m128i m; __m128 f; u64 d[2]; u32 w[4]; i32 sw[4]; u16 h[8]; i16 sh[8]; u8 b[16]; i8 sb[16]; float s[4]; u128 q; } vr;
#define EB(v, i) (v).b[15 - (i)]
#define EH(v, i) (v).h[7 - (i)]
#define EW(v, i) (v).w[3 - (i)]

typedef struct { i32 h; u8 a, b, c, d; i64 imm; } insn;                 /* one decoded instruction; h = 0 means not decoded yet */

enum { ST_RET = 0, ST_ADDR, ST_HOOK, ST_SYSCALL, ST_FAULT, ST_ILLEGAL, ST_TRAP, ST_LIMIT, ST_JUMP, ST_HANDLER };      /* why the run ended */
enum { HK_STOP = 1, HK_RET, HK_ASK, HK_C, HK_JUMP, HK_TRACE };           /* what happens at a hooked address */

typedef struct cpu cpu;
typedef int (*handler)(cpu *C);                                          /* own handler in C: 0 = return to the caller, 1 = go on at C->pc, 2 = do the original function, -1 = stop */
typedef struct { u32 addr; u8 kind, nargs, log, setr3; u64 val; handler fn; u64 count; } hook;
typedef struct { u32 id, lr; u32 nargs, r; u64 a[8]; } extcall;         /* one call that left the program: hook address, or 0x80000000 + number of a system call */

struct cpu {
    u64 r[34];                                                          /* r[32] is always 0: base register "0" of loads, stores and addi */
    union { double f; u64 u; } f[32];
    vr v[32];
    u64 lr, ctr, pc;
    u8 cr[8];                                                           /* one field each: 8 less, 4 greater, 2 equal, 1 summary overflow / unordered */
    u32 ca, ov, so, xcnt, fpscr, vrsave, sat, nj;
    vr njm;                                                             /* 0x7fffffff in every element while small numbers are flushed to zero */
    u64 res;                                                            /* reserved line + 1 */
    u32 scfail, sccount;                                                /* let every n-th stwcx. fail */
    u64 tb, tbstep; u32 tbmode;                                         /* time base: mode 0 = +tbstep per read, 1 = out of the instruction count, 2 = out of the cycles of the model */
    u32 strict;                                                         /* 1 = an address with something in the upper 32 bits is an error like on the PS3 */
    u32 mode;                                                           /* 0 plain, 1 counters, 2 cost model */
    insn *ip, *seg; u64 n, limit, reallimit; u32 rehook;                /* where we are, start of the straight run, finished instructions */
    int stop; u64 fea; u32 fsize; char msg[400]; int hooknr; u32 sysnr;
    u64 unal, n0; double cyc;                                           /* cyc = time of the cost model */
    sigjmp_buf jb;
    u32 clean, low;                                                     /* option cleanstack: lowest stack pointer since the last return */
};

#ifdef PLUGIN
/* What own handlers may use: the registers in C (r, f, v, lr, ctr, pc, cr; C->n = instructions so far) and these four.  They stop the run when the memory does not exist,
   and everything they write is taken back by reset() like the writes of the program.  Example:
       #include "ppcrun.c"
       int my_copy(cpu *C) { static u8 b[65536]; u32 n = C->r[5]; rdblk(C, C->r[4], b, n); wrblk(C, C->r[3], b, n); return 0; }       // memcpy(r3, r4, r5): r3 stays
   and in Python: m.plugin('my.c'); m.hook(0x7b95d8, c='my_copy') */
u64 rdmem(cpu *C, u64 ea, int n); void wrmem(cpu *C, u64 ea, int n, u64 v);              /* 1, 2, 4 or 8 bytes as a number */
void rdblk(cpu *C, u64 ea, void *p, u32 n); void wrblk(cpu *C, u64 ea, const void *p, u32 n);       /* bytes in the order of the memory */
#else

u8 *mem;                                                                /* 4 GB of address space, only existing pages are readable */
u8 pf[1 << 20];                                                         /* flags of every 4 KB page */
enum { PF_R = 1, PF_W = 2, PF_MAP = 4, PF_CODE = 8, PF_DIRTY = 16, PF_TRACK = 32 };       /* R/W: a read/write has to take the slow way */
static insn *code;                                                      /* decoded instructions, index = address / 4 */
static u32 *ent, *lea;                                                  /* counters: straight runs that begin / end at this instruction */
#define RETADDR 0xfffffff0u                                             /* return address of the outermost function */
#define PC(p) ((u32)((p) - code) << 2)

typedef struct { u32 page; u8 *copy; } saved;
static saved *sv; static u32 nsv, csv; static u8 **pool; static u32 npool, cpool;
typedef struct { saved *s; u32 n; } stash; static stash st[8];
static u8 *rdbits;                                                      /* one bit per 16 bytes: read before written (option track) */
static hook *hooks; static u32 nhooks; static i32 hkhash[65536];
static struct { u8 kind, setr3, nargs, log; u64 val; handler fn; u64 count; } sysc[1024];
static extcall *ext; static u32 next_, cext; static u64 extlost;
static cpu cpu0;

static NOINL void quitrun(cpu *C, int why, const char *f, ...)
{
    va_list a; va_start(a, f); vsnprintf(C->msg, sizeof C->msg, f, a); va_end(a); C->stop = why; siglongjmp(C->jb, 1);
}
static NOINL void fault(cpu *C, u64 ea, int n, const char *what)
{
    C->fea = ea; C->fsize = n;
    if (ea >> 32) quitrun(C, ST_FAULT, "%s of %d bytes at %016llx: the upper 32 bits of the address are not zero (the PS3 would crash here)", what, n, (unsigned long long)ea);
    quitrun(C, ST_FAULT, "%s of %d bytes at %08x: this memory does not exist here", what, n, (u32)ea);
}
static u8 *getpage(void)
{
    if (!npool) { u8 *p = mmap(0, 1 << 20, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); if (p == MAP_FAILED) { fprintf(stderr, "ppcrun: out of memory\n"); exit(3); }
        if (cpool < 256) pool = realloc(pool, (cpool = 1 << 16) * sizeof *pool);
        for (int i = 0; i < 256; i++) pool[npool++] = p + 4096 * i; }
    return pool[--npool];
}
static void putpage(u8 *p) { if (npool == cpool) pool = realloc(pool, (cpool *= 2) * sizeof *pool); pool[npool++] = p; }
static void costforget(u32 page); static void costclear(void);
static void uncode(u32 a, u32 n)                                        /* the program text changed here */
{
    for (u32 p = a >> 12; p <= (a + n - 1) >> 12; p++) if (pf[p] & PF_CODE) {
        u32 lo = p << 12, hi = lo + 4095; if (lo < a) lo = a & ~3u; if (hi > a + n - 1) hi = a + n - 1;
        for (u32 x = lo >> 2; x <= hi >> 2; x++) code[x].h = 0;
        costforget(p); }
}
/* first write into a page: keep a copy of the old contents */
static void touch(cpu *C, u32 p, u64 ea, int n)
{
    if (!(pf[p] & PF_MAP)) fault(C, ea, n, "write");
    if (!(pf[p] & PF_DIRTY)) {
        if (nsv == csv) sv = realloc(sv, (csv = csv ? 2 * csv : 256) * sizeof *sv);
        sv[nsv].page = p; memcpy(sv[nsv].copy = getpage(), mem + ((u64)p << 12), 4096); nsv++; pf[p] |= PF_DIRTY; }
    if (!(pf[p] & (PF_CODE | PF_TRACK))) pf[p] &= ~PF_W;
}
static void trackrd(u32 ea, int n) { for (u32 a = ea >> 4; a <= (ea + n - 1) >> 4; a++) if (!(rdbits[(1u << 28 >> 3) + (a >> 3)] >> (a & 7) & 1)) rdbits[a >> 3] |= 1 << (a & 7); }
static void trackwr(u32 ea, int n) { for (; n >= 16; n -= 16, ea += 16) rdbits[(1u << 28 >> 3) + (ea >> 7)] |= 1 << (ea >> 4 & 7); }       /* only completely written blocks are known */
static NOINL u64 ldslow(cpu *C, u64 ea, int n)
{
    if (ea >> 32) { if (C->strict) fault(C, ea, n, "read"); ea = (u32)ea; }
    u32 p = ea >> 12, q = (ea + n - 1) >> 12; u64 v = 0;
    if (q >> 20 || !(pf[p] & PF_MAP) || !(pf[q] & PF_MAP)) fault(C, ea, n, "read");
    if (ea & (n - 1)) C->unal++;
    if (pf[p] & PF_TRACK) trackrd(ea, n);
    for (int i = 0; i < n; i++) v = v << 8 | mem[ea + i];
    return v;
}
static NOINL void stslow(cpu *C, u64 ea, int n, u64 v)
{
    if (ea >> 32) { if (C->strict) fault(C, ea, n, "write"); ea = (u32)ea; }
    u32 p = ea >> 12, q = (ea + n - 1) >> 12;
    if (q >> 20 || !(pf[q] & PF_MAP)) fault(C, ea, n, "write");
    touch(C, p, ea, n); if (q != p) touch(C, q, ea, n);
    if (ea & (n - 1)) C->unal++;
    for (int i = n - 1; i >= 0; i--, v >>= 8) mem[ea + i] = v;
    if ((pf[p] | pf[q]) & PF_CODE) uncode(ea, n);
}
static NOINL void ldvslow(cpu *C, u64 ea, int n)                         /* only checks, the block never crosses a page */
{
    if (ea >> 32) { if (C->strict) fault(C, ea, n, "read"); ea = (u32)ea; }
    if (!(pf[ea >> 12] & PF_MAP)) fault(C, ea, n, "read");
    if (pf[ea >> 12] & PF_TRACK) trackrd(ea, n);
}
static NOINL void stvslow(cpu *C, u64 ea, int n)
{
    if (ea >> 32) { if (C->strict) fault(C, ea, n, "write"); ea = (u32)ea; }
    touch(C, ea >> 12, ea, n); if (pf[ea >> 12] & PF_TRACK) trackwr(ea, n);
    if (pf[ea >> 12] & PF_CODE) uncode(ea & ~127u, 128);
}
u64 rdmem(cpu *C, u64 ea, int n) { return ldslow(C, ea, n); }
void wrmem(cpu *C, u64 ea, int n, u64 v) { stslow(C, ea, n, v); }
void rdblk(cpu *C, u64 ea, void *p, u32 n) { u8 *q = p; while (n) { u32 k = 4096 - (ea & 4095); if (k > n) k = n; ldslow(C, ea, 1); ldslow(C, ea + k - 1, 1); ea = (u32)ea; if (rdbits) for (u32 i = 0; i < k; i += 16) ldslow(C, ea + i, 1); memcpy(q, mem + ea, k); q += k; ea += k; n -= k; } }
void wrblk(cpu *C, u64 ea, const void *p, u32 n) { const u8 *q = p; while (n) { u32 k = 4096 - (ea & 4095); if (k > n) k = n; stslow(C, ea, 1, *q); if (k > 1) { stslow(C, ea + k - 1, 1, q[k - 1]); ea = (u32)ea; memcpy(mem + ea, q, k); uncode(ea, k); } q += k; ea += k; n -= k; } }

static void undo(void)                                                  /* everything written since the last commit is taken back */
{
    for (u32 i = 0; i < nsv; i++) { u32 p = sv[i].page; memcpy(mem + ((u64)p << 12), sv[i].copy, 4096); if (pf[p] & PF_CODE) uncode(p << 12, 4096); pf[p] = (pf[p] & ~PF_DIRTY) | PF_W; putpage(sv[i].copy); }
    nsv = 0;
}
static void commit(void) { for (u32 i = 0; i < nsv; i++) { u32 p = sv[i].page; pf[p] = (pf[p] & ~PF_DIRTY) | PF_W; putpage(sv[i].copy); } nsv = 0; }
static void stashdrop(int k) { for (u32 i = 0; i < st[k].n; i++) putpage(st[k].s[i].copy); free(st[k].s); st[k].s = 0; st[k].n = 0; }
static void stashnow(int k)                                             /* remember what the written pages look like now */
{
    stashdrop(k); st[k].s = malloc((nsv + 1) * sizeof(saved)); st[k].n = nsv;
    for (u32 i = 0; i < nsv; i++) { st[k].s[i].page = sv[i].page; memcpy(st[k].s[i].copy = getpage(), mem + ((u64)sv[i].page << 12), 4096); }
}
static int mappages(u32 a, u64 n)                                       /* new pages full of zeros; existing ones stay */
{
    for (u64 p = a >> 12; p <= ((u64)a + n - 1) >> 12 && p < 1 << 20; ) {
        if (pf[p] & PF_MAP) { p++; continue; }
        u64 q = p; while (q < 1 << 20 && q <= ((u64)a + n - 1) >> 12 && !(pf[q] & PF_MAP)) { pf[q] = PF_MAP | PF_W; q++; }
        if (mmap(mem + (p << 12), (q - p) << 12, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED | MAP_NORESERVE, -1, 0) == MAP_FAILED) return -1;
        p = q; }
    return 0;
}

/* ------------------------------------------------------------------------------------------------ 2 exact floating point helpers */
static inline u64 d2u(double d) { u64 u; memcpy(&u, &d, 8); return u; }
static inline double u2d(u64 u) { double d; memcpy(&d, &u, 8); return d; }
static inline u32 f2u(float d) { u32 u; memcpy(&u, &d, 4); return u; }
static inline float u2f(u32 u) { float d; memcpy(&d, &u, 4); return d; }

static NOINL u64 s2dslow(u32 w)
{
    if (!(w << 1)) return (u64)w << 32;                                 /* zero */
    if ((w >> 23 & 255) == 255) return (u64)(w & 0x80000000) << 32 | 0x7ff0000000000000ull | (u64)(w & 0x7fffff) << 29;       /* infinity, NaN: bits stay */
    return d2u((double)u2f(w));                                         /* below the normal range: exact */
}
static inline u64 s2d(u32 w)                                            /* lfs: single in memory -> register */
{
    if (likely((u32)((w & 0x7f800000) - 0x00800000) < 0x7f000000)) return ((u64)(w & 0x80000000) << 32) | (((u64)(w & 0x7fffffff) << 29) + 0x3800000000000000ull);
    return s2dslow(w);
}
static inline u32 d2s(u64 d)                                            /* stfs: bits are cut off, not rounded */
{
    u32 e = d >> 52 & 0x7ff, s = d >> 32 & 0x80000000;
    if (likely(e > 896 || !(d << 1))) return (d >> 32 & 0xc0000000) | (d >> 29 & 0x3fffffff);
    if (e < 874) return s;                                              /* not defined by the architecture, natural continuation */
    return s | (u32)(((d & 0xfffffffffffffull) | 1ull << 52) >> (29 + 897 - e));
}

static inline double quiet(double x) { return u2d(d2u(x) | 0x0008000000000000ull); }
/* result is not a number: the first NaN among the operands in this order, else the standard one (positive on the PowerPC, negative on the PC) */
static NOINL double nanof(double a, double b, double c) { return a != a ? quiet(a) : b != b ? quiet(b) : c != c ? quiet(c) : u2d(0x7ff8000000000000ull); }

static inline int clz128(u128 x) { u64 h = x >> 64; return h ? __builtin_clzll(h) : 64 + __builtin_clzll((u64)x); }
static void split(double x, int *s, u64 *m, int *e)                     /* x = (-1)^s * m * 2^e */
{
    u64 u = d2u(x), f = u & 0xfffffffffffffull; int k = u >> 52 & 0x7ff; *s = u >> 63; if (k) { *m = f | 1ull << 52; *e = k - 1075; } else { *m = f; *e = -1074; }
}
/* rounds (-1)^s * (p + something between 0 and 1 if st) * 2^e once to single precision; rn = rounding mode of the FPSCR */
static double roundsingle(int s, u128 p, int e, int st, int rn, double zero)
{
    if (!p && !st) return zero;
    int n = p ? 128 - clz128(p) : 0, q = e + n - 24, sh, up = 0; u128 m, rem, half; if (q < -149) q = -149; sh = q - e;
    if (sh <= 0) { m = p << -sh; rem = 0; half = 1; } else if (sh > 127) { m = 0; rem = 1; half = 2; } else { m = p >> sh; rem = p & (((u128)1 << sh) - 1); half = (u128)1 << (sh - 1); }
    if (rn == 0) up = rem > half || (rem == half && (st || (m & 1))); else if (rn == 2) up = !s && (rem || st); else if (rn == 3) up = s && (rem || st);
    m += up; double r = ldexp((double)(u64)m, q);
    if (r > 3.4028234663852886e38) r = rn == 0 || (rn == 2 && !s) || (rn == 3 && s) ? INFINITY : 3.4028234663852886e38;
    return s ? -r : r;
}
static inline void top125(u128 *p, int *e) { int k = clz128(*p) - 2; if (k > 0) { *p <<= k; *e -= k; } }
static double exactfma(double a, double c, double b, int rn, double zero)     /* a*c+b, finite numbers, one single rounding */
{
    int sa, sb, sc, ea, eb, ec, st = 0; u64 ma, mb, mc; split(a, &sa, &ma, &ea); split(b, &sb, &mb, &eb); split(c, &sc, &mc, &ec);
    u128 p = (u128)ma * mc, q = mb; int ep = ea + ec, eq = eb, sp = sa ^ sc, sq = sb;
    if (!p && !q) return zero;
    if (!p) { p = q; ep = eq; sp = sq; q = 0; }
    top125(&p, &ep);
    if (q) {
        top125(&q, &eq);
        if (eq > ep || (eq == ep && q > p)) { u128 t = p; p = q; q = t; int k = ep; ep = eq; eq = k; k = sp; sp = sq; sq = k; }
        int d = ep - eq;
        if (d > 127) { q = 0; st = 1; } else if (d) { st = (q & (((u128)1 << d) - 1)) != 0; q >>= d; }
        if (sp == sq) p += q; else p = p - q - st;
    }
    return roundsingle(sp, p, ep, st, rn, zero);
}
static void norm53(u64 *m, int *e) { int k = __builtin_clzll(*m) - 11; if (k > 0) { *m <<= k; *e -= k; } }
static double exactdiv(double a, double b, int rn, double zero)
{
    int sa, sb, ea, eb; u64 ma, mb; split(a, &sa, &ma, &ea); split(b, &sb, &mb, &eb); if (!ma) return zero;
    norm53(&ma, &ea); norm53(&mb, &eb); u128 n = (u128)ma << 70; return roundsingle(sa ^ sb, n / mb, ea - eb - 70, n % mb != 0, rn, zero);
}
static double exactsqrt(double b, int rn)
{
    int s, e; u64 m; split(b, &s, &m, &e); norm53(&m, &e); if (e & 1) { m <<= 1; e--; }
    u128 x = (u128)m << 64; u64 r = (u64)sqrtl((long double)x); while ((u128)r * r > x) r--; while ((u128)(r + 1) * (r + 1) <= x) r++;
    return roundsingle(0, r, (e - 64) / 2, (u128)r * r != x, rn, 0);
}
/* Single precision instructions calculate with full accuracy and round once.  The PC calculates in double (first rounding) and then goes to
   single (second rounding).  That is only different when the double lies exactly between two singles, or when the result is below the normal
   range; these cases are calculated exactly here. */
static inline int hard(double r) { u64 u = d2u(r); return ((u & 0x1fffffff) == 0x10000000) | ((u32)((u32)(u >> 52 & 0x7ff) - 897) > 253u); }
enum { FX_FMA, FX_DIV, FX_SQRT };
static NOINL double fixs(cpu *C, int op, double a, double c, double b, double r)
{
    int rn = C->fpscr & 3; u64 k = d2u(r) << 1;
    if (r != r) return nanof(a, b, c);
    if (k == 0xffe0000000000000ull || (!k && !rn)) return r;            /* infinity, zero */
    if ((op == FX_SQRT && b == 0) || (op == FX_DIV && (isinf(b) || a == 0))) return op == FX_SQRT ? b : r;
    return op == FX_FMA ? exactfma(a, c, b, rn, r) : op == FX_DIV ? exactdiv(a, b, rn, r) : exactsqrt(b, rn);
}
static void setround(cpu *C) { static const u32 k[4] = { 0, 0x6000, 0x4000, 0x2000 }; _mm_setcsr((_mm_getcsr() & ~0x6000) | k[C->fpscr & 3]); }

/* Estimates: the real bits are only known to the PS3.  With a table file (option est) they are exact, without it: see README.md */
/* answers of the real processor for the estimate instructions 0 fres 1 frsqrte 2 vrefp 3 vrsqrtefp 4 vexptefp 5 vlogefp (file estimates.bin, made by build/wf1/replay/console/bench.py):
   ranges of inputs x0 + (i << shift), i < n, as runs of equal answers: run j begins at at[j] and answers val[j] (scalar instructions: upper half of the double) */
typedef struct { u32 x0, shift, n, nr, *at, *val; } range_; static struct { u32 n; range_ r[24]; } est[6]; static u32 *estmem;
static int tabget(int k, u32 x, u32 *v)
{
    for (u32 i = 0; i < est[k].n; i++) { range_ *r = &est[k].r[i]; u32 q = (x - r->x0) >> r->shift; if (x < r->x0 || q >= r->n) continue; u32 l = 0, h = r->nr; while (h - l > 1) { u32 m = (l + h) / 2; if (r->at[m] <= q) l = m; else h = m; } *v = r->val[l]; return 1; }
    return 0;
}
static double e_fres(double b); static double e_frsqrte(double b); static u32 e_vec(int k, u32 x);

/* ------------------------------------------------------------------------------------------------ 3 decoder */
#define LABELS(X) X(dec) X(illegal) X(nocode) X(retstop) X(hook) X(unsup) X(nop) X(addi) X(li) X(addic) X(addic_) X(subfic) X(mulli) X(ori) X(mr) X(xori) X(andi_) \
    X(cmpwi) X(cmplwi) X(cmpdi) X(cmpldi) X(cmpw) X(cmplw) X(cmpd) X(cmpld) X(b) X(bl) X(bt) X(bf) X(bdnz) X(bdz) X(bcx) X(blr) X(bclrx) X(bcctr) X(bcctrl) X(bcctrx) X(sc) X(tw) X(twi) X(td) X(tdi) \
    X(mcrf) X(crop) X(mfcr) X(mfocrf) X(mtcrf) X(mcrxr) X(mfspr) X(mtspr) X(mtlr) X(mflr) X(mtctr) \
    X(rlwinm) X(rlwinm_) X(rlwimi) X(rlwimi_) X(rlwnm) X(rlwnm_) X(rldm) X(rldm_) X(andm) X(andm_) X(rldimi) X(rldimi_) X(rldc) X(rldc_) \
    X(add) X(add_) X(subf) X(subf_) X(addc) X(addc_) X(subfc) X(subfc_) X(adde) X(adde_) X(subfe) X(subfe_) X(addze) X(addze_) X(addme) X(addme_) X(subfze) X(subfze_) X(subfme) X(subfme_) X(neg) X(neg_) \
    X(mullw) X(mullw_) X(mulld) X(mulld_) X(mulhw) X(mulhw_) X(mulhwu) X(mulhwu_) X(mulhd) X(mulhd_) X(mulhdu) X(mulhdu_) X(divw) X(divw_) X(divwu) X(divwu_) X(divd) X(divd_) X(divdu) X(divdu_) X(xooe) \
    X(and) X(and_) X(andc) X(andc_) X(or) X(or_) X(orc) X(orc_) X(xor) X(xor_) X(nor) X(nor_) X(nand) X(nand_) X(eqv) X(eqv_) X(extsb) X(extsb_) X(extsh) X(extsh_) X(extsw) X(extsw_) X(cntlzw) X(cntlzw_) X(cntlzd) X(cntlzd_) \
    X(slw) X(slw_) X(srw) X(srw_) X(sraw) X(sraw_) X(srawi) X(srawi_) X(sld) X(sld_) X(srd) X(srd_) X(srad) X(srad_) X(sradi) X(sradi_) \
    X(lbz) X(lbzu) X(lbzx) X(lbzux) X(lhz) X(lhzu) X(lhzx) X(lhzux) X(lha) X(lhau) X(lhax) X(lhaux) X(lwz) X(lwzu) X(lwzx) X(lwzux) X(lwa) X(lwau) X(lwax) X(lwaux) X(ld) X(ldu) X(ldx) X(ldux) \
    X(stb) X(stbu) X(stbx) X(stbux) X(sth) X(sthu) X(sthx) X(sthux) X(stw) X(stwu) X(stwx) X(stwux) X(std) X(stdu) X(stdx) X(stdux) \
    X(lhbrx) X(lwbrx) X(ldbrx) X(sthbrx) X(stwbrx) X(stdbrx) X(lmw) X(stmw) X(lsw) X(stsw) X(lwarx) X(ldarx) X(stwcx) X(stdcx) X(dcbz) \
    X(lfs) X(lfsu) X(lfsx) X(lfsux) X(lfd) X(lfdu) X(lfdx) X(lfdux) X(stfs) X(stfsu) X(stfsx) X(stfsux) X(stfd) X(stfdu) X(stfdx) X(stfdux) X(stfiwx) \
    X(fadd) X(fsub) X(fmul) X(fdiv) X(fsqrt) X(fmadd) X(fmsub) X(fnmadd) X(fnmsub) X(fadds) X(fsubs) X(fmuls) X(fdivs) X(fsqrts) X(fmadds) X(fmsubs) X(fnmadds) X(fnmsubs) X(fres) X(frsqrte) X(fsel) \
    X(fcmpu) X(frsp) X(fctiw) X(fctiwz) X(fctid) X(fctidz) X(fcfid) X(fmr) X(fneg) X(fabs) X(fnabs) X(mffs) X(mtfs) X(mcrfs) \
    X(lvx) X(stvx) X(lvlx) X(lvrx) X(stvlx) X(stvrx) X(stvebx) X(stvehx) X(stvewx) X(lvsl) X(lvsr) \
    X(vaddfp) X(vsubfp) X(vmaddfp) X(vnmsubfp) X(vmaxfp) X(vminfp) X(vperm) X(vsldoi) X(vsel) X(vspltw) X(vsplth) X(vspltb) X(vspltis) X(vand) X(vandc) X(vor) X(vxor) X(vnor) \
    X(vmrghw) X(vmrglw) X(vadduwm) X(vsubuwm) X(vslw) X(vsrw) X(vsraw) X(vcmpeqfp) X(vcmpgefp) X(vcmpgtfp) X(vcmpequw) X(vcmpgtuw) X(vcmpgtsw) X(vcfsx) X(vctsxs) X(vest) X(vmisc)
#define X(n) O_##n,
enum { LABELS(X) O_COUNT };
#undef X

static inline u64 rotl64(u64 x, u32 n) { return n ? x << n | x >> (64 - n) : x; }
static inline u64 rot32(u64 x, u32 n) { u32 y = x; y = y << n | y >> (-n & 31); return (u64)y << 32 | y; }     /* 32 bit rotate, result doubled into the upper half */
static u64 mask64(int mb, int me) { u64 a = ~0ull >> mb, b = ~0ull << (63 - me); return mb <= me ? a & b : a | b; }
static inline u32 be32(const u8 *p) { u32 x; memcpy(&x, p, 4); return __builtin_bswap32(x); }
static u8 *fnmap;                                /* one bit per instruction: a function begins here */
static int isfn(u32 a) { return fnmap[a >> 5] >> (a >> 2 & 7) & 1; }
static u32 hkslot(u32 a) { u32 i = (a >> 2) * 2654435761u >> 16; while (hkhash[i] && hooks[hkhash[i] - 1].addr != a) i = (i + 1) & 65535; return i; }
static u8 *codepages; static u32 *cplist, ncp, ccp;

/* fills o; returns the number of the handler */
static int decode1(cpu *C, u32 pc, u32 w, insn *o)
{
    u32 op = w >> 26, rt = w >> 21 & 31, ra = w >> 16 & 31, rb = w >> 11 & 31, rcf = w >> 6 & 31, rc = w & 1, x10 = w >> 1 & 0x3ff; i64 si = (i16)w; u64 ui = (u16)w;
#define SET(d_, a_, b_, c_, i_) (o->d = (d_), o->a = (a_), o->b = (b_), o->c = (c_), o->imm = (i64)(i_))
#define RET(name, d_, a_, b_, c_, i_) do { SET(d_, a_, b_, c_, i_); return O_##name; } while (0)
#define RETRC(name, d_, a_, b_, c_, i_) do { SET(d_, a_, b_, c_, i_); return rc ? O_##name##_ : O_##name; } while (0)
    u32 r0 = ra ? ra : 32;
    switch (op) {
    case 2: RET(tdi, rt, ra, 0, 0, si);
    case 3: RET(twi, rt, ra, 0, 0, si);
    case 7: RET(mulli, rt, ra, 0, 0, si);
    case 8: RET(subfic, rt, ra, 0, 0, si);
    case 10: if (w >> 21 & 1) RET(cmpldi, rt >> 2, ra, 0, 0, ui); else RET(cmplwi, rt >> 2, ra, 0, 0, ui);
    case 11: if (w >> 21 & 1) RET(cmpdi, rt >> 2, ra, 0, 0, si); else RET(cmpwi, rt >> 2, ra, 0, 0, si);
    case 12: RET(addic, rt, ra, 0, 0, si);
    case 13: RET(addic_, rt, ra, 0, 0, si);
    case 14: if (!ra) RET(li, rt, 0, 0, 0, si); else RET(addi, rt, ra, 0, 0, si);
    case 15: if (!ra) RET(li, rt, 0, 0, 0, si * 65536); else RET(addi, rt, ra, 0, 0, si * 65536);
    case 16: {
        i64 t = (i64)(u32)((i16)(w & 0xfffc) + (w & 2 ? 0 : pc)) - pc; t >>= 2;
        if (rc) RET(bcx, 1, ra, rt, 0, t);
        if ((rt & 0x1c) == 0x0c) RET(bt, 0, ra >> 2, 8 >> (ra & 3), 0, t);
        if ((rt & 0x1c) == 0x04) RET(bf, 0, ra >> 2, 8 >> (ra & 3), 0, t);
        if ((rt & 0x16) == 0x10) RET(bdnz, 0, 0, 0, 0, t);
        if ((rt & 0x16) == 0x12) RET(bdz, 0, 0, 0, 0, t);
        RET(bcx, 0, ra, rt, 0, t); }
    case 17: if (!(w & 2)) return O_illegal; RET(sc, 0, 0, 0, 0, w >> 5 & 127);
    case 18: {
        u32 a = (u32)((i32)((w & 0x3fffffc) << 6) >> 6) + (w & 2 ? 0 : pc); i64 t = ((i64)a - pc) >> 2;
        if (rc) RET(bl, 0, 0, 0, 0, t); else RET(b, isfn(a), 0, 0, 0, t); }
    case 19:
        switch (x10) {
        case 0: RET(mcrf, rt >> 2, ra >> 2, 0, 0, 0);
        case 16: if ((rt & 0x14) == 0x14 && !rc) RET(blr, 0, 0, 0, 0, 0); RET(bclrx, rc, ra, rt, 0, 0);
        case 528: if ((rt & 0x14) == 0x14) { if (rc) RET(bcctrl, 0, 0, 0, 0, 0); else RET(bcctr, 0, 0, 0, 0, 0); } if (!(rt & 4)) return O_illegal; RET(bcctrx, rc, ra, rt, 0, 0);
        case 33: RET(crop, rt, ra, rb, 0, 1); case 129: RET(crop, rt, ra, rb, 0, 4); case 193: RET(crop, rt, ra, rb, 0, 6); case 225: RET(crop, rt, ra, rb, 0, 7);
        case 257: RET(crop, rt, ra, rb, 0, 8); case 289: RET(crop, rt, ra, rb, 0, 9); case 417: RET(crop, rt, ra, rb, 0, 13); case 449: RET(crop, rt, ra, rb, 0, 14);
        case 150: RET(nop, 0, 0, 0, 0, 0); }
        return O_illegal;
    case 20: case 21: case 23: {
        u64 m = mask64((w >> 6 & 31) + 32, (w >> 1 & 31) + 32);
        if (op == 20) RETRC(rlwimi, ra, rt, 0, rb, m); if (op == 21) RETRC(rlwinm, ra, rt, 0, rb, m); RETRC(rlwnm, ra, rt, rb, 0, m); }
    case 24: if (!ui) { if (rt == ra) RET(nop, 0, 0, 0, 0, 0); RET(mr, ra, rt, 0, 0, 0); } RET(ori, ra, rt, 0, 0, ui);
    case 25: RET(ori, ra, rt, 0, 0, ui << 16);
    case 26: RET(xori, ra, rt, 0, 0, ui);
    case 27: RET(xori, ra, rt, 0, 0, ui << 16);
    case 28: RET(andi_, ra, rt, 0, 0, ui);
    case 29: RET(andi_, ra, rt, 0, 0, ui << 16);
    case 30: {
        u32 sh = rb | (w >> 1 & 1) << 5, mb = rcf | (w & 32); u64 m;
        switch (w >> 2 & 7) {
        case 0: m = mask64(mb, 63); break;
        case 1: m = mask64(0, mb); break;
        case 2: m = mask64(mb, 63 - sh); break;
        case 3: RETRC(rldimi, ra, rt, 0, sh, mask64(mb, 63 - sh));
        case 4: if (w >> 1 & 1) RETRC(rldc, ra, rt, rb, 0, mask64(0, mb)); RETRC(rldc, ra, rt, rb, 0, mask64(mb, 63));
        default: return O_illegal; }
        if (!sh) RETRC(andm, ra, rt, 0, 0, m); RETRC(rldm, ra, rt, 0, sh, m); }
    case 32: RET(lwz, rt, r0, 0, 0, si); case 33: RET(lwzu, rt, ra, 0, 0, si); case 34: RET(lbz, rt, r0, 0, 0, si); case 35: RET(lbzu, rt, ra, 0, 0, si);
    case 36: RET(stw, rt, r0, 0, 0, si); case 37: RET(stwu, rt, ra, 0, 0, si); case 38: RET(stb, rt, r0, 0, 0, si); case 39: RET(stbu, rt, ra, 0, 0, si);
    case 40: RET(lhz, rt, r0, 0, 0, si); case 41: RET(lhzu, rt, ra, 0, 0, si); case 42: RET(lha, rt, r0, 0, 0, si); case 43: RET(lhau, rt, ra, 0, 0, si);
    case 44: RET(sth, rt, r0, 0, 0, si); case 45: RET(sthu, rt, ra, 0, 0, si); case 46: RET(lmw, rt, r0, 0, 0, si); case 47: RET(stmw, rt, r0, 0, 0, si);
    case 48: RET(lfs, rt, r0, 0, 0, si); case 49: RET(lfsu, rt, ra, 0, 0, si); case 50: RET(lfd, rt, r0, 0, 0, si); case 51: RET(lfdu, rt, ra, 0, 0, si);
    case 52: RET(stfs, rt, r0, 0, 0, si); case 53: RET(stfsu, rt, ra, 0, 0, si); case 54: RET(stfd, rt, r0, 0, 0, si); case 55: RET(stfdu, rt, ra, 0, 0, si);
    case 58: si &= ~3; switch (w & 3) { case 0: RET(ld, rt, r0, 0, 0, si); case 1: RET(ldu, rt, ra, 0, 0, si); case 2: RET(lwa, rt, r0, 0, 0, si); } return O_illegal;
    case 62: si &= ~3; switch (w & 3) { case 0: RET(std, rt, r0, 0, 0, si); case 1: RET(stdu, rt, ra, 0, 0, si); } return O_illegal;
    case 59:
        if (rc) return O_unsup;
        switch (w >> 1 & 31) {
        case 18: RET(fdivs, rt, ra, rb, 0, 0); case 20: RET(fsubs, rt, ra, rb, 0, 0); case 21: RET(fadds, rt, ra, rb, 0, 0); case 22: RET(fsqrts, rt, 0, rb, 0, 0); case 24: RET(fres, rt, 0, rb, 0, 0);
        case 25: RET(fmuls, rt, ra, 0, rcf, 0); case 28: RET(fmsubs, rt, ra, rb, rcf, 0); case 29: RET(fmadds, rt, ra, rb, rcf, 0); case 30: RET(fnmsubs, rt, ra, rb, rcf, 0); case 31: RET(fnmadds, rt, ra, rb, rcf, 0); }
        return O_illegal;
    case 63:
        if (x10 == 0 || x10 == 32) RET(fcmpu, rt >> 2, ra, rb, 0, 0);
        if (x10 == 64) RET(mcrfs, rt >> 2, ra >> 2, 0, 0, 0);
        if (rc) return O_unsup;
        switch (w >> 1 & 31) {
        case 18: RET(fdiv, rt, ra, rb, 0, 0); case 20: RET(fsub, rt, ra, rb, 0, 0); case 21: RET(fadd, rt, ra, rb, 0, 0); case 22: RET(fsqrt, rt, 0, rb, 0, 0); case 23: RET(fsel, rt, ra, rb, rcf, 0);
        case 25: RET(fmul, rt, ra, 0, rcf, 0); case 26: RET(frsqrte, rt, 0, rb, 0, 0); case 28: RET(fmsub, rt, ra, rb, rcf, 0); case 29: RET(fmadd, rt, ra, rb, rcf, 0); case 30: RET(fnmsub, rt, ra, rb, rcf, 0); case 31: RET(fnmadd, rt, ra, rb, rcf, 0); }
        switch (x10) {
        case 12: RET(frsp, rt, 0, rb, 0, 0); case 14: RET(fctiw, rt, 0, rb, 0, 0); case 15: RET(fctiwz, rt, 0, rb, 0, 0); case 814: RET(fctid, rt, 0, rb, 0, 0); case 815: RET(fctidz, rt, 0, rb, 0, 0); case 846: RET(fcfid, rt, 0, rb, 0, 0);
        case 72: RET(fmr, rt, 0, rb, 0, 0); case 40: RET(fneg, rt, 0, rb, 0, 0); case 264: RET(fabs, rt, 0, rb, 0, 0); case 136: RET(fnabs, rt, 0, rb, 0, 0); case 583: RET(mffs, rt, 0, 0, 0, 0);
        case 711: RET(mtfs, 0, 0, rb, 0, w >> 17 & 255); case 134: RET(mtfs, 1, 0, 0, 0, (u64)(rt >> 2) << 8 | (w >> 12 & 15)); case 38: RET(mtfs, 2, 0, 0, 0, 0x80000000u >> rt); case 70: RET(mtfs, 3, 0, 0, 0, 0x80000000u >> rt); }
        return O_illegal;
    case 4: {
        u32 x6 = w & 63, x11 = w & 0x7ff; o->d = rt; o->a = ra; o->b = rb; o->c = rcf; o->imm = 0;
        if (x6 >= 32) switch (x6) {
            case 42: return O_vsel; case 43: return O_vperm; case 44: o->c = rcf & 15; return O_vsldoi; case 46: return O_vmaddfp; case 47: return O_vnmsubfp;
            case 32: case 33: case 34: case 36: case 37: case 38: case 39: case 40: case 41: o->imm = x6; return O_vmisc;
            default: return O_illegal; }
        if ((x6 & 15) == 6) {
            u32 x = w & 0x3ff; o->c = w >> 10 & 1; o->imm = x;
            switch (x) { case 198: return O_vcmpeqfp; case 454: return O_vcmpgefp; case 710: return O_vcmpgtfp; case 134: return O_vcmpequw; case 646: return O_vcmpgtuw; case 902: return O_vcmpgtsw;
            case 6: case 70: case 518: case 582: case 774: case 838: case 966: return O_vmisc; }
            return O_illegal; }
        o->imm = x11;
        switch (x11) {
        case 10: return O_vaddfp; case 74: return O_vsubfp; case 1034: return O_vmaxfp; case 1098: return O_vminfp; case 1028: return O_vand; case 1092: return O_vandc; case 1156: return O_vor; case 1220: return O_vxor; case 1284: return O_vnor;
        case 140: return O_vmrghw; case 396: return O_vmrglw; case 128: return O_vadduwm; case 1152: return O_vsubuwm; case 388: return O_vslw; case 644: return O_vsrw; case 900: return O_vsraw;
        case 652: o->c = 3 - (ra & 3); return O_vspltw; case 588: o->c = 7 - (ra & 7); return O_vsplth; case 524: o->c = 15 - (ra & 15); return O_vspltb;
        case 780: case 844: case 908: { u32 k = (i32)(ra << 27) >> 27; o->imm = x11 == 908 ? k : x11 == 844 ? (k & 0xffff) * 0x10001u : (k & 255) * 0x1010101u; return O_vspltis; }
        case 842: return O_vcfsx; case 970: return O_vctsxs; case 266: o->imm = 2; return O_vest; case 330: o->imm = 3; return O_vest; case 394: o->imm = 4; return O_vest; case 458: o->imm = 5; return O_vest;
        case 0: case 64: case 384: case 512: case 576: case 640: case 768: case 832: case 896: case 1024: case 1088: case 1408: case 1536: case 1600: case 1664: case 1792: case 1856: case 1920:
        case 2: case 66: case 130: case 258: case 322: case 386: case 514: case 578: case 642: case 770: case 834: case 898: case 1026: case 1090: case 1154: case 1282: case 1346: case 1410:
        case 4: case 68: case 132: case 260: case 324: case 452: case 516: case 580: case 708: case 772: case 836: case 1540: case 1604: case 8: case 72: case 264: case 328: case 520: case 584: case 776: case 840:
        case 1544: case 1800: case 1608: case 1672: case 1928: case 522: case 586: case 650: case 714: case 778: case 906: case 12: case 76: case 268: case 332: case 1036: case 1100:
        case 14: case 78: case 142: case 206: case 270: case 334: case 398: case 462: case 526: case 590: case 654: case 718: case 782: case 846: case 974: return O_vmisc; }
        return O_illegal; }
    case 31: break;
    default: return O_illegal; }
    /* primary opcode 31 */
#define LSX(name) RET(name, rt, r0, rb, 0, 0)
#define LSUX(name) RET(name, rt, ra, rb, 0, 0)
    switch (x10) {
    case 0: if (w >> 21 & 1) RET(cmpd, rt >> 2, ra, rb, 0, 0); else RET(cmpw, rt >> 2, ra, rb, 0, 0);
    case 32: if (w >> 21 & 1) RET(cmpld, rt >> 2, ra, rb, 0, 0); else RET(cmplw, rt >> 2, ra, rb, 0, 0);
    case 4: RET(tw, rt, ra, rb, 0, 0);
    case 68: RET(td, rt, ra, rb, 0, 0);
    case 28: RETRC(and, ra, rt, rb, 0, 0); case 60: RETRC(andc, ra, rt, rb, 0, 0); case 412: RETRC(orc, ra, rt, rb, 0, 0); case 316: RETRC(xor, ra, rt, rb, 0, 0);
    case 444: if (rt == rb && !rc) { if (rt == ra) RET(nop, 0, 0, 0, 0, 0); RET(mr, ra, rt, 0, 0, 0); } RETRC(or, ra, rt, rb, 0, 0);
    case 124: RETRC(nor, ra, rt, rb, 0, 0); case 476: RETRC(nand, ra, rt, rb, 0, 0); case 284: RETRC(eqv, ra, rt, rb, 0, 0);
    case 954: RETRC(extsb, ra, rt, 0, 0, 0); case 922: RETRC(extsh, ra, rt, 0, 0, 0); case 986: RETRC(extsw, ra, rt, 0, 0, 0); case 26: RETRC(cntlzw, ra, rt, 0, 0, 0); case 58: RETRC(cntlzd, ra, rt, 0, 0, 0);
    case 24: RETRC(slw, ra, rt, rb, 0, 0); case 536: RETRC(srw, ra, rt, rb, 0, 0); case 792: RETRC(sraw, ra, rt, rb, 0, 0); case 824: RETRC(srawi, ra, rt, 0, rb, 0);
    case 27: RETRC(sld, ra, rt, rb, 0, 0); case 539: RETRC(srd, ra, rt, rb, 0, 0); case 794: RETRC(srad, ra, rt, rb, 0, 0); case 826: case 827: RETRC(sradi, ra, rt, 0, rb | (w >> 1 & 1) << 5, 0);
    case 23: LSX(lwzx); case 55: LSUX(lwzux); case 87: LSX(lbzx); case 119: LSUX(lbzux); case 279: LSX(lhzx); case 311: LSUX(lhzux); case 343: LSX(lhax); case 375: LSUX(lhaux);
    case 341: LSX(lwax); case 373: LSUX(lwaux); case 21: LSX(ldx); case 53: LSUX(ldux); case 151: LSX(stwx); case 183: LSUX(stwux); case 215: LSX(stbx); case 247: LSUX(stbux);
    case 407: LSX(sthx); case 439: LSUX(sthux); case 149: LSX(stdx); case 181: LSUX(stdux); case 535: LSX(lfsx); case 567: LSUX(lfsux); case 599: LSX(lfdx); case 631: LSUX(lfdux);
    case 663: LSX(stfsx); case 695: LSUX(stfsux); case 727: LSX(stfdx); case 759: LSUX(stfdux); case 983: LSX(stfiwx);
    case 790: LSX(lhbrx); case 534: LSX(lwbrx); case 532: LSX(ldbrx); case 918: LSX(sthbrx); case 662: LSX(stwbrx); case 660: LSX(stdbrx);
    case 20: LSX(lwarx); case 84: LSX(ldarx); case 150: if (!rc) return O_illegal; LSX(stwcx); case 214: if (!rc) return O_illegal; LSX(stdcx);
    case 597: RET(lsw, rt, r0, 32, 0, rb ? rb : 32); case 533: RET(lsw, rt, r0, rb, 1, 0); case 725: RET(stsw, rt, r0, 32, 0, rb ? rb : 32); case 661: RET(stsw, rt, r0, rb, 1, 0);
    case 6: LSX(lvsl); case 38: LSX(lvsr); case 7: case 39: case 71: case 103: case 359: LSX(lvx); case 135: LSX(stvebx); case 167: LSX(stvehx); case 199: LSX(stvewx); case 231: case 487: LSX(stvx);
    case 519: case 775: LSX(lvlx); case 551: case 807: LSX(lvrx); case 647: case 903: LSX(stvlx); case 679: case 935: LSX(stvrx);
    case 1014: LSX(dcbz);
    case 86: case 54: case 246: case 278: case 982: case 598: case 854: case 342: case 374: case 822: RET(nop, 0, 0, 0, 0, 0);
    case 19: if (w >> 20 & 1) RET(mfocrf, rt, 0, 0, 0, w >> 12 & 255); RET(mfcr, rt, 0, 0, 0, 0);
    case 144: RET(mtcrf, 0, rt, 0, 0, w >> 12 & 255);
    case 339: case 371: { u32 s = ra | rb << 5; if (s == 8) RET(mflr, rt, 0, 0, 0, 0); if (s != 1 && s != 9 && s != 256 && s != 268 && s != 269 && s != 259) return O_illegal; RET(mfspr, rt, 0, 0, 0, s); }
    case 467: { u32 s = ra | rb << 5; if (s == 8) RET(mtlr, 0, rt, 0, 0, 0); if (s == 9) RET(mtctr, 0, rt, 0, 0, 0); if (s != 1 && s != 256) return O_illegal; RET(mtspr, 0, rt, 0, 0, s); }
    case 512: RET(mcrxr, rt >> 2, 0, 0, 0, 0); }
    if (w >> 10 & 1) switch (x10 & 0x1ff) {                              /* arithmetic with overflow bit: one common slow handler */
    case 8: case 10: case 40: case 104: case 136: case 138: case 200: case 202: case 232: case 233: case 234: case 235: case 266: case 457: case 459: case 489: case 491: RET(xooe, rt, ra, rb, rc, x10 & 0x1ff); }
    switch (x10) {
    case 266: RETRC(add, rt, ra, rb, 0, 0); case 40: RETRC(subf, rt, ra, rb, 0, 0); case 10: RETRC(addc, rt, ra, rb, 0, 0); case 8: RETRC(subfc, rt, ra, rb, 0, 0); case 138: RETRC(adde, rt, ra, rb, 0, 0); case 136: RETRC(subfe, rt, ra, rb, 0, 0);
    case 202: RETRC(addze, rt, ra, 0, 0, 0); case 234: RETRC(addme, rt, ra, 0, 0, 0); case 200: RETRC(subfze, rt, ra, 0, 0, 0); case 232: RETRC(subfme, rt, ra, 0, 0, 0); case 104: RETRC(neg, rt, ra, 0, 0, 0);
    case 235: RETRC(mullw, rt, ra, rb, 0, 0); case 233: RETRC(mulld, rt, ra, rb, 0, 0); case 75: RETRC(mulhw, rt, ra, rb, 0, 0); case 11: RETRC(mulhwu, rt, ra, rb, 0, 0); case 73: RETRC(mulhd, rt, ra, rb, 0, 0); case 9: RETRC(mulhdu, rt, ra, rb, 0, 0);
    case 491: RETRC(divw, rt, ra, rb, 0, 0); case 459: RETRC(divwu, rt, ra, rb, 0, 0); case 489: RETRC(divd, rt, ra, rb, 0, 0); case 457: RETRC(divdu, rt, ra, rb, 0, 0); }
    return O_illegal;
}
static const void *const *labtab[3]; static const char *labbase[3];
static void decode(cpu *C, insn *ip)
{
    u32 pc = PC(ip), k; int op;
    if (pc == RETADDR) op = O_retstop;
    else if (!(pf[pc >> 12] & PF_MAP)) op = O_nocode;
    else {
        if (!(pf[pc >> 12] & PF_CODE)) pf[pc >> 12] |= PF_CODE | PF_W;
        if (!codepages[pc >> 12]) { codepages[pc >> 12] = 1; if (ncp == ccp) cplist = realloc(cplist, (ccp = ccp ? 2 * ccp : 1024) * 4); cplist[ncp++] = pc >> 12; }
        if (nhooks && (k = hkhash[hkslot(pc)]) && C->rehook != pc + 1) { op = O_hook; ip->imm = k - 1; } else op = decode1(C, pc, be32(mem + pc), ip); }
    ip->h = (const char *)labtab[C->mode][op] - labbase[C->mode];
}

/* ------------------------------------------------------------------------------------------------ 4 rare instructions as functions */
static inline u32 cr0of(cpu *C, u64 v) { return ((i64)v < 0 ? 8 : v ? 4 : 2) | C->so; }
static NOINL void xooe(cpu *C, insn *ip)                                /* add, subtract, multiply, divide with OE = 1 */
{
    u64 a = C->r[ip->a], b = C->r[ip->b], r = 0, x, y; int ov = 0, ci = C->ca; u32 op = ip->imm;
    switch (op) {
    case 235: { i64 p = (i64)(i32)a * (i32)b; r = p; ov = p != (i32)p; break; }
    case 233: { __int128 p = (__int128)(i64)a * (i64)b; r = p; ov = p != (i64)p; break; }
    case 491: { i32 m = a, n = b; ov = !n || (m == INT32_MIN && n == -1); r = ov ? 0 : (u32)(m / n); break; }
    case 459: { ov = !(u32)b; r = ov ? 0 : (u32)a / (u32)b; break; }
    case 489: { ov = !b || ((i64)a == INT64_MIN && (i64)b == -1); r = ov ? 0 : (i64)a / (i64)b; break; }
    case 457: { ov = !b; r = ov ? 0 : a / b; break; }
    default:                                                            /* all the others are x + y + carry */
        x = op == 8 || op == 40 || op == 104 || op == 136 || op == 200 || op == 232 ? ~a : a;
        y = op == 104 || op == 200 || op == 202 ? 0 : op == 232 || op == 234 ? ~0ull : b;
        if (op == 8 || op == 40 || op == 104) ci = 1; else if (op == 10 || op == 266) ci = 0;
        { u128 s = (u128)x + y + ci; r = s; ov = (~(x ^ y) & (x ^ r)) >> 63; if (op != 266 && op != 40 && op != 104) C->ca = s >> 64; } }
    C->ov = ov; C->so |= ov; C->r[ip->d] = r; if (ip->c) C->cr[0] = cr0of(C, r);
}
static u32 getcr(cpu *C) { u32 x = 0; for (int i = 0; i < 8; i++) x = x << 4 | C->cr[i]; return x; }
static void setcr(cpu *C, u32 x, u32 fxm) { for (int i = 0; i < 8; i++) if (fxm >> (7 - i) & 1) C->cr[i] = x >> (28 - 4 * i) & 15; }
static inline u32 crbit(cpu *C, u32 i) { return C->cr[i >> 2] >> (3 - (i & 3)) & 1; }
static NOINL void crop(cpu *C, insn *ip)                                /* imm = truth table: result for (a,b) = (0,0) bit 0, (0,1) bit 1, (1,0) bit 2, (1,1) bit 3 */
{
    u32 v = (u32)ip->imm >> (crbit(C, ip->a) * 2 + crbit(C, ip->b)) & 1, m = 8 >> (ip->d & 3); C->cr[ip->d >> 2] = v ? C->cr[ip->d >> 2] | m : C->cr[ip->d >> 2] & ~m;
}
static u64 timebase(cpu *C, insn *ip)
{
    if (C->tbmode == 1) return C->tb + (C->n + (ip - C->seg)) / 40;
    if (C->tbmode == 2) return C->tb + (u64)(C->cyc / 40.1);
    return C->tb += C->tbstep;
}
static NOINL void mfspr(cpu *C, insn *ip)
{
    u64 v = 0;
    switch (ip->imm) { case 1: v = C->so << 31 | C->ov << 30 | C->ca << 29 | C->xcnt; break; case 9: v = C->ctr; break; case 256: v = C->vrsave; break; case 268: v = timebase(C, ip); break; case 269: v = timebase(C, ip) >> 32; break; }
    C->r[ip->d] = v;
}
static NOINL void mtspr(cpu *C, insn *ip)
{
    u64 v = C->r[ip->a]; if (ip->imm == 256) C->vrsave = v; else { C->so = v >> 31 & 1; C->ov = v >> 30 & 1; C->ca = v >> 29 & 1; C->xcnt = v & 127; }
}
static NOINL void mtfs(cpu *C, insn *ip)                                /* mtfsf, mtfsfi, mtfsb1, mtfsb0: only the control bits mean anything here */
{
    u32 m = 0, v = 0;
    if (ip->d == 0) { v = C->f[ip->b].u; for (int i = 0; i < 8; i++) if (ip->imm >> (7 - i) & 1) m |= 0xf0000000u >> 4 * i; }
    else if (ip->d == 1) { int i = ip->imm >> 8; m = 0xf0000000u >> 4 * i; v = (u32)(ip->imm & 15) << (28 - 4 * i); }
    else { m = ip->imm; v = ip->d == 2 ? m : 0; }
    u32 x = ((C->fpscr & ~m) | (v & m)) & 0x9fffffff; if (x & 0x01f80700) x |= 0x20000000;      /* the two sums of the exceptions */
    if ((x >> 29 & 1 & x >> 7) | (x >> 28 & x >> 6 & 1) | (x >> 27 & x >> 5 & 1) | (x >> 26 & x >> 4 & 1) | (x >> 25 & x >> 3 & 1)) x |= 0x40000000;
    C->fpscr = x; setround(C);
}
static int trapcond(u32 to, i64 a, i64 b) { return (to & 16 && a < b) || (to & 8 && a > b) || (to & 4 && a == b) || (to & 2 && (u64)a < (u64)b) || (to & 1 && (u64)a > (u64)b); }
static NOINL u64 sat64(double b, int rn)                                /* fctid: rn = 1 cut off, 0 to nearest, 2 up, 3 down */
{
    if (b != b) return 1ull << 63; if (b >= 9223372036854775808.0) return ~0ull >> 1; if (b < -9223372036854775808.0) return 1ull << 63;
    return rn == 1 ? _mm_cvttsd_si64(_mm_set_sd(b)) : _mm_cvtsd_si64(_mm_set_sd(b));
}
/* fctiw: the upper half is not defined by the architecture; the pattern is the one older PowerPC processors give */
static inline u64 sat32(double b, int rn) { i64 v; if (b != b) v = INT32_MIN; else { v = sat64(b, rn); v = v > INT32_MAX ? INT32_MAX : v < INT32_MIN ? INT32_MIN : v; } return 0xfff8000000000000ull | (u32)v; }

static NOINL void strload(cpu *C, insn *ip)                             /* lswi, lswx */
{
    u64 ea = C->r[ip->a] + C->r[ip->b]; int n = ip->c ? C->xcnt : ip->imm, r = ip->d; if (!ip->c) ea = C->r[ip->a];
    for (int i = 0; i < n; i++) { u32 v = ldslow(C, ea + i, 1); if (!(i & 3)) C->r[r] = 0; C->r[r] |= (u64)v << (24 - 8 * (i & 3)); if ((i & 3) == 3) r = (r + 1) & 31; }
}
static NOINL void wipe(cpu *C)                                          /* option cleanstack: after a return everything below the stack pointer (and the 288 bytes a leaf may use there) is dead: zeros instead of leftovers */
{
    static const u8 zero[4096]; u32 a = C->low, e = C->r[1]; C->low = e; if (a >= e || e - a > 1u << 16) return;                    /* further away = another stack (version 19 runs a part of the scene 96 KB below) */
    for (a -= a > 288 ? 288 : a; a < e; ) { u32 k = 4096 - (a & 4095); if (k > e - a) k = e - a; if (pf[a >> 12] & PF_MAP) wrblk(C, a, zero, k); a += k; }
}
static NOINL void strstore(cpu *C, insn *ip)
{
    u64 ea = C->r[ip->a] + C->r[ip->b]; int n = ip->c ? C->xcnt : ip->imm, r = ip->d; if (!ip->c) ea = C->r[ip->a];
    for (int i = 0; i < n; i++) { stslow(C, ea + i, 1, C->r[r] >> (24 - 8 * (i & 3)) & 255); if ((i & 3) == 3) r = (r + 1) & 31; }
}

/* ---- vectors ---- */
static const u8 shtab[48] = { 128,128,128,128,128,128,128,128,128,128,128,128,128,128,128,128, 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15, 128,128,128,128,128,128,128,128,128,128,128,128,128,128,128,128 };
#define SHL(x, n) _mm_shuffle_epi8(x, _mm_loadu_si128((const __m128i *)(shtab + 16 - (n))))          /* n bytes towards the first element, zeros behind */
#define SHR16(x, n) _mm_shuffle_epi8(x, _mm_loadu_si128((const __m128i *)(shtab + 32 - (n))))        /* the first n bytes, moved to the end */
#define REV _mm_set_epi8(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15)
static inline __m128 fz(cpu *C, __m128 x)                               /* numbers below the normal range become zero with the same sign */
{
    __m128i i = _mm_castps_si128(x), z = _mm_cmpeq_epi32(_mm_and_si128(i, _mm_set1_epi32(0x7f800000)), _mm_setzero_si128());
    return _mm_castsi128_ps(_mm_andnot_si128(_mm_and_si128(z, C->njm.m), i));
}
static inline int anynan(__m128 r) { return _mm_movemask_ps(_mm_cmpunord_ps(r, r)); }
static NOINL __m128 vnan(__m128 r, __m128 a, __m128 b, __m128 c)        /* same rule as nanof, for every element */
{
    vr R = { .f = r }, A = { .f = a }, B = { .f = b }, K = { .f = c };
    for (int i = 0; i < 4; i++) if (R.s[i] != R.s[i]) R.w[i] = A.s[i] != A.s[i] ? A.w[i] | 0x400000 : B.s[i] != B.s[i] ? B.w[i] | 0x400000 : K.s[i] != K.s[i] ? K.w[i] | 0x400000 : 0x7fc00000;
    return R.f;
}
#define NEAREST(C, stmt) do { if (unlikely((C)->fpscr & 3)) { u32 cs_ = _mm_getcsr(); _mm_setcsr(cs_ & ~0x6000); stmt; _mm_setcsr(cs_); } else { stmt; } } while (0)
static inline i32 satsw(cpu *C, i64 v) { if (v > INT32_MAX) { C->sat = 1; return INT32_MAX; } if (v < INT32_MIN) { C->sat = 1; return INT32_MIN; } return v; }
static inline u32 satuw(cpu *C, i64 v) { if (v > 0xffffffffll) { C->sat = 1; return ~0u; } if (v < 0) { C->sat = 1; return 0; } return v; }
static inline i32 sat16(cpu *C, i64 v, i32 lo, i32 hi) { if (v > hi) { C->sat = 1; return hi; } if (v < lo) { C->sat = 1; return lo; } return v; }
static u32 tosx(cpu *C, float x, int sc)                                /* vctsxs, one element */
{
    double v = ldexp(x, sc); if (v != v) return 0; if (v >= 2147483648.0) { C->sat = 1; return 0x7fffffff; } if (v <= -2147483648.0) { C->sat = 1; return 0x80000000; } return (i32)v;
}
static u32 toux(cpu *C, float x, int sc)
{
    double v = ldexp(x, sc); if (v != v) return 0; if (v >= 4294967296.0) { C->sat = 1; return ~0u; } if (v <= -1.0) { C->sat = 1; return 0; } return v < 0 ? 0 : (u32)v;
}
static void cr6(cpu *C, __m128i r) { u32 k = _mm_movemask_epi8(r); C->cr[6] = (k == 0xffff ? 8 : 0) | (k == 0 ? 2 : 0); }
static NOINL void vmisc(cpu *C, insn *ip)
{
    vr A = C->v[ip->a], B = C->v[ip->b], K = C->v[ip->c], R; int i, sh; u32 x = ip->imm; R.m = _mm_setzero_si128();
#define ALL(n, stmt) for (i = 0; i < n; i++) { stmt; } break
#define SATV(rr, ww) { R.m = rr; if (_mm_movemask_epi8(_mm_cmpeq_epi8(R.m, ww)) != 0xffff) C->sat = 1; } break
#define CMP(e) R.m = e; if (ip->c) cr6(C, R.m); break
    switch (x) {
    case 0: R.m = _mm_add_epi8(A.m, B.m); break;
    case 64: R.m = _mm_add_epi16(A.m, B.m); break;
    case 384: ALL(4, R.w[i] = (u32)(A.w[i] + B.w[i]) < A.w[i]);
    case 512: SATV(_mm_adds_epu8(A.m, B.m), _mm_add_epi8(A.m, B.m));
    case 576: SATV(_mm_adds_epu16(A.m, B.m), _mm_add_epi16(A.m, B.m));
    case 640: ALL(4, R.w[i] = satuw(C, (i64)A.w[i] + B.w[i]));
    case 768: SATV(_mm_adds_epi8(A.m, B.m), _mm_add_epi8(A.m, B.m));
    case 832: SATV(_mm_adds_epi16(A.m, B.m), _mm_add_epi16(A.m, B.m));
    case 896: ALL(4, R.sw[i] = satsw(C, (i64)A.sw[i] + B.sw[i]));
    case 1024: R.m = _mm_sub_epi8(A.m, B.m); break;
    case 1088: R.m = _mm_sub_epi16(A.m, B.m); break;
    case 1408: ALL(4, R.w[i] = A.w[i] >= B.w[i]);
    case 1536: SATV(_mm_subs_epu8(A.m, B.m), _mm_sub_epi8(A.m, B.m));
    case 1600: SATV(_mm_subs_epu16(A.m, B.m), _mm_sub_epi16(A.m, B.m));
    case 1664: ALL(4, R.w[i] = satuw(C, (i64)A.w[i] - B.w[i]));
    case 1792: SATV(_mm_subs_epi8(A.m, B.m), _mm_sub_epi8(A.m, B.m));
    case 1856: SATV(_mm_subs_epi16(A.m, B.m), _mm_sub_epi16(A.m, B.m));
    case 1920: ALL(4, R.sw[i] = satsw(C, (i64)A.sw[i] - B.sw[i]));
    case 2: R.m = _mm_max_epu8(A.m, B.m); break; case 66: R.m = _mm_max_epu16(A.m, B.m); break; case 130: R.m = _mm_max_epu32(A.m, B.m); break;
    case 258: R.m = _mm_max_epi8(A.m, B.m); break; case 322: R.m = _mm_max_epi16(A.m, B.m); break; case 386: R.m = _mm_max_epi32(A.m, B.m); break;
    case 514: R.m = _mm_min_epu8(A.m, B.m); break; case 578: R.m = _mm_min_epu16(A.m, B.m); break; case 642: R.m = _mm_min_epu32(A.m, B.m); break;
    case 770: R.m = _mm_min_epi8(A.m, B.m); break; case 834: R.m = _mm_min_epi16(A.m, B.m); break; case 898: R.m = _mm_min_epi32(A.m, B.m); break;
    case 1026: R.m = _mm_avg_epu8(A.m, B.m); break; case 1090: R.m = _mm_avg_epu16(A.m, B.m); break; case 1154: ALL(4, R.w[i] = ((u64)A.w[i] + B.w[i] + 1) >> 1);
    case 1282: ALL(16, R.sb[i] = (A.sb[i] + B.sb[i] + 1) >> 1); case 1346: ALL(8, R.sh[i] = (A.sh[i] + B.sh[i] + 1) >> 1); case 1410: ALL(4, R.sw[i] = ((i64)A.sw[i] + B.sw[i] + 1) >> 1);
    case 4: ALL(16, sh = B.b[i] & 7; R.b[i] = A.b[i] << sh | A.b[i] >> (8 - sh)); case 68: ALL(8, sh = B.h[i] & 15; R.h[i] = A.h[i] << sh | A.h[i] >> (16 - sh)); case 132: ALL(4, sh = B.w[i] & 31; R.w[i] = A.w[i] << sh | A.w[i] >> (-sh & 31));
    case 260: ALL(16, R.b[i] = A.b[i] << (B.b[i] & 7)); case 324: ALL(8, R.h[i] = A.h[i] << (B.h[i] & 15)); case 516: ALL(16, R.b[i] = A.b[i] >> (B.b[i] & 7)); case 580: ALL(8, R.h[i] = A.h[i] >> (B.h[i] & 15));
    case 772: ALL(16, R.sb[i] = A.sb[i] >> (B.b[i] & 7)); case 836: ALL(8, R.sh[i] = A.sh[i] >> (B.h[i] & 15));
    case 452: R.q = A.q << (B.b[0] & 7); break; case 708: R.q = A.q >> (B.b[0] & 7); break;
    case 1036: R.q = A.q << (B.b[0] >> 3 & 15) * 8; break; case 1100: R.q = A.q >> (B.b[0] >> 3 & 15) * 8; break;
    case 1540: R.w[0] = C->nj << 16 | C->sat; break;
    case 1604: C->nj = B.w[0] >> 16 & 1; C->sat = B.w[0] & 1; C->njm.m = _mm_set1_epi32(C->nj ? 0x7fffffff : 0); return;
    /* the odd elements of the PowerPC are the even ones here */
    case 8: ALL(8, R.h[i] = A.b[2 * i] * B.b[2 * i]); case 72: ALL(4, R.w[i] = (u32)A.h[2 * i] * B.h[2 * i]); case 264: ALL(8, R.sh[i] = A.sb[2 * i] * B.sb[2 * i]); case 328: ALL(4, R.sw[i] = A.sh[2 * i] * B.sh[2 * i]);
    case 520: ALL(8, R.h[i] = A.b[2 * i + 1] * B.b[2 * i + 1]); case 584: ALL(4, R.w[i] = (u32)A.h[2 * i + 1] * B.h[2 * i + 1]); case 776: ALL(8, R.sh[i] = A.sb[2 * i + 1] * B.sb[2 * i + 1]); case 840: ALL(4, R.sw[i] = A.sh[2 * i + 1] * B.sh[2 * i + 1]);
    case 1544: ALL(4, R.w[i] = satuw(C, (i64)A.b[4 * i] + A.b[4 * i + 1] + A.b[4 * i + 2] + A.b[4 * i + 3] + B.w[i])); case 1800: ALL(4, R.sw[i] = satsw(C, (i64)A.sb[4 * i] + A.sb[4 * i + 1] + A.sb[4 * i + 2] + A.sb[4 * i + 3] + B.sw[i]));
    case 1608: ALL(4, R.sw[i] = satsw(C, (i64)A.sh[2 * i] + A.sh[2 * i + 1] + B.sw[i]));
    case 1672: R.sw[2] = satsw(C, (i64)A.sw[3] + A.sw[2] + B.sw[2]); R.sw[0] = satsw(C, (i64)A.sw[1] + A.sw[0] + B.sw[0]); break;
    case 1928: R.sw[0] = satsw(C, (i64)A.sw[3] + A.sw[2] + A.sw[1] + A.sw[0] + B.sw[0]); break;
    case 32: ALL(8, R.sh[i] = sat16(C, (A.sh[i] * B.sh[i] >> 15) + K.sh[i], -32768, 32767)); case 33: ALL(8, R.sh[i] = sat16(C, ((A.sh[i] * B.sh[i] + 0x4000) >> 15) + K.sh[i], -32768, 32767));
    case 34: ALL(8, R.h[i] = (u32)A.h[i] * B.h[i] + K.h[i]);
    case 36: ALL(16, R.w[i / 4] = (i & 3 ? R.w[i / 4] : K.w[i / 4]) + A.b[i] * B.b[i]); case 37: ALL(16, R.w[i / 4] = (i & 3 ? R.w[i / 4] : K.w[i / 4]) + A.sb[i] * B.b[i]);
    case 38: ALL(4, R.w[i] = K.w[i] + (u32)A.h[2 * i] * B.h[2 * i] + (u32)A.h[2 * i + 1] * B.h[2 * i + 1]); case 39: ALL(4, R.w[i] = satuw(C, (i64)K.w[i] + (i64)A.h[2 * i] * B.h[2 * i] + (i64)A.h[2 * i + 1] * B.h[2 * i + 1]));
    case 40: ALL(4, R.w[i] = K.w[i] + (u32)(A.sh[2 * i] * B.sh[2 * i]) + (u32)(A.sh[2 * i + 1] * B.sh[2 * i + 1])); case 41: ALL(4, R.sw[i] = satsw(C, (i64)K.sw[i] + A.sh[2 * i] * B.sh[2 * i] + (i64)(A.sh[2 * i + 1] * B.sh[2 * i + 1])));
    case 12: R.m = _mm_unpackhi_epi8(B.m, A.m); break; case 76: R.m = _mm_unpackhi_epi16(B.m, A.m); break; case 268: R.m = _mm_unpacklo_epi8(B.m, A.m); break; case 332: R.m = _mm_unpacklo_epi16(B.m, A.m); break;
    case 14: ALL(16, R.b[i] = i < 8 ? B.h[i] : A.h[i - 8]); case 78: ALL(8, R.h[i] = i < 4 ? B.w[i] : A.w[i - 4]);
    case 142: ALL(16, R.b[i] = sat16(C, i < 8 ? B.h[i] : A.h[i - 8], 0, 255)); case 206: ALL(8, R.h[i] = sat16(C, i < 4 ? B.w[i] : A.w[i - 4], 0, 65535));
    case 270: ALL(16, R.b[i] = sat16(C, i < 8 ? B.sh[i] : A.sh[i - 8], 0, 255)); case 334: ALL(8, R.h[i] = sat16(C, i < 4 ? B.sw[i] : A.sw[i - 4], 0, 65535));
    case 398: ALL(16, R.b[i] = sat16(C, i < 8 ? B.sh[i] : A.sh[i - 8], -128, 127)); case 462: ALL(8, R.h[i] = sat16(C, i < 4 ? B.sw[i] : A.sw[i - 4], -32768, 32767));
    case 526: ALL(8, R.sh[i] = B.sb[i + 8]); case 590: ALL(4, R.sw[i] = B.sh[i + 4]); case 654: ALL(8, R.sh[i] = B.sb[i]); case 718: ALL(4, R.sw[i] = B.sh[i]);
    case 782: ALL(8, u32 p = i < 4 ? B.w[i] : A.w[i - 4]; R.h[i] = (p >> 24 & 1) << 15 | (p >> 19 & 31) << 10 | (p >> 11 & 31) << 5 | (p >> 3 & 31));
    case 846: case 974: ALL(4, u32 p = B.h[x == 846 ? i + 4 : i]; R.w[i] = (p >> 15 ? 0xff000000u : 0) | (p >> 10 & 31) << 16 | (p >> 5 & 31) << 8 | (p & 31));
    case 522: R.f = _mm_round_ps(fz(C, B.f), 8); if (anynan(R.f)) R.f = vnan(R.f, B.f, B.f, B.f); break;
    case 586: R.f = _mm_round_ps(fz(C, B.f), 11); if (anynan(R.f)) R.f = vnan(R.f, B.f, B.f, B.f); break;
    case 650: R.f = _mm_round_ps(fz(C, B.f), 10); if (anynan(R.f)) R.f = vnan(R.f, B.f, B.f, B.f); break;
    case 714: R.f = _mm_round_ps(fz(C, B.f), 9); if (anynan(R.f)) R.f = vnan(R.f, B.f, B.f, B.f); break;
    case 778: NEAREST(C, for (i = 0; i < 4; i++) R.s[i] = (float)(double)B.w[i] * u2f((127 - ip->a) << 23)); break;
    case 906: B.f = fz(C, B.f); ALL(4, R.w[i] = toux(C, B.s[i], ip->a));
    case 6: CMP(_mm_cmpeq_epi8(A.m, B.m)); case 70: CMP(_mm_cmpeq_epi16(A.m, B.m));
    case 518: CMP(_mm_xor_si128(_mm_cmpeq_epi8(_mm_max_epu8(A.m, B.m), B.m), _mm_set1_epi8(-1))); case 582: CMP(_mm_xor_si128(_mm_cmpeq_epi16(_mm_max_epu16(A.m, B.m), B.m), _mm_set1_epi8(-1)));
    case 774: CMP(_mm_cmpgt_epi8(A.m, B.m)); case 838: CMP(_mm_cmpgt_epi16(A.m, B.m));
    case 966: { A.f = fz(C, A.f); B.f = fz(C, B.f); for (i = 0; i < 4; i++) R.w[i] = (A.s[i] <= B.s[i] ? 0 : 0x80000000u) | (A.s[i] >= -B.s[i] ? 0 : 0x40000000u);
        if (ip->c) C->cr[6] = _mm_testz_si128(R.m, R.m) ? 2 : 0; break; }
    default: quitrun(C, ST_ILLEGAL, "vector instruction %u is missing in the interpreter", x); }
    C->v[ip->d] = R;
}
static NOINL void vest(cpu *C, insn *ip) { vr B = C->v[ip->b], R; int k = ip->imm; B.f = fz(C, B.f); for (int i = 0; i < 4; i++) R.w[i] = e_vec(k, B.w[i]); C->v[ip->d] = R; }

/* the estimate instructions: out of the table of the real processor when there is one (it holds one or two powers of two, the others follow by scaling), otherwise the correctly rounded value */
static double e_fres(double b)
{
    if (b != b) return quiet(b); u64 u = d2u(b); int e = u >> 52 & 0x7ff; u32 v;
    if (e == 0x7ff) return u2d(u & 1ull << 63); if (!(u << 1)) return u2d((u & 1ull << 63) | 0x7ff0000000000000ull);
    if (e && tabget(0, 0x3f800000 | (u32)(u >> 29 & 0x7fffff), &v)) return (double)(float)copysign(ldexp(u2d((u64)v << 32), 1023 - e), b);
    return (double)(float)(1.0 / b);
}
static double e_frsqrte(double b)
{
    if (b != b) return quiet(b); if (b == 0) return u2d((d2u(b) & 1ull << 63) | 0x7ff0000000000000ull); if (b < 0) return u2d(0x7ff8000000000000ull); if (isinf(b)) return 0;
    u64 u = d2u(b); int e = (int)(u >> 52 & 0x7ff) - 1023; u32 v; if (e > -1023 && tabget(1, 0x3f800000 + ((u32)(e & 1) << 23) + (u32)(u >> 29 & 0x7fffff), &v)) return ldexp(u2d((u64)v << 32), -((e - (e & 1)) / 2));
    return 1.0 / sqrt(b);
}
static u32 scalef32(u32 v, int d) { int e = (int)(v >> 23 & 255) + d; return e >= 255 ? (v & 0x80000000) | 0x7f800000 : e <= 0 ? v & 0x80000000 : (v & 0x807fffff) | (u32)e << 23; }      /* times 2^d, too small = 0 */
static u32 e_vec(int k, u32 x)
{
    float f = u2f(x), r; if (f != f) return x | 0x400000; u32 v, m = x & 0x7fffff, s = x & 0x80000000; int e = (int)(x >> 23 & 255) - 127;
    switch (k) {
    case 2: if (!(x << 1)) return s | 0x7f800000; if (e == 128) return s; if (e > -127 && tabget(2, 0x3f800000 | m, &v)) return scalef32(v, -e) | s; r = 1.0f / f; break;
    case 3: if (!(x << 1)) return s | 0x7f800000; if (f < 0) return 0x7fc00000; if (e == 128) return 0; if (e > -127 && tabget(3, 0x3f800000 + ((u32)(e & 1) << 23) + m, &v)) return scalef32(v, -((e - (e & 1)) / 2)); r = (float)(1.0 / sqrt(f)); break;
    case 4: if (f >= 128) return 0x7f800000; if (f < -127) return 0; if (tabget(4, x, &v)) return v; { double n = floor(f); if (tabget(4, 0x3f800000 | ((u32)((f - n) * 8388608.0) & 0x7fffff), &v)) return scalef32(v, (int)n - 1); } r = (float)exp2(f); break;
    default: if (!(x << 1)) return 0xff800000; if (f < 0) return 0x7fc00000; if (e == 128) return x; if (tabget(5, x, &v)) return v;
        if (est[5].n) { int q = 0, w = 999; for (u32 i = 0; i < est[5].n; i++) { int g = (int)(est[5].r[i].x0 >> 23) - 127; if (abs(g - e) < w) { w = abs(g - e); q = g; } } if (tabget(5, (u32)(q + 127) << 23 | m, &v)) return f2u(u2f(v) + (e - q)); }
        r = (float)log2(f); }
    x = f2u(r); return x & 0x7f800000 ? x : x & 0x80000000;
}

/* ------------------------------------------------------------------------------------------------ 5 counters and call stack */
typedef struct { u32 fn, active; u64 calls, incl, n0; double cinc, c0; } fnrec;
typedef struct { u32 site, fn; u64 calls, incl; double cinc; } edgerec;
typedef struct { u32 ret, tail, f, e; u64 n0; double c0; } frame;
static fnrec *fr; static edgerec *er; static u32 nfr, cfr, ner, cer; static u32 *frh, *erh; static u32 frhn, erhn;       /* records and their hash tables (index + 1) */
static frame *cs; static u32 ncs, ccs;
/* cost model, per instruction: cycles, events, what the cycles were spent with: turn of the thread / latency of instructions / load that hits the first cache / unit busy, queue full, microcode, sync / taken branch / wrongly predicted
   branch / program text not in the first cache / data out of the second cache / out of memory / page not among the last 64 / store shortly before a load /
   page table entry not among 1024 / sync, lwarx, stwcx. / integer result used as address / compare of the vector/floating point unit before a branch */
enum { W_BASE, W_DEP, W_LD, W_UNIT, W_JUMP, W_WRONG, W_L1I, W_L2, W_MEM, W_ERAT, W_LHS, W_TLB, W_SYNC, W_AGEN, W_CRV, W_COUNT };
typedef struct { double cyc; u32 l1i, l1d, l2, erat, br, lhs, tlb; float why[W_COUNT]; } costrec;
static u32 hh(u64 k) { k *= 0x9e3779b97f4a7c15ull; return k >> 32; }
static u32 fnget(u32 fn)
{
    if (nfr * 2 >= frhn) { frhn = frhn ? frhn * 2 : 4096; frh = realloc(frh, frhn * 4); memset(frh, 0, frhn * 4); for (u32 i = 0; i < nfr; i++) { u32 k = hh(fr[i].fn) & (frhn - 1); while (frh[k]) k = (k + 1) & (frhn - 1); frh[k] = i + 1; } }
    u32 k = hh(fn) & (frhn - 1); while (frh[k] && fr[frh[k] - 1].fn != fn) k = (k + 1) & (frhn - 1);
    if (!frh[k]) { if (nfr == cfr) fr = realloc(fr, (cfr = cfr ? 2 * cfr : 1024) * sizeof *fr); memset(&fr[nfr], 0, sizeof *fr); fr[nfr].fn = fn; frh[k] = ++nfr; }
    return frh[k] - 1;
}
static u32 edget(u32 site, u32 fn)
{
    u64 key = (u64)site << 32 | fn;
    if (ner * 2 >= erhn) { erhn = erhn ? erhn * 2 : 4096; erh = realloc(erh, erhn * 4); memset(erh, 0, erhn * 4); for (u32 i = 0; i < ner; i++) { u32 k = hh((u64)er[i].site << 32 | er[i].fn) & (erhn - 1); while (erh[k]) k = (k + 1) & (erhn - 1); erh[k] = i + 1; } }
    u32 k = hh(key) & (erhn - 1); while (erh[k] && (er[erh[k] - 1].site != site || er[erh[k] - 1].fn != fn)) k = (k + 1) & (erhn - 1);
    if (!erh[k]) { if (ner == cer) er = realloc(er, (cer = cer ? 2 * cer : 1024) * sizeof *er); memset(&er[ner], 0, sizeof *er); er[ner].site = site; er[ner].fn = fn; erh[k] = ++ner; }
    return erh[k] - 1;
}
static NOINL void callpush(cpu *C, u32 site, u32 fn, u32 ret, int tail)
{
    if (tail) { if (!ncs || fr[cs[ncs - 1].f].fn == fn) return; ret = cs[ncs - 1].ret; }     /* a jump to another function: returns to the same place */
    if (ncs == ccs) { if (ccs >= 1 << 22) quitrun(C, ST_HANDLER, "more than 4 million nested calls"); cs = realloc(cs, (ccs = ccs ? 2 * ccs : 1024) * sizeof *cs); }
    u32 f = fnget(fn), e = edget(site, fn); fr[f].calls++; er[e].calls++; if (!fr[f].active++) { fr[f].n0 = C->n; fr[f].c0 = C->cyc; }
    cs[ncs++] = (frame){ ret, tail, f, e, C->n, C->cyc };
}
static void popone(cpu *C)
{
    frame *f = &cs[--ncs]; fnrec *r = &fr[f->f]; if (!--r->active) { r->incl += C->n - r->n0; r->cinc += C->cyc - r->c0; } er[f->e].incl += C->n - f->n0; er[f->e].cinc += C->cyc - f->c0;
}
static NOINL void retpop(cpu *C, u32 to)
{
    u32 i = ncs; while (i && (cs[i - 1].ret != to || cs[i - 1].tail)) i--;
    if (!i) return;                                                     /* somebody else's return address (longjmp and such): leave the stack alone */
    while (ncs >= i) popone(C);
}
static void profclear(void)
{
    if (ent) { madvise(ent, 4ull << 30, MADV_DONTNEED); madvise(lea, 4ull << 30, MADV_DONTNEED); }
    costclear();
    nfr = ner = ncs = 0; if (frhn) memset(frh, 0, frhn * 4); if (erhn) memset(erh, 0, erhn * 4);
}

/* ------------------------------------------------------------------------------------------------ 6 cost model */
/* What an instruction reads and writes, for the cost model: bits */
enum { SA = 1, SB = 2, SD = 4, DD = 8, DA = 16,                         /* integer registers: source a, b, d, target d, a */
       FA = 32, FB = 64, FC = 128, FS = 256, FD_ = 512,                 /* floating point registers */
       VA = 1024, VB = 2048, VC = 4096, VS = 8192, VD = 16384,          /* vector registers */
       K0 = 1 << 15, KD = 1 << 16, KA = 1 << 17, K6 = 1 << 18, XS = 1 << 19, XD = 1 << 20, LS = 1 << 21, LD = 1 << 22, TS = 1 << 23, TD = 1 << 24, KS = 1 << 25, KM = 1 << 26, MR = 1 << 27, MW = 1 << 28 };   /* CR0, CR field d/a, CR6, carry, LR, CTR, whole CR read / written by mask, memory read/write */
enum { U_NONE, U_FX, U_LS, U_BR, U_FP, U_VA, U_VP };                    /* units: integer, load/store, branch + CR logic, FPU, vector arithmetic, vector permute */
#define CLASSES(X) X(nop, U_NONE) X(fx, U_FX) X(fxrc, U_FX) X(cmp, U_FX) X(shift, U_FX) X(srai, U_FX) X(mulli, U_FX) X(mullw, U_FX) X(mulld, U_FX) X(divw, U_FX) X(divd, U_FX) X(ld, U_LS) X(ldmc, U_LS) X(ldmany, U_LS) X(st, U_LS) X(stmany, U_LS) X(lfd, U_LS) X(stfd, U_LS) \
    X(lvx, U_LS) X(stvx, U_LS) X(lvs, U_LS) X(resv, U_LS) X(sync, U_LS) X(isync, U_LS) X(dcbt, U_LS) X(dcbz, U_LS) X(fp, U_FP) X(fmr, U_FP) X(fcmp, U_FP) X(fdiv, U_FP) X(fsqrt, U_FP) X(fpscr, U_FP) \
    X(vs, U_VA) X(vc, U_VA) X(vf, U_VA) X(ve, U_VA) X(vcmpr, U_VA) X(vp, U_VP) X(br, U_BR) X(bc, U_BR) X(blr, U_BR) X(bctr, U_BR) X(cr, U_BR) X(mtlr, U_BR) X(mflr, U_BR) X(mfcr, U_FX) X(mtcrf, U_FX) X(spr, U_FX) X(sc, U_BR) X(trap, U_FX) X(drop, U_LS)
#define X(n, u) K_##n,
enum { CLASSES(X) K_COUNT };
#undef X
#define X(n, u) u,
static const u8 kunit[] = { CLASSES(X) };
#undef X
static struct { u32 fl; u8 k; } cinf[O_COUNT];
static void cg(u8 k, u32 fl, int from, int to, int step) { for (int i = from; i <= to; i += step) { cinf[i].k = k; cinf[i].fl = fl; } }
static void costinit(void)
{
#define ONE(k, f, x) cg(K_##k, f, O_##x, O_##x, 1)
#define BOTH(k, f, x) (cg(K_##k, f, O_##x, O_##x, 1), cg((int)K_##k == K_fx ? K_fxrc : (int)K_##k, (f) | K0, O_##x##_, O_##x##_, 1))
    ONE(nop, 0, nop); ONE(fx, DD, li); ONE(fx, DD | SA, addi); ONE(fx, DD | SA | XD, addic); ONE(fxrc, DD | SA | XD | K0, addic_); ONE(fx, DD | SA | XD, subfic); ONE(mulli, DD | SA, mulli); ONE(fx, DD | SA, ori); ONE(fx, DD | SA, mr); ONE(fx, DD | SA, xori); ONE(fxrc, DD | SA | K0, andi_);
    cg(K_cmp, KD | SA, O_cmpwi, O_cmpldi, 1); cg(K_cmp, KD | SA | SB, O_cmpw, O_cmpld, 1);
    ONE(br, 0, b); ONE(br, LD, bl); ONE(bc, KA, bt); ONE(bc, KA, bf); ONE(bc, TS | TD, bdnz); ONE(bc, TS | TD, bdz); ONE(bc, KS, bcx); ONE(blr, LS, blr); ONE(blr, LS | KS, bclrx); ONE(bctr, TS, bcctr); ONE(bctr, TS | LD, bcctrl); ONE(bctr, TS | KS, bcctrx);
    ONE(sc, 0, sc); ONE(trap, SA | SB, tw); ONE(trap, SA, twi); ONE(trap, SA | SB, td); ONE(trap, SA, tdi);
    ONE(cr, KA | KD, mcrf); ONE(cr, KS | KM, crop); ONE(mfcr, DD | KS, mfcr); ONE(mfcr, DD | KS, mfocrf); ONE(mtcrf, SA | KM, mtcrf); ONE(spr, KD, mcrxr); ONE(spr, DD, mfspr); ONE(spr, SA, mtspr); ONE(mtlr, SA | LD, mtlr); ONE(mflr, DD | LS, mflr); ONE(mtlr, SA | TD, mtctr);
    BOTH(fx, DD | SA, rlwinm); BOTH(fx, DD | SA | SD, rlwimi); BOTH(shift, DD | SA | SB, rlwnm); BOTH(fx, DD | SA, rldm); BOTH(fx, DD | SA, andm); BOTH(fx, DD | SA | SD, rldimi); BOTH(shift, DD | SA | SB, rldc);
    BOTH(fx, DD | SA | SB, add); BOTH(fx, DD | SA | SB, subf); BOTH(fx, DD | SA | SB | XD, addc); BOTH(fx, DD | SA | SB | XD, subfc); BOTH(fx, DD | SA | SB | XS | XD, adde); BOTH(fx, DD | SA | SB | XS | XD, subfe);
    BOTH(fx, DD | SA | XS | XD, addze); BOTH(fx, DD | SA | XS | XD, addme); BOTH(fx, DD | SA | XS | XD, subfze); BOTH(fx, DD | SA | XS | XD, subfme); BOTH(fx, DD | SA, neg);
    BOTH(mullw, DD | SA | SB, mullw); BOTH(mulld, DD | SA | SB, mulld); BOTH(mullw, DD | SA | SB, mulhw); BOTH(mullw, DD | SA | SB, mulhwu); BOTH(mulld, DD | SA | SB, mulhd); BOTH(mulld, DD | SA | SB, mulhdu); BOTH(divw, DD | SA | SB, divw); BOTH(divw, DD | SA | SB, divwu); BOTH(divd, DD | SA | SB, divd); BOTH(divd, DD | SA | SB, divdu); ONE(fxrc, DD | SA | SB | XS | XD, xooe);
    BOTH(fx, DD | SA | SB, and); BOTH(fx, DD | SA | SB, andc); BOTH(fx, DD | SA | SB, or); BOTH(fx, DD | SA | SB, orc); BOTH(fx, DD | SA | SB, xor); BOTH(fx, DD | SA | SB, nor); BOTH(fx, DD | SA | SB, nand); BOTH(fx, DD | SA | SB, eqv);
    BOTH(fx, DD | SA, extsb); BOTH(fx, DD | SA, extsh); BOTH(fx, DD | SA, extsw); BOTH(fx, DD | SA, cntlzw); BOTH(fx, DD | SA, cntlzd);
    BOTH(shift, DD | SA | SB, slw); BOTH(shift, DD | SA | SB, srw); BOTH(shift, DD | SA | SB | XD, sraw); BOTH(srai, DD | SA | XD, srawi); BOTH(shift, DD | SA | SB, sld); BOTH(shift, DD | SA | SB, srd); BOTH(shift, DD | SA | SB | XD, srad); BOTH(srai, DD | SA | XD, sradi);
#define MEM4(k, f, m_) (ONE(k, (f) | SA, m_), ONE(k, (f) | SA | DA, m_##u), ONE(k, (f) | SA | SB, m_##x), ONE(k, (f) | SA | SB | DA, m_##ux))
    MEM4(ld, DD | MR, lbz); MEM4(ld, DD | MR, lhz); MEM4(ldmc, DD | MR, lha); MEM4(ld, DD | MR, lwz); MEM4(ldmc, DD | MR, lwa); MEM4(ld, DD | MR, ld); MEM4(st, SD | MW, stb); MEM4(st, SD | MW, sth); MEM4(st, SD | MW, stw); MEM4(st, SD | MW, std);
    MEM4(lfd, FD_ | MR, lfs); MEM4(lfd, FD_ | MR, lfd); MEM4(stfd, FS | MW, stfs); MEM4(stfd, FS | MW, stfd); ONE(stfd, FS | SA | SB | MW, stfiwx);
    ONE(ld, DD | SA | SB | MR, lhbrx); ONE(ld, DD | SA | SB | MR, lwbrx); ONE(ld, DD | SA | SB | MR, ldbrx); ONE(st, SD | SA | SB | MW, sthbrx); ONE(st, SD | SA | SB | MW, stwbrx); ONE(st, SD | SA | SB | MW, stdbrx);
    ONE(ldmany, SA | MR, lmw); ONE(stmany, SA | MW, stmw); ONE(ldmany, SA | SB | MR, lsw); ONE(stmany, SA | SB | MW, stsw); ONE(resv, DD | SA | SB | MR, lwarx); ONE(resv, DD | SA | SB | MR, ldarx); ONE(resv, SD | SA | SB | K0 | MW, stwcx); ONE(resv, SD | SA | SB | K0 | MW, stdcx); ONE(dcbz, SA | SB | MW, dcbz);
    ONE(fp, FD_ | FA | FB, fadd); ONE(fp, FD_ | FA | FB, fsub); ONE(fp, FD_ | FA | FC, fmul); ONE(fdiv, FD_ | FA | FB, fdiv); ONE(fsqrt, FD_ | FB, fsqrt); cg(K_fp, FD_ | FA | FB | FC, O_fmadd, O_fnmsub, 1);
    ONE(fp, FD_ | FA | FB, fadds); ONE(fp, FD_ | FA | FB, fsubs); ONE(fp, FD_ | FA | FC, fmuls); ONE(fdiv, FD_ | FA | FB, fdivs); ONE(fsqrt, FD_ | FB, fsqrts); cg(K_fp, FD_ | FA | FB | FC, O_fmadds, O_fnmsubs, 1); ONE(fp, FD_ | FB, fres); ONE(fp, FD_ | FB, frsqrte); ONE(fp, FD_ | FA | FB | FC, fsel);
    ONE(fcmp, KD | FA | FB, fcmpu); cg(K_fp, FD_ | FB, O_frsp, O_fcfid, 1); cg(K_fmr, FD_ | FB, O_fmr, O_fnabs, 1); ONE(fpscr, FD_, mffs); ONE(fpscr, FB, mtfs); ONE(fpscr, KD, mcrfs);
    ONE(lvx, VD | SA | SB | MR, lvx); ONE(lvx, VD | SA | SB | MR, lvlx); ONE(lvx, VD | SA | SB | MR, lvrx); ONE(lvs, VD | SA | SB, lvsl); ONE(lvs, VD | SA | SB, lvsr); cg(K_stvx, VS | SA | SB | MW, O_stvlx, O_stvewx, 1); ONE(stvx, VS | SA | SB | MW, stvx);
    ONE(vf, VD | VA | VB, vaddfp); ONE(vf, VD | VA | VB, vsubfp); ONE(vf, VD | VA | VB | VC, vmaddfp); ONE(vf, VD | VA | VB | VC, vnmsubfp); ONE(vs, VD | VA | VB, vmaxfp); ONE(vs, VD | VA | VB, vminfp);
    ONE(vp, VD | VA | VB | VC, vperm); ONE(vp, VD | VA | VB, vsldoi); ONE(vs, VD | VA | VB | VC, vsel); cg(K_vp, VD | VB, O_vspltw, O_vspltb, 1); ONE(vp, VD, vspltis); cg(K_vs, VD | VA | VB, O_vand, O_vnor, 1);
    ONE(vp, VD | VA | VB, vmrghw); ONE(vp, VD | VA | VB, vmrglw); cg(K_vs, VD | VA | VB, O_vadduwm, O_vsraw, 1); cg(K_vs, VD | VA | VB | K6, O_vcmpeqfp, O_vcmpgtsw, 1); ONE(vf, VD | VB, vcfsx); ONE(vf, VD | VB, vctsxs); ONE(ve, VD | VB, vest); ONE(vs, VD | VA | VB, vmisc);
}
typedef struct { u32 fl, w; u8 op, k, d, a, b, c, ns, nd, src[6], dst[3], n, ok, size, mc; i64 imm; } cinsn;     /* op + 256 * n = number of the operation, size = bytes of a load/store, mc = runs out of the microcode memory */      /* decoded once more for the model; registers: 0.. integer (32 = zero), 33.. FPR, 65.. VR, 97.. CR fields, 105 CA, 106 LR, 107 CTR */
enum { G_F = 33, G_V = 65, G_K = 97, G_X = 105, G_L = 106, G_T = 107, G_N = 108 };
static int memsize(u32 w, int k)                                        /* bytes that a load or store moves */
{
    u32 o = w >> 26, x = w >> 1 & 1023;
    if (o != 31) return o == 34 || o == 35 || o == 38 || o == 39 ? 1 : o >= 40 && o <= 45 ? 2 : o == 58 ? (w & 3) == 2 ? 4 : 8 : o == 62 || o == 50 || o == 51 || o == 54 || o == 55 ? 8 : 4;
    if (k == K_lvx) return 16;
    if (k == K_stvx) return x == 135 ? 1 : x == 167 ? 2 : x == 199 ? 4 : 16;
    switch (x) { case 87: case 119: case 215: case 247: return 1; case 279: case 311: case 343: case 375: case 790: case 407: case 439: case 918: return 2;
    case 21: case 53: case 532: case 599: case 631: case 149: case 181: case 660: case 727: case 759: return 8; default: return 4; }
}
static void cdecode(cpu *C, u32 pc, cinsn *q)
{
    insn t; u32 w = be32(mem + pc); memset(q, 0, sizeof *q); memset(&t, 0, sizeof t); q->w = w; q->op = 0; int op = decode1(C, pc, w, &t); q->d = t.d; q->a = t.a; q->b = t.b; q->c = t.c; q->imm = t.imm; u32 f = cinf[op].fl, k = cinf[op].k;
    u32 x10 = w >> 1 & 1023;
    if (op == O_nop && w >> 26 == 31) {                                  /* hints and barriers */
        q->a = w >> 16 & 31 ? w >> 16 & 31 : 32; q->b = w >> 11 & 31;
        if (x10 == 278 || x10 == 246) { k = K_dcbt; f = SA | SB; } else if (x10 == 598) k = w >> 21 & 1 ? K_nop : K_sync; else if (x10 == 86 || x10 == 54 || x10 == 982) { k = x10 == 54 ? K_nop : K_drop; f = SA | SB; } }
    else if (op == O_nop && w >> 26 == 19) k = K_isync;
    if (op == O_vmisc) {
        u32 x = t.imm, x6 = x & 63; f = VD | VA | VB;
        if (x < 64 && x6 >= 32) { f |= VC; k = K_vc; }
        else if (x6 == 6) { f |= K6; k = K_vs; }
        else if (x == 1540) { f = VD; k = K_vs; } else if (x == 1604) { f = VB; k = K_vs; }
        else if (x6 == 8) k = K_vc; else if (x == 522 || x == 586 || x == 650 || x == 714 || x == 778 || x == 906) { f = VD | VB; k = K_vf; }
        else if (x6 == 12 || x6 == 14 || x == 1036 || x == 1100 || x == 452 || x == 708) { k = K_vp; if (x == 526 || x == 590 || x == 654 || x == 718 || x == 846 || x == 974) f = VD | VB; } }
    if ((f & K6) && !q->c) f &= ~K6;
    {   /* microcode: shifts by a register, loads with sign, lmw/stmw/strings, every record form of the integer unit and FPU (andi. and andis. are said to be simple ones: not proved), mtcrf with more than one field */
        u32 o = w >> 26, fm = w >> 12 & 255; q->mc = k == K_shift || k == K_ldmc || k == K_ldmany || k == K_stmany || (k == K_mtcrf && fm & (fm - 1)) || o == 13 || (w & 1 && k != K_resv && (o == 20 || o == 21 || o == 23 || o == 30 || (o == 31 && f & K0) || ((o == 59 || o == 63) && op != O_fcmpu))); }
    q->fl = f; q->k = k; q->op = op & 255; q->n = op >> 8; q->size = memsize(w, k);
#define S_(x) (q->src[q->ns++] = (x))
#define D_(x) (q->dst[q->nd++] = (x))
    if (f & SA && q->a != 32) S_(q->a); if (f & SB && q->b != 32) S_(q->b); if (f & SD) S_(q->d); if (f & FA) S_(G_F + q->a); if (f & FB) S_(G_F + q->b); if (f & FC) S_(G_F + q->c); if (f & FS) S_(G_F + q->d);
    if (f & VA) S_(G_V + q->a); if (f & VB) S_(G_V + q->b); if (f & VC) S_(G_V + q->c); if (f & VS) S_(G_V + q->d); if (f & KA) S_(G_K + q->a); if (f & XS) S_(G_X); if (f & LS) S_(G_L); if (f & TS) S_(G_T);
    if (f & DD) D_(q->d); if (f & FD_) D_(G_F + q->d); if (f & VD) D_(G_V + q->d); if (f & DA) D_(q->a); if (f & K0) D_(G_K); if (f & KD) D_(G_K + q->d); if (f & K6) D_(G_K + 6); if (f & XD) D_(G_X); if (f & LD) D_(G_L); if (f & TD) D_(G_T);
    if (op == O_crop) { S_(G_K + (q->a >> 2)); S_(G_K + (q->b >> 2)); D_(G_K + (q->d >> 2)); } if (op == O_bcx || op == O_bclrx || op == O_bcctrx) if (!(q->b & 16)) S_(G_K + (q->a >> 2));
    if (op == O_mfocrf || op == O_mtcrf) for (int i = 0; i < 8; i++) if (t.imm >> (7 - i) & 1) { if (op == O_mfocrf) { S_(G_K + i); break; } D_(G_K + i); if (q->nd == 3) break; }
}
typedef struct { cinsn i[1024]; costrec c[1024]; } cpg; static cpg *cpage[1 << 20];
static void costforget(u32 page) { if (cpage[page]) memset(cpage[page]->i, 0, sizeof cpage[page]->i); }
static void costclear(void) { for (u32 i = 0; i < 1 << 20; i++) if (cpage[i]) memset(cpage[i]->c, 0, sizeof cpage[i]->c); }
/* All numbers of the model in cycles (3.2 GHz), two sets of them:
   first  = "game": one thread of the running game while the other hardware thread of the processor works too.  F = fitted: these numbers make the model agree with 58,000 recorded program counters of the
            server thread (a whole server frame was run here with the memory of the console; build/wf1/replay/calib*.py).  They contain what the other thread takes away, so many of them are far above the documentation.
   second = "alone": the thread has the processor for itself; G = from the machine description of gcc (cell.md) and the handbook, A = assumed.  Not checked against the console. */
#define PARAMS(X) \
    X(smt, 4, 1)          /* F G  a pair of instructions starts every so many cycles */ \
    X(split, 1, 1)        /* F G  the second of a pair needs the same unit: this much later */ \
    X(each, 1.3, 0)       /* F    every instruction on top */ \
    X(fx, 4.4, 2)         /* F G  result of an integer instruction */ \
    X(agen, 6.9, 3)       /* F G  this much more when an address is made of it */ \
    X(ld, 6.4, 5)         /* F G  load that hits the first cache */ \
    X(ldagen, 1, 1)       /* A    more when an address is made of it */ \
    X(ldfp, 6.4, 5)       /* F G  the same for floating point and vector registers */ \
    X(mulli, 6.8, 6) X(mullw, 10.2, 9) X(mulld, 17, 15) X(divw, 36, 32) X(divd, 72, 64)       /* G (first set: 1.13 times as much, too few samples of their own)  not pipelined */ \
    X(mc, 25, 11)         /* F G  microcoded instruction (shift by register, lha, lwa, dot forms of shifts): everything waits this long */ \
    X(many, 2.3, 2)       /* A    per register of lmw/stmw */ \
    X(fp, 14.7, 10) X(fdiv, 108, 74) X(fsqrt, 123, 84) X(vs, 5.9, 4) X(vp, 5.9, 4) X(vc, 13.2, 9) X(vf, 17.6, 12) X(ve, 20.5, 14)     /* F (one common factor) G  floating point and vector unit */ \
    X(vq, 2, 2)           /* A    way through the queue in front of this unit */ \
    X(vqlen, 32, 16)      /* F A  places in the queue */ \
    X(crv, 51, 12)        /* F G  way of a compare result from this unit to a branch */ \
    X(mfcr, 34, 34) X(mtcrf, 2, 2) X(spr, 11, 11) X(sync, 325, 60) X(isync, 18, 11) X(sc, 200, 200)              /* sync, isync: F; others G / A */ \
    X(lwarx, 195, 100) X(stwcx, 195, 100)   /* F A */ \
    X(taken, 6.5, 2) X(call, 15.3, 2) X(ret, 12.2, 2)     /* F A  taken branch, predicted: the target cannot start earlier; the same for bl and blr */ \
    X(mispred, 52, 23)    /* F G  wrongly predicted branch, after its condition is known */ \
    X(bctr, 46, 23)       /* F A  jump through the counter register: target not predicted */ \
    X(iahead, 24, 8)      /* F A  the program text is fetched this far in front */ \
    X(inext, 0, 0)        /* F    1 = a miss of the program text also fetches the next line (clearly worse agreement) */ \
    X(l2, 128, 40)        /* F A  first cache missed, second hit */ \
    X(mem, 468, 400)      /* F A  both missed */ \
    X(memgap, 16, 16)     /* A    distance of lines that come from memory */ \
    X(missq, 8, 8)        /* G    lines on their way at the same time */ \
    X(lhs, 123, 34)       /* F G  load right behind a store to the same place: data this long after the store */ \
    X(stq, 16, 16) X(stdrain, 30, 30)     /* G / A  lines in the store queue, time to the second cache */ \
    X(cross, 20, 20)      /* A    access across a 32 byte border */ \
    X(erat, 96, 30)       /* F A  page (4 KB) not among the 64 last ones */ \
    X(tlb, 0, 0) X(tlbpage, 65536, 65536)   /* A    page table entry not among 1024 (4 ways); 0 = left out */ \
    X(hist, 8, 6)         /* F G  bits of the history that choose the counter of a branch */ \
    X(hold, 1, 1)         /* F    1 = after a page miss the next load/store waits for the translation as well */ \
    X(l1isize, 32768, 32768) X(l1iways, 2, 2) X(l1dsize, 16384, 32768) X(l1dways, 4, 4) X(l2size, 131072, 524288) X(l2ways, 8, 8)      /* F G: what is left for this thread */
#define X(n, v, w) P_##n,
enum { PARAMS(X) P_COUNT };
#undef X
#define X(n, v, w) v,
static double par[] = { PARAMS(X) }; static const double pargame[] = { PARAMS(X) };
#undef X
#define X(n, v, w) w,
static const double paralone[] = { PARAMS(X) };
#undef X
#define X(n, v, w) #n,
static const char *const parname[] = { PARAMS(X) };
#undef X
#define P(n) par[P_##n]
typedef struct { u32 sets, ways, clock; u32 *tag, *age; double *when; u8 *why; } cache;     /* when = the line arrives, why = where it comes from */
static struct {
    double t, fetch, busy, hold, vlast, vbusy, vend, memlast; u32 pc, line, vpipe; int redirect, fetchwhy, holdwhy, vqn, stn, sqn, mn, nlink; u8 slot, mask, busywhy;
    double rdy[G_N]; u8 kind[G_N], why[G_N];                            /* when a register can be used; who makes it: 0 integer side, 1 load, 2 vector/floating point unit; what it waits for */
    double vq[64], mq[64], sqt[64]; struct { u32 ea, n; double seen; } st[64]; u32 sql[64]; u8 bht[4096]; u32 hist, link[4]; cache i1, d1, l2, ie, de, tl;
} M;
static void mkcache(cache *c, u32 lines, u32 ways)
{
    free(c->tag); free(c->age); free(c->when); free(c->why); c->ways = ways ? ways : 1; c->sets = lines / c->ways ? lines / c->ways : 1; c->clock = 0; u32 n = c->sets * c->ways;
    c->tag = calloc(n, 4); c->age = calloc(n, 4); c->when = calloc(n, 8); c->why = calloc(n, 1);
}
static void costreset(void)                                             /* all caches empty, nothing on its way */
{
    cache k[6] = { M.i1, M.d1, M.l2, M.ie, M.de, M.tl }; double t = M.t; memset(&M, 0, sizeof M); M.i1 = k[0]; M.d1 = k[1]; M.l2 = k[2]; M.ie = k[3]; M.de = k[4]; M.tl = k[5]; M.t = M.fetch = t; for (int i = 0; i < G_N; i++) M.rdy[i] = t; M.line = ~0u; memset(M.bht, 1, sizeof M.bht); M.redirect = 1; M.vlast = M.vbusy = M.vend = M.memlast = t;
    mkcache(&M.i1, P(l1isize) / 128, P(l1iways)); mkcache(&M.d1, P(l1dsize) / 128, P(l1dways)); mkcache(&M.l2, P(l2size) / 128, P(l2ways)); mkcache(&M.ie, 64, 2); mkcache(&M.de, 64, 2); mkcache(&M.tl, 1024, 4);
}
static int look(cache *c, u32 line, u32 *at, int fill)                  /* 1 = there; 0 = not there, with fill the oldest one makes room */
{
    u32 s = (line % c->sets) * c->ways, *t = c->tag + s, *a = c->age + s, o = 0;
    for (u32 i = 0; i < c->ways; i++) { if (t[i] == line + 1) { a[i] = ++c->clock; *at = s + i; return 1; } if (a[i] < a[o]) o = i; }
    if (fill) { t[o] = line + 1; a[o] = ++c->clock; *at = s + o; }
    return 0;
}
static void drop(cache *c, u32 line) { u32 s = (line % c->sets) * c->ways; for (u32 i = 0; i < c->ways; i++) if (c->tag[s + i] == line + 1) c->tag[s + i] = c->age[s + i] = 0; }
static double max2(double a, double b) { return a > b ? a : b; }
static double fromL2(u32 line, double now, costrec *r, u8 *why)         /* when does a line arrive that the first cache does not have */
{
    u32 w; if (look(&M.l2, line, &w, 1)) { double e = now + P(l2); if (M.l2.when[w] > e) { *why = W_MEM; return M.l2.when[w]; } *why = W_L2; return e; }
    if (r) r->l2++;
    M.memlast = max2(now + P(mem), M.memlast + P(memgap)); *why = W_MEM; return M.l2.when[w] = M.memlast;
}
static double room(double *q, int *n, int lim, double t)                /* queue of end times: wait until there is a free place */
{
    if (lim > 63) lim = 63;
    for (;;) { int k = 0; for (int i = 0; i < *n; i++) if (q[i] > t) q[k++] = q[i]; *n = k; if (k < lim) return t; double m = q[0]; for (int i = 1; i < k; i++) if (q[i] < m) m = q[i]; t = m; }
}
static double dtrans(u32 ea, double t, costrec *r, u8 *why)             /* translation of the address -> when it is known */
{
    u32 w; if (!look(&M.de, ea >> 12, &w, 1)) { t += P(erat); r->erat++; *why = W_ERAT; if (P(tlb) && !look(&M.tl, ea / (u32)P(tlbpage), &w, 1)) { t += P(tlb); r->tlb++; *why = W_TLB; } if (P(hold)) { M.hold = t; M.holdwhy = *why; } } return t;
}
static double cload(u32 ea, u32 n, double *t, double hit, costrec *r, int dcbt, u8 *why)    /* -> when the data are there; *t moves when the queue of misses is full */
{
    u8 tw = W_LD; double x = *t, y = dtrans(ea, x, r, &tw), e = y + hit; u32 w; *why = tw;
    if (!dcbt && n > 1 && (ea ^ (ea + n - 1)) >> 5) e += P(cross);
    for (u32 l = ea >> 7; l <= (ea + n - 1) >> 7; l++) {
        if (look(&M.d1, l, &w, 1)) { if (M.d1.when[w] > e) { e = M.d1.when[w]; *why = M.d1.why[w]; } }
        else { r->l1d++; *t = room(M.mq, &M.mn, P(missq), *t); double a = fromL2(l, max2(y, *t), r, &M.d1.why[w]); M.d1.when[w] = a; M.mq[M.mn++] = a; if (a > e) { e = a; *why = M.d1.why[w]; } } }
    if (!dcbt) for (int i = 0; i < M.stn; i++) if (M.st[i].seen > x && ea < M.st[i].ea + M.st[i].n && M.st[i].ea < ea + n) { if (M.st[i].seen > e) { e = M.st[i].seen; *why = W_LHS; } r->lhs++; break; }
    return e;
}
static void cstore(u32 ea, u32 n, double *t, double data, costrec *r, int zero)
{
    u8 tw; double y = dtrans(ea, *t, r, &tw); u32 l = ea >> 7, w; if (!zero && n > 1 && (ea ^ (ea + n - 1)) >> 5) *t += P(cross);
    int i; for (i = 0; i < M.sqn; i++) if (M.sql[i] == l && M.sqt[i] > *t) break;             /* gathered with an earlier store into the same line */
    if (i == M.sqn) {
        int k = 0; for (int j = 0; j < M.sqn; j++) if (M.sqt[j] > *t) { M.sqt[k] = M.sqt[j]; M.sql[k++] = M.sql[j]; } M.sqn = k;
        if (k >= P(stq)) { double m = M.sqt[0]; for (int j = 1; j < k; j++) if (M.sqt[j] < m) m = M.sqt[j]; *t = max2(*t, m); }
        double e = max2(y, data) + P(stdrain);
        if (look(&M.l2, l, &w, 1)) e = max2(e, M.l2.when[w]); else if (zero) M.l2.when[w] = e; else { r->l2++; M.memlast = max2(y + P(mem), M.memlast + P(memgap)); e = M.l2.when[w] = M.memlast; }
        if (M.sqn < 63) { M.sql[M.sqn] = l; M.sqt[M.sqn++] = e; } }
    if (!zero) { int k = 0; for (int j = 0; j < M.stn; j++) if (M.st[j].seen > *t) M.st[k++] = M.st[j]; M.stn = k; if (k < 64) { M.st[k].ea = ea; M.st[k].n = n; M.st[k].seen = max2(*t, data) + P(lhs); M.stn++; } }
}
static int umask(int k) { int u = kunit[k]; return k == K_st || k == K_stmany || k == K_resv ? 3 : u == U_FX ? 1 : u == U_LS ? 2 : u == U_BR ? 4 : 0; }     /* what cannot start together */
static NOINL void cost(cpu *C, insn *ip)                                /* is called in front of every instruction */
{
    static i32 hk; u32 pc = PC(ip); if (!hk) hk = (const char *)labtab[2][O_hook] - labbase[2];
    if (!(pf[pc >> 12] & PF_MAP)) return; if (!ip->h) decode(C, ip); if (ip->h == hk) return;
    cpg *g = cpage[pc >> 12]; if (unlikely(!g)) g = cpage[pc >> 12] = calloc(1, sizeof *g);
    cinsn *q = &g->i[pc >> 2 & 1023]; costrec *r = &g->c[pc >> 2 & 1023]; if (unlikely(!q->ok)) { cdecode(C, pc, q); q->ok = 1; }
    if (unlikely(!M.i1.tag)) costreset();
    double t0 = M.t, t; int k = q->k, seq = pc == M.pc + 4 && !M.redirect; u32 w;
#define WAIT(x, y) do { double e_ = (x); if (e_ > t) { r->why[y] += e_ - t; t = e_; } } while (0)      /* the instruction cannot go on before time x, because of y */
    /* program text */
    if (pc >> 7 != M.line) {
        double f = seq ? max2(M.fetch, t0 - P(iahead)) : max2(M.fetch, t0); u32 l = M.line = pc >> 7; if (seq) M.fetchwhy = W_L1I;
        if (!look(&M.ie, pc >> 12, &w, 1)) { f += P(erat); r->erat++; M.fetchwhy = W_L1I; }
        if (look(&M.i1, l, &w, 1)) { if (M.i1.when[w] > f) { f = M.i1.when[w]; M.fetchwhy = W_L1I; } } else { u8 y; r->l1i++; f = M.i1.when[w] = fromL2(l, f, r, &y); M.fetchwhy = W_L1I; }
        if (P(inext) && !look(&M.i1, l + 1, &w, 0)) { u8 y; double b = f; look(&M.i1, l + 1, &w, 1); M.i1.when[w] = max2(fromL2(l + 1, max2(M.fetch, t0), 0, &y), b); }
        M.fetch = f; }
    /* start: pairs lie at even words */
    int um = umask(k), mc = q->mc;
    t = t0; if (seq && pc & 4) { if (!M.slot || um & M.mask || mc) WAIT(t0 + P(split), W_BASE); } else WAIT(t0 + P(smt), W_BASE);
    WAIT(t + P(each), W_BASE);
    WAIT(M.fetch, M.fetchwhy); if (mc) WAIT(t + P(mc), W_UNIT);
    /* wait for operands; the vector/floating point unit has a queue, only operands out of memory stop the start */
    int vsu = kunit[k] == U_FP || kunit[k] == U_VA || kunit[k] == U_VP; double vx = 0;
    for (int i = 0; i < q->ns; i++) {
        int s = q->src[i]; double y = M.rdy[s]; if (y < t0 - 40) continue;
        if (vsu && M.kind[s] == 2) { vx = max2(vx, y); continue; }
        if ((k == K_stfd || k == K_stvx) && s >= G_F && s < G_K) { vx = max2(vx, y); continue; }
        if (s < 32 && q->fl & (MR | MW) && !(q->fl & SD && s == q->d && s != q->a && s != q->b)) { if (M.kind[s] == 0) { WAIT(y, M.why[s]); WAIT(y + P(agen), W_AGEN); continue; } y += P(ldagen); }
        if (s >= G_K && s < G_X) { if (M.kind[s] == 2) { WAIT(y, M.why[s]); WAIT(y + P(crv), W_CRV); continue; } if (k == K_bc && M.kind[s] == 0) continue; }     /* a branch behind an integer compare does not wait */
        if (s == G_L && k == K_blr) continue;
        WAIT(y, M.why[s]); }
    if (q->fl & (MR | MW) || k == K_dcbt || k == K_dcbz || k == K_drop) WAIT(M.hold, M.holdwhy);
    if (um & 1) WAIT(M.busy, W_UNIT);
    double lat = P(fx), done; int kd = 0; u32 ea = 0, n = 0; u8 y = W_DEP;
    if (q->fl & (MR | MW) || k == K_dcbt || k == K_drop) { ea = (u32)((q->a == 32 ? 0 : C->r[q->a]) + (q->fl & SB || k == K_dcbt ? C->r[q->b] : (u64)q->imm)); }
    /* the instruction itself */
    double t1 = t;
    switch (k) {
    case K_mulli: lat = P(mulli); M.busy = t + lat - 2; break; case K_mullw: lat = P(mullw); M.busy = t + lat - 2; break; case K_mulld: lat = P(mulld); M.busy = t + lat - 2; break; case K_divw: lat = P(divw); M.busy = t + lat; break; case K_divd: lat = P(divd); M.busy = t + lat; break;
    case K_ld: case K_ldmc: case K_lfd: lat = cload(ea, q->size, &t1, k == K_lfd ? P(ldfp) : P(ld), r, 0, &y); WAIT(t1, W_MEM); lat -= t; kd = 1; break;
    case K_lvx: lat = cload(ea & ~15u, 16, &t1, P(ldfp), r, 0, &y); WAIT(t1, W_MEM); lat -= t; kd = 1; break;
    case K_ldmany: n = q->op == (O_lmw & 255) ? 32 - q->d : 8; for (u32 i = 0; i < n; i++) { double e = cload(ea + 4 * i, 4, &t1, P(ld), r, 0, &y); WAIT(t1 + P(many), W_UNIT); t1 = t; if (q->op == (O_lmw & 255)) { M.rdy[q->d + i] = e; M.kind[q->d + i] = 1; M.why[q->d + i] = y; } } break;
    case K_stmany: n = q->op == (O_stmw & 255) ? 32 - q->d : 8; for (u32 i = 0; i < n; i++) { cstore(ea + 4 * i, 4, &t1, t, r, 0); WAIT(t1 + P(many), W_UNIT); t1 = t; } break;
    case K_st: case K_stfd: case K_stvx: cstore(k == K_stvx ? ea & -(u32)q->size : ea, q->size, &t1, max2(t, vx), r, 0); WAIT(t1, W_UNIT); break;
    case K_dcbz: cstore(ea & ~127u, 128, &t1, t, r, 1); WAIT(t1, W_UNIT); break;
    case K_dcbt: cload(ea, 1, &t1, P(ld), r, 1, &y); WAIT(t1, W_MEM); break;
    case K_drop: if ((q->w >> 1 & 1023) == 982) drop(&M.i1, ea >> 7); else { drop(&M.d1, ea >> 7); drop(&M.l2, ea >> 7); } break;       /* icbi, dcbf */
    case K_resv: if (q->fl & MW) { cstore(ea, 4, &t1, t, r, 0); lat = P(stwcx); } else { lat = cload(ea, 4, &t1, P(lwarx), r, 0, &y) - t; } kd = 1; y = W_SYNC; break;
    case K_sync: WAIT(M.vend, W_DEP); WAIT(t + P(sync) / 4, W_SYNC); M.hold = t + P(sync) * 0.75; M.holdwhy = W_SYNC; break; case K_isync: WAIT(t + P(isync), W_SYNC); break; case K_sc: WAIT(t + P(sc), W_UNIT); break;
    case K_mfcr: lat = P(mfcr); M.busy = t + lat - 2; break; case K_mtcrf: lat = P(mtcrf); break; case K_spr: lat = P(spr); break; case K_mflr: case K_mtlr: case K_cr: case K_cmp: lat = 1; break;
    case K_fpscr: WAIT(M.vend, W_DEP); WAIT(t + P(spr), W_UNIT); break; }
    if (vsu && k != K_fpscr) {
        WAIT(room(M.vq, &M.vqn, P(vqlen), t), W_UNIT); u32 pipe = kunit[k] == U_VP ? 2 : 1; double x = max2(t + P(vq), max2(vx, M.vlast)); if (pipe == M.vpipe && x < M.vlast + 1) x = M.vlast + 1; if (pipe == 1) x = max2(x, M.vbusy);
        lat = k == K_fp || k == K_fcmp || k == K_fmr ? P(fp) : k == K_fdiv ? P(fdiv) : k == K_fsqrt ? P(fsqrt) : k == K_vs || k == K_vcmpr ? P(vs) : k == K_vp ? P(vp) : k == K_vc ? P(vc) : k == K_ve ? P(ve) : P(vf); if (k == K_fdiv || k == K_fsqrt) M.vbusy = x + lat;
        M.vlast = x; M.vpipe = pipe; M.vend = max2(M.vend, x + lat); M.vq[M.vqn++] = x; done = x + lat; kd = 2; }
    else done = t + lat;
    for (int i = 0; i < q->nd; i++) { int d = q->dst[i], up = q->fl & DA && d == q->a && d < 32 && (i || !(q->fl & DD)); M.rdy[d] = up ? t + P(fx) : done; M.kind[d] = up ? 0 : kd; M.why[d] = up ? W_DEP : y; }     /* up = address register of a load/store with update */
    M.redirect = 0; M.slot = !(pc & 4) && !mc && k != K_sync && k != K_isync && k != K_sc; M.mask = um;
    /* branches */
    if (kunit[k] == U_BR && k != K_cr && k != K_mtlr && k != K_mflr && k != K_sc) {
        int op = q->w >> 26, bo = q->w >> 21 & 31, bi = q->w >> 16 & 31, lk = q->w & 1, uncond = op == 18 || (bo & 20) == 20, taken = 1, wrong = 0; u32 to = 0;
        if (!uncond) { int ctr = bo & 4 || ((C->ctr - 1 != 0) != (bo >> 1 & 1)), cr = bo & 16 || crbit(C, bi) == (bo >> 3 & 1); taken = ctr && cr; }
        if (!uncond) {
            int hint = (bo & 20) == 4 ? bo & 2 : (bo & 20) == 16 ? bo & 8 : 0, say = bo & 1; u32 h = ((pc >> 2) ^ (M.hist << (12 - (int)P(hist)))) & 4095; u8 *b = &M.bht[h];
            if (hint) wrong = say != taken; else { wrong = (*b >> 1) != taken; if (taken) { if (*b < 3) ++*b; } else if (*b) --*b; }
            M.hist = (M.hist << 1 | taken) & ((1u << (int)P(hist)) - 1); }
        if (op == 18) to = pc + ((i32)((q->w & 0x3fffffc) << 6) >> 6); else if (op == 16) to = pc + (i16)(q->w & 0xfffc);
        double after = t; if (k == K_blr) { u32 l = M.nlink ? M.link[(M.nlink - 1) & 3] : 0; if (taken) { if (M.nlink) M.nlink--; if (l != ((u32)C->lr & ~3u)) { wrong = 1; after = max2(t, M.rdy[G_L]); } } }
        if (lk && !(op == 16 && to == pc + 4)) { if (M.nlink == 4) { memmove(M.link, M.link + 1, 12); M.nlink = 3; } M.link[M.nlink++] = pc + 4; }
        if (!uncond && !(bo & 16)) after = max2(after, M.rdy[G_K + (bi >> 2)] + (M.kind[G_K + (bi >> 2)] == 2 ? P(crv) : 0));
        if (wrong) { r->br++; M.fetch = after + P(mispred); } else if (k == K_bctr && taken) { r->br++; M.fetch = max2(t, M.rdy[G_T]) + P(bctr); } else if (taken) M.fetch = t + (lk ? P(call) : k == K_blr ? P(ret) : P(taken));
        if (wrong || taken) { M.redirect = 1; M.fetchwhy = wrong || k == K_bctr ? W_WRONG : W_JUMP; } }
    r->cyc += t - t0; M.t = t; M.pc = pc; C->cyc = t;
#undef WAIT
}

/* ------------------------------------------------------------------------------------------------ hooks and system calls */
static void extlog(cpu *C, u32 id, int nargs)
{
    if (next_ == cext) { if (cext >= 1 << 20) { extlost++; return; } ext = realloc(ext, (cext = cext ? 2 * cext : 1024) * sizeof *ext); }
    extcall *e = &ext[next_++]; e->id = id; e->lr = C->lr; e->nargs = nargs; e->r = 0; for (int i = 0; i < 8; i++) e->a[i] = C->r[3 + i];
}
/* 0 = return to the caller, 1 = go on at C->pc, 2 = do the original instruction, 3 = stop */
static NOINL int dohook(cpu *C, insn *ip)
{
    hook *k = &hooks[ip->imm]; u32 pc = PC(ip); k->count++; C->hooknr = ip->imm; if (k->log) extlog(C, pc, k->nargs);
    switch (k->kind) {
    case HK_RET: if (k->setr3) C->r[3] = k->val; return 0;
    case HK_JUMP: C->pc = k->val; return 1;
    case HK_TRACE: return 2;
    case HK_C: { int r = k->fn(C); if (r >= 0) return r; C->stop = ST_HANDLER; if (!C->msg[0]) snprintf(C->msg, sizeof C->msg, "handler at %08x stopped the run", pc); return 3; }
    case HK_ASK: C->stop = ST_HOOK; snprintf(C->msg, sizeof C->msg, "hook at %08x", pc); return 3;
    default: C->stop = ST_ADDR; snprintf(C->msg, sizeof C->msg, "reached %08x", pc); return 3; }
}
static NOINL int dosys(cpu *C, insn *ip)                                /* 0 = go on behind it, 1 = at C->pc, 3 = stop */
{
    u64 nr = C->r[11]; C->sysnr = nr;
    if (nr < 1024 && sysc[nr].kind) {
        sysc[nr].count++; if (sysc[nr].log) extlog(C, 0x80000000u | nr, sysc[nr].nargs);
        if (sysc[nr].kind == HK_RET) { if (sysc[nr].setr3) C->r[3] = sysc[nr].val; return 0; }
        if (sysc[nr].kind == HK_C) { int r = sysc[nr].fn(C); if (r >= 0) return r & 1; C->stop = ST_HANDLER; return 3; } }
    else extlog(C, 0x80000000u | (nr & 0x7fffffff), 8);
    C->stop = ST_SYSCALL; snprintf(C->msg, sizeof C->msg, "system call %llu at %08x", (unsigned long long)nr, PC(ip)); return 3;
}
/* ready answers in C, found by name */
static int c_time(cpu *C) { u64 t = timebase(C, C->ip); wrmem(C, C->r[3], 8, 1700000000 + t / 79800000); wrmem(C, C->r[4], 8, t % 79800000 * 10000 / 798); C->r[3] = 0; return 0; }     /* sys_time_get_current_time(sec, nsec) */
static int c_systime(cpu *C) { C->r[3] = timebase(C, C->ip) * 10 / 798; return 0; }                                                                                                    /* microseconds since the start */
static handler findc(const char *n) { if (!strcmp(n, "c_time")) return c_time; if (!strcmp(n, "c_systime")) return c_systime; return (handler)dlsym(RTLD_DEFAULT, n); }

#define CORE 0
#define CORENAME core0
#include __FILE__
#undef CORE
#undef CORENAME
#define CORE 1
#define CORENAME core1
#include __FILE__
#undef CORE
#undef CORENAME
#define CORE 2
#define CORENAME core2
#include __FILE__
#undef CORE
#undef CORENAME

static void endrun(cpu *C)                                              /* the straight run that was interrupted: C->ip itself was not executed */
{
    if (C->ip != C->seg) { if (C->mode) { ent[C->seg - code]++; lea[C->ip - 1 - code]++; } C->n += C->ip - C->seg; C->seg = C->ip; }
    C->pc = PC(C->ip);
}
static void unhook(cpu *C) { if (C->rehook) { code[(C->rehook - 1) >> 2].h = 0; C->rehook = 0; C->limit = C->reallimit; } }
static void setmode(cpu *C, int m)                                      /* the decoded table belongs to one of the three loops */
{
    if (m && !ent) { ent = mmap(0, 4ull << 30, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); lea = mmap(0, 4ull << 30, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
        if (ent == MAP_FAILED || lea == MAP_FAILED) { fprintf(stderr, "ppcrun: no address space for the counters\n"); exit(3); } }
    if (C->mode != m) { C->mode = m; madvise(code, sizeof(insn) << 30, MADV_DONTNEED); }
}
static int run(cpu *C, int over)
{
    C->stop = 0; C->msg[0] = 0; C->ip = C->seg = code + ((u32)C->pc >> 2); C->reallimit = C->limit;
    if (C->pc >> 32 || C->pc & 3) { C->stop = ST_JUMP; snprintf(C->msg, sizeof C->msg, "start address %016llx is no address", (unsigned long long)C->pc); return C->stop; }
    if (C->mode && !ncs) callpush(C, 0, C->pc, RETADDR, 0);
    if (over) { C->rehook = (u32)C->pc + 1; C->ip->h = 0; C->limit = 0; }
    if ((u32)C->lr == RETADDR || C->low > (u32)C->r[1]) { C->low = (u32)C->r[1] - (C->clean ? 0x10000 : 0); if (C->clean) wipe(C); }
    setround(C);
    if (!sigsetjmp(C->jb, 0)) { if (C->mode == 0) core0(C); else if (C->mode == 1) core1(C); else core2(C); }
    endrun(C); unhook(C); _mm_setcsr(_mm_getcsr() & ~0x6000); return C->stop;
}

/* ------------------------------------------------------------------------------------------------ 7 command loop
   request: u8 command, u32 length, data     answer: u32 length, u8 0 = good / 1 = error text, data      all numbers little endian
   Answers are collected and only sent at the command 'F', so the other side may send as much as it likes before it reads. */
static u8 *ob; static u64 on, oc;
static void put(const void *p, u64 n) { if (on + n > oc) ob = realloc(ob, oc = (on + n) * 2 + 4096); memcpy(ob + on, p, n); on += n; }
static void put32(u32 x) { put(&x, 4); } static void put64(u64 x) { put(&x, 8); }
static u64 mark; static void begin(void) { mark = on; put32(0); u8 z = 0; put(&z, 1); } static void done(void) { u32 n = on - mark - 5; memcpy(ob + mark, &n, 4); }
static void bad(const char *f, ...) { char t[600]; va_list a; va_start(a, f); int n = vsnprintf(t, sizeof t, f, a); va_end(a); on = mark + 5; ob[mark + 4] = 1; put(t, n); }
static u8 ib[1 << 20]; static size_t ia, ie;
static int get(void *p, size_t n)
{
    u8 *q = p;
    while (n) { if (ia == ie) { ssize_t k = read(0, ib, sizeof ib); if (k < 0 && errno == EINTR) continue; if (k <= 0) return 0; ia = 0; ie = k; } size_t k = ie - ia < n ? ie - ia : n; memcpy(q, ib + ia, k); q += k; ia += k; n -= k; }
    return 1;
}
static void putregs(cpu *C)
{
    u32 x[6] = { getcr(C), C->so << 31 | C->ov << 30 | C->ca << 29 | C->xcnt, C->fpscr, C->vrsave, C->nj << 16 | C->sat, 0 };
    put(C->r, 256); put(C->f, 256); for (int i = 0; i < 32; i++) { vr t; t.m = _mm_shuffle_epi8(C->v[i].m, REV); put(&t, 16); }
    put64(C->lr); put64(C->ctr); put64(C->pc); put(x, 24);
}
static void setregs(cpu *C, const u8 *p)
{
    u32 x[6]; memcpy(C->r, p, 256); memcpy(C->f, p + 256, 256); for (int i = 0; i < 32; i++) { vr t; memcpy(&t, p + 512 + 16 * i, 16); C->v[i].m = _mm_shuffle_epi8(t.m, REV); }
    memcpy(&C->lr, p + 1024, 8); memcpy(&C->ctr, p + 1032, 8); memcpy(&C->pc, p + 1040, 8); memcpy(x, p + 1048, 24);
    setcr(C, x[0], 255); C->so = x[1] >> 31; C->ov = x[1] >> 30 & 1; C->ca = x[1] >> 29 & 1; C->xcnt = x[1] & 127; C->fpscr = x[2]; C->vrsave = x[3]; C->nj = x[4] >> 16 & 1; C->sat = x[4] & 1; C->njm.m = _mm_set1_epi32(C->nj ? 0x7fffffff : 0);
}
static int cmp32(const void *a, const void *b) { u32 x = *(const u32 *)a, y = *(const u32 *)b; return x < y ? -1 : x > y; }
static int cmpsv(const void *a, const void *b) { return cmp32(&((const saved *)a)->page, &((const saved *)b)->page); }
/* differences between two pictures of a page, joined over gaps of up to 3 equal bytes; range = u32 address, u32 length, bytes of a, bytes of b */
static u32 nrange; static u64 nbytes; static struct { u32 a, n; } *skip_; static u32 nskip;
static int skipped(u32 a) { u32 l = 0, h = nskip; while (l < h) { u32 m = (l + h) / 2; if (skip_[m].a <= a) l = m + 1; else h = m; } return l && a - skip_[l - 1].a < skip_[l - 1].n; }
static void diffpage(u32 page, const u8 *a, const u8 *b, u64 max)
{
    if (!memcmp(a, b, 4096)) return;
    u32 base = page << 12, i = 0;
    while (i < 4096) {
        if (a[i] == b[i] || (nskip && skipped(base + i))) { i++; continue; }
        u32 j = i + 1, k = j; for (; k < 4096 && k < j + 4; k++) if (a[k] != b[k] && !(nskip && skipped(base + k))) j = k + 1; else if (nskip && skipped(base + k)) break;
        nrange++; nbytes += j - i; if (on - mark < max) { put32(base + i); put32(j - i); put(a + i, j - i); put(b + i, j - i); }
        i = j; }
}
static struct { const char *name; u32 *p; } opt32[] = { { "strict", &cpu0.strict }, { "tbmode", &cpu0.tbmode }, { "scfail", &cpu0.scfail }, { "cleanstack", &cpu0.clean } };
static u8 *m0(u32 a) { return mem + a; }
static void command(cpu *C, u8 c, u8 *p, u32 n)
{
    u32 a = 0, b = 0; if (n >= 4) memcpy(&a, p, 4); if (n >= 8) memcpy(&b, p + 4, 4);
    begin();
    switch (c) {
    case 'm': { u64 l; memcpy(&l, p + 4, 8); if (a + l > 1ull << 32 || mappages(a, l)) bad("cannot create memory at %08x", a); break; }
    case 'f': {                                                         /* file into memory: whole pages are only looked up when they are needed (mmap) */
        u64 off, l; memcpy(&off, p + 4, 8); memcpy(&l, p + 12, 8); const char *path = (char *)p + 20; int fd = open(path, O_RDONLY); if (fd < 0) { bad("cannot open %s", path); break; }
        commit(); if (a + l > 1ull << 32 || mappages(a, l)) { bad("cannot create memory at %08x", a); close(fd); break; }
        u64 s = a, e = a + l, s1 = (s + 4095) & ~4095ull, e1 = e & ~4095ull; u64 fsz = lseek(fd, 0, SEEK_END); if (off + l > fsz) { bad("%s is too short", path); close(fd); break; }
        if (((off ^ a) & 4095) || e1 <= s1 || mmap(mem + s1, e1 - s1, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_FIXED, fd, off + (s1 - s)) == MAP_FAILED) s1 = e1 = e;
        for (int k = 0; k < 2; k++) { u64 x = k ? e1 : s, y = k ? e : s1; while (x < y) { ssize_t g = pread(fd, mem + x, y - x, off + (x - s)); if (g <= 0) { bad("cannot read %s", path); break; } x += g; } }
        uncode(a, l); close(fd); break; }
    case 'w': { u32 l = n - 4; if (!l) break; for (u32 q = a >> 12; q <= (a + l - 1) >> 12; q++) if (!(pf[q] & PF_MAP)) { bad("write to %08x: this memory does not exist", a); goto out; }
        memcpy(mem + a, p + 4, l); uncode(a, l);
        for (u32 i = 0; i < nsv; i++) { u64 s = (u64)sv[i].page << 12, x = a > s ? a : s, y = a + (u64)l < s + 4096 ? a + (u64)l : s + 4096; if (x < y) memcpy(sv[i].copy + (x - s), p + 4 + (x - a), y - x); }
        break; }
    case 'j': { u32 l = n - 4; if (!l) break; for (u32 q = a >> 12; q <= (a + l - 1) >> 12; q++) { if (!(pf[q] & PF_MAP)) { bad("write to %08x: this memory does not exist", a); goto out; } touch(C, q, a, l); }
        memcpy(mem + a, p + 4, l); uncode(a, l); break; }
    case 'r': if (!b) break; for (u64 q = a >> 12; q <= ((u64)a + b - 1) >> 12; q++) if (q >> 20 || !(pf[q] & PF_MAP)) { bad("read of %u bytes at %08x: this memory does not exist", b, a); goto out; } put(mem + a, b); break;
    case 'S': if (n != 1072) bad("wrong length of the registers"); else setregs(C, p); break;
    case 'G': putregs(C); break;
    case 'h': {                                                         /* u32 address, u8 kind, nargs, log, setr3, u64 value, name of a C handler */
        u64 v; memcpy(&v, p + 8, 8); handler f = 0; if (p[4] == HK_C && !(f = findc((char *)p + 16))) { bad("no C handler with the name %s", (char *)p + 16); break; }
        u32 i = hkslot(a); if (!hkhash[i]) { if (nhooks == 60000) { bad("too many hooks"); break; } if (!(nhooks & 255)) hooks = realloc(hooks, (nhooks + 256) * sizeof *hooks); hooks[nhooks].addr = a; hooks[nhooks].count = 0; hkhash[i] = ++nhooks; }
        hook *k = &hooks[hkhash[i] - 1]; k->kind = p[4]; k->nargs = p[5]; k->log = p[6]; k->setr3 = p[7]; k->val = v; k->fn = f; code[a >> 2].h = 0; put32(hkhash[i] - 1); break; }
    case 'H': if (a == 0xffffffff) { for (u32 i = 0; i < nhooks; i++) code[hooks[i].addr >> 2].h = 0; nhooks = 0; memset(hkhash, 0, sizeof hkhash); }
        else { u32 i = hkslot(a); if (hkhash[i]) { hook t = hooks[nhooks - 1]; u32 k = hkhash[i] - 1; hooks[k] = t; nhooks--; code[a >> 2].h = 0; code[t.addr >> 2].h = 0; memset(hkhash, 0, sizeof hkhash); for (u32 q = 0; q < nhooks; q++) hkhash[hkslot(hooks[q].addr)] = q + 1; } } break;
    case 'y': {                                                         /* the same for system calls */
        if (a >= 1024) { bad("system call number too high"); break; } handler f = 0; if (p[4] == HK_C && !(f = findc((char *)p + 16))) { bad("no C handler with the name %s", (char *)p + 16); break; }
        sysc[a].kind = p[4]; sysc[a].nargs = p[5]; sysc[a].log = p[6]; sysc[a].setr3 = p[7]; memcpy(&sysc[a].val, p + 8, 8); sysc[a].fn = f; break; }
    case 'x': {                                                         /* u32 1 = do the hooked instruction itself first, 2 = a handler has just returned to pc; u64 limit in instructions */
        u64 l; memcpy(&l, p + 4, 8); C->limit = C->n + l; u64 n0 = C->n; double c0 = C->cyc; if (a & 2 && C->mode) retpop(C, C->pc); run(C, a & 1); put32(C->stop); put32(C->hooknr); put32(C->sysnr); put32(C->fsize); put64(C->fea); put64(C->n - n0); put64(C->unal); double d = C->cyc - c0; put(&d, 8); putregs(C); put(C->msg, strlen(C->msg)); break; }
    case 'u': undo(); break;
    case 'c': commit(); break;
    case 's': stashnow(a & 7); break;
    case 'i': free(skip_); nskip = n / 8; skip_ = malloc(n + 8); memcpy(skip_, p, n); break;          /* sorted list of address ranges that do not count in 'l' and 'd' */
    case 'l': {                                                         /* everything that is different from the start; u64 limit of the answer */
        u64 l; memcpy(&l, p, 8); nrange = nbytes = 0; qsort(sv, nsv, sizeof *sv, cmpsv); u64 k = on; put32(0); put64(0); for (u32 i = 0; i < nsv; i++) diffpage(sv[i].page, sv[i].copy, mem + ((u64)sv[i].page << 12), l); memcpy(ob + k, &nrange, 4); memcpy(ob + k + 4, &nbytes, 8); break; }
    case 'd': {                                                         /* stashed state against the present one */
        u64 l; memcpy(&l, p + 4, 8); stash *t = &st[a & 7]; nrange = nbytes = 0; qsort(sv, nsv, sizeof *sv, cmpsv); qsort(t->s, t->n, sizeof(saved), cmpsv); u64 k = on; put32(0); put64(0);
        for (u32 i = 0, j = 0; i < nsv || j < t->n; ) { u32 x = i < nsv ? sv[i].page : ~0u, y = j < t->n ? t->s[j].page : ~0u, g = x < y ? x : y; const u8 *old = y == g ? t->s[j].copy : sv[i].copy; diffpage(g, old, mem + ((u64)g << 12), l); i += x == g; j += y == g; }
        memcpy(ob + k, &nrange, 4); memcpy(ob + k + 4, &nbytes, 8); break; }
    case 'e': put64(extlost); for (u32 i = 0; i < next_; i++) { put32(ext[i].id); put32(ext[i].lr); put32(ext[i].nargs); put(ext[i].a, 64); } next_ = 0; extlost = 0; break;
    case 'k': put32(nhooks); for (u32 i = 0; i < nhooks; i++) { put32(hooks[i].addr); put64(hooks[i].count); } break;
    case 'n': memset(fnmap, 0, 1u << 27); for (u32 i = 0; i + 4 <= n; i += 4) { u32 x; memcpy(&x, p + i, 4); fnmap[x >> 5] |= 1 << (x >> 2 & 7); } madvise(code, sizeof(insn) << 30, MADV_DONTNEED); break;
    case 'P': profclear(); break;
    case 'p': {                                                         /* counters: per instruction, per function, per call edge */
        if (!ent) { put32(0); put32(0); put32(0); break; }
        qsort(cplist, ncp, 4, cmp32); u64 k = on; u32 cnt = 0, acc = 0, last = ~0u; put32(0);
        for (u32 i = 0; i < ncp; i++) { u32 g = cplist[i]; if (g != last + 1) acc = 0; last = g;
            for (u32 x = g << 10; x < (g + 1) << 10; x++) { acc += ent[x]; if (acc) { costrec none = { 0 }, *q = cpage[g] ? &cpage[g]->c[x & 1023] : &none; put32(x << 2); put32(acc); put32(lea[x]); float f = q->cyc; put(&f, 4); put(&q->l1i, 28 + sizeof q->why); cnt++; } acc -= lea[x]; } }
        memcpy(ob + k, &cnt, 4);
        put32(nfr); for (u32 i = 0; i < nfr; i++) { fnrec *r = &fr[i]; put32(r->fn); put64(r->calls); put64(r->incl + (r->active ? C->n - r->n0 : 0)); double d = r->cinc + (r->active ? C->cyc - r->c0 : 0); put(&d, 8); }
        put32(ner); for (u32 i = 0; i < ner; i++) { edgerec *r = &er[i]; put32(r->site); put32(r->fn); put64(r->calls); put64(r->incl); put(&r->cinc, 8); } break; }
    case 'o': {                                                         /* u64 value, name */
        u64 v; memcpy(&v, p, 8); char *t = (char *)p + 8; int hit = 0;
        for (u32 i = 0; i < sizeof opt32 / sizeof *opt32; i++) if (!strcmp(t, opt32[i].name)) { *opt32[i].p = v; hit = 1; }
        if (!strncmp(t, "cost.", 5)) { double d; memcpy(&d, p, 8); for (int i = 0; i < P_COUNT; i++) if (!strcmp(t + 5, parname[i])) { par[i] = d; hit = 1; if (i >= P_l1isize) costreset(); } }
        if (!strcmp(t, "costset")) { memcpy(par, v ? paralone : pargame, sizeof par); costreset(); hit = 1; }                     /* 0 = game, 1 = alone */
        if (!strcmp(t, "coldcache")) { costreset(); hit = 1; }
        if (!strcmp(t, "mode")) { if (v > 2) bad("mode 0, 1 or 2"); else setmode(C, v); hit = 1; }
        if (!strcmp(t, "tb")) { C->tb = v; hit = 1; } if (!strcmp(t, "tbstep")) { C->tbstep = v; hit = 1; }
        if (!strcmp(t, "track")) { hit = 1; if (v && !rdbits) rdbits = mmap(0, 1u << 26, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); if (rdbits) madvise(rdbits, 1u << 26, MADV_DONTNEED);
            for (u32 i = 0; i < 1 << 20; i++) if (pf[i] & PF_MAP) { if (v) pf[i] |= PF_R | PF_W | PF_TRACK; else pf[i] = (pf[i] & ~(PF_R | PF_TRACK)) | PF_W; } }
        if (!hit) bad("unknown option %s", t); break; }
    case 'T': if (rdbits) for (u32 i = 0; i < 1u << 28; ) { if (!(i & 7) && !rdbits[i >> 3]) { i += 8; continue; } if (rdbits[i >> 3] >> (i & 7) & 1) { u32 j = i; while (j < 1u << 28 && rdbits[j >> 3] >> (j & 7) & 1) j++; put32(i << 4); put32((j - i) << 4); i = j; } else i++; } break;
    case 't': {                                                         /* tables of the estimate instructions: records k, x0, shift, n, runs, at[runs], val[runs]; nothing = no tables */
        free(estmem); estmem = malloc(n + 4); memcpy(estmem, p, n); memset(est, 0, sizeof est); u32 w = n / 4, i = 0;
        while (i + 5 <= w) { u32 *q = estmem + i, k = q[0], nr = q[4]; if (k > 5 || est[k].n == 24 || !nr || nr > w || i + 5 + 2 * nr > w) { bad("wrong table of the estimate instructions"); memset(est, 0, sizeof est); break; } range_ *r = &est[k].r[est[k].n++]; r->x0 = q[1]; r->shift = q[2]; r->n = q[3]; r->nr = nr; r->at = q + 5; r->val = q + 5 + nr; i += 5 + 2 * nr; } break; }
    case 'D': for (u32 i = 0; i < b; i++) { insn t; u32 q = a + 4 * i; if (!(pf[q >> 12] & PF_MAP)) { bad("no memory at %08x", q); break; } u16 k = decode1(C, q, be32(m0(q)), &t); put(&k, 2); } break;       /* numbers of the operations of a piece of text */
    case 'I': for (u32 i = 0; i < b; i++) { u32 q = a + 4 * i; if (!(pf[q >> 12] & PF_MAP)) { bad("no memory at %08x", q); break; } cinsn t; cdecode(C, q, &t); put(&t, sizeof t); } break;      /* what the instructions read and write */
    case 'M': for (int i = 0; i < P_COUNT; i++) { put(&par[i], 8); put(parname[i], strlen(parname[i]) + 1); } break;            /* numbers of the cost model */
    case 'K': {
#define X(n, u) #n " "
        static const char names[] = CLASSES(X);
#undef X
        put(names, sizeof names - 1); break; }
    case 'N': {
#define X(n) #n " "
        static const char names[] = LABELS(X);
#undef X
        put(names, sizeof names - 1); break; }
    case 'L': if (!dlopen((char *)p, RTLD_NOW | RTLD_GLOBAL)) bad("%s", dlerror()); break;
    default: bad("unknown command %d", c); }
out: done();
}
static void onsegv(int s, siginfo_t *i, void *u)                        /* should not happen: every access is checked before */
{
    (void)u; if (cpu0.ip) { snprintf(cpu0.msg, sizeof cpu0.msg, "signal %d inside of the interpreter near %08x (host address %p)", s, PC(cpu0.ip), i->si_addr); cpu0.stop = ST_FAULT; siglongjmp(cpu0.jb, 1); } _exit(4);
}
int main(void)
{
    cpu *C = &cpu0; mem = mmap(0, (4ull << 30) + 65536, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); code = mmap(0, sizeof(insn) << 30, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    fnmap = mmap(0, 1u << 27, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); codepages = calloc(1, 1 << 20); if (mem == MAP_FAILED || code == MAP_FAILED || fnmap == MAP_FAILED) { fprintf(stderr, "ppcrun: no address space\n"); return 3; }
    memset(pf, PF_R | PF_W, sizeof pf); core0(0); core1(0); core2(0); costinit(); C->strict = 1; C->nj = 1; C->njm.m = _mm_set1_epi32(0x7fffffff); C->tb = (1ull << 40) + 0x1234567; C->tbstep = 1;           /* lower half not 0: the game reads again as long as it gets 0 */
    struct sigaction sa; memset(&sa, 0, sizeof sa); sa.sa_sigaction = onsegv; sa.sa_flags = SA_SIGINFO | SA_NODEFER; sigaction(SIGSEGV, &sa, 0); sigaction(SIGBUS, &sa, 0); sigaction(SIGFPE, &sa, 0);
    for (;;) {
        u8 c, *p; u32 n; if (!get(&c, 1)) return 0;
        if (c == 'F') { for (u64 i = 0; i < on; ) { ssize_t k = write(1, ob + i, on - i); if (k <= 0) return 0; i += k; } on = 0; continue; }
        if (!get(&n, 4)) return 0; p = malloc((u64)n + 16); if (!get(p, n)) return 0; memset(p + n, 0, 16); if (c == 'q') return 0; command(C, c, p, n); free(p); }
}
#endif /* PLUGIN */
#undef CORE

#else /* CORE ------------------------------------------------------------------------------------- 8 the interpreter loop (one copy per mode) */
static NOINL int CORENAME(cpu *C)
{
#define X(n) &&L_##n,
    static const void *const lab[] = { LABELS(X) };
#undef X
    if (!C) { labtab[CORE] = lab; labbase[CORE] = &&L_dec; return 0; }
    const char *const base = &&L_dec; insn *ip = C->ip; u8 *const m = mem; const __m128i rev = REV;
#undef PRE
#undef RUNEND
#undef CALL
#undef RETN
#if CORE == 2
#define PRE cost(C, ip);
#else
#define PRE
#endif
#if CORE
#define RUNEND(p) (ent[C->seg - code]++, lea[(p) - code]++)
#define CALL(site, fn, ret, tail) callpush(C, site, fn, ret, tail)
#define RETN(to) retpop(C, to)
#else
#define RUNEND(p) ((void)0)
#define CALL(site, fn, ret, tail) ((void)0)
#define RETN(to) ((void)0)
#endif
#undef GO
#undef NEXT
#undef LEAVE
#undef ENTER
#undef TAKE
#define GO do { PRE goto *(const void *)(base + ip->h); } while (0)
#define NEXT do { ip++; GO; } while (0)
#define LEAVE do { RUNEND(ip); C->n += ip - C->seg + 1; } while (0)
#define ENTER(t) do { ip = C->seg = (t); if (unlikely(C->n >= C->limit)) goto over; GO; } while (0)
#define TAKE(t) do { insn *t_ = (t); LEAVE; ENTER(t_); } while (0)
#define R(x) C->r[ip->x]
#define F(x) C->f[ip->x].f
#define V(x) C->v[ip->x].m
#define VF(x) C->v[ip->x].f
#define CR0(v) (C->cr[0] = ((i64)(v) < 0 ? 8 : (v) ? 4 : 2) | C->so)
#define BAD(ea, n, f) unlikely((pf[(u32)(ea) >> 12] & (f)) | ((ea) >> 32) | ((ea) & ((n) - 1)))
#define RDN(v, ea, n, fast) do { if (BAD(ea, n, PF_R)) { C->ip = ip; v = ldslow(C, ea, n); } else v = fast; } while (0)
#define RD8(v, ea) RDN(v, ea, 1, m[ea])
#define RD16(v, ea) RDN(v, ea, 2, __builtin_bswap16(*(u16 *)(m + (ea))))
#define RD32(v, ea) RDN(v, ea, 4, __builtin_bswap32(*(u32 *)(m + (ea))))
#define RD64(v, ea) RDN(v, ea, 8, __builtin_bswap64(*(u64 *)(m + (ea))))
#define WRN(ea, v, n, fast) do { if (BAD(ea, n, PF_W)) { C->ip = ip; stslow(C, ea, n, v); } else { fast; } } while (0)
#define WR8(ea, v) WRN(ea, v, 1, m[ea] = (v))
#define WR16(ea, v) WRN(ea, v, 2, *(u16 *)(m + (ea)) = __builtin_bswap16(v))
#define WR32(ea, v) WRN(ea, v, 4, *(u32 *)(m + (ea)) = __builtin_bswap32(v))
#define WR64(ea, v) WRN(ea, v, 8, *(u64 *)(m + (ea)) = __builtin_bswap64(v))
    GO;

L_dec: decode(C, ip); goto *(const void *)(base + ip->h);
L_illegal: C->ip = ip; quitrun(C, ST_ILLEGAL, "no known instruction: %08x at %08x", be32(m + PC(ip)), PC(ip));
L_unsup: C->ip = ip; quitrun(C, ST_ILLEGAL, "floating point instruction with record bit is not supported: %08x at %08x", be32(m + PC(ip)), PC(ip));
L_nocode: C->ip = ip; quitrun(C, ST_JUMP, "jump to %08x: this memory does not exist here", PC(ip));
L_retstop: C->ip = ip; C->stop = ST_RET; return 0;
L_hook: {
    C->ip = ip; int k = dohook(C, ip);
    if (k == 3) return 0;
    if (k == 2) { if (C->rehook) code[(C->rehook - 1) >> 2].h = 0; C->rehook = PC(ip) + 1; C->limit = 0; ip->h = 0; decode(C, ip); goto *(const void *)(base + ip->h); }
    if (ip != C->seg) { RUNEND(ip - 1); C->n += ip - C->seg; C->seg = ip; }
    u64 t = k ? C->pc : C->lr & ~3ull; if (t >> 32 || t & 3) quitrun(C, ST_JUMP, "jump to %016llx out of the handler of %08x", (unsigned long long)t, PC(ip));
    if (k) CALL(PC(ip), (u32)t, 0, 1); else RETN((u32)t);
    ENTER(code + (t >> 2)); }
over:
    if (C->rehook) { code[(C->rehook - 1) >> 2].h = 0; C->rehook = 0; C->limit = C->reallimit; if (C->n < C->limit) GO; }
    C->ip = ip; C->stop = ST_LIMIT; snprintf(C->msg, sizeof C->msg, "limit of instructions reached at %08x", PC(ip)); return 0;

    /* ---- integer ---- */
L_nop: NEXT;
L_addi: R(d) = R(a) + ip->imm; NEXT;
L_li: R(d) = ip->imm; NEXT;
L_addic: { u64 x = R(a), y = x + ip->imm; C->ca = y < x; R(d) = y; NEXT; }
L_addic_: { u64 x = R(a), y = x + ip->imm; C->ca = y < x; R(d) = y; CR0(y); NEXT; }
L_subfic: { u64 x = R(a), y = ip->imm; C->ca = y >= x; R(d) = y - x; NEXT; }
L_mulli: R(d) = R(a) * (u64)ip->imm; NEXT;
L_ori: R(d) = R(a) | ip->imm; NEXT;
L_mr: R(d) = R(a); NEXT;
L_xori: R(d) = R(a) ^ ip->imm; NEXT;
L_andi_: { u64 v = R(a) & ip->imm; R(d) = v; CR0(v); NEXT; }
#define CMPS(name, T, y_) L_##name: { T x = (T)R(a), y = (T)(y_); C->cr[ip->d] = (x < y ? 8 : x > y ? 4 : 2) | C->so; NEXT; }
CMPS(cmpwi, i32, ip->imm) CMPS(cmplwi, u32, ip->imm) CMPS(cmpdi, i64, ip->imm) CMPS(cmpldi, u64, ip->imm)
CMPS(cmpw, i32, R(b)) CMPS(cmplw, u32, R(b)) CMPS(cmpd, i64, R(b)) CMPS(cmpld, u64, R(b))
#define RC(name, expr) L_##name: R(d) = (expr); NEXT; L_##name##_: { u64 v = (expr); R(d) = v; CR0(v); NEXT; }
RC(rlwinm, rot32(R(a), ip->c) & ip->imm)
RC(rlwimi, (rot32(R(a), ip->c) & ip->imm) | (R(d) & ~ip->imm))
RC(rlwnm, rot32(R(a), R(b) & 31) & ip->imm)
RC(rldm, rotl64(R(a), ip->c) & ip->imm)
RC(andm, R(a) & ip->imm)
RC(rldimi, (rotl64(R(a), ip->c) & ip->imm) | (R(d) & ~ip->imm))
RC(rldc, rotl64(R(a), R(b) & 63) & ip->imm)
RC(add, R(a) + R(b)) RC(subf, R(b) - R(a)) RC(neg, -R(a))
#define ADDC(name, x_, y_, ci_) L_##name: { u64 x = (x_), y = (y_), s = x + y; u32 k = s < x; u64 t = s + (ci_); C->ca = k | (t < s); R(d) = t; NEXT; } \
    L_##name##_: { u64 x = (x_), y = (y_), s = x + y; u32 k = s < x; u64 t = s + (ci_); C->ca = k | (t < s); R(d) = t; CR0(t); NEXT; }
ADDC(addc, R(a), R(b), 0) ADDC(adde, R(a), R(b), C->ca) ADDC(addze, R(a), 0, C->ca) ADDC(addme, R(a), ~0ull, C->ca)
ADDC(subfc, ~R(a), R(b), 1) ADDC(subfe, ~R(a), R(b), C->ca) ADDC(subfze, ~R(a), 0, C->ca) ADDC(subfme, ~R(a), ~0ull, C->ca)
RC(mullw, (u64)((i64)(i32)R(a) * (i32)R(b))) RC(mulld, R(a) * R(b))
RC(mulhw, (u64)((i64)(i32)R(a) * (i32)R(b) >> 32)) RC(mulhwu, (u64)(u32)R(a) * (u32)R(b) >> 32)
RC(mulhd, (u64)((__int128)(i64)R(a) * (i64)R(b) >> 64)) RC(mulhdu, (u64)((u128)R(a) * R(b) >> 64))
RC(divw, ({ i32 x = R(a), y = R(b); (u64)(u32)(!y || (x == INT32_MIN && y == -1) ? 0 : x / y); }))
RC(divwu, ({ u32 x = R(a), y = R(b); (u64)(y ? x / y : 0); }))
RC(divd, ({ i64 x = R(a), y = R(b); (u64)(!y || (x == INT64_MIN && y == -1) ? 0 : x / y); }))
RC(divdu, ({ u64 x = R(a), y = R(b); y ? x / y : 0; }))
L_xooe: xooe(C, ip); NEXT;
RC(and, R(a) & R(b)) RC(andc, R(a) & ~R(b)) RC(or, R(a) | R(b)) RC(orc, R(a) | ~R(b)) RC(xor, R(a) ^ R(b)) RC(nor, ~(R(a) | R(b))) RC(nand, ~(R(a) & R(b))) RC(eqv, ~(R(a) ^ R(b)))
RC(extsb, (u64)(i64)(i8)R(a)) RC(extsh, (u64)(i64)(i16)R(a)) RC(extsw, (u64)(i64)(i32)R(a))
RC(cntlzw, (u64)_lzcnt_u32(R(a))) RC(cntlzd, (u64)_lzcnt_u64(R(a)))
RC(slw, ({ u32 n = R(b) & 63; n > 31 ? 0ull : (u64)((u32)R(a) << n); })) RC(srw, ({ u32 n = R(b) & 63; n > 31 ? 0ull : (u64)((u32)R(a) >> n); }))
RC(sld, ({ u32 n = R(b) & 127; n > 63 ? 0ull : R(a) << n; })) RC(srd, ({ u32 n = R(b) & 127; n > 63 ? 0ull : R(a) >> n; }))
RC(sraw, ({ u32 n = R(b) & 63; i32 x = R(a); C->ca = x < 0 && (n > 31 || (x & ((1u << n) - 1))); (u64)(i64)(x >> (n > 31 ? 31 : n)); }))
RC(srawi, ({ u32 n = ip->c; i32 x = R(a); C->ca = x < 0 && (x & ((1u << n) - 1)); (u64)(i64)(x >> n); }))
RC(srad, ({ u32 n = R(b) & 127; i64 x = R(a); C->ca = x < 0 && (n > 63 || (x & ((1ull << n) - 1))); (u64)(x >> (n > 63 ? 63 : n)); }))
RC(sradi, ({ u32 n = ip->c; i64 x = R(a); C->ca = x < 0 && (x & ((1ull << n) - 1)); (u64)(x >> n); }))

    /* ---- branches, condition register, special registers ---- */
L_b: { insn *t = ip + ip->imm; LEAVE; if (ip->d) CALL(PC(ip), PC(t), 0, 1); ENTER(t); }
L_bl: { insn *t = ip + ip->imm; C->lr = PC(ip) + 4; LEAVE; CALL(PC(ip), PC(t), (u32)C->lr, 0); ENTER(t); }
L_bt: if (C->cr[ip->a] & ip->b) TAKE(ip + ip->imm); NEXT;
L_bf: if (!(C->cr[ip->a] & ip->b)) TAKE(ip + ip->imm); NEXT;
L_bdnz: if (--C->ctr) TAKE(ip + ip->imm); NEXT;
L_bdz: if (!--C->ctr) TAKE(ip + ip->imm); NEXT;
#define COND(bo, bi) (((bo) & 4 || (--C->ctr != 0) != ((bo) >> 1 & 1)) & ((bo) & 16 || crbit(C, bi) == ((bo) >> 3 & 1)))
L_bcx: { int t = COND(ip->b, ip->a); if (ip->d) C->lr = PC(ip) + 4;
    if (t) { insn *q = ip + ip->imm; LEAVE; if (ip->d && ip->imm != 1) CALL(PC(ip), PC(q), (u32)C->lr, 0); ENTER(q); } NEXT; }
L_blr: { u64 t = C->lr & ~3ull; if (unlikely(t >> 32)) goto badjump_lr; if (unlikely(C->clean)) wipe(C); LEAVE; RETN((u32)t); ENTER(code + (t >> 2)); }
L_bclrx: { u64 t = C->lr & ~3ull; int k = COND(ip->b, ip->a); if (ip->d) C->lr = PC(ip) + 4;
    if (k) { if (unlikely(t >> 32)) { C->lr = t; goto badjump_lr; } LEAVE; if (ip->d) CALL(PC(ip), (u32)t, (u32)C->lr, 0); else RETN((u32)t); ENTER(code + (t >> 2)); } NEXT; }
badjump_lr: C->ip = ip; quitrun(C, ST_JUMP, "return to %016llx at %08x: no address", (unsigned long long)C->lr, PC(ip));
badjump_ctr: C->ip = ip; quitrun(C, ST_JUMP, "jump to %016llx (counter register) at %08x: no address", (unsigned long long)C->ctr, PC(ip));
L_bcctr: { u64 t = C->ctr & ~3ull; if (unlikely(t >> 32)) goto badjump_ctr; LEAVE; if (CORE && isfn(t)) CALL(PC(ip), (u32)t, 0, 1); ENTER(code + (t >> 2)); }
L_bcctrl: { u64 t = C->ctr & ~3ull; if (unlikely(t >> 32)) goto badjump_ctr; C->lr = PC(ip) + 4; LEAVE; CALL(PC(ip), (u32)t, (u32)C->lr, 0); ENTER(code + (t >> 2)); }
L_bcctrx: { u64 t = C->ctr & ~3ull; int k = ip->b & 16 || crbit(C, ip->a) == (ip->b >> 3 & 1); if (unlikely(k && t >> 32)) goto badjump_ctr; if (ip->d) C->lr = PC(ip) + 4;
    if (k) { LEAVE; if (ip->d) CALL(PC(ip), (u32)t, (u32)C->lr, 0); ENTER(code + (t >> 2)); } NEXT; }
L_sc: { C->ip = ip; int k = dosys(C, ip); if (k == 3) { C->ip = ip + 1; return 0; } if (k == 1) { u64 t = C->pc; if (t >> 32 || t & 3) quitrun(C, ST_JUMP, "jump to %016llx out of a system call", (unsigned long long)t); TAKE(code + (t >> 2)); } NEXT; }
#define TRAP(name, T, y) L_##name: if (unlikely(trapcond(ip->d, (T)R(a), (T)(y)))) { C->ip = ip; quitrun(C, ST_TRAP, "trap instruction at %08x", PC(ip)); } NEXT;
L_tw: if (unlikely(trapcond(ip->d, (i32)R(a), (i32)R(b)))) goto trap; NEXT;
L_twi: if (unlikely(trapcond(ip->d, (i32)R(a), (i32)ip->imm))) goto trap; NEXT;
L_td: if (unlikely(trapcond(ip->d, R(a), R(b)))) goto trap; NEXT;
L_tdi: if (unlikely(trapcond(ip->d, R(a), ip->imm))) goto trap; NEXT;
trap: C->ip = ip; quitrun(C, ST_TRAP, "trap instruction at %08x", PC(ip));
L_mcrf: C->cr[ip->d] = C->cr[ip->a]; NEXT;
L_crop: crop(C, ip); NEXT;
L_mfcr: R(d) = getcr(C); NEXT;
L_mfocrf: { u32 k = _lzcnt_u32(ip->imm << 24) & 7; R(d) = (u32)C->cr[k] << (28 - 4 * k); NEXT; }
L_mtcrf: setcr(C, R(a), ip->imm); NEXT;
L_mcrxr: C->cr[ip->d] = C->so << 3 | C->ov << 2 | C->ca << 1; C->so = C->ov = C->ca = 0; NEXT;
L_mfspr: mfspr(C, ip); NEXT;
L_mtspr: mtspr(C, ip); NEXT;
L_mtlr: C->lr = R(a); NEXT;
L_mflr: R(d) = C->lr; NEXT;
L_mtctr: C->ctr = R(a); NEXT;

    /* ---- loads and stores ---- */
#define LOADS(name, RD, DST, conv) \
L_##name: { u64 ea = R(a) + ip->imm, v; RD(v, ea); DST = conv; NEXT; } \
L_##name##u: { u64 ea = R(a) + ip->imm, v; RD(v, ea); DST = conv; R(a) = ea; NEXT; } \
L_##name##x: { u64 ea = R(a) + R(b), v; RD(v, ea); DST = conv; NEXT; } \
L_##name##ux: { u64 ea = R(a) + R(b), v; RD(v, ea); DST = conv; R(a) = ea; NEXT; }
LOADS(lbz, RD8, R(d), v) LOADS(lhz, RD16, R(d), v) LOADS(lha, RD16, R(d), (u64)(i64)(i16)v) LOADS(lwz, RD32, R(d), v) LOADS(lwa, RD32, R(d), (u64)(i64)(i32)v) LOADS(ld, RD64, R(d), v)
LOADS(lfs, RD32, C->f[ip->d].u, s2d(v)) LOADS(lfd, RD64, C->f[ip->d].u, v)
#define STORES(name, WR, src) \
L_##name: { u64 ea = R(a) + ip->imm, v = src; WR(ea, v); NEXT; } \
L_##name##u: { u64 ea = R(a) + ip->imm, v = src; WR(ea, v); R(a) = ea; if (unlikely(ip->a == 1) && (u32)ea < C->low) C->low = ea; NEXT; } \
L_##name##x: { u64 ea = R(a) + R(b), v = src; WR(ea, v); NEXT; } \
L_##name##ux: { u64 ea = R(a) + R(b), v = src; WR(ea, v); R(a) = ea; if (unlikely(ip->a == 1) && (u32)ea < C->low) C->low = ea; NEXT; }
STORES(stb, WR8, R(d)) STORES(sth, WR16, R(d)) STORES(stw, WR32, R(d)) STORES(std, WR64, R(d)) STORES(stfs, WR32, d2s(C->f[ip->d].u)) STORES(stfd, WR64, C->f[ip->d].u)
L_stfiwx: { u64 ea = R(a) + R(b), v = C->f[ip->d].u; WR32(ea, v); NEXT; }
L_lhbrx: { u64 ea = R(a) + R(b), v; RD16(v, ea); R(d) = __builtin_bswap16(v); NEXT; }
L_lwbrx: { u64 ea = R(a) + R(b), v; RD32(v, ea); R(d) = __builtin_bswap32(v); NEXT; }
L_ldbrx: { u64 ea = R(a) + R(b), v; RD64(v, ea); R(d) = __builtin_bswap64(v); NEXT; }
L_sthbrx: { u64 ea = R(a) + R(b), v = __builtin_bswap16(R(d)); WR16(ea, v); NEXT; }
L_stwbrx: { u64 ea = R(a) + R(b), v = __builtin_bswap32(R(d)); WR32(ea, v); NEXT; }
L_stdbrx: { u64 ea = R(a) + R(b), v = __builtin_bswap64(R(d)); WR64(ea, v); NEXT; }
L_lmw: { u64 ea = R(a) + ip->imm, v; for (int i = ip->d; i < 32; i++, ea += 4) { RD32(v, ea); C->r[i] = v; } NEXT; }
L_stmw: { u64 ea = R(a) + ip->imm; for (int i = ip->d; i < 32; i++, ea += 4) { u64 v = C->r[i]; WR32(ea, v); } NEXT; }
L_lsw: C->ip = ip; strload(C, ip); NEXT;
L_stsw: C->ip = ip; strstore(C, ip); NEXT;
#define CKRES(n) if (unlikely(ea & ((n) - 1))) { C->ip = ip; C->fea = ea; quitrun(C, ST_FAULT, "address %08x of a reservation instruction is not aligned", (u32)ea); }
L_lwarx: { u64 ea = R(a) + R(b), v; CKRES(4) RD32(v, ea); R(d) = v; C->res = (ea & ~127ull) + 1; NEXT; }
L_ldarx: { u64 ea = R(a) + R(b), v; CKRES(8) RD64(v, ea); R(d) = v; C->res = (ea & ~127ull) + 1; NEXT; }
#define STCX(WR) u64 ea = R(a) + R(b), v = R(d); int ok = C->res == (ea & ~127ull) + 1 && !(C->scfail && ++C->sccount % C->scfail == 0); if (ok) WR(ea, v); C->res = 0; C->cr[0] = (ok ? 2 : 0) | C->so; NEXT;
L_stwcx: { STCX(WR32) }
L_stdcx: { STCX(WR64) }
#define BADV(ea, f) unlikely((pf[(u32)(ea) >> 12] & (f)) | ((ea) >> 32))
L_dcbz: { u64 ea = (R(a) + R(b)) & ~127ull; if (BADV(ea, PF_W)) { C->ip = ip; stvslow(C, ea, 128); ea = (u32)ea; } memset(m + ea, 0, 128); NEXT; }

    /* ---- floating point ---- */
#define FD(x) C->f[ip->d].f = (x)
#define FP2(name, expr, na, nb, nc) L_##name: { double a = F(a), b = F(b), c = F(c), r = expr; if (unlikely(r != r)) r = nanof(na, nb, nc); FD(r); NEXT; }
#define FMA(x, y, z) _mm_cvtsd_f64(_mm_fmadd_sd(_mm_set_sd(x), _mm_set_sd(y), _mm_set_sd(z)))
FP2(fadd, a + b, a, b, b) FP2(fsub, a - b, a, b, b) FP2(fmul, a * c, a, c, c) FP2(fdiv, a / b, a, b, b) FP2(fsqrt, _mm_cvtsd_f64(_mm_sqrt_sd(_mm_setzero_pd(), _mm_set_sd(b))), b, b, b)
FP2(fmadd, FMA(a, c, b), a, b, c) FP2(fmsub, FMA(a, c, -b), a, b, c)
#define FPN(name, expr) L_##name: { double a = F(a), b = F(b), c = F(c), r = expr; if (unlikely(r != r)) r = nanof(a, b, c); else r = -r; FD(r); NEXT; }
FPN(fnmadd, FMA(a, c, b)) FPN(fnmsub, FMA(a, c, -b))
    /* single precision: see fixs() */
#define FS(name, expr, op, xa, xc, xb) L_##name: { double a = F(a), b = F(b), c = F(c), r = expr; if (unlikely(hard(r))) r = fixs(C, op, xa, xc, xb, r); else r = (double)(float)r; FD(r); NEXT; }
FS(fadds, a + b, FX_FMA, a, 1.0, b) FS(fmuls, a * c, FX_FMA, a, c, 0.0) FS(fdivs, a / b, FX_DIV, a, 1.0, b) FS(fsqrts, _mm_cvtsd_f64(_mm_sqrt_sd(_mm_setzero_pd(), _mm_set_sd(b))), FX_SQRT, b, 1.0, b) FS(fmadds, FMA(a, c, b), FX_FMA, a, c, b)
    /* minus b: the sign of a NaN in b must stay */
#define FSM(name, expr, xc, NEG) L_##name: { double a = F(a), b = F(b), c = F(c), r = expr; if (unlikely(hard(r))) { if (r != r) r = nanof(a, b, xc); else { r = fixs(C, FX_FMA, a, xc, -b, r); r = NEG r; } } else { r = (double)(float)r; r = NEG r; } FD(r); NEXT; }
FSM(fsubs, a - b, 1.0, +) FSM(fmsubs, FMA(a, c, -b), c, +) FSM(fnmsubs, FMA(a, c, -b), c, -)
L_fnmadds: { double a = F(a), b = F(b), c = F(c), r = FMA(a, c, b); if (unlikely(hard(r))) { if (r != r) r = nanof(a, b, c); else r = -fixs(C, FX_FMA, a, c, b, r); } else r = -(double)(float)r; FD(r); NEXT; }
L_fres: FD(e_fres(F(b))); NEXT;
L_frsqrte: FD(e_frsqrte(F(b))); NEXT;
L_fsel: C->f[ip->d].u = F(a) >= 0 ? C->f[ip->c].u : C->f[ip->b].u; NEXT;
L_fcmpu: { double a = F(a), b = F(b); C->cr[ip->d] = a < b ? 8 : a > b ? 4 : a == b ? 2 : 1; NEXT; }
L_frsp: { double b = F(b); FD((double)(float)b); NEXT; }
L_fctiw: { static const u8 k[4] = { 0, 1, 2, 3 }; C->f[ip->d].u = sat32(F(b), k[C->fpscr & 3]); NEXT; }
L_fctiwz: C->f[ip->d].u = sat32(F(b), 1); NEXT;
L_fctid: C->f[ip->d].u = sat64(F(b), C->fpscr & 3); NEXT;
L_fctidz: C->f[ip->d].u = sat64(F(b), 1); NEXT;
L_fcfid: FD((double)(i64)C->f[ip->b].u); NEXT;
L_fmr: C->f[ip->d].u = C->f[ip->b].u; NEXT;
L_fneg: C->f[ip->d].u = C->f[ip->b].u ^ 1ull << 63; NEXT;
L_fabs: C->f[ip->d].u = C->f[ip->b].u & ~(1ull << 63); NEXT;
L_fnabs: C->f[ip->d].u = C->f[ip->b].u | 1ull << 63; NEXT;
L_mffs: C->f[ip->d].u = 0xfff8000000000000ull | C->fpscr; NEXT;
L_mtfs: mtfs(C, ip); NEXT;
L_mcrfs: C->cr[ip->d] = C->fpscr >> (28 - 4 * ip->a) & 15; NEXT;

    /* ---- vectors: loads and stores ---- */
L_lvx: { u64 ea = (R(a) + R(b)) & ~15ull; if (BADV(ea, PF_R)) { C->ip = ip; ldvslow(C, ea, 16); ea = (u32)ea; } V(d) = _mm_shuffle_epi8(_mm_load_si128((__m128i *)(m + ea)), rev); NEXT; }
L_stvx: { u64 ea = (R(a) + R(b)) & ~15ull; if (BADV(ea, PF_W)) { C->ip = ip; stvslow(C, ea, 16); ea = (u32)ea; } _mm_store_si128((__m128i *)(m + ea), _mm_shuffle_epi8(V(d), rev)); NEXT; }
L_lvlx: { u64 ea = R(a) + R(b); u32 k = ea & 15; ea &= ~15ull; if (BADV(ea, PF_R)) { C->ip = ip; ldvslow(C, ea, 16); ea = (u32)ea; } __m128i x = _mm_shuffle_epi8(_mm_load_si128((__m128i *)(m + ea)), rev); V(d) = SHL(x, k); NEXT; }
L_lvrx: { u64 ea = R(a) + R(b); u32 k = ea & 15; ea &= ~15ull; if (!k) { V(d) = _mm_setzero_si128(); NEXT; } if (BADV(ea, PF_R)) { C->ip = ip; ldvslow(C, ea, 16); ea = (u32)ea; } __m128i x = _mm_shuffle_epi8(_mm_load_si128((__m128i *)(m + ea)), rev); V(d) = SHR16(x, k); NEXT; }
L_stvlx: { u64 ea = R(a) + R(b); u32 k = ea & 15; if (BADV(ea, PF_W)) { C->ip = ip; stvslow(C, ea, 16 - k); ea = (u32)ea; } const u8 *s = C->v[ip->d].b; for (u32 i = 0; i < 16 - k; i++) m[ea + i] = s[15 - i]; NEXT; }
L_stvrx: { u64 ea = R(a) + R(b); u32 k = ea & 15; ea &= ~15ull; if (!k) NEXT; if (BADV(ea, PF_W)) { C->ip = ip; stvslow(C, ea, k); ea = (u32)ea; } const u8 *s = C->v[ip->d].b; for (u32 i = 0; i < k; i++) m[ea + i] = s[k - 1 - i]; NEXT; }
L_stvebx: { u64 ea = R(a) + R(b), v = EB(C->v[ip->d], ea & 15); WR8(ea, v); NEXT; }
L_stvehx: { u64 ea = (R(a) + R(b)) & ~1ull, v = EH(C->v[ip->d], ea >> 1 & 7); WR16(ea, v); NEXT; }
L_stvewx: { u64 ea = (R(a) + R(b)) & ~3ull, v = EW(C->v[ip->d], ea >> 2 & 3); WR32(ea, v); NEXT; }
L_lvsl: { u32 k = (R(a) + R(b)) & 15; V(d) = _mm_add_epi8(rev, _mm_set1_epi8(k)); NEXT; }
L_lvsr: { u32 k = (R(a) + R(b)) & 15; V(d) = _mm_add_epi8(rev, _mm_set1_epi8(16 - k)); NEXT; }

    /* ---- vectors: arithmetic; small numbers count as zero before and after (non Java mode) ---- */
#define VFP(name, expr, na, nb, nc) L_##name: { __m128 a = fz(C, VF(a)), b = fz(C, VF(b)), c = fz(C, VF(c)), r; (void)c; NEAREST(C, r = expr); r = fz(C, r); if (unlikely(anynan(r))) r = vnan(r, na, nb, nc); VF(d) = r; NEXT; }
VFP(vaddfp, _mm_add_ps(a, b), a, b, b) VFP(vsubfp, _mm_sub_ps(a, b), a, b, b) VFP(vmaddfp, _mm_fmadd_ps(a, c, b), a, b, c) VFP(vnmsubfp, _mm_xor_ps(_mm_fmsub_ps(a, c, b), _mm_set1_ps(-0.0f)), a, b, c)
#define VMM(name, expr) L_##name: { __m128 a = fz(C, VF(a)), b = fz(C, VF(b)), u = _mm_cmpunord_ps(a, b), r = expr; if (unlikely(_mm_movemask_ps(u))) r = vnan(_mm_or_ps(r, u), a, b, b); VF(d) = r; NEXT; }
VMM(vmaxfp, _mm_and_ps(_mm_max_ps(a, b), _mm_max_ps(b, a))) VMM(vminfp, _mm_or_ps(_mm_min_ps(a, b), _mm_min_ps(b, a)))
L_vperm: { __m128i s = V(c), k = _mm_andnot_si128(s, _mm_set1_epi8(15)); V(d) = _mm_blendv_epi8(_mm_shuffle_epi8(V(a), k), _mm_shuffle_epi8(V(b), k), _mm_slli_epi16(s, 3)); NEXT; }
L_vsldoi: { u32 k = ip->c; V(d) = _mm_or_si128(SHL(V(a), k), SHR16(V(b), k)); NEXT; }
L_vsel: { __m128i c = V(c); V(d) = _mm_or_si128(_mm_andnot_si128(c, V(a)), _mm_and_si128(c, V(b))); NEXT; }
L_vspltw: V(d) = _mm_set1_epi32(C->v[ip->b].w[ip->c]); NEXT;
L_vsplth: V(d) = _mm_set1_epi16(C->v[ip->b].h[ip->c]); NEXT;
L_vspltb: V(d) = _mm_set1_epi8(C->v[ip->b].b[ip->c]); NEXT;
L_vspltis: V(d) = _mm_set1_epi32(ip->imm); NEXT;
L_vand: V(d) = _mm_and_si128(V(a), V(b)); NEXT;
L_vandc: V(d) = _mm_andnot_si128(V(b), V(a)); NEXT;
L_vor: V(d) = _mm_or_si128(V(a), V(b)); NEXT;
L_vxor: V(d) = _mm_xor_si128(V(a), V(b)); NEXT;
L_vnor: V(d) = _mm_xor_si128(_mm_or_si128(V(a), V(b)), _mm_set1_epi32(-1)); NEXT;
L_vmrghw: V(d) = _mm_unpackhi_epi32(V(b), V(a)); NEXT;
L_vmrglw: V(d) = _mm_unpacklo_epi32(V(b), V(a)); NEXT;
L_vadduwm: V(d) = _mm_add_epi32(V(a), V(b)); NEXT;
L_vsubuwm: V(d) = _mm_sub_epi32(V(a), V(b)); NEXT;
L_vslw: V(d) = _mm_sllv_epi32(V(a), _mm_and_si128(V(b), _mm_set1_epi32(31))); NEXT;
L_vsrw: V(d) = _mm_srlv_epi32(V(a), _mm_and_si128(V(b), _mm_set1_epi32(31))); NEXT;
L_vsraw: V(d) = _mm_srav_epi32(V(a), _mm_and_si128(V(b), _mm_set1_epi32(31))); NEXT;
#define VCMPF(name, f) L_##name: { __m128i r = _mm_castps_si128(f(fz(C, VF(a)), fz(C, VF(b)))); V(d) = r; if (ip->c) cr6(C, r); NEXT; }
VCMPF(vcmpeqfp, _mm_cmpeq_ps) VCMPF(vcmpgefp, _mm_cmpge_ps) VCMPF(vcmpgtfp, _mm_cmpgt_ps)
#define VCMPI(name, expr) L_##name: { __m128i a = V(a), b = V(b), r = expr; V(d) = r; if (ip->c) cr6(C, r); NEXT; }
VCMPI(vcmpequw, _mm_cmpeq_epi32(a, b)) VCMPI(vcmpgtsw, _mm_cmpgt_epi32(a, b)) VCMPI(vcmpgtuw, _mm_cmpgt_epi32(_mm_xor_si128(a, _mm_set1_epi32(0x80000000)), _mm_xor_si128(b, _mm_set1_epi32(0x80000000))))
L_vcfsx: { __m128 r, k = _mm_castsi128_ps(_mm_set1_epi32((127 - ip->a) << 23)); __m128i b = V(b); NEAREST(C, r = _mm_mul_ps(_mm_cvtepi32_ps(b), k)); VF(d) = r; NEXT; }
L_vctsxs: { __m128 b = fz(C, VF(b)), s = _mm_mul_ps(b, _mm_castsi128_ps(_mm_set1_epi32((127 + ip->a) << 23))), big = _mm_cmpge_ps(s, _mm_set1_ps(2147483648.0f));
    if (unlikely(_mm_movemask_ps(_mm_or_ps(big, _mm_cmple_ps(s, _mm_set1_ps(-2147483648.0f)))))) C->sat = 1;
    V(d) = _mm_and_si128(_mm_xor_si128(_mm_cvttps_epi32(s), _mm_castps_si128(big)), _mm_castps_si128(_mm_cmpord_ps(s, s))); NEXT; }
L_vest: vest(C, ip); NEXT;
L_vmisc: C->ip = ip; vmisc(C, ip); NEXT;
}
#endif
