#include <stdio.h>
#include <string.h>
#include <math.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;
typedef struct { u32 w[4]; } Q;
extern Q R[128]; extern u8 LS[0x40000]; extern u64 cyc, ninst, taken; extern u64 rdy[129]; extern int lastpipe; extern u64 lastcyc; extern u32 lastpc; extern int stopat, trace; extern u64 missed; extern u64 prof[0x10000], hits[0x10000], pcyc;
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
extern u32 hintat, hintto; extern u64 hintt;
#define HINT(b, t) do { hintat = (b); hintto = (t); hintt = cyc; } while (0)
/* a hinted branch costs nothing when the hint came at least 11 cycles before, else 18 cycles */
#define BR(a, t) do { u32 t_ = (t); if (hintat == (a) && hintto == t_) { if (cyc < hintt + 11) cyc = hintt + 11; } else cyc += 18, missed++; taken++; lastpipe = 1; pc = t_; goto top; } while (0)
static inline void issue(u32 a, int pipe, int lat, int s0, int s1, int s2, int d) {
    u64 t = cyc; int s[3] = { s0, s1, s2 }, k; for (k = 0; k < 3; k++) if (s[k] >= 0 && rdy[s[k]] > t) t = rdy[s[k]];
    if (!(lastpipe == 0 && pipe == 1 && (a & 7) == 4 && t <= lastcyc)) { if (t <= lastcyc) t = lastcyc + 1; } else t = lastcyc;
    if (trace > 0) { trace--; printf("%05x (%d) %08x %08x %08x %08x | %08x %08x %08x\n", a, d, d < 0 ? 0 : R[d].w[0], d < 0 ? 0 : R[d].w[1], d < 0 ? 0 : R[d].w[2], d < 0 ? 0 : R[d].w[3], s0 < 0 ? 0 : R[s0].w[0], s1 < 0 ? 0 : R[s1].w[0], s2 < 0 ? 0 : R[s2].w[0]); }
    prof[a >> 2] += t - (pcyc < t ? pcyc : t); pcyc = t; hits[a >> 2]++;
    cyc = t; lastcyc = t; lastpipe = pipe; if (d >= 0) rdy[d] = t + lat; ninst++; lastpc = a; }
#define ISSUE(a, p, l, s0, s1, s2, d) issue(a, p, l, s0, s1, s2, d);
static inline Q ld(u32 a) { Q q; int i; a &= 0x3fff0; for (i = 0; i < 4; i++) q.w[i] = (u32)LS[a + 4 * i] << 24 | LS[a + 4 * i + 1] << 16 | LS[a + 4 * i + 2] << 8 | LS[a + 4 * i + 3]; return q; }
static inline void st(u32 a, Q q) { int i; a &= 0x3fff0; for (i = 0; i < 4; i++) { LS[a + 4 * i] = q.w[i] >> 24; LS[a + 4 * i + 1] = q.w[i] >> 16; LS[a + 4 * i + 2] = q.w[i] >> 8; LS[a + 4 * i + 3] = q.w[i]; } }
static inline Q ins(u32 a, int n) { Q q; int i, o = a & 15 & ~(n - 1); for (i = 0; i < 16; i++) SB(q, i, 16 + i); for (i = 0; i < n; i++) SB(q, o + i, (n == 1 ? 3 : n == 2 ? 2 : 0) + i); return q; }
static inline Q shuf(Q a, Q b, Q c) { Q q; int i; for (i = 0; i < 16; i++) { u32 k = GB(c, i), v = (k & 0xc0) == 0x80 ? 0 : (k & 0xe0) == 0xc0 ? 255 : (k & 0xe0) == 0xe0 ? 128 : k & 16 ? GB(b, k & 15) : GB(a, k & 15); SB(q, i, v); } return q; }
static inline u32 rl(u32 x, int n) { return n ? x << n | x >> (32 - n) : x; }
static inline float gf(Q q, int i) { float f; memcpy(&f, &q.w[i], 4); return f; }
static inline u32 fb(double v) { float f = v; u32 x; memcpy(&x, &f, 4); return x; }
void wrch(int c, Q v); Q rdch(int c); Q rchcnt(int c);

