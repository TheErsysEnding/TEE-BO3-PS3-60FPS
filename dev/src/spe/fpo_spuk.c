/* fpo_spu.c - the part that runs inside the game's own SPE job r_shaderpatch_ps3, called just before a finished pixel program is copied to the video memory (stub.s) */
#include <spu_intrinsics.h>
typedef unsigned int u32; extern int fpo(vector unsigned int *prog, int nq, u32 ct, int *regs);
#define Q(a) (*(vector unsigned int *)(a))                /* variables of the job (local store) */
/* mark, switches (1 on, 2 count, 4 every program), shortest program in units of 16 bytes, address of the counters; address of the table, least gain in 1/256, registers: value, rule (0 value more, 1 at least value; +16*n only programs with at least n texture reads) */
const unsigned int head[8] __attribute__((section(".head"), aligned(16))) = { 0x2b0b3, 1, 40, 0, 0, 40, 0, 0 };
extern void start(void) __attribute__((section(".start")));
void *memcpy(void *d, const void *s, unsigned long n) { char *a = d; const char *b = s; while (n--) *a++ = *b++; return d; }
#define TAB 512
static unsigned char tab[TAB] __attribute__((aligned(128)));                 /* per template: 0 unknown, 1 worth it, 2 not */
static vector unsigned int have __attribute__((section(".data"))) = { 0, 0, 0, 0 };
static unsigned char line[128] __attribute__((aligned(128)));
/* The same finished program often comes several times in one job (14 of 35 of the effects): the last results are kept, found by a checksum of 128 bits over the long program */
#define SLOTS 9
#define KEEP 80
static vector unsigned int ck[SLOTS], cp[SLOTS][KEEP]; static u32 cl[SLOTS], cn;
/* every step is reversible: two programs that differ in one place only never get the same sum */
#define MIX(x, q) (x = spu_xor(x, q), x = spu_add(x, spu_sl(x, 7)), x = spu_rlqwbyte(x, 4), x = spu_xor(x, spu_and(spu_rlqwbyte(x, 4), odd)), x = spu_rl(x, 11))
static vector unsigned int sum(const vector unsigned int *p, u32 n, u32 seed) {
    const vector unsigned int odd = { ~0u, 0, ~0u, 0 }; vector unsigned int a = spu_splats(seed), b = spu_add(a, 0x3c6ef372), c = spu_add(a, 0x1b873593), d = spu_add(a, 0x5bd1e995); u32 i;
    for (i = 0; i + 4 <= n; i += 4) { MIX(a, p[i]); MIX(b, p[i + 1]); MIX(c, p[i + 2]); MIX(d, p[i + 3]); }
    for (; i < n; i++) MIX(a, p[i]);
    MIX(a, b); MIX(a, c); MIX(a, d); return a;
}
#define GET ((void (*)(void *, u32, u32))0x6728)          /* the job's own functions: 2728 copy into the local store (waits), 43f0 atomic addition */
#define ADD ((u32 (*)(void *, unsigned long long, u32))0x83f0)
static void add(u32 ea, u32 v) { ADD(line, ea, v); }
static void work(void) {
    vector unsigned int *prog = (vector unsigned int *)0x1ed80; u32 size = spu_extract(Q(0xc730), 0), nq = size >> 4, flags = spu_extract((vector unsigned char)Q(0xc770), 1), regs0 = spu_extract(Q(0xc750), 0), key = spu_extract(Q(0xc710), 2); int regs = 0, n; const volatile u32 *h = (const volatile u32 *)head; u32 sw = h[1], ea = h[3], tb = h[4], i, k, t0 = 0, s, j; vector unsigned int sm;
    if (!(sw & 1) || nq < h[2] || nq > 400) return;
    if (tb && !spu_extract(have, 0)) { GET(tab, tb, TAB); have = spu_insert(1u, have, 0); }
    i = (key >> 7 ^ key >> 17) & (TAB - 1); k = tb ? tab[i] : 1;
    if (k == 2 && !(sw & 4)) return;
    if (sw & 2) t0 = spu_readch(SPU_RdDec);
    if (!spu_extract(have, 1)) { for (s = 0; s < SLOTS; s++) cl[s] = 0; cn = 0; have = spu_insert(1u, have, 1); }
    sm = sum(prog, nq, size << 16 ^ flags << 8 ^ regs0);
    for (s = 0; s < SLOTS; s++) if (cl[s] && spu_extract(spu_gather(spu_cmpeq(ck[s], sm)), 0) == 15) break;
    if (s < SLOTS) { n = cl[s] >> 8 & 0xffff; regs = cl[s] & 0xff; for (j = 0; j < (u32)n; j++) prog[j] = cp[s][j]; if (sw & 2) add(ea + 16, 1); }
    else {
        n = fpo(prog, nq, (flags & 0xc0) | (flags & 1 ? 14 : 0), &regs);
        if (n <= KEEP) { ck[cn] = sm; cl[cn] = 1u << 24 | (u32)n << 8 | (regs & 0xff); for (j = 0; j < (u32)n; j++) cp[cn][j] = prog[j]; cn = cn + 1 == SLOTS ? 0 : cn + 1; }
    }
    if (n) { Q(0xc730) = spu_insert((u32)n << 4, Q(0xc730), 0); if (regs < 2) regs = 2; if ((u32)regs < regs0) Q(0xc750) = spu_insert((u32)regs, Q(0xc750), 0); }
    if (!k) { u32 q = i & ~15u; tab[i] = n && (nq - n) * 256 >= nq * h[5] ? 1 : 2; spu_writech(MFC_LSA, (u32)&tab[q]); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, tb + q); spu_writech(MFC_Size, 16); spu_writech(MFC_TagID, 0); spu_writech(MFC_Cmd, 0x20); spu_writech(MFC_WrTagMask, 1); spu_writech(MFC_WrTagUpdate, 2); (void)spu_readch(MFC_RdTagStat); }
    if (sw & 2) { u32 t = t0 - spu_readch(SPU_RdDec); add(ea, 1); add(ea + 4, t); add(ea + 8, nq); add(ea + 12, n ? n : nq); }
}
/* Fewer pixels in flight keep the texture cache warm: the register count of a program decides how many pixels the chip works on at the same time */
void start(void) {
    const volatile u32 *h = (const volatile u32 *)head; u32 v = h[6], m = h[7], r, n; work(); if (!v) return;
    if (m >> 4) {
        const u32 *p = (const u32 *)0x1ed80, *e = p + (spu_extract(Q(0xc730), 0) >> 2); n = 0;
        while (p < e) { u32 o = p[0] >> 8 & 0x3f; n += o == 0x17 || o == 0x18 || o == 0x19 || o == 0x2f || o == 0x31; p += ((p[1] >> 16 & 3) == 2 || (p[2] >> 16 & 3) == 2 || (p[3] >> 16 & 3) == 2) ? 8 : 4; }
        if (n < (m >> 4)) return;
    }
    r = spu_extract(Q(0xc750), 0); Q(0xc750) = spu_insert(m & 1 ? (r < v ? v : r) : r + v, Q(0xc750), 0);
}
