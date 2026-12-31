#include "spusim.h"
int r_0150502b4bcb(u32 *);
int r_029426d1bd85(u32 *);
int r_06d7b44aa41f(u32 *);
int r_15675772a72e(u32 *);
int r_40f49989f13d(u32 *);
int r_4494ac413d47(u32 *);
int r_46944a5bb55f(u32 *);
int r_4ec7474a0fe7(u32 *);
int r_5aee1ac49401(u32 *);
int r_739d40b67ef4(u32 *);
int r_792f69f6bce9(u32 *);
int r_ad966a21fbdd(u32 *);
int r_b3d1a057d75c(u32 *);
int r_d190c8371f56(u32 *);
static int (*const F[32])(u32 *) = { [0x2] = r_d190c8371f56, [0x3] = r_15675772a72e, [0x4] = r_06d7b44aa41f, [0x5] = r_792f69f6bce9, [0x6] = r_5aee1ac49401, [0x7] = r_029426d1bd85, [0x8] = r_ad966a21fbdd, [0x9] = r_0150502b4bcb, [0xa] = r_739d40b67ef4, [0xb] = r_b3d1a057d75c, [0x13] = r_4ec7474a0fe7, [0x14] = r_40f49989f13d, [0x15] = r_4494ac413d47, [0x16] = r_46944a5bb55f };
int run(u32 pc) { for (;;) { if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc >= 0x40000 || !F[pc >> 13]) { printf("no code at %#x\n", pc); return -1; } u32 o = pc; int r = F[pc >> 13](&pc); if (r != 2) return r; if (pc == o) { printf("no code at %#x\n", pc); return -1; } } }
