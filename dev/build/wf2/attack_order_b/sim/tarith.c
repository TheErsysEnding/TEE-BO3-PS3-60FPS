/* tarith: checks the exact functions of spusim.h: truncated results against long double / integers, estimate against 1/x */
#include "spusim.h"
#include <stdlib.h>
Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, missed, rdy[129], lastcyc, hintt; u32 hintat, hintto; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc; void wrch(int c, Q v) {} Q rdch(int c) { Q q = {{0}}; return q; } Q rchcnt(int c) { Q q = {{0}}; return q; }
#include "tables.h"
static u32 rn(void) { return (u32)rand() << 17 ^ (u32)rand() << 5 ^ rand() >> 3; }
static u32 cut(__float128 v) { double d = (double)v; if (v == 0) return 0; int neg = v < 0; if (neg) v = -v; int e = 0; __float128 x = v; while (x >= 2) x /= 2, e++; while (x < 1) x *= 2, e--; u32 m = (u32)(x * (1 << 23)); if (e < -126) return 0; if (e > 128) return neg << 31 | 0x7fffffff; return (u32)neg << 31 | (u32)(e + 127) << 23 | (m & 0x7fffff); }
int main() { long i, bad = 0; double w = 0; for (i = 0; i < 3000000; i++) { u32 a = rn(), b = rn(), c = rn(); int k = rand() % 40 - 20; a = (a & 0x807fffff) | (u32)(127 + rand() % 30 - 15) << 23; b = (b & 0x807fffff) | (u32)(127 + rand() % 30 - 15) << 23; c = (c & 0x807fffff) | (u32)(127 + rand() % 60 - 30) << 23; if (rand() % 8 == 0) c = xfm(a, b) ^ 0x80000000u ^ (rand() % 4);
      __float128 A = xd(a), B_ = xd(b), C = xd(c); if (xfa(a, b) != cut(A + B_) || xfs(a, b) != cut(A - B_) || xfm(a, b) != cut(A * B_) || xfma(a, b, c) != cut(A * B_ + C) || xfnms(a, b, c) != cut(C - A * B_) || xfms(a, b, c) != cut(A * B_ - C)) { if (bad++ < 5) printf("%08x %08x %08x: %08x %08x\n", a, b, c, xfma(a, b, c), cut(A * B_ + C)); }
      { double r = xd(xfi(a, xfrest(a))) * xd(a) - 1; if (fabs(r) > w) w = fabs(r); } }
    printf("wrong results: %ld, largest relative error of the reciprocal estimate 2^%.3f\n", bad, log2(w)); return 0; }
