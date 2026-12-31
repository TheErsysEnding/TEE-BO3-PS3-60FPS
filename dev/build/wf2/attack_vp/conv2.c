/* conv2 V19 TABLE(big endian) OUT OUT_OLD [REFERENCE] : converts all programs with the corrected converter; OUT = as it is, OUT_OLD = all figures switched to the old order; checks: nothing written behind a block, second run changes nothing, one word per switch */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define GW(a) (gw(a))
static unsigned gw(unsigned a) { (void)a; abort(); }
#ifdef SHIP
#define PLAIN(B, nw, T) 1
#define OLDSTEPS 0
#else
#define PLAIN(B, nw, T) plain(B, nw, T)
#define OLDSTEPS 13
#endif
#include "api.c"
static u32 *rd(const char *f, u32 *n, int swap) { FILE *h = fopen(f, "rb"); if (!h) { perror(f); exit(1); } fseek(h, 0, 2); long l = ftell(h); rewind(h); u32 *d = malloc(l + 4); if (fread(d, 1, l, h) != (size_t)l) exit(1); fclose(h); *n = l / 4; if (swap) for (u32 i = 0; i < *n; i++) d[i] = __builtin_bswap32(d[i]); return d; }
int main(int ac, char **av)
{
    u32 nv, nt, nr = 0, *V = rd(av[1], &nv, 0), *T = rd(av[2], &nt, 1), *R = ac > 5 ? rd(av[5], &nr, 0) : 0, k = 1, i, c[8] = { 0 }, di = 0, twice = 0, n0 = 0, n1 = 0, sw = 0, same = 0;
    FILE *o = fopen(av[3], "wb"), *p = fopen(av[4], "wb"); fwrite(V, 4, 1, o); fwrite(V, 4, 1, p); if (R && R[0] != V[0]) return 1;
    for (i = 0; i < V[0]; i++) {
        u32 a = V[k], nw = V[k + 1], t, r = 0, *B = malloc(4 * nw + 64), *Q = malloc(4 * nw); memcpy(B, V + k + 2, 4 * nw); memset(B + nw, 0xa5, 64); n0 += count(B, nw, &t);
        u32 fig = B[5] >> 27 == S_BRB && (B[7] >> 23 & 31) == 1; if (!fig) r = vp_regen(B, nw, T) >> 16; else if ((r = PLAIN(B, nw, T)) == 1) { r = vp_regen(B, nw, T) >> 16; if (!r) r = vp_figpos(B, nw, T) ? 4 : OLDSTEPS ? 5 : 0; } else if (r) r = 5; c[r]++; n1 += count(B, nw, &t);
        if (r == 4 || r == 2) n1 -= OLDSTEPS;
        for (u32 j = 0; j < 16; j++) if (B[nw + j] != 0xa5a5a5a5) { printf("%x writes behind the block\n", a); return 1; }
        memcpy(Q, B, 4 * nw); u32 r2 = vp_regen(Q, nw, T); if (r2 || memcmp(Q, B, 4 * nw)) twice++; r2 = PLAIN(Q, nw, T) == 1 && vp_figpos(Q, nw, T); if (r2 || memcmp(Q, B, 4 * nw)) twice++;
        u32 h[2] = { a, nw }; fwrite(h, 4, 2, o); fwrite(B, 4, nw, o); fwrite(h, 4, 2, p);
        r2 = vp_old(Q, nw, 1); if (r2 != (OLDSTEPS && (r == 2 || r == 4))) { printf("%x switch wrong: %u, kind %u\n", a, r2, r); return 1; } u32 dw = 0; for (u32 j = 0; j < nw; j++) dw += Q[j] != B[j]; if (dw != r2) { printf("%x switch changes %u words\n", a, dw); return 1; } sw += r2; fwrite(Q, 4, nw, p);
        if (r2) { vp_old(Q, nw, 1); vp_old(Q, nw, 0); if (memcmp(Q, B, 4 * nw)) { printf("%x switching back is not the same\n", a); return 1; } }
        if (R && !memcmp(R + k + 2, B, 4 * nw)) same++; else if (R) { di++; }
        k += 2 + nw; free(B); free(Q);
    }
    fclose(o); fclose(p); printf("left %u, models/walls %u, figures %u, rain %u, position only %u, old position %u; instructions %u -> %u (without the old order behind the figures); programs with a switch %u; same as the reference %u, other %u; changed by a second run %u\n", c[0], c[1], c[2], c[3], c[4], c[5], n0, n1, sw, same, di, twice); return 0;
}
