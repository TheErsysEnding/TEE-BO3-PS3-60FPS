#include "spusim.h"
int r_0085c63759cf(u32 *);
int r_206f3150b77b(u32 *);
int r_40f49989f13d(u32 *);
int r_4494ac413d47(u32 *);
int r_46944a5bb55f(u32 *);
int r_4ec7474a0fe7(u32 *);
int r_57ec3a3801f9(u32 *);
int r_812e92a1f4b9(u32 *);
int r_83877b6e17f5(u32 *);
int r_96deaea09b1e(u32 *);
int r_9b6dc4e67931(u32 *);
int r_9b901c966ac0(u32 *);
int r_cb2d5572f541(u32 *);
int r_e8a7480919a0(u32 *);
int r_eedeb3810da7(u32 *);
static int (*const F[32])(u32 *) = { [0x2] = r_83877b6e17f5, [0x3] = r_0085c63759cf, [0x4] = r_9b6dc4e67931, [0x5] = r_57ec3a3801f9, [0x6] = r_eedeb3810da7, [0x7] = r_812e92a1f4b9, [0x8] = r_e8a7480919a0, [0x9] = r_96deaea09b1e, [0xa] = r_9b901c966ac0, [0xb] = r_206f3150b77b, [0xc] = r_cb2d5572f541, [0x13] = r_4ec7474a0fe7, [0x14] = r_40f49989f13d, [0x15] = r_4494ac413d47, [0x16] = r_46944a5bb55f };
int run(u32 pc) { for (;;) { if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc >= 0x40000 || !F[pc >> 13]) { printf("no code at %#x\n", pc); return -1; } u32 o = pc; int r = F[pc >> 13](&pc); if (r != 2) return r; if (pc == o) { printf("no code at %#x\n", pc); return -1; } } }
