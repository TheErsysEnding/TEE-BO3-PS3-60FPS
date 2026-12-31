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
static void event(void) { }
static u32 rr(u32 a) { while (cnt >= next) event(); cnt++; return m32(a); }
#include "keep_race.c"
/* real.c: finished lists of the lamps as the REAL job of the game writes them together with the short index lists (results of the bench in shadow/mesh/run/out, only read): does the part accept them, does the sum depend on where the short lists lie? */
int main(int c, char **v) {
    int f = open(v[1], O_RDONLY), i; long pg = 4096; if (f < 0) return 1;
    { long o = 72, b = o / pg * pg; m1 = mmap(0, 51118080 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, f, b); m1 += o - b; o = 52232288; b = o / pg * pg; m3 = mmap(0, 166723584 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, f, b); m3 += o - b; }
    jr = malloc(64 << 20); next = ~0u; static u8 buf[0x200000]; u32 pA = m32(0x1997400 + 0xca508), pB = m32(0x1a8ac80 + 0xca508), view = 0x1b7e510; data = m32(0xe0be58); pool = m32(data + 0xca508);
    printf("block %x pool %x (pools %x %x)\n", data, pool, pA, pB);
    for (i = 2; i < c; i++) {
        u32 t = strtoul(strstr(v[i], "_2") + 1, 0, 10), n = 0, fst = 0, k, w, a, nidx = 0, own = 0, oth = 0, words = 0, mk; u64 sg[3]; u32 kk[3]; FILE *q = fopen(v[i], "rb"); u8 h[8]; if (!q) { perror(v[i]); return 1; }
        list = m32(data + 0xda2d0 + 1872 * m32(view + 388) + 128 + 48 * t + 20); no = m32(list + 12);
        while (fread(h, 1, 8, q) == 8) { u32 e = h[0] << 24 | h[1] << 16 | h[2] << 8 | h[3], l = h[4] << 24 | h[5] << 16 | h[6] << 8 | h[7], x; if (l > sizeof buf || fread(buf, 1, l, q) != l) { printf("cut file\n"); break; } n++; if (!fst && e - pool >= 0xc0000 && e - pool < 0x402000) fst = e;
            if (l & 3 || e & 3) { memcpy(ea(e), buf, l); continue; } for (x = 0; x < l; x += 4) { u32 y; memcpy(&y, buf + x, 4); s32(e + x, __builtin_bswap32(y)); } } fclose(q);
        list = m32(data + 0xda2d0 + 1872 * m32(view + 388) + 128 + 48 * t + 20); no = m32(data + 0xca60c); s32(list, 0x20000000 | (list + 128 - 0x30000000)); s32(list + 12, no); s32(data + 0xda268, 0x300000);     /* the head as the game has it */
        if (!m32(list + 128)) s32(list + 128, 0x20000000 | (fst - 0x30000000));
        a = list + 128; if (setjmp(jb)) { printf("no memory %x\n", badea); return 1; }
        for (k = 0; k < 60000; k++) { w = m32(a); if ((w & 0xe0000003) == 0x20000000) { a = 0x30000000 + (w & 0x1ffffffc); if (a == list + 16) break; continue; } a += 4; if ((w & 3) == 2 || !w) continue; if ((w & 0xfffc) == 0x181c && (m32(a + 4) & 15) == 1) { u32 z = 0x30000000 + m32(a); nidx++; if (z - pA < 0x402000) (pA == pool) ? own++ : oth++; if (z - pB < 0x402000) (pB == pool) ? own++ : oth++; } a += 4 * (w >> 18 & 2047); words++; }
        for (mk = 0; mk < 3; mk++) { u32 p; for (p = 0; p < 2; p++) { u32 z = p ? pB : pA; s32(z, mk ? 0x53434c31 : 0); s32(z + 4, 0x5a7e11b0); s32(z + 12, mk == 2 ? 0x1000 : 0xc0000); } sg[mk] = 0; kk[mk] = finished(list, data, pool, no, &sg[mk], 1); }
        { u64 g = 0; u32 kz, mv = 0; for (k = 0; k < 2; k++) { u32 z = k ? pB : pA; s32(z, 0x53434c31); s32(z + 4, 0x5a7e11b0); s32(z + 12, 0xc0000); }     /* the same short lists in the memory of the other picture block */
          a = list + 128; for (k = 0; k < 60000; k++) { w = m32(a); if ((w & 0xe0000003) == 0x20000000) { a = 0x30000000 + (w & 0x1ffffffc); if (a == list + 16) break; continue; } a += 4; if ((w & 3) == 2 || !w) continue; if ((w & 0xfffc) == 0x181c && (m32(a + 4) & 15) == 1) { u32 z = 0x30000000 + m32(a); if (z - pA < 0xc0000) s32(a, m32(a) + pB - pA), mv++; else if (z - pB < 0xc0000) s32(a, m32(a) + pA - pB), mv++; } a += 4 * (w >> 18 & 2047); }
          kz = finished(list, data, pool, no, &g, 1); printf("%s in the other memory (%u): %u, sum %s | ", mv ? "" : "-", mv, kz, g == sg[1] ? "the same" : "DIFFERENT"); }
        printf("%-22s list %u: %u transfers, %u commands, index lists %u, short ones in the own memory %u, in the other %u | with the mark: %u sum %016llx | without the mark: %u | START too small: %u\n", strrchr(v[i], '/') + 1, t, n, words, nidx, own, oth, kk[1], sg[1], kk[0], kk[2]); undo(); }
    return 0; }
