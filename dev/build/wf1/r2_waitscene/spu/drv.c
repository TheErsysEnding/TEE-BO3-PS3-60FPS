/* drv.c: runs the figures program with (OV set) or without the memory of lines; every word taken out of it is compared with the main memory */
#include "spusim.h"
#include <stdlib.h>
u32 OV[0x10000]; extern int ofp_run(u32 *), exp_run(u32 *); extern void ea_get(u32 ea, void *p, u32 n); u64 nhit[8], nstale[8], nfill; extern u64 dman; FILE *hitlog;
static u32 be(u32 x) { return __builtin_bswap32(x); }
#include "extsym.h"
static const struct { u32 a; int k, s; } ENT[] = { EXT_LIST };         /* entry, number of the counter, bytes (0 = block) */
static int kind(u32 pc) { int i; for (i = 0; i < sizeof ENT / sizeof *ENT; i++) if (ENT[i].a == pc) return i; return -1; }
int ofl2_run(u32 pc) {
    for (;;) {
        if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc == 0x3fff8) { stopat = 0x1eca0; return 1; }
        u32 o = pc; int r, e = OV[0x4004 >> 2] && ((pc >= 0x26080 && pc < 0x27000) || (pc >= 0x1f640 && pc < 0x1f6d8)), k = e ? kind(pc) : -1; u32 a = R[3].w[0], n = R[4].w[0], b = R[5].w[0], ret = R[0].w[0]; u64 d = dman; u8 x[4096];
        r = e ? exp_run(&pc) : ofp_run(&pc);
        if (r != 2) return r;
        if (pc == o) { stopat = pc; return -2; }
        if (k >= 0) { int sz = ENT[k].s, k_ = k; k = ENT[k].k; nfill += dman - d; nhit[k]++;
            if (hitlog) { u32 q[4] = { ret - 4, a, sz ? sz : n, (u32)dman }; fwrite(q, 4, 4, hitlog); }
            if (pc != (ret & 0x3fffc)) { fprintf(stderr, "ext %x came back to %x instead of %x\n", o, pc, ret); exit(5); }
            if (sz) { u32 s = sz, v = 0; ea_get(a, x, s); u32 i; for (i = 0; i < s; i++) v = v << 8 | x[i]; if (v != R[3].w[0]) { if (nstale[k]++ < 20) fprintf(stderr, "stale: %x kind %d from %x: %x, memory %x\n", a, k, ret - 4, R[3].w[0], v); } }
            else if (n) { u32 lo = a & ~15, hi = (a + n + 15) & ~15; if (hi - lo > 4096) { fprintf(stderr, "block %x\n", hi - lo); exit(5); } ea_get(lo, x, hi - lo); if (R[3].w[0] != b + (a & 127)) { fprintf(stderr, "block result %x\n", R[3].w[0]); exit(5); } if (memcmp(x, LS + ((b + (a & 127)) & 0x3fff0), hi - lo)) { if (nstale[k]++ < 20) fprintf(stderr, "stale block: %x %x from %x\n", a, n, ret - 4); } } } } }
