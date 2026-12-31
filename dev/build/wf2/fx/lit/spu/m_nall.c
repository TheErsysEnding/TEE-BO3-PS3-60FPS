#include "spusim.h"
int r_071339d9538e(u32 *);
int r_15737cd99d5a(u32 *);
int r_20748e206252(u32 *);
int r_3052af8c3e98(u32 *);
int r_37e20b296ed2(u32 *);
int r_3b206fcd6918(u32 *);
int r_430a6310944b(u32 *);
int r_676d05353735(u32 *);
int r_705207a3d784(u32 *);
int r_797e68396a61(u32 *);
int r_8754cf0d7fe3(u32 *);
int r_8c8ef2889ec7(u32 *);
int r_8e4934092ddb(u32 *);
int r_90031f89d585(u32 *);
int r_9c5951927ae9(u32 *);
int r_a0e904001d75(u32 *);
int r_b345362d8182(u32 *);
int r_dfebb77a6502(u32 *);
static int (*const F[32])(u32 *) = { [0x2] = r_15737cd99d5a, [0x3] = r_8754cf0d7fe3, [0x4] = r_797e68396a61, [0x5] = r_676d05353735, [0x6] = r_430a6310944b, [0x7] = r_8e4934092ddb, [0x8] = r_20748e206252, [0x9] = r_37e20b296ed2, [0xa] = r_a0e904001d75, [0xb] = r_8c8ef2889ec7, [0xc] = r_dfebb77a6502, [0xd] = r_3b206fcd6918, [0xe] = r_9c5951927ae9, [0xf] = r_90031f89d585, [0x10] = r_3052af8c3e98, [0x11] = r_b345362d8182, [0x12] = r_071339d9538e, [0x1a] = r_705207a3d784 };
int run(u32 pc) { for (;;) { if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc >= 0x40000 || !F[pc >> 13]) { printf("no code at %#x\n", pc); return -1; } u32 o = pc; int r = F[pc >> 13](&pc); if (r != 2) return r; if (pc == o) { printf("no code at %#x\n", pc); return -1; } } }
