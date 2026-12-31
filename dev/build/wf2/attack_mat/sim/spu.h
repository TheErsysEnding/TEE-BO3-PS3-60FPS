/* spu.h: my own interpreter of SPU machine code (nothing taken from the translator of the other agents). Registers: four words, w[0] = preferred slot.
 * Single floats like the real SPU: results cut off (not rounded), no denormals, no infinity, exponent 255 is a normal number. frest / frsqest give 1/x with 12 bits, fi passes the value on (not the table of the real chip). */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <fenv.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#pragma STDC FENV_ACCESS ON
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64; typedef short s16; typedef int s32; typedef signed char s8; typedef long long s64;
typedef struct { u32 w[4]; } Q;
#define NS 8
#define NTAG 32
struct ent { u32 cmd, l, ea, n, tag; int nc, left; u32 hold; u8 done[132]; };
struct op { int k; u32 a, b; u8 *d; u32 n; };
struct spe { Q r[128]; u8 *ls; u32 m[8]; struct ent q[17]; int nq; u32 res; int reson; u32 atom; u32 pc, lastpc; u64 ni, nd, nb, t0; struct op *ops; int nop, cop, cap; int running, img, id; u32 wmask; int wtype, wpend; u32 jobs; u64 limit; int weight; int stall; u32 st8, end; };
extern struct spe S[NS]; extern int cur;
static u16 H[2048];
enum { I_BAD, I_ILA, I_HB, I_LQA, I_LQR, I_STQA, I_STQR, I_ILHU, I_ILH, I_IL, I_IOHL, I_FSMBI, I_BR, I_BRA, I_BRSL, I_BRASL, I_BRNZ, I_BRZ, I_BRHNZ, I_BRHZ,
 I_LQD, I_STQD, I_ORI, I_ORHI, I_ORBI, I_SFI, I_SFHI, I_ANDI, I_ANDHI, I_ANDBI, I_AI, I_AHI, I_XORI, I_XORHI, I_XORBI, I_CGTI, I_CGTHI, I_CGTBI, I_HGTI, I_CLGTI, I_CLGTHI, I_CLGTBI, I_HLGTI, I_MPYI, I_MPYUI, I_CEQI, I_CEQHI, I_CEQBI, I_HEQI,
 I_CFLTS, I_CFLTU, I_CSFLT, I_CUFLT, I_SELB, I_SHUFB, I_MPYA, I_FNMS, I_FMA, I_FMS,
 I_STOP, I_NOP, I_RDCH, I_RCHCNT, I_WRCH, I_SF, I_OR, I_BG, I_SFH, I_NOR, I_ABSDB, I_ROT, I_ROTM, I_ROTMA, I_SHL, I_ROTH, I_ROTHM, I_ROTMAH, I_SHLH, I_ROTI, I_ROTMI, I_ROTMAI, I_SHLI, I_ROTHI, I_ROTHMI, I_ROTMAHI, I_SHLHI,
 I_A, I_AND, I_CG, I_AH, I_NAND, I_AVGB, I_BIZ, I_BINZ, I_BIHZ, I_BIHNZ, I_STQX, I_BI, I_BISL, I_HBR, I_GB, I_GBH, I_GBB, I_FSM, I_FSMH, I_FSMB, I_FREST, I_FRSQEST, I_LQX, I_ROTQBYBI, I_ROTQMBYBI, I_SHLQBYBI, I_CBX, I_CHX, I_CWX, I_CDX, I_ROTQBI, I_ROTQMBI, I_SHLQBI, I_ROTQBY, I_ROTQMBY, I_SHLQBY, I_ORX,
 I_CBD, I_CHD, I_CWD, I_CDD, I_ROTQBII, I_ROTQMBII, I_SHLQBII, I_ROTQBYI, I_ROTQMBYI, I_SHLQBYI, I_CGT, I_XOR, I_CGTH, I_EQV, I_CGTB, I_SUMB, I_HGT, I_CLZ, I_XSWD, I_XSHW, I_CNTB, I_XSBH, I_CLGT, I_ANDC, I_FCGT, I_FA, I_FS, I_FM, I_CLGTH, I_ORC, I_FCMGT, I_DFA, I_DFS, I_DFM, I_CLGTB, I_HLGT, I_DFMA, I_DFMS, I_DFNMS, I_DFNMA,
 I_CEQ, I_MPYHHU, I_ADDX, I_SFX, I_CGX, I_BGX, I_MPYHHA, I_MPYHHAU, I_FSCRRD, I_FESD, I_FRDS, I_FSCRWR, I_FCEQ, I_MPY, I_MPYH, I_MPYHH, I_MPYS, I_CEQH, I_FCMEQ, I_MPYU, I_CEQB, I_FI, I_HEQ };
