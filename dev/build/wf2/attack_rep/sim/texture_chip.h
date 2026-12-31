/* rsxsim: texture units. All formats of the recorded pictures: DXT1/3/5, A8R8G8B8, B8, depth 24 as float with compare, X32 and RGBA16 as float; swizzled and linear; 2D, 3D, cube; mip levels, trilinear, anisotropic, 3x3 filter */
#ifndef TEXTURE_H
#define TEXTURE_H
#include "../../sim/common.h"
typedef struct { int w, h, d; u32 off, pitch, slice, mx, my, mz; } Lev;
typedef struct { u8 on, fmt, ln, un, dim, cube, mips, ws, wt, wr, zf, gamma, minf, magf, conv, aniso, cmp, isf, konst; int w, h, d; float minl, maxl, bias; u8 rc[4], ri[4]; const u8 *base; u32 fsize, lim; u32 raw[9]; __m128 border; Lev l[14]; __m128i perm; __m128 rand_, ror_; int rplain; u8 *mk; } Tex;
typedef struct { const u8 *key; u32 px[16]; } Blk;                    /* decoded 4x4 block */
#define NBLK 2048
static float srgb_tab[256];
/* settings that were fitted to the recording: added to the level, sharpness of the change between two levels, kind of length, kind of anisotropy */
static float o_lb = .25f, o_ts = 1, o_ar = 1; static int o_lm = 0, o_am = 1;
static void tex_init(void) { int i; for (i = 0; i < 256; i++) { float x = i / 255.f; srgb_tab[i] = x <= .04045f ? x / 12.92f : powf((x + .055f) / 1.055f, 2.4f); } }
static void masks(int lw, int lh, int ld, u32 *mx, u32 *my, u32 *mz) { int s = 0; *mx = *my = *mz = 0; while (lw | lh | ld) { if (lw) *mx |= 1u << s++, lw--; if (lh) *my |= 1u << s++, lh--; if (ld) *mz |= 1u << s++, ld--; } }
static int lg2(int x) { int n = 0; while ((1 << n) < x) n++; return n; }
static int blk_size(int f) { return f == 0x86 ? 8 : f == 0x87 || f == 0x88 ? 16 : 0; }
static int px_size(int f) { switch (f) { case 0x81: return 1; case 0x82: case 0x83: case 0x84: case 0x8b: case 0x8f: case 0x92: case 0x93: case 0x94: case 0x97: case 0x98: case 0x9d: return 2; case 0x9a: return 8; case 0x9b: return 16; default: return 4; } }
static u32 fmt_seen[256];
/* reads the registers of unit u */
static void tex_parse(Ctx *c, int u, Tex *t) {
    u32 b = 0x1a00 + 32 * u, of = R(c, b), f = R(c, b + 4), ad = R(c, b + 8), c0 = R(c, b + 12), c1 = R(c, b + 16), fl = R(c, b + 20), rc = R(c, b + 24), bc = R(c, b + 28), c3 = R(c, 0x1840 + 4 * u); u32 raw[9] = { of, f, ad, c0, c1, fl, rc, bc, c3 }; int i;
    if (t->on != 255 && !memcmp(raw, t->raw, sizeof raw)) return;
    memset(t, 0, sizeof *t); memcpy(t->raw, raw, sizeof raw); t->on = c0 >> 31; if (!t->on) return;
    t->fmt = f >> 8 & 0x9f; t->ln = f >> 13 & 1; t->un = f >> 14 & 1; t->cube = f >> 2 & 1; t->dim = f >> 4 & 15; t->mips = f >> 16; if (t->mips > 13) t->mips = 13; if (!t->mips) t->mips = 1;
    t->w = rc >> 16; t->h = rc & 0xffff; t->d = c3 >> 20; if (!t->w) t->w = 1; if (!t->h || t->dim == 1) t->h = 1; if (!t->d || t->dim != 3) t->d = 1; u32 pitch = c3 & 0xfffff; fmt_seen[t->fmt]++;
    t->ws = ad & 15; t->wt = ad >> 8 & 15; t->wr = ad >> 16 & 15; t->zf = ad >> 28; t->gamma = ad >> 20 & 15; t->minf = fl >> 16 & 7; t->magf = fl >> 24 & 7; t->conv = fl >> 13 & 7; t->bias = ((i32)(fl << 19) >> 19) / 256.f;
    static const u8 AN[8] = { 1, 2, 4, 6, 8, 10, 12, 16 }; t->aniso = AN[c0 >> 4 & 7]; t->minl = (c0 >> 19 & 0xfff) / 256.f; t->maxl = (c0 >> 7 & 0xfff) / 256.f;
    for (i = 0; i < 4; i++) { t->rc[i] = c1 >> (8 + 2 * i) & 3; t->ri[i] = c1 >> (2 * i) & 3; }                                      /* order A R G B */
    { static const u8 IX[4] = { 3, 0, 1, 2 }; int o[4], a[4], r[4]; float one = 1; for (i = 0; i < 4; i++) { int d = IX[i]; o[d] = IX[t->ri[i]]; a[d] = t->rc[i] >= 2 ? -1 : 0; r[d] = t->rc[i] == 1 ? asu(one) : 0; } t->perm = _mm_setr_epi32(o[0], o[1], o[2], o[3]); t->rand_ = _mm_castsi128_ps(_mm_setr_epi32(a[0], a[1], a[2], a[3])); t->ror_ = _mm_castsi128_ps(_mm_setr_epi32(r[0], r[1], r[2], r[3])); t->konst = t->rc[0] < 2 && t->rc[1] < 2 && t->rc[2] < 2 && t->rc[3] < 2; }
    t->border = _mm_setr_ps((bc >> 16 & 255) / 255.f, (bc >> 8 & 255) / 255.f, (bc & 255) / 255.f, (bc >> 24) / 255.f);
    int loc = (f & 3) == 2; t->base = ptr(c, loc, of); t->lim = t->base == zero_page ? 0 : c->msize[loc] - of; t->cmp = t->fmt >= 0x90 && t->fmt <= 0x93 && t->zf > 0 && t->zf < 7; t->isf = t->fmt == 0x9a || t->fmt == 0x9b || t->fmt == 0x9c || t->fmt == 0x9f;
    u32 o = 0; int bs = blk_size(t->fmt), ps = px_size(t->fmt); for (i = 0; i < t->mips; i++) { Lev *l = &t->l[i]; l->w = t->w >> i ? t->w >> i : 1; l->h = t->h >> i ? t->h >> i : 1; l->d = t->d >> i ? t->d >> i : 1; l->off = o;
        if (bs) { int bw = (l->w + 3) >> 2, bh = (l->h + 3) >> 2; l->pitch = t->ln ? pitch : (u32)bw * bs; l->slice = l->pitch * bh; o += l->slice * (t->dim == 3 && !t->ln ? l->d : l->d); }
        else { l->pitch = t->ln ? pitch : (u32)l->w * ps; l->slice = l->pitch * l->h; masks(lg2(l->w), lg2(l->h), lg2(l->d), &l->mx, &l->my, &l->mz); o += l->slice * l->d; } }
    t->fsize = (o + 127) & ~127u; t->mk = !c->id && rdm && t->cmp && !loc && of >= OWB && of < OWE ? rdm + ((of - OWB) >> 2) : 0;
}
INL u32 c565(u32 c) { u32 r = c >> 11, g = c >> 5 & 63, b = c & 31; return (r << 3 | r >> 2) | (g << 2 | g >> 4) << 8 | (b << 3 | b >> 2) << 16 | 0xff000000u; }
static void dxt_block(const u8 *b, int fmt, u32 *px) {
    const u8 *cb = fmt == 0x86 ? b : b + 8; u32 c0 = cb[0] | cb[1] << 8, c1 = cb[2] | cb[3] << 8, bits = cb[4] | cb[5] << 8 | cb[6] << 16 | (u32)cb[7] << 24, p[4]; int i, k; p[0] = c565(c0); p[1] = c565(c1);
    if (c0 > c1 || fmt != 0x86) { p[2] = p[3] = 0; for (k = 0; k < 24; k += 8) { u32 x = p[0] >> k & 255, y = p[1] >> k & 255; p[2] |= ((2 * x + y) / 3) << k; p[3] |= ((x + 2 * y) / 3) << k; } p[2] |= 0xff000000u; p[3] |= 0xff000000u; }
    else { p[2] = 0; p[3] = 0; for (k = 0; k < 24; k += 8) { u32 x = p[0] >> k & 255, y = p[1] >> k & 255; p[2] |= ((x + y) / 2) << k; } p[2] |= 0xff000000u; }
    for (i = 0; i < 16; i++) px[i] = p[bits >> (2 * i) & 3];
    if (fmt == 0x87) for (i = 0; i < 16; i++) { u32 a = b[i >> 1] >> (4 * (i & 1)) & 15; px[i] = (px[i] & 0xffffff) | (a * 17) << 24; }
    if (fmt == 0x88) { u32 a0 = b[0], a1 = b[1], a[8]; u64 q = 0; for (i = 0; i < 6; i++) q |= (u64)b[2 + i] << (8 * i); a[0] = a0; a[1] = a1; if (a0 > a1) for (i = 1; i < 7; i++) a[i + 1] = ((7 - i) * a0 + i * a1) / 7; else { for (i = 1; i < 5; i++) a[i + 1] = ((5 - i) * a0 + i * a1) / 5; a[6] = 0; a[7] = 255; } for (i = 0; i < 16; i++) px[i] = (px[i] & 0xffffff) | a[q >> (3 * i) & 7] << 24; }
}
INL __m128 u8x4(u32 x) { return _mm_mul_ps(_mm_cvtepi32_ps(_mm_cvtepu8_epi32(_mm_cvtsi32_si128(x))), _mm_set1_ps(1 / 255.f)); }
/* one texel as R G B A before the remap */
static inline __m128 texel(Blk *bc, const Tex *t, const Lev *l, u32 fo, int x, int y, int z) {
    u32 v; const u8 *b;
    switch (t->fmt) {
    case 0x86: case 0x87: case 0x88: { int bs = t->fmt == 0x86 ? 8 : 16; u32 o = fo + l->off + (y >> 2) * l->pitch + (x >> 2) * bs + z * l->slice; if (o + 16 > t->lim) { outside++; return _mm_setzero_ps(); } b = t->base + o; Blk *k = &bc[((uintptr_t)b >> 3) & (NBLK - 1)]; if (k->key != b) { dxt_block(b, t->fmt, k->px); k->key = b; } v = k->px[(y & 3) * 4 + (x & 3)];
        if (t->gamma & 7) return _mm_setr_ps(srgb_tab[v & 255], srgb_tab[v >> 8 & 255], srgb_tab[v >> 16 & 255], (v >> 24) / 255.f); return u8x4(v); }
    default: break; }
    int ps = px_size(t->fmt); u32 o = fo + l->off + (t->ln ? (u32)y * l->pitch + (u32)x * ps + z * l->slice : (_pdep_u32(x, l->mx) | _pdep_u32(y, l->my) | _pdep_u32(z, l->mz)) * ps); if (o + 16 > t->lim) { outside++; return _mm_setzero_ps(); } b = t->base + o;
    switch (t->fmt) {
    case 0x85: v = be32(b); v = (v & 0xff00ff00u) | (v >> 16 & 255) | (v & 255) << 16; if (t->gamma & 7) return _mm_setr_ps(srgb_tab[v & 255], srgb_tab[v >> 8 & 255], srgb_tab[v >> 16 & 255], (v >> 24) / 255.f); return u8x4(v);
    case 0x9e: v = be32(b); v = (v & 0xff00) | (v >> 16 & 255) | (v & 255) << 16 | 0xff000000u; return u8x4(v);
    case 0x81: { float f = b[0] / 255.f; return _mm_setr_ps(f, f, f, 1); }
    case 0x8b: { float g = b[0] / 255.f, h = b[1] / 255.f; return _mm_setr_ps(g, h, g, h); }                                       /* G8B8: G in the upper byte; not used in the recordings */
    case 0x9c: { float f = asf(be32(b)); return _mm_set1_ps(f); }
    case 0x9a: return _mm_cvtph_ps(_mm_setr_epi16(be16(b), be16(b + 2), be16(b + 4), be16(b + 6), 0, 0, 0, 0));
    case 0x9b: return _mm_setr_ps(asf(be32(b)), asf(be32(b + 4)), asf(be32(b + 8)), asf(be32(b + 12)));
    case 0x9f: { float f = h2f(be16(b)), g = h2f(be16(b + 2)); return _mm_setr_ps(f, g, f, g); }
    case 0x84: { u32 q = be16(b); return u8x4(c565(q) & 0xffffffff); }
    case 0x90: return _mm_set1_ps((be32(b) >> 8) / 16777215.f);
    case 0x91: return _mm_set1_ps(asf((be32(b) >> 8) << 7));
    default: return _mm_setzero_ps(); }
}
INL int wrap(int i, int n, int m) { switch (m) { case 1: return (n & (n - 1)) ? ((i % n) + n) % n : i & (n - 1); case 2: { int p = 2 * n; i = ((i % p) + p) % p; return i < n ? i : p - 1 - i; } case 4: return i < 0 || i >= n ? -1 : i; default: return i < 0 ? 0 : i >= n ? n - 1 : i; } }
INL u32 zcode_t(float z) { return z > 0 ? asu(z) >> 7 : 0; }
INL float zcmp(int f, u32 tex, u32 ref) { switch (f) { case 1: return tex < ref; case 2: return tex == ref; case 3: return tex <= ref; case 4: return tex > ref; case 5: return tex != ref; case 6: return tex >= ref; default: return 1; } }
/* depth texture with compare: 2x2 texels, weighted; the texel stands on the left side of the comparison */
static __m128 shadow(const Tex *t, float s, float tt, float ref, int lin) {
    const Lev *l = &t->l[0]; float u = t->un ? s : s * l->w, v = t->un ? tt : tt * l->h; u32 rf = t->fmt == 0x91 ? zcode_t(ref) : (u32)((ref < 0 ? 0 : ref > 1 ? 1 : ref) * 16777215.f); int k; float q[4];
    if (!(fabsf(u) < 1e6f) || !(fabsf(v) < 1e6f)) return _mm_set1_ps(1);
    if (!lin) { int x = wrap((int)floorf(u), l->w, t->ws), y = wrap((int)floorf(v), l->h, t->wt); u32 o = y * l->pitch + x * 4; if (x < 0 || y < 0 || o + 4 > t->lim) return _mm_set1_ps(1); if (t->mk) t->mk[o >> 2] = 1; return _mm_set1_ps(zcmp(t->zf, be32(t->base + o) >> 8, rf)); }
    float a = floorf(u * 256.f) - 128.f, b = floorf(v * 256.f) - 128.f; int xi = (int)floorf(a / 256.f), yi = (int)floorf(b / 256.f); float fx = a / 256.f - xi, fy = b / 256.f - yi;
    for (k = 0; k < 4; k++) { int x = wrap(xi + (k & 1), l->w, t->ws), y = wrap(yi + (k >> 1), l->h, t->wt); u32 o = y * l->pitch + x * 4; if (x < 0 || y < 0 || o + 4 > t->lim) { q[k] = 1; continue; } if (t->mk) t->mk[o >> 2] = 1; q[k] = zcmp(t->zf, be32(t->base + o) >> 8, rf); }
    float p0 = q[0] + (q[1] - q[0]) * fx, p1 = q[2] + (q[3] - q[2]) * fx; return _mm_set1_ps(p0 + (p1 - p0) * fy);
}
INL __m128 lerp4(__m128 a, __m128 b, float f) { return _mm_add_ps(a, _mm_mul_ps(_mm_sub_ps(b, a), _mm_set1_ps(f))); }
static float o_shift;  /* places are cut a little lower: part of 1/256 texel (option -shift) */
static int o_chip8;   /* 1 = 8 bit pictures (format 85, no sRGB) are mixed as the real chip does: along x, rounded to 8 bits, then along y, rounded to 8 bits (attack_rep/filter/edge12.py); 2 = also the colour cube */
INL __m128 r8(__m128 v) { return _mm_div_ps(_mm_floor_ps(_mm_add_ps(_mm_mul_ps(v, _mm_set1_ps(255.f)), _mm_set1_ps(.5f))), _mm_set1_ps(255.f)); }
/* one level, u v w in texels of that level */
static __m128 level(Blk *bc, const Tex *t, const Lev *l, u32 fo, float u, float v, float w, int lin) {
    if (!(fabsf(u) < 1e7f) || !(fabsf(v) < 1e7f) || !(fabsf(w) < 1e7f)) return _mm_setzero_ps();
#define TX(x, y, z) ((x) < 0 || (y) < 0 || (z) < 0 ? t->border : texel(bc, t, l, fo, x, y, z))
    if (!lin) { int x = wrap((int)floorf(u), l->w, t->ws), y = wrap((int)floorf(v), l->h, t->wt), z = t->dim == 3 ? wrap((int)floorf(w), l->d, t->wr) : 0; return TX(x, y, z); }
    float a = floorf(u * 256.f - o_shift) - 128.f, b = floorf(v * 256.f - o_shift) - 128.f; int xi = (int)floorf(a / 256.f), yi = (int)floorf(b / 256.f); float fx = a / 256.f - xi, fy = b / 256.f - yi; int x0 = wrap(xi, l->w, t->ws), x1 = wrap(xi + 1, l->w, t->ws), y0 = wrap(yi, l->h, t->wt), y1 = wrap(yi + 1, l->h, t->wt);
    if (t->dim == 3) { float cc = floorf(w * 256.f) - 128.f; int zi = (int)floorf(cc / 256.f); float fz = cc / 256.f - zi; int z0 = wrap(zi, l->d, t->wr), z1 = wrap(zi + 1, l->d, t->wr);
        if (o_chip8 == 2 && t->fmt == 0x85) { __m128 p = r8(lerp4(r8(lerp4(TX(x0, y0, z0), TX(x1, y0, z0), fx)), r8(lerp4(TX(x0, y1, z0), TX(x1, y1, z0), fx)), fy)), q = r8(lerp4(r8(lerp4(TX(x0, y0, z1), TX(x1, y0, z1), fx)), r8(lerp4(TX(x0, y1, z1), TX(x1, y1, z1), fx)), fy)); return r8(lerp4(p, q, fz)); }
        __m128 p = lerp4(lerp4(TX(x0, y0, z0), TX(x1, y0, z0), fx), lerp4(TX(x0, y1, z0), TX(x1, y1, z0), fx), fy), q = lerp4(lerp4(TX(x0, y0, z1), TX(x1, y0, z1), fx), lerp4(TX(x0, y1, z1), TX(x1, y1, z1), fx), fy); return lerp4(p, q, fz); }
    if (o_chip8 && t->fmt == 0x85 && !(t->gamma & 7)) return r8(lerp4(r8(lerp4(TX(x0, y0, 0), TX(x1, y0, 0), fx)), r8(lerp4(TX(x0, y1, 0), TX(x1, y1, 0), fx)), fy));
    return lerp4(lerp4(TX(x0, y0, 0), TX(x1, y0, 0), fx), lerp4(TX(x0, y1, 0), TX(x1, y1, 0), fx), fy);
}
INL __m128 remap(const Tex *t, __m128 v) { return _mm_or_ps(_mm_and_ps(_mm_permutevar_ps(v, t->perm), t->rand_), t->ror_); }
/* one sample with given level of detail */
static __m128 sample_lod(Blk *bc, const Tex *t, u32 fo, float s, float tt, float r, float lod) {
    float mx = t->mips - 1; if (lod < t->minl) lod = t->minl; if (lod > t->maxl) lod = t->maxl; int mag = lod <= 0, f = mag ? t->magf : t->minf; const Lev *l = &t->l[0];
#define LV(l, lin) level(bc, t, l, fo, t->un ? s : s * (l)->w, t->un ? tt : tt * (l)->h, r * (l)->d, lin)
    if (f == 7 || f == 4 && mag) {                                                    /* 3x3 filter 1 2 1 / 2 4 2 / 1 2 1 (GAUSSIAN) around the nearest texel */
        float u = t->un ? s : s * l->w, v = t->un ? tt : tt * l->h; int x = (int)floorf(u), y = (int)floorf(v), i, j; __m128 q = _mm_setzero_ps(); static const float W[3] = { .25f, .5f, .25f };
        for (j = -1; j < 2; j++) for (i = -1; i < 2; i++) { int xx = wrap(x + i, l->w, t->ws), yy = wrap(y + j, l->h, t->wt); q = _mm_add_ps(q, _mm_mul_ps(_mm_set1_ps(W[i + 1] * W[j + 1]), TX(xx, yy, 0))); } return q; }
    if (mag || f < 3 || mx == 0) return LV(l, mag ? f == 2 : f == 2 || f == 4 || f == 6);
    if (lod > mx) lod = mx;
    if (f == 3 || f == 4) { int k = (int)floorf(lod + .5f); return LV(&t->l[k], f == 4); }
    float ql = floorf(lod * 256.f + .5f) / 256.f; int k = (int)ql; float fr = ql - k; if (o_ts != 1) { fr = (fr - .5f) * o_ts + .5f; fr = fr < 0 ? 0 : fr > 1 ? 1 : floorf(fr * 256.f + .5f) / 256.f; } __m128 p = LV(&t->l[k], f == 6); if (fr <= 0 || k >= mx) return p; return lerp4(p, LV(&t->l[k + 1], f == 6), fr);
}
static int cube_face(float x, float y, float z, float *s, float *t) {
    float ax = fabsf(x), ay = fabsf(y), az = fabsf(z), m, sc, tc; int f; if (ax >= ay && ax >= az) { f = x < 0; m = ax; sc = x < 0 ? z : -z; tc = -y; } else if (ay >= az) { f = 2 + (y < 0); m = ay; sc = x; tc = y < 0 ? -z : z; } else { f = 4 + (z < 0); m = az; sc = z < 0 ? -x : x; tc = -y; }
    m = m > 1e-30f ? .5f / m : 0; *s = sc * m + .5f; *t = tc * m + .5f; return f;
}
static void cube_on(int f, float x, float y, float z, float *s, float *t) { float m, sc, tc; switch (f) { case 0: m = x; sc = -z; tc = -y; break; case 1: m = -x; sc = z; tc = -y; break; case 2: m = y; sc = x; tc = z; break; case 3: m = -y; sc = x; tc = -z; break; case 4: m = z; sc = x; tc = -y; break; default: m = -z; sc = -x; tc = -y; } m = m > 1e-6f ? .5f / m : 5e5f; *s = sc * m + .5f; *t = tc * m + .5f; }
/* four pixels: order (0,0) (1,0) (0,1) (1,1). mode 0 = level from the differences, 1 = explicit level L, 2 = differences plus L */
static void sample4(Blk *bc, const Tex *t, const float *S, const float *T, const float *Q, int mode, const float *L, __m128 *o) {
#ifdef FPTEST
    { int q, c; for (q = 0; q < 4; q++) { float r[4]; for (c = 0; c < 4; c++) r[c] = .5f + .5f * sinf((1.3f + c * .37f) * S[q] + (2.1f - c * .23f) * T[q] + .31f * (Q[q] + (mode ? .1f * L[q] : 0)) + t->dim * 1.7f + c); o[q] = _mm_loadu_ps(r); } return; }
#endif
    int k; if (!t->on) { for (k = 0; k < 4; k++) o[k] = _mm_setr_ps(0, 0, 0, 1); return; }
    if (t->konst) { __m128 v = remap(t, _mm_setzero_ps()); for (k = 0; k < 4; k++) o[k] = v; return; }
    if (t->cmp) { for (k = 0; k < 4; k++) o[k] = remap(t, shadow(t, S[k], T[k], Q[k], t->magf == 2)); return; }
    float lod = 0, dx = 0, dy = 0; int n = 1;
    if (mode != 1 && (t->mips > 1 || t->minf != t->magf)) {
        float s[3], q[3], r[3] = { 0, 0, 0 }, w = t->un ? 1 : t->w, h = t->un ? 1 : t->h; if (t->cube) { int f = cube_face(S[0], T[0], Q[0], &s[0], &q[0]); cube_on(f, S[1], T[1], Q[1], &s[1], &q[1]); cube_on(f, S[2], T[2], Q[2], &s[2], &q[2]); } else for (k = 0; k < 3; k++) { s[k] = S[k]; q[k] = T[k]; r[k] = t->dim == 3 ? Q[k] : 0; }
        float ax = (s[1] - s[0]) * w, ay = (q[1] - q[0]) * h, az = (r[1] - r[0]) * t->d, bx = (s[2] - s[0]) * w, by = (q[2] - q[0]) * h, bz = (r[2] - r[0]) * t->d, pa = ax * ax + ay * ay + az * az, pb = bx * bx + by * by + bz * bz, mxp = pa > pb ? pa : pb, mnp = pa > pb ? pb : pa;
        if (o_lm == 1) { float x = fabsf(ax) > fabsf(bx) ? fabsf(ax) : fabsf(bx), y = fabsf(ay) > fabsf(by) ? fabsf(ay) : fabsf(by), z = fabsf(az) > fabsf(bz) ? fabsf(az) : fabsf(bz); mxp = x > y ? x : y; if (z > mxp) mxp = z; mxp *= mxp; if (mnp > mxp) mnp = mxp; }
        else if (o_lm == 2) { float x = fabsf(ax) + fabsf(bx), y = fabsf(ay) + fabsf(by); mxp = x > y ? x : y; mxp *= mxp; }
        if (!(mxp >= 0)) mxp = mnp = 0;
        if (t->aniso > 1 && mxp > 1e-12f && !t->cube && t->dim == 2) {
            /* the footprint is an ellipse: long and short axis (o_am 1) or the two edges as they are (o_am 0) */
            if (o_am == 1) { float det = fabsf(ax * by - ay * bx), sum = pa + pb, q_ = sqrtf(sum * sum * .25f - det * det > 0 ? sum * sum * .25f - det * det : 0); mxp = sum * .5f + q_; mnp = sum * .5f - q_; if (mnp < 0) mnp = 0; }
            else if (o_am == 2) { float det = fabsf(ax * by - ay * bx); mnp = det * det / mxp; }
            float ra = sqrtf(mxp / (mnp > 1e-12f ? mnp : 1e-12f)); if (ra > t->aniso) ra = t->aniso; ra = 1 + (ra - 1) * o_ar; n = (int)ceilf(ra - 1e-3f); if (n < 1) n = 1; if (mxp <= 1) n = 1; lod = .5f * log2f(mxp / (ra * ra) > 1e-20f ? mxp / (ra * ra) : 1e-20f); if (n > 1) { if (pa > pb) { dx = s[1] - s[0]; dy = q[1] - q[0]; } else { dx = s[2] - s[0]; dy = q[2] - q[0]; } } }
        else lod = .5f * log2f(mxp > 1e-20f ? mxp : 1e-20f);
    }
    for (k = 0; k < 4; k++) { float l = (mode == 1 ? L[k] : (mode == 2 ? lod + L[k] : lod) + o_lb) + t->bias, s = S[k], q = T[k], r = Q[k]; u32 fo = 0; if (t->cube) { int f = cube_face(S[k], T[k], Q[k], &s, &q); fo = f * t->fsize; r = 0; }
        if (!(l == l)) l = 0;
        if (n == 1) o[k] = remap(t, sample_lod(bc, t, fo, s, q, r, l)); else { __m128 a = _mm_setzero_ps(); int j; for (j = 0; j < n; j++) { float g = (j + .5f) / n - .5f; a = _mm_add_ps(a, sample_lod(bc, t, fo, s + dx * g, q + dy * g, r, l)); } o[k] = remap(t, _mm_mul_ps(a, _mm_set1_ps(1.f / n))); } }
}
#endif
