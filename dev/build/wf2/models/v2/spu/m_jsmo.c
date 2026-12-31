#include "spusim.h"
int r_1b8301e9b3b2(u32 *);
int r_3671b85930db(u32 *);
int r_4a1881bddc30(u32 *);
int r_63d1031db58a(u32 *);
int r_7c68b1b070b9(u32 *);
int r_8242a265893e(u32 *);
int r_a64ed868b065(u32 *);
int r_b5a1df72982b(u32 *);
int r_c09c90354088(u32 *);
int r_d3b01ed19930(u32 *);
static int (*const F[32])(u32 *) = { [0x2] = r_1b8301e9b3b2, [0x3] = r_63d1031db58a, [0x4] = r_d3b01ed19930, [0x5] = r_c09c90354088, [0x6] = r_4a1881bddc30, [0x7] = r_b5a1df72982b, [0x8] = r_7c68b1b070b9, [0x9] = r_3671b85930db, [0xa] = r_8242a265893e, [0xb] = r_a64ed868b065 };
int run(u32 pc) { for (;;) { if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc >= 0x40000 || !F[pc >> 13]) { printf("no code at %#x\n", pc); return -1; } u32 o = pc; int r = F[pc >> 13](&pc); if (r != 2) return r; if (pc == o) { printf("no code at %#x\n", pc); return -1; } } }
