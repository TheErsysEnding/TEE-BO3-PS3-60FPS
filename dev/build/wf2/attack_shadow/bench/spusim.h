#include <stdio.h>
#include <string.h>
#include <math.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;
typedef struct { u32 w[4]; } Q;
extern __thread Q R[128]; extern __thread u8 LS[0x40000] __attribute__((aligned(128))); extern __thread u64 cyc, ninst, taken; extern __thread int lastpipe; extern __thread u32 lastpc; extern __thread int stopat;
#define FW for (i = 0; i < 4; i++)
#define FH for (i = 0; i < 8; i++)
#define FB for (i = 0; i < 16; i++)
#define GB(q, i) ((q).w[(i) >> 2] >> (24 - 8 * ((i) & 3)) & 255)
#define GH(q, i) ((q).w[(i) >> 1] >> (16 - 16 * ((i) & 1)) & 65535)
#define SB(q, i, v) ((q).w[(i) >> 2] = ((q).w[(i) >> 2] & ~(255u << (24 - 8 * ((i) & 3)))) | ((u32)(v) & 255) << (24 - 8 * ((i) & 3)))
#define SH(q, i, v) ((q).w[(i) >> 1] = ((q).w[(i) >> 1] & ~(65535u << (16 - 16 * ((i) & 1)))) | ((u32)(v) & 65535) << (16 - 16 * ((i) & 1)))
#define STOP(a) do { stopat = a; return 1; } while (0)
#define BAD(a, m) do { printf("unbekannt %s bei %#x\n", m, a); return -1; } while (0)
/* a taken branch without a hint costs 18 cycles */
#define BR(t) do { cyc += 18; taken++; lastpipe = 1; pc = (t); goto top; } while (0)
#define ISSUE(a, p, l, s0, s1, s2, d) lastpc = a; ninst++;
static __attribute__((noinline)) Q ld(u32 a) { Q q; int i; a &= 0x3fff0; for (i = 0; i < 4; i++) q.w[i] = (u32)LS[a + 4 * i] << 24 | LS[a + 4 * i + 1] << 16 | LS[a + 4 * i + 2] << 8 | LS[a + 4 * i + 3]; return q; }
static __attribute__((noinline)) void st(u32 a, Q q) { int i; a &= 0x3fff0; for (i = 0; i < 4; i++) { LS[a + 4 * i] = q.w[i] >> 24; LS[a + 4 * i + 1] = q.w[i] >> 16; LS[a + 4 * i + 2] = q.w[i] >> 8; LS[a + 4 * i + 3] = q.w[i]; } }
static __attribute__((noinline)) Q ins(u32 a, int n) { Q q; int i, o = a & 15 & ~(n - 1); for (i = 0; i < 16; i++) SB(q, i, 16 + i); for (i = 0; i < n; i++) SB(q, o + i, (n == 1 ? 3 : n == 2 ? 2 : 0) + i); return q; }
static __attribute__((noinline)) Q shuf(Q a, Q b, Q c) { Q q; int i; for (i = 0; i < 16; i++) { u32 k = GB(c, i), v = (k & 0xc0) == 0x80 ? 0 : (k & 0xe0) == 0xc0 ? 255 : (k & 0xe0) == 0xe0 ? 128 : k & 16 ? GB(b, k & 15) : GB(a, k & 15); SB(q, i, v); } return q; }
static __attribute__((noinline)) u32 rl(u32 x, int n) { return n ? x << n | x >> (32 - n) : x; }
static __attribute__((noinline)) float gf(Q q, int i) { float f; memcpy(&f, &q.w[i], 4); return f; }
/* the real SPE cuts results off (no rounding), knows no tiny numbers; fuzz: its estimate of 1/x has 12 good bits (only our own code from 27000 on gets the error, so that the game's commands stay comparable) */
static __attribute__((noinline)) u32 fb(double v) { float f = (float)v; u32 x; memcpy(&x, &f, 4); if (fabs((double)f) > fabs(v)) x--; if (!(x & 0x7f800000)) x = 0; return x; }
u32 rnd_(void); extern double recip_err;
static __attribute__((noinline)) u32 fuzz(u32 x) { float f; if (lastpc < 0x27000 || recip_err == 0) return x; memcpy(&f, &x, 4); return fb((double)f * (1 + recip_err * ((int)(rnd_() & 0xffff) - 32768) / 32768.)); }
static __attribute__((noinline)) double gd(const Q *q, int i) { u64 a = (u64)q->w[2 * i] << 32 | q->w[2 * i + 1]; double d; memcpy(&d, &a, 8); return d; }
static __attribute__((noinline)) void sd(Q *q, int i, double d) { u64 a; memcpy(&a, &d, 8); q->w[2 * i] = a >> 32; q->w[2 * i + 1] = (u32)a; }
void wrch(int c, Q v); Q rdch(int c); Q rchcnt(int c);
