#ifndef FPO_H
#define FPO_H
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
enum { NOP = 0, MOV = 1, MUL = 2, ADD = 3, MAD = 4, DP3 = 5, DP4 = 6, MIN_ = 8, MAX_ = 9, SLT = 10, SGE = 11, SLE = 12, SGT = 13, SNE = 14, SEQ = 15, FRC = 16, FLR = 17, KIL = 18, DDX = 21, DDY = 22, TEX = 23, TXP = 24, RCP = 26, RSQ = 27, EX2 = 28, LG2 = 29, COS = 34, SIN = 35, TXL = 47, TXB = 49, DP2 = 56, NRM = 57, DIV = 58, DIVSQ = 59, FENCT = 61, FENCB = 62 };
#define FPO_REGS 24
#ifdef __SPU__
#define FPO_MAX 136
#else
#define FPO_MAX 512
#endif
typedef struct { u8 t, r, h, neg, abs, s[4], pad[7]; } __attribute__((aligned(16))) Src;       /* t: 0 register, 1 input, 2 built-in number */
typedef struct { u32 w[4]; float c[4]; u8 op, kd, n, dst, half, mask, sat, prec, cc, nod, scale, cond, attr, ck, rk, alive, nc, wide, cs[4], sk[3]; Src src[3]; float rv[4], sv[3][4], k[4]; } Ins;
int fpo(const u32 *prog, int nq, u32 ct, u32 *out, int room, int *regs);
#endif
