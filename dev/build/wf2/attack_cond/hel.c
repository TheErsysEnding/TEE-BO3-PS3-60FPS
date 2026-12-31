/* hel.c: runs one of the four helper functions of a drawing program (always, condition, report, clear) 4 x 20000 times with random contents and all four positions of the cursor in the quad word
   and prints a checksum of everything that counts: the four words, the bytes in front of the cursor, the new cursor, the copy of the open quad word (bytes in front of the cursor),
   registers 1 and 80..127, all other memory */
#include "spusim.h"
#include <stdlib.h>
int run(u32 pc); Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, rdy[129], lastcyc; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc; u64 lim = ~0ull, hard = ~0ull;
void look(void) {} void wrch(int c, Q v) { printf("wrch %d\n", c); exit(1); } Q rdch(int c) { Q q = {{ 0 }}; printf("rdch\n"); exit(1); return q; } Q rchcnt(int c) { Q q = {{ 1 }}; return q; }
static u32 seed = 12345; static u32 rnd(void) { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return seed; }
static u32 g(u32 a) { return LS[a] << 24 | LS[a + 1] << 16 | LS[a + 2] << 8 | LS[a + 3]; } static void p(u32 a, u32 v) { LS[a] = v >> 24; LS[a + 1] = v >> 16; LS[a + 2] = v >> 8; LS[a + 3] = v; }
int main(int c, char **v) { static u8 L0[0x40000]; static const char *N[4] = { "always", "condition", "report", "clear" }; u32 F[4]; int f, k, i, j; static u8 img[0x30000]; FILE *q = fopen(v[1], "rb"); int n = fread(img, 1, sizeof img, q); fclose(q);
    for (i = 0; i < 4; i++) F[i] = strtoul(v[2 + i], 0, 16);
    for (i = 0; i < 0x40000; i++) LS[i] = rnd(); memcpy(LS + 0x4000, img, n);
    for (f = 0; f < 4; f++) for (int al = 0; al < 4; al++) { u64 h = 0xcbf29ce484222325ull; u32 err = 0, words = 0;
        for (k = 0; k < 20000; k++) { u32 S = 0x30000 + rnd() % 0xb00 * 16, cur = 0x35000 + (rnd() & 0x7f0) * 4 + 4 * al, num; if (S < 0x37400 && S > 0x34f00) S += 0x4000;
            for (i = 0; i < 48; i++) { LS[(cur & ~15) - 16 + i] = rnd(); }
            p(S, cur); for (i = 4; i < 16; i++) LS[S + i] = rnd(); for (i = 0; i < 16; i++) LS[S + 16 + i] = i < 4 * al ? LS[(cur & ~15) + i] : rnd();
            for (i = 0; i < 128; i++) for (j = 0; j < 4; j++) R[i].w[j] = rnd(); num = rnd() >> (rnd() & 15); R[3].w[0] = S; R[4].w[0] = num; R[1].w[0] = 0x3f000 + (rnd() & 0xff0); R[0].w[0] = 0x3fffc; Q A[128]; memcpy(A, R, sizeof A); memcpy(L0, LS + 0x30000, 0x10000); static int shown; u8 B4[48]; memcpy(B4, LS + (cur & ~15) - 16, 48);
            stopat = 0; if (run(0x4000 + F[f]) != 1 || stopat != 0x3fffc) { printf("does not come back\n"); return 1; }
            for (i = 0; i < 4; i++) { u32 w = g(cur + 4 * i); h = (h ^ w) * 0x100000001b3ull; }            /* the four words */
            if (g(S) != cur + 16) err |= 1;                                                                  /* cursor */
            for (i = 0; i < 4 * al; i++) if (LS[(cur & ~15) + i] != L0[(cur & ~15) + i - 0x30000]) err |= 2; /* in front of it */
            for (i = 0; i < 4 * al; i++) if (LS[S + 16 + i] != LS[(cur & ~15) + 16 + i]) err |= 4;           /* copy of the open quad word */
            memcpy(L0 + S - 0x30000, LS + S, 32); memcpy(L0 + (cur & ~15) - 0x30000, LS + (cur & ~15), al ? 32 : 16); if (memcmp(L0, LS + 0x30000, 0x10000)) err |= 8;
            for (i = 0; i < 128; i++) if ((i == 1 || i >= 80) && memcmp(&A[i], &R[i], 16)) err |= 16;
            if (err && !shown++) { printf("  case: cursor %x struct %x\n   before ", cur, S); for (i = 0; i < 48; i++) printf("%02x", B4[i]); printf("\n   after  "); for (i = 0; i < 48; i++) printf("%02x", LS[(cur & ~15) - 16 + i]); printf("\n   copy "); for (i = 0; i < 32; i++) printf("%02x", LS[S + i]); printf("\n"); } }
        printf("%-9s cursor + %2d: words %016llx, errors %x\n", N[f], 4 * al, h, err); }
    return 0; }
