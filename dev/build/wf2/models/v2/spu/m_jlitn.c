#include "spusim.h"
int r_1ba0f57ff370(u32 *);
int r_20748e206252(u32 *);
int r_3052af8c3e98(u32 *);
int r_31501351f675(u32 *);
int r_37e20b296ed2(u32 *);
int r_40f49989f13d(u32 *);
int r_430a6310944b(u32 *);
int r_4494ac413d47(u32 *);
int r_44f5d9b4eb3a(u32 *);
int r_46944a5bb55f(u32 *);
int r_4ec7474a0fe7(u32 *);
int r_66a75f309db7(u32 *);
int r_676d05353735(u32 *);
int r_797e68396a61(u32 *);
int r_8754cf0d7fe3(u32 *);
int r_8c8ef2889ec7(u32 *);
int r_8e4934092ddb(u32 *);
int r_9c5951927ae9(u32 *);
int r_a0e904001d75(u32 *);
int r_a9d42e792904(u32 *);
int r_d331860b438c(u32 *);
static int (*const F[32])(u32 *) = { [0x2] = r_d331860b438c, [0x3] = r_8754cf0d7fe3, [0x4] = r_797e68396a61, [0x5] = r_676d05353735, [0x6] = r_430a6310944b, [0x7] = r_8e4934092ddb, [0x8] = r_20748e206252, [0x9] = r_37e20b296ed2, [0xa] = r_a0e904001d75, [0xb] = r_8c8ef2889ec7, [0xc] = r_a9d42e792904, [0xd] = r_44f5d9b4eb3a, [0xe] = r_9c5951927ae9, [0xf] = r_66a75f309db7, [0x10] = r_3052af8c3e98, [0x11] = r_1ba0f57ff370, [0x12] = r_31501351f675, [0x13] = r_4ec7474a0fe7, [0x14] = r_40f49989f13d, [0x15] = r_4494ac413d47, [0x16] = r_46944a5bb55f };
int run(u32 pc) { for (;;) { if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc >= 0x40000 || !F[pc >> 13]) { printf("no code at %#x\n", pc); return -1; } u32 o = pc; int r = F[pc >> 13](&pc); if (r != 2) return r; if (pc == o) { printf("no code at %#x\n", pc); return -1; } } }