static void hset(u32 op, int len, int id) { u32 i, b = op << (11 - len); for (i = 0; i < 1u << (11 - len); i++) { if (H[b + i]) { printf("table twice %x\n", op); exit(2); } H[b + i] = id; } }
static void hinit(void) {
    static const u32 T[][3] = { {0x21,7,I_ILA},{8,7,I_HB},{9,7,I_HB},{0x61,9,I_LQA},{0x67,9,I_LQR},{0x41,9,I_STQA},{0x47,9,I_STQR},{0x82,9,I_ILHU},{0x83,9,I_ILH},{0x81,9,I_IL},{0xc1,9,I_IOHL},{0x65,9,I_FSMBI},{0x64,9,I_BR},{0x60,9,I_BRA},{0x66,9,I_BRSL},{0x62,9,I_BRASL},{0x42,9,I_BRNZ},{0x40,9,I_BRZ},{0x46,9,I_BRHNZ},{0x44,9,I_BRHZ},
    {0x34,8,I_LQD},{0x24,8,I_STQD},{4,8,I_ORI},{5,8,I_ORHI},{6,8,I_ORBI},{0xc,8,I_SFI},{0xd,8,I_SFHI},{0x14,8,I_ANDI},{0x15,8,I_ANDHI},{0x16,8,I_ANDBI},{0x1c,8,I_AI},{0x1d,8,I_AHI},{0x44,8,I_XORI},{0x45,8,I_XORHI},{0x46,8,I_XORBI},{0x4c,8,I_CGTI},{0x4d,8,I_CGTHI},{0x4e,8,I_CGTBI},{0x4f,8,I_HGTI},{0x5c,8,I_CLGTI},{0x5d,8,I_CLGTHI},{0x5e,8,I_CLGTBI},{0x5f,8,I_HLGTI},{0x74,8,I_MPYI},{0x75,8,I_MPYUI},{0x7c,8,I_CEQI},{0x7d,8,I_CEQHI},{0x7e,8,I_CEQBI},{0x7f,8,I_HEQI},
    {0x1d8,10,I_CFLTS},{0x1d9,10,I_CFLTU},{0x1da,10,I_CSFLT},{0x1db,10,I_CUFLT},{8,4,I_SELB},{0xb,4,I_SHUFB},{0xc,4,I_MPYA},{0xd,4,I_FNMS},{0xe,4,I_FMA},{0xf,4,I_FMS},
    {0,11,I_STOP},{1,11,I_NOP},{2,11,I_NOP},{3,11,I_NOP},{0x201,11,I_NOP},{0xd,11,I_RDCH},{0xf,11,I_RCHCNT},{0x10d,11,I_WRCH},{0x40,11,I_SF},{0x41,11,I_OR},{0x42,11,I_BG},{0x48,11,I_SFH},{0x49,11,I_NOR},{0x53,11,I_ABSDB},{0x58,11,I_ROT},{0x59,11,I_ROTM},{0x5a,11,I_ROTMA},{0x5b,11,I_SHL},{0x5c,11,I_ROTH},{0x5d,11,I_ROTHM},{0x5e,11,I_ROTMAH},{0x5f,11,I_SHLH},{0x78,11,I_ROTI},{0x79,11,I_ROTMI},{0x7a,11,I_ROTMAI},{0x7b,11,I_SHLI},{0x7c,11,I_ROTHI},{0x7d,11,I_ROTHMI},{0x7e,11,I_ROTMAHI},{0x7f,11,I_SHLHI},
    {0xc0,11,I_A},{0xc1,11,I_AND},{0xc2,11,I_CG},{0xc8,11,I_AH},{0xc9,11,I_NAND},{0xd3,11,I_AVGB},{0x128,11,I_BIZ},{0x129,11,I_BINZ},{0x12a,11,I_BIHZ},{0x12b,11,I_BIHNZ},{0x144,11,I_STQX},{0x1a8,11,I_BI},{0x1a9,11,I_BISL},{0x1ac,11,I_HBR},{0x1b0,11,I_GB},{0x1b1,11,I_GBH},{0x1b2,11,I_GBB},{0x1b4,11,I_FSM},{0x1b5,11,I_FSMH},{0x1b6,11,I_FSMB},{0x1b8,11,I_FREST},{0x1b9,11,I_FRSQEST},{0x1c4,11,I_LQX},{0x1cc,11,I_ROTQBYBI},{0x1cd,11,I_ROTQMBYBI},{0x1cf,11,I_SHLQBYBI},{0x1d4,11,I_CBX},{0x1d5,11,I_CHX},{0x1d6,11,I_CWX},{0x1d7,11,I_CDX},{0x1d8,11,I_ROTQBI},{0x1d9,11,I_ROTQMBI},{0x1db,11,I_SHLQBI},{0x1dc,11,I_ROTQBY},{0x1dd,11,I_ROTQMBY},{0x1df,11,I_SHLQBY},{0x1f0,11,I_ORX},
    {0x1f4,11,I_CBD},{0x1f5,11,I_CHD},{0x1f6,11,I_CWD},{0x1f7,11,I_CDD},{0x1f8,11,I_ROTQBII},{0x1f9,11,I_ROTQMBII},{0x1fb,11,I_SHLQBII},{0x1fc,11,I_ROTQBYI},{0x1fd,11,I_ROTQMBYI},{0x1ff,11,I_SHLQBYI},{0x240,11,I_CGT},{0x241,11,I_XOR},{0x248,11,I_CGTH},{0x249,11,I_EQV},{0x250,11,I_CGTB},{0x253,11,I_SUMB},{0x258,11,I_HGT},{0x2a5,11,I_CLZ},{0x2a6,11,I_XSWD},{0x2ae,11,I_XSHW},{0x2b4,11,I_CNTB},{0x2b6,11,I_XSBH},{0x2c0,11,I_CLGT},{0x2c1,11,I_ANDC},{0x2c2,11,I_FCGT},{0x2c4,11,I_FA},{0x2c5,11,I_FS},{0x2c6,11,I_FM},{0x2c8,11,I_CLGTH},{0x2c9,11,I_ORC},{0x2ca,11,I_FCMGT},{0x2cc,11,I_DFA},{0x2cd,11,I_DFS},{0x2ce,11,I_DFM},{0x2d0,11,I_CLGTB},{0x2d8,11,I_HLGT},{0x35c,11,I_DFMA},{0x35d,11,I_DFMS},{0x35e,11,I_DFNMS},{0x35f,11,I_DFNMA},
    {0x3c0,11,I_CEQ},{0x3ce,11,I_MPYHHU},{0x340,11,I_ADDX},{0x341,11,I_SFX},{0x342,11,I_CGX},{0x343,11,I_BGX},{0x346,11,I_MPYHHA},{0x34e,11,I_MPYHHAU},{0x398,11,I_FSCRRD},{0x3b8,11,I_FESD},{0x3b9,11,I_FRDS},{0x3ba,11,I_FSCRWR},{0x3c2,11,I_FCEQ},{0x3c4,11,I_MPY},{0x3c5,11,I_MPYH},{0x3c6,11,I_MPYHH},{0x3c7,11,I_MPYS},{0x3c8,11,I_CEQH},{0x3ca,11,I_FCMEQ},{0x3cc,11,I_MPYU},{0x3d0,11,I_CEQB},{0x3d4,11,I_FI},{0x3d8,11,I_HEQ} };
    u32 i; for (i = 0; i < sizeof T / sizeof T[0]; i++) hset(T[i][0], T[i][1], T[i][2]);
}
#define FW for (i = 0; i < 4; i++)
#define FH for (i = 0; i < 8; i++)
#define FB for (i = 0; i < 16; i++)
static inline u32 gb(Q q, u32 i) { return q.w[i >> 2] >> (24 - 8 * (i & 3)) & 255; }
static inline u32 gh(Q q, u32 i) { return q.w[i >> 1] >> (16 - 16 * (i & 1)) & 65535; }
static inline Q fromb(const u8 *b) { Q q; int i; FW q.w[i] = (u32)b[4 * i] << 24 | b[4 * i + 1] << 16 | b[4 * i + 2] << 8 | b[4 * i + 3]; return q; }
static inline void tob(u8 *b, Q q) { int i; FW { b[4 * i] = q.w[i] >> 24; b[4 * i + 1] = q.w[i] >> 16; b[4 * i + 2] = q.w[i] >> 8; b[4 * i + 3] = q.w[i]; } }
static inline Q lds(const u8 *ls, u32 a) { Q q; int i; u32 t[4]; memcpy(t, ls + (a & 0x3fff0), 16); FW q.w[i] = __builtin_bswap32(t[i]); return q; }
static inline void sts(u8 *ls, u32 a, Q q) { int i; u32 t[4]; FW t[i] = __builtin_bswap32(q.w[i]); memcpy(ls + (a & 0x3fff0), t, 16); }
/* numbers: single float of the SPU <-> double */
static inline double td(u32 x) { u32 e = x >> 23 & 255; u64 b; double d; if (!e) return x >> 31 ? -0.0 : 0.0; b = (u64)(x >> 31) << 63 | (u64)(e + 896) << 52 | (u64)(x & 0x7fffff) << 29; memcpy(&d, &b, 8); return d; }
static inline u32 fd_(double d) { u64 b; s32 e; memcpy(&b, &d, 8); e = (s32)(b >> 52 & 2047) - 896; if (e <= 0) return 0; if (e > 255) return (u32)(b >> 63) << 31 | 0x7fffffff; return (u32)(b >> 63) << 31 | (u32)e << 23 | (u32)(b >> 29 & 0x7fffff); }
static inline s64 fkey(u32 x) { s64 m = x & 0x7fffffff; if (!(x & 0x7f800000)) return 0; return x >> 31 ? -m : m; }
static inline s64 fabk(u32 x) { return x & 0x7f800000 ? (s64)(x & 0x7fffffff) : 0; }
static inline double dd(Q q, int i) { u64 b = (u64)q.w[2 * i] << 32 | q.w[2 * i + 1]; double d; memcpy(&d, &b, 8); return d; }
static inline void sd(Q *q, int i, double d) { u64 b; memcpy(&b, &d, 8); q->w[2 * i] = b >> 32; q->w[2 * i + 1] = b; }
static inline Q insm(u32 a, u32 n) { u8 b[16]; u32 i, o = a & 15 & ~(n - 1); for (i = 0; i < 16; i++) b[i] = 16 + i; for (i = 0; i < n; i++) b[o + i] = (n == 1 ? 3 : n == 2 ? 2 : 0) + i; return fromb(b); }
static inline Q bytes_left(Q a, u32 n, int rot) { u8 b[48], o[16]; tob(b, a); if (rot) tob(b + 16, a); else memset(b + 16, 0, 32); memcpy(o, b + (rot ? n & 15 : n & 31), 16); return fromb(o); }
static inline Q bytes_right(Q a, u32 n) { u8 b[48]; memset(b, 0, 48); tob(b + 32, a); if (n > 31) n = 31; return fromb(b + 32 - n); }
static inline Q bits_left(Q a, u32 n, int rot) { Q t; int i; if (!n) return a; FW t.w[i] = a.w[i] << n | (i < 3 ? a.w[i + 1] : rot ? a.w[0] : 0) >> (32 - n); return t; }
static inline Q bits_right(Q a, u32 n) { Q t; int i; if (!n) return a; for (i = 3; i >= 0; i--) t.w[i] = a.w[i] >> n | (i ? a.w[i - 1] << (32 - n) : 0); return t; }
