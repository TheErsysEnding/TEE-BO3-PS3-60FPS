/* drv.c: runs the figures program with (OV set) or without the memory of lines; every word taken out of it is compared with the main memory */
#include "spusim.h"
#include <stdlib.h>
u32 OV[0x10000]; extern int ofp_run(u32 *), exp_run(u32 *); extern void ea_get(u32 ea, void *p, u32 n); u64 nhit[8], nstale[8], nfill; extern u64 dman;
static u32 be(u32 x) { return __builtin_bswap32(x); }
#include "extsym.h"
static const struct { u32 a; int k, s; } ENT[] = { EXT_LIST };         /* entry, number of the counter, bytes (0 = block) */
static int kind(u32 pc) { int i; for (i = 0; i < sizeof ENT / sizeof *ENT; i++) if (ENT[i].a == pc) return i; return -1; }
FILE *setlog; int c_set;
/* checker: call 194a8 -> 1a198 (search of the set of constants, append when missing): note the wanted set and the number that came back */
int ofl2_run(u32 pc) { u32 setp = 0;
    for (;;) {
        if (pc == 0x3fff0) { setp = R[3].w[0] & 0x3ffff; if (c_set & 2) { static u32 q = 1; extern int set_seed; if (q == 1) q = 99991u * (set_seed + 7); q ^= q << 13; q ^= q >> 17; q ^= q << 5; static const u32 val[4] = {0, 0x3f800000, 0x3f000000, 0x3e800000}; u32 v = val[q >> 9 & (c_set & 8 ? 3 : 1)]; if (c_set & 8 && !(q >> 9 & 3)) v = 0x3f800000; LS[setp + 4] = v >> 24; LS[setp + 5] = v >> 16; LS[setp + 6] = LS[setp + 7] = 0; } memset(&R[0], 0, sizeof R[0]); R[0].w[0] = 0x3ffe8; pc = 0x1a198; continue; }
        if (pc == 0x3ffe8) { if (setlog) { int i; fprintf(setlog, "%u ", R[3].w[0]); for (i = 0; i < 120; i++) fprintf(setlog, "%02x", LS[(setp + i) & 0x3ffff]); { extern int fig_curjob(void); fprintf(setlog, " %d\n", fig_curjob()); } fflush(setlog); } { extern void (*spu_yield)(int); extern unsigned fig_rnd(void); int n = c_set & 4 && spu_yield ? fig_rnd() % 60 : 0; while (n--) spu_yield(1); } pc = 0x194ac; continue; }
        /* unit test of the search 1a198: 3ffe0 = behind the loader of the job, 3ffdc = back from a search */
        if (pc == 0x3ffe0) { extern unsigned unit_n(void); ea_get(0x2552200, LS + 0x23300, 0x360); memset(LS + 0x25fd0, 0, 16); LS[0x25fd1] = 2; LS[0x25fd2] = 0x33; LS[0x30000] = 0; LS[0x30001] = unit_n(); pc = 0x3ffdc; }
        if (pc == 0x3ffdc) { extern int unit_next(int first, u32 res, u8 *set); extern void (*spu_yield)(int); extern unsigned unit_gap(void);
            unit_next(LS[0x30000] == 0, R[3].w[0], LS + 0x30100); if (LS[0x30000]++ == LS[0x30001]) { pc = 0x3fffc; } else { int n = unit_gap(); while (n-- && spu_yield) spu_yield(1); unit_next(2, 0, LS + 0x30100); memset(&R[0], 0, sizeof R[0]); R[0].w[0] = 0x3ffdc; { int i; for (i = 0; i < 4; i++) R[3].w[i] = 0x30100; } pc = 0x1a198; continue; } }
        if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc == 0x3fff8) { stopat = 0x1eca0; return 1; }
        u32 o = pc; int r, e = OV[0x4004 >> 2] && ((pc >= 0x26080 && pc < 0x27000) || (pc >= 0x1f640 && pc < 0x1f6d8)), k = e ? kind(pc) : -1; u32 a = R[3].w[0], n = R[4].w[0], b = R[5].w[0], ret = R[0].w[0]; u64 d = dman; u8 x[4096];
        r = e ? exp_run(&pc) : ofp_run(&pc);
        if (r != 2) return r;
        if (pc == o) { stopat = pc; return -2; }
        if (k >= 0) { int sz = ENT[k].s, k_ = k; k = ENT[k].k; nfill += dman - d; nhit[k]++;
            if (pc != (ret & 0x3fffc)) { fprintf(stderr, "ext %x came back to %x instead of %x\n", o, pc, ret); exit(5); }
            if (sz) { u32 s = sz, v = 0; ea_get(a, x, s); u32 i; for (i = 0; i < s; i++) v = v << 8 | x[i]; if (v != R[3].w[0]) { if (nstale[k]++ < 20) fprintf(stderr, "stale: %x kind %d from %x: %x, memory %x\n", a, k, ret - 4, R[3].w[0], v); } }
            else if (n) { u32 lo = a & ~15, hi = (a + n + 15) & ~15; if (hi - lo > 4096) { fprintf(stderr, "block %x\n", hi - lo); exit(5); } ea_get(lo, x, hi - lo); if (R[3].w[0] != b + (a & 127)) { fprintf(stderr, "block result %x\n", R[3].w[0]); exit(5); } if (memcmp(x, LS + ((b + (a & 127)) & 0x3fff0), hi - lo)) { if (nstale[k]++ < 20) fprintf(stderr, "stale block: %x %x from %x\n", a, n, ret - 4); } } } } }
