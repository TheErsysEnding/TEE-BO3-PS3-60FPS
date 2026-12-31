/* PC side: test hash <in> = prints the formula numbers of every block; test run <in> <table> <out> [fig] = rewrites the blocks (fig: also the position rule for unknown figures); test conv <in> <template + known> <out> = the bone part of version 19 (src/patch/vpconv.c).  in = number of words, words ... (native byte order) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "vpregen.c"
#undef INS
#define mul vc_mul
#define add vc_add
#include "../../../../src/patch/vpconv.c"
static u32 *rd(const char *p, long *n) { FILE *f = fopen(p, "rb"); u32 *b; fseek(f, 0, 2); *n = ftell(f) / 4; rewind(f); b = malloc(*n * 4 + 4); if (fread(b, 4, *n, f) != (size_t)*n) exit(1); fclose(f); return b; }
int main(int c, char **v)
{
    long n, i, nt = 0; u32 *b = rd(v[2], &n), *t = c > 3 ? rd(v[3], &nt) : 0, k = 0, r; FILE *o = c > 4 ? fopen(v[4], "wb") : 0;
    for (i = 0; i < n; i += 1 + b[i], k++) {
        u32 *B = b + i + 1, nw = b[i], *copy = malloc(nw * 4 + 64); struct st s; u32 w, m;      /* copy at the end of a block of its own: the address checker sees every step outside */
        memcpy(copy, B, nw * 4);
        if (!strcmp(v[1], "conv")) { copy = realloc(copy, nw * 4); r = vp_convert(copy, nw, t, t + 184); fwrite(&r, 4, 1, o); fwrite(&nw, 4, 1, o); fwrite(copy, 4, nw, o); }
        else if (!strcmp(v[1], "hash")) {
            m = count(copy, nw, &w); if (!m) { printf("%u -\n", k); continue; }
            clear(&s, copy, w, nw); if (follow(&s, m) != 2) { printf("%u -\n", k); continue; }
            printf("%u", k); for (r = 0; r < 17; r++) if (s.O[r][0] | s.O[r][1] | s.O[r][2] | s.O[r][3]) printf(" %u:%016llx", r, formula(s.O[r], r)); printf("\n");
        } else { copy = realloc(copy, nw * 4); r = vp_regen(copy, nw, t); if (!r && c > 5) r = vp_figpos(copy, nw) ? 4 << 16 : 0; fwrite(&r, 4, 1, o); fwrite(&nw, 4, 1, o); fwrite(copy, 4, nw, o); }
        free(copy);
    }
    if (o) fclose(o);
    return 0;
}
