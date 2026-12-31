/* figure programs as version 19 leaves them, but with one more (empty) command behind the program: version 19 accepts that (its search in the constants steps over it), count() does not. Does the check of the position see it?  tailtest FILE */
#include <stdio.h>
#include <string.h>
static unsigned lim = 0x36fb00, lim2 = 0x36fb00;
#include SRC
#undef LIMIT
#undef LIMIT2
int main(int c, char **v)
{
    FILE *f = fopen(v[1], "rb"); u32 n, i, figs = 0, right = 0, unk = 0, seen = 0, nofig = 0, nf1 = 0; static u32 w[4200], x[4200]; fread(&n, 4, 1, f);
    for (i = 0; i < n; i++) {
        u32 a, nw, t, k; u64 h; fread(&a, 4, 1, f); fread(&nw, 4, 1, f); fread(w, 4, nw, f); k = count(w, nw, &t); h = figxyw(w, nw);
        if (!k) { printf("%x not counted\n", a); continue; }
        if (!figure(w, k)) { nofig++; if (h) nf1++; continue; }
        figs++; if ((u32)(h >> 32) == FIGPOS1 && (u32)h == FIGPOS2) right++;
        memcpy(x, w, 4 * (t + 4)); x[t + 4] = 0; memcpy(x + t + 5, w + t + 4, 4 * (nw - t - 4)); h = figxyw(x, nw + 1); if (!count(x, nw + 1, &t)) unk++; if (h && !((u32)(h >> 32) == FIGPOS1 && (u32)h == FIGPOS2)) seen++;
    }
    printf("%u programs: %u no figures (%u of them wrongly reported), %u figures with the known position %u; with one more command behind the program: not counted %u, reported as unknown %u of %u\n", n, nofig, nf1, figs, right, unk, seen, figs); return 0;
}