/* exact single precision of the SPU: truncation, exponent 255 is a normal number, numbers with exponent 0 are zero, no NaN */
static inline double xd(u32 x) { u32 e = x >> 23 & 255; double v; if (!e) return 0.0; u64 b = (u64)(x >> 31) << 63 | (u64)(e - 127 + 1023) << 52 | (u64)(x & 0x7fffff) << 29; memcpy(&v, &b, 8); return v; }
static inline u32 xr(double v) { u64 b; memcpy(&b, &v, 8); u32 s = (u32)(b >> 63) << 31; int e = (int)(b >> 52 & 2047) - 1023 + 127; if (!(b << 1)) return 0; if (e < 1) return 0; if (e > 255) return s | 0x7fffffff; return s | (u32)e << 23 | (u32)(b >> 29 & 0x7fffff); }
extern double tz_add(double, double), tz_fma(double, double, double);          /* rounding to zero in 64 bits, then cut to 24 bits = exact result cut to 24 bits */
static inline u32 xfa(u32 a, u32 b) { return xr(tz_add(xd(a), xd(b))); }
static inline u32 xfs(u32 a, u32 b) { return xr(tz_add(xd(a), -xd(b))); }
static inline u32 xfm(u32 a, u32 b) { return xr(xd(a) * xd(b)); }
static inline u32 xfma(u32 a, u32 b, u32 c) { return xr(tz_add(xd(a) * xd(b), xd(c))); }
static inline u32 xfnms(u32 a, u32 b, u32 c) { return xr(tz_add(xd(c), -(xd(a) * xd(b)))); }
static inline u32 xfms(u32 a, u32 b, u32 c) { return xr(tz_add(xd(a) * xd(b), -xd(c))); }
extern const u32 frest_t[32];
static inline u32 xfrest(u32 a) { u32 e = a >> 23 & 255; if (!e) return (a & 0x80000000u) | 0x7fffffff; int x = 253 - (int)e; if (x < 0) x = 0; return (a & 0x80000000u) | (u32)x << 23 | frest_t[a >> 18 & 31]; }
static inline u32 xfi(u32 a, u32 b) { u32 e = b & 0xff800000u; u64 r = ((u64)1 << 32 | (u64)(b & 0x007ffc00) << 9) - (u64)(b & 0x3ff) * (a & 0x7ffff); if (!(r >> 32)) { r <<= 1; e -= 0x800000; } return e | (u32)(r >> 9 & 0x7fffff); }
static inline u32 xfcgt(u32 a, u32 b) { return xd(a) > xd(b) ? ~0u : 0; }
static inline u32 xfceq(u32 a, u32 b) { return xd(a) == xd(b) ? ~0u : 0; }
static inline u32 xfcmgt(u32 a, u32 b) { return fabs(xd(a)) > fabs(xd(b)) ? ~0u : 0; }
static inline u32 xfcmeq(u32 a, u32 b) { return fabs(xd(a)) == fabs(xd(b)) ? ~0u : 0; }
static inline u32 xcsflt(u32 a, int i) { return xr(ldexp((double)(int)a, -i)); }
static inline u32 xcuflt(u32 a, int i) { return xr(ldexp((double)a, -i)); }
static inline u32 xcflts(u32 a, int i) { double q = ldexp(xd(a), i); return q >= 2147483648.0 ? 0x7fffffff : q < -2147483648.0 ? 0x80000000u : (u32)(int)q; }
static inline u32 xcfltu(u32 a, int i) { double q = ldexp(xd(a), i); return q >= 4294967296.0 ? ~0u : q < 0 ? 0 : (u32)q; }
