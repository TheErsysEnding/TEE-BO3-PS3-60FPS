/* fpeq.h: arithmetic of the pixel units for the comparison of two pixel programs (generated C, see chk.py).
   One model = a set of switches: TR 1 = cut off instead of rounding (32 and 16 bit), FM 1 = MAD/DP without rounding between product and sum, FZ 1 = 32 bit denormals become 0, NM = which operand MIN/MAX give back with a NaN */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef uint32_t u32; typedef uint64_t u64; typedef uint16_t u16;
#ifndef TR
#define TR 1
#endif
#ifndef FM
#define FM 0
#endif
#ifndef FZ
#define FZ 1
#endif
#ifndef NM
#define NM 0
#endif
static inline u32 fb(float f) { u32 u; memcpy(&u, &f, 4); return u; }
static inline float bf(u32 u) { float f; memcpy(&f, &u, 4); return f; }
/* number with 53 bits -> 32 bit */
static inline float q32(double x) {
    float f = (float)x;
#if TR
    if (!isnan(x) && !isinf(x) && fabs((double)f) > fabs(x)) f = nextafterf(f, 0.f);
#endif
#if FZ
    if (fabsf(f) < 1.17549435e-38f) f = copysignf(0.f, f);
#endif
    return f;
}
static inline u16 to16(float f) {
    u32 u = fb(f), s = u >> 16 & 0x8000; int e = (int)(u >> 23 & 255) - 127; u32 m = u & 0x7fffff;
    if (e == 128) return s | 0x7c00 | (m ? 0x200 : 0);
    if (e > 15) return s | 0x7c00;                                      /* too large: infinity */
    if (e < -25) return s;
    if (e >= -14) {
        u32 r = (u32)(e + 15) << 10 | m >> 13;
#if !TR
        u32 l = m & 0x1fff; r += l > 0x1000 || (l == 0x1000 && (r & 1));
#endif
        return s | r;
    }
    m |= 0x800000; int k = -14 - e + 13; u32 r = k > 24 ? 0 : m >> k;
#if !TR
    { u32 l = m & ((1u << k) - 1), h = 1u << (k - 1); r += l > h || (l == h && (r & 1)); }
#endif
    return s | r;
}
static inline float from16(u16 h) {
    u32 s = (u32)(h & 0x8000) << 16, e = h >> 10 & 31, m = h & 1023;
    if (e == 31) return bf(s | 0x7f800000 | m << 13);
    if (e) return bf(s | (e + 112) << 23 | m << 13);
    return copysignf((float)m * 5.9604644775390625e-8f, bf(s | 0x3f800000));
}
static inline float q16(float x) { return from16(to16(x)); }
static inline float q12(float x) {                                      /* fixed point with 10 bits behind the point, -2 .. 2 */
    if (isnan(x)) return 0.f; double y = (double)x * 1024.;
#if TR
    y = trunc(y);
#else
    y = nearbyint(y);
#endif
    if (y > 2047.) y = 2047.; if (y < -2048.) y = -2048.; return (float)(y / 1024.);
}
static inline float sat(float x) { return x > 0.f ? (x < 1.f ? x : 1.f) : 0.f; }        /* NaN -> 0 */
static inline double mad(float a, float b, float c) {
    double p = (double)a * b;
#if !FM
    p = q32(p);
#endif
    return p + c;
}
static inline float fmin_(float a, float b) { if (isnan(a) || isnan(b)) return NM ? a : b; return a < b ? a : b; }
static inline float fmax_(float a, float b) { if (isnan(a) || isnan(b)) return NM ? a : b; return a > b ? a : b; }
/* registers as bits: R(n) = 4 words, H(2n) = words 0 1, H(2n+1) = words 2 3 */
typedef struct { u32 r[16][4]; float cc[4]; } St;
static inline float rdH(const St *s, int n, int c) { u32 w = s->r[n >> 1][(n & 1) * 2 + (c >> 1)]; return from16(c & 1 ? w >> 16 : w); }
static inline void wrH(St *s, int n, int c, float v) { u32 *w = &s->r[n >> 1][(n & 1) * 2 + (c >> 1)]; u32 h = to16(v); *w = c & 1 ? (*w & 0xffff) | h << 16 : (*w & 0xffff0000u) | h; }
static inline float rdR(const St *s, int n, int c) { return bf(s->r[n][c]); }
static inline void wrR(St *s, int n, int c, float v) { s->r[n][c] = fb(v); }
static inline float cut(float v, int prec) { return prec == 1 ? q16(v) : prec == 2 ? q12(v) : v; }
typedef struct { float in[16][4]; } In;
static u64 rs = 88172645463325252ull;
static inline u64 rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline u32 rn(u32 n) { return (u32)((rnd() >> 32) * (u64)n >> 32); }
/* the texture unit: the first program (reference) fetches and gets free numbers; the second one gets the same numbers when it asks for the same coordinates */
#define MAXT 24
typedef struct { int unit, dep, dim; float c[4], v[4]; } Fe;
static Fe fe[MAXT]; static int nfe, run2, miss; static double cdif;
