#include <stdio.h>
#define GW(a) 0
#include "new/vpregen.c"
int main(int ac, char **av)
{
    static u32 T[4000], N[4000]; FILE *g = fopen(av[1], "rb"); u32 nt = fread(T, 4, 4000, g), i, len, tex, t, m, D, L, row[3], hi, k, way; struct st s; for (i = 0; i < nt; i++) T[i] = __builtin_bswap32(T[i]);
    m = emit(N, NMAX, T, 2, 1, 0xffff, 0x20ffff, &len, &tex, &t); hi = trio(N, len, &D, &L, row); printf("bones %u, instructions %u, last DPH %u, D R%u L R%u rows R%u R%u R%u\n", T[T[4]], len, hi, D, L, row[0], row[1], row[2]);
    for (way = 2; way--;) { u64 h = 0; clear(&s, N, t, m); s.way = way; for (i = 0; i < 100 && s.pc != T[T[4]]; i++) if (step(&s, len) != 1) { printf("stops at %u\n", s.pc); return 1; } for (k = 0; k < 12; k++) h = mix(h, s.R[row[k / 4]][k & 3]); printf("way %u: new %016llx, table %08x%08x\n", way, (unsigned long long)h, T[6 + 2 * way], T[7 + 2 * way]); }
    return 0;
}
