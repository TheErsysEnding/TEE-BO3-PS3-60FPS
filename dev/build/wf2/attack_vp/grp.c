/* position formula of every figure program: which is the plain one of the table, which are others; and what vp_regen / vp_figpos do with them */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define GW(a) (0)
#include "new/vpregen.c"
int main(int ac, char **av)
{
    FILE *f = fopen(av[1], "rb"); u32 n, i; if (!f || fread(&n, 4, 1, f) != 1) return 1; FILE *g = fopen(av[2], "rb"); u32 T[4000], nt = fread(T, 4, 4000, g); for (i = 0; i < nt; i++) T[i] = __builtin_bswap32(T[i]);
    for (i = 0; i < n; i++) {
        u32 h[2]; if (fread(h, 4, 2, f) != 2) return 1; u32 *w = malloc(4 * h[1]); if (fread(w, 4, h[1], f) != h[1]) return 1; if (w[5] >> 27 != S_BRB) { free(w); continue; }
        struct st s; u32 t, c = count(w, h[1], &t), k; clear(&s, w, t, h[1]); if (follow(&s, c) != 2) { printf("%x not followed\n", h[0]); continue; }
        u64 p = formula(s.O[0], 0); const u32 *e = T + 12; for (k = 0; k < T[0]; k++, e += 5) if (e[2] >> 28 == 2 && !(e[2] >> 24 & 15) && e[0] == (u32)(p >> 32) && e[1] == (u32)p) break;
        u32 r = vp_regen(w, h[1], T) >> 16, q = r || !(k < T[0]) ? 0 : vp_figpos(w, h[1], T); printf("%x position %016llx %s regen %u figpos %u instructions %u\n", h[0], (unsigned long long)p, k < T[0] ? e[2] & 1 ? "plain" : "scaled depth" : "NOT IN TABLE", r, q, c); free(w);
    }
}
