#include <stdio.h>
#include <string.h>
#include <math.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;
typedef struct { u32 w[4]; } Q;
extern Q R[128]; extern u8 LS[0x40000]; extern u64 cyc, ninst, taken; extern u64 rdy[129]; extern int lastpipe; extern u64 lastcyc; extern u32 lastpc; extern int stopat, trace; extern u64 prof[0x10000], hits[0x10000], pcyc;
extern u64 lim; void look(void);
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
static __attribute__((noinline)) void issue(u32 a, int pipe, int lat, int s0, int s1, int s2, int d) {
    u64 t = cyc; int s[3] = { s0, s1, s2 }, k; for (k = 0; k < 3; k++) if (s[k] >= 0 && rdy[s[k]] > t) t = rdy[s[k]];
    if (!(lastpipe == 0 && pipe == 1 && (a & 7) == 4 && t <= lastcyc)) { if (t <= lastcyc) t = lastcyc + 1; } else t = lastcyc;
    if (trace > 0) { trace--; printf("%05x (%d) %08x %08x %08x %08x | %08x %08x %08x\n", a, d, d < 0 ? 0 : R[d].w[0], d < 0 ? 0 : R[d].w[1], d < 0 ? 0 : R[d].w[2], d < 0 ? 0 : R[d].w[3], s0 < 0 ? 0 : R[s0].w[0], s1 < 0 ? 0 : R[s1].w[0], s2 < 0 ? 0 : R[s2].w[0]); }
    prof[a >> 2] += t - (pcyc < t ? pcyc : t); pcyc = t; hits[a >> 2]++;
    cyc = t; lastcyc = t; lastpipe = pipe; if (d >= 0) rdy[d] = t + lat; if (++ninst > lim) look(); lastpc = a; }
#define ISSUE(a, p, l, s0, s1, s2, d) issue(a, p, l, s0, s1, s2, d);
static __attribute__((noinline)) Q ld(u32 a) { Q q; int i; a &= 0x3fff0; for (i = 0; i < 4; i++) q.w[i] = (u32)LS[a + 4 * i] << 24 | LS[a + 4 * i + 1] << 16 | LS[a + 4 * i + 2] << 8 | LS[a + 4 * i + 3]; return q; }
static __attribute__((noinline)) void st(u32 a, Q q) { int i; a &= 0x3fff0; for (i = 0; i < 4; i++) { LS[a + 4 * i] = q.w[i] >> 24; LS[a + 4 * i + 1] = q.w[i] >> 16; LS[a + 4 * i + 2] = q.w[i] >> 8; LS[a + 4 * i + 3] = q.w[i]; } }
static __attribute__((noinline)) Q ins(u32 a, int n) { Q q; int i, o = a & 15 & ~(n - 1); for (i = 0; i < 16; i++) SB(q, i, 16 + i); for (i = 0; i < n; i++) SB(q, o + i, (n == 1 ? 3 : n == 2 ? 2 : 0) + i); return q; }
static __attribute__((noinline)) Q shuf(Q a, Q b, Q c) { Q q; int i; for (i = 0; i < 16; i++) { u32 k = GB(c, i), v = (k & 0xc0) == 0x80 ? 0 : (k & 0xe0) == 0xc0 ? 255 : (k & 0xe0) == 0xe0 ? 128 : k & 16 ? GB(b, k & 15) : GB(a, k & 15); SB(q, i, v); } return q; }
static __attribute__((noinline)) u32 rl(u32 x, int n) { return n ? x << n | x >> (32 - n) : x; }
static __attribute__((noinline)) float gf(Q q, int i) { float f; memcpy(&f, &q.w[i], 4); return f; }
static __attribute__((noinline)) u32 fb(double v) { float f = v; u32 x; memcpy(&x, &f, 4); return x; }
void wrch(int c, Q v); Q rdch(int c); Q rchcnt(int c);
