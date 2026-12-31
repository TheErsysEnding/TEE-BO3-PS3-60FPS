#include "spusim.h"
int r_0f44a82f337c(u32 *);
int r_5e873742a6c9(u32 *);
int r_99e234d4cd61(u32 *);
int r_c975ca4918cd(u32 *);
int r_d7ab9390f2a4(u32 *);
int r_f891d052ce78(u32 *);
static int (*const F[32])(u32 *) = { [0x2] = r_5e873742a6c9, [0x3] = r_c975ca4918cd, [0x4] = r_f891d052ce78, [0x5] = r_99e234d4cd61, [0x10] = r_0f44a82f337c, [0x11] = r_d7ab9390f2a4 };
int run(u32 pc) { for (;;) { if (pc == 0x3fffc) { stopat = pc; return 1; } if (pc >= 0x40000 || !F[pc >> 13]) { printf("no code at %#x\n", pc); return -1; } u32 o = pc; int r = F[pc >> 13](&pc); if (r != 2) return r; if (pc == o) { printf("no code at %#x\n", pc); return -1; } } }
