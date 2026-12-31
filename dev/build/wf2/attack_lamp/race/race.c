/* race.c: the memory of a finished list is given out again and filled WHILE the part reads the list (checker attack_lamp).
 *   race mem.bin runs seed
 * Order as in the game (40f5b0): number of the new picture into the block (+ca60c), counter of the command memory back (+da268), then pieces are given out from there on (counter first, contents later, in any order).
 * Invariant: finished() says 'not now' or it says 'fine' with exactly the sum of the untouched list; it never touches memory that does not exist and never says 'may not be kept'. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <setjmp.h>
#include <unistd.h>
typedef unsigned int u32; typedef unsigned char u8; typedef unsigned long long u64;
static u8 *m1, *m3; static jmp_buf jb; static u32 badea;
static u8 *ea(u32 a) { if (a >= 0x10000 && a < 0x10000 + 51118080u) return m1 + a - 0x10000; if (a >= 0x30000000u && a < 0x30000000u + 166723584u) return m3 + a - 0x30000000u; badea = a; longjmp(jb, 3); }
static u32 m32(u32 a) { u32 v; memcpy(&v, ea(a), 4); return __builtin_bswap32(v); }
static struct { u32 a, v; } *jr; static u32 nj;
static void s32(u32 a, u32 v) { jr[nj].a = a; jr[nj++].v = m32(a); v = __builtin_bswap32(v); memcpy(ea(a), &v, 4); }
static void undo(void) { while (nj) { u32 v = __builtin_bswap32(jr[--nj].v); memcpy(ea(jr[nj].a), &v, 4); } }
static u64 rs; static u32 rnd(u32 n) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 20) % n; }
static u32 data, pool, list, no, opool, cnt, next, phase, touched; static struct { u32 a, n; } pend[64]; static u32 np;
static u32 junk(u32 a) {
    static u32 kind; if (!(a & 127) && !rnd(3)) kind = rnd(7);
    switch (kind) { case 0: return rnd(0x10000) << 16 | rnd(0x10000); case 1: return 0x20000000 | (pool - 0x30000000 + (rnd(0x100000) & ~3)); case 2: return 0; case 3: return m32(opool + (a - pool)); case 4: return 0x20000000 | (rnd(0x7fffffff) & 0x1ffffffc);
        case 5: return 2 | (rnd(0x7fffffff) & 0x1ffffffc); default: return 2 | (pool - 0x30000000 + (rnd(0x402000) & ~3)); } }
static void event(void) {
    if (phase == 0) { s32(data + 0xca60c, no + 2); phase = 1; next = cnt + (rnd(3) ? 1 : rnd(200)); return; }
    if (phase == 1) { s32(data + 0xda268, rnd(4) ? rnd(list - pool + 0x100) & ~127 : 0); phase = 2; next = cnt + (rnd(3) ? 1 : rnd(100)); return; }
    if (np && (np > 60 || rnd(2))) {        /* fill some lines of a piece that was given out */
        u32 i = rnd(np), j, k, l = 1 + rnd(6); while (l--) { j = pend[i].a + (rnd(pend[i].n) & ~127); if (!rnd(4)) j = pend[i].a; for (k = 0; k < 128; k += 4) s32(pool + j + k, junk(pool + j + k)); if (pool + j >= list) touched = 1; } if (!rnd(6)) pend[i] = pend[--np]; }
    else { static const u32 sz[] = { 128, 256, 1024, 0x4000, 0x4000, 0x4000, 0x8000 }; u32 n = sz[rnd(7)], o = m32(data + 0xda268); if (o + n < 0x300000 && np < 63) { s32(data + 0xda268, o + n); pend[np].a = o; pend[np++].n = n; } }
    next = cnt + 1 + (rnd(4) ? rnd(20) : rnd(400)); }
static u32 rr(u32 a) { while (cnt >= next) event(); cnt++; return m32(a); }
#include "keep_race.c"
int main(int c, char **v) {
    int f = open(v[1], O_RDONLY); long pg = 4096; u32 runs = atoi(v[2]), i, q, t; rs = 88172645463325252ull * (atoi(v[3]) + 1) + 7;
    { long o = 72, b = o / pg * pg; m1 = mmap(0, 51118080 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, f, b); m1 += o - b; o = 52232288; b = o / pg * pg; m3 = mmap(0, 166723584 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, f, b); m3 += o - b; }
    jr = malloc(64 << 20); static const u32 views[2] = { 0x1b7ef40, 0x1b7e510 };
    for (q = 0; q < 2; q++) for (t = 25; t < 29; t++) {
        u32 view = views[q], ov = views[1 - q], k, st[6] = { 0 }, tb = 0, len; u64 s0 = 0, s; data = m32(m32(view + 1908) + 4200); pool = m32(data + 0xca508); opool = m32(m32(m32(ov + 1908) + 4200) + 0xca508); list = m32(data + 0xda2d0 + 1872 * m32(view + 388) + 128 + 48 * t + 20); no = m32(data + 0xca60c);
        next = ~0u; cnt = 0; nj = 0; if (setjmp(jb)) { printf("no memory %x\n", badea); return 1; } if (m32(list + 12) != no) s32(list + 12, no); nj = 0; k = finished(list, data, pool, no, &s0, 1); len = cnt; if (k != 2) { printf("list %u of block %x: %u\n", t, data, k); continue; }
        for (i = 0; i < runs; i++) {
            u32 first = rnd(2); cnt = phase = np = touched = 0; next = rnd(6) ? rnd(len + 50) : 0; s = 0; badea = 0;
            if (setjmp(jb)) { static u32 pr; k = 5; if (pr++ < 6) printf("   no memory at %x: read %u of %u, phase %u, first %u, list %x pool %x other pool %x\n", badea, cnt, len, phase, first, list, pool, opool); } else k = finished(list, data, pool, no, &s, first);
            st[k == 2 && s != s0 ? 0 : k]++; tb += touched; undo(); }
        printf("block %x list %u (%u words read): %u runs, contents overwritten during the reading in %u; not now %u, fine with the right sum %u, WRONG SUM %u, 'may not be kept' %u, perhaps cut short %u, NO MEMORY THERE %u\n", data, t, len, runs, tb, st[1], st[2], st[0], st[3], st[4], st[5]); }
    return 0; }
