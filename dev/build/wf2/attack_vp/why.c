/* which program of the game is refused by which strict rule */
#include <stdio.h>
#include <stdlib.h>
#define ODDLOG
#include "new/vpregen.c"
int main(int ac, char **av)
{
    FILE *f = fopen(av[1], "rb"); u32 n, i; int bad = 0; if (!f || fread(&n, 4, 1, f) != 1) return 1;
    for (i = 0; i < n; i++) {
        u32 h[2]; if (fread(h, 4, 2, f) != 2) return 1; u32 *w = malloc(4 * h[1]); if (fread(w, 4, h[1], f) != h[1]) return 1;
        struct st s; u32 t, c = count(w, h[1], &t), k; if (!c) { printf("%x count refuses, words %x %x %x\n", h[0], w[0], w[3], w[h[1] - 1]); bad++; continue; }
        clear(&s, w, t, h[1]); u32 r = 1; int st = 0; while (r == 1 && st++ < 600) { k = s.pc; r = step(&s, c); }
        if (r != 2) { const u32 *q = INS(w, k); printf("%x stops at %u of %u: %08x %08x %08x %08x odd %u vec %u sca %u\n", h[0], k, c, q[0], q[1], q[2], q[3], odd(q, q[1] >> 22 & 31, q[1] >> 27), q[1] >> 22 & 31, q[1] >> 27); bad++; }
        free(w);
    }
    printf("%u programs, %d refused\n", n, bad); return 0;
}
