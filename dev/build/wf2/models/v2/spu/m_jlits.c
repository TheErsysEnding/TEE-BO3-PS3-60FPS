#include "spusim.h"
int r_3a3a89d64e3f(u32 *);
int r_40f49989f13d(u32 *);
int r_4494ac413d47(u32 *);
int r_46944a5bb55f(u32 *);
int r_4ec7474a0fe7(u32 *);
int r_c800a179ee4a(u32 *);
static int (*const F[32])(u32 *) = { [0xf] = r_3a3a89d64e3f, [0x12] = r_c800a179ee4a, [0x13] = r_4ec7474a0fe7, [0x14] = r_40f49989f13d, [0x15] = r_4494ac413d47, [0x16] = r_46944a5bb55f };
int run(u32 pc) { for (;;) { if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc >= 0x40000 || !F[pc >> 13]) { printf("no code at %#x\n", pc); return -1; } u32 o = pc; int r = F[pc >> 13](&pc); if (r != 2) return r; if (pc == o) { printf("no code at %#x\n", pc); return -1; } } }
