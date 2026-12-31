#include "spusim.h"
int r_02ccf5da44c3(u32 *);
int r_2030f6525b3d(u32 *);
int r_40f49989f13d(u32 *);
int r_4494ac413d47(u32 *);
int r_46944a5bb55f(u32 *);
int r_4ec7474a0fe7(u32 *);
int r_57ec3a3801f9(u32 *);
int r_812e92a1f4b9(u32 *);
int r_8992c6850f24(u32 *);
int r_a2a8714234d3(u32 *);
int r_acdf3b751361(u32 *);
int r_b25ee9827f37(u32 *);
int r_e88de4e44ad3(u32 *);
int r_e8a7480919a0(u32 *);
int r_eedeb3810da7(u32 *);
static int (*const F[32])(u32 *) = { [0x2] = r_b25ee9827f37, [0x3] = r_2030f6525b3d, [0x4] = r_acdf3b751361, [0x5] = r_57ec3a3801f9, [0x6] = r_eedeb3810da7, [0x7] = r_812e92a1f4b9, [0x8] = r_e8a7480919a0, [0x9] = r_8992c6850f24, [0xa] = r_e88de4e44ad3, [0xb] = r_a2a8714234d3, [0xc] = r_02ccf5da44c3, [0x13] = r_4ec7474a0fe7, [0x14] = r_40f49989f13d, [0x15] = r_4494ac413d47, [0x16] = r_46944a5bb55f };
int run(u32 pc) { for (;;) { if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc >= 0x40000 || !F[pc >> 13]) { printf("no code at %#x\n", pc); return -1; } u32 o = pc; int r = F[pc >> 13](&pc); if (r != 2) return r; if (pc == o) { printf("no code at %#x\n", pc); return -1; } } }
