/* The loops of the main thread over all figures, models and movable brushes (inside 41d668), same results. The original walks through all records again and again, once per shadow light,
 * and calls a small function for every single test: about 525 records, 4 lights, 3 cascades and 7 views per picture. Here one walk per step: the balls are tested 32 at a time against the
 * planes (balls.S, shared with the part ent), all shadow lights are looked up together, and nothing that is constant for the picture is read again.
 * lp_sun   3eb054: what the three sets of planes of the sun shadow cannot see (2 = outside)
 * lp_spot  40e300 and 423250: which figures and models a shadow light touches
 * lp_seen  3e93ec: one byte "seen in view v" per record instead of per entity, records that are seen are added
 * lp_scan  loop of 3e9e68: next movable brush that is seen or lit. */
#include <altivec.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64; typedef vector float vf;
/* 64 bit addresses: the compiler would cut every address to 32 bits again and again */
#define LD_(op, b, i) ({ u64 x_; __asm__ volatile(op " %0,%1,%2" : "=r"(x_) : "b"((u64)(b)), "r"((u64)(i))); x_; })
#define LDD(op, b, d) ({ u64 x_; __asm__ volatile(op " %0,%1(%2)" : "=r"(x_) : "i"(d), "b"((u64)(b))); x_; })
#define WX(b, i) LD_("lwzx", b, i)
#define BX(b, i) LD_("lbzx", b, i)
#define WD(b, d) LDD("lwz", b, d)
#define BD(b, d) LDD("lbz", b, d)
#define HD(b, d) LDD("lhz", b, d)
#define SW(v, b, d) __asm__ volatile("stw %0,%1(%2)" : : "r"((u64)(v)), "i"(d), "b"((u64)(b)) : "memory")
#define SB(v, b, d) __asm__ volatile("stb %0,%1(%2)" : : "r"((u64)(v)), "i"(d), "b"((u64)(b)) : "memory")
#define SX(v, b, i) __asm__ volatile("stbx %0,%1,%2" : : "r"((u64)(v)), "b"((u64)(b)), "r"((u64)(i)) : "memory")
#define TOUCH(b, i) __asm__ volatile("dcbt %0,%1" : : "b"((u64)(b)), "r"((u64)(i)))
#define G(a) ({ u64 y_; __asm__ volatile("lis %0,%1@ha\n lwz %0,%1@l(%0)" : "=b"(y_) : "i"(a)); y_; })                              /* word at a fixed address */
#define FIG 0x1bcfa18u                                   /* records of the figures: 140 bytes, +1c centre, +2c radius, +30 state, +34 / +40 box, +74 entity, +80 flags and number */
#define MOD 0x1bf4620u                                   /* records of the models: 92 bytes, +20 centre, +38 radius, +50 flags and number */
#define NFIG 0x1bcfa14
#define NMOD 0x1bf461c
#define VIS 0x1c23284                                    /* seven pointers: one byte per entity for every view (3 cascades of the sun, 4 shadow lights) */
#define NONE G(0x1975014)                                /* number that means "belongs to no entity" */
#define N 256
typedef struct { vf g[N / 32][32]; u64 o[3][N / 8]; u32 w[N]; } work;
void o_shape(u32 rec, u32 vis); void o_off(u32 cent); u32 o_box(u32 lo, u32 hi, u32 planes, int n);                                  /* 3f14dc, 9c52c, 985580 (1 = outside) */
void o_spots(u32 on, u32 view); void o_spot(u32 client, u32 light, u32 lv);                                                           /* 40e300, 423250 */
u32 o_fig(u32 rec); u32 o_mod(u32 rec, u32 a, u32 b, u32 c, u32 d, u32 k, u32 l, u32 e, float f);                                     /* 40adb0, 40ad5c */
void balls(const vf *g, u32 blocks, const float *planes, u32 n, u64 *out);
#define FLAGS(w) WX(G(0xe0be58) + 0xca61c, 12 * ((w) >> 16))
#define CLIENT() ((u64)(long long)(signed char)BD(0x1c20000, 0x3280))

void lp_sun(void)
{
    work s[1] __attribute__((aligned(16))); u64 v, i, r, w, e, f, t, q, x, y, z, c, pl[3], vis[3], o[3]; int at, n, m, k, np[3]; u32 all;
    for (v = 0; v < 3; v++) { pl[v] = (u32)(0x19719bc + 864 * (int)CLIENT() + 0x120 * (int)v); np[v] = (int)WD(pl[v], 0x11c); pl[v] += 4; vis[v] = WX(VIS, 4 * v); o[v] = (u64)(u32)s->o[v]; }
    for (k = 0; k < 2; k++) for (at = 0, n = k ? (int)G(NMOD) : (int)G(NFIG); at < n; at += N) {
        m = n - at < N ? n - at : N; w = (u64)(u32)s->w; r = k ? MOD + 92 * (u64)at + 0x50 : FIG + 140 * (u64)at + 0x80;
        for (i = 0; i < (u64)m; i++, r += k ? 92 : 140, w += 4) {
            q = (u64)(u32)s->g + (i >> 5 << 9) + 4 * (i & 31); TOUCH(r, 420); SW(WD(r, 0), w, 0);
            if (k) { x = WD(r, -0x30); y = WD(r, -0x2c); z = WD(r, -0x28); c = WD(r, -0x18); } else { TOUCH(r, 320); x = WD(r, -0x64); y = WD(r, -0x60); z = WD(r, -0x5c); c = WD(r, -0x54); }
            SW(y, q, 0); SW(x, q, 128); SW(z, q, 256); SW(c, q, 384);
        }
        for (v = 0; v < 3; v++) if (np[v] > 0) balls(s->g[0], (u32)(m + 31) >> 5, (const float *)(u32)pl[v], np[v], s->o[v]); else for (i = 0; i < N / 8; i++) s->o[v][i] = ~0ull;
        if (k) for (i = 0; i < (u64)m; i++) {
            w = WX((u32)s->w, 4 * i); e = w & 0xffff; f = w >> 16 ? FLAGS(w) : 0;
            if (f & 0x04000000) SX(1, vis[0], e); else if (!BX(o[0], i)) SX(2, vis[0], e);
            if (!BX(o[1], i)) SX(2, vis[1], e);
            if (!BX(o[2], i)) SX(2, vis[2], e);
        } else for (i = 0, r = FIG + 140 * (u64)at; i < (u64)m; i++, r += 140) {
            w = WX((u32)s->w, 4 * i); e = w & 0xffff; f = w >> 16 ? FLAGS(w) : 0;
            for (v = 0, all = 1; v < 3; v++) {
                if (!v && f & 0x05000000) { if (!(f & 0x04000000) && !BX(o[0], i)) SX(2, vis[0], e); else o_shape(r, vis[0]); all = 0; continue; }
                t = WD(r, 0x30); if (t < 2 ? !BX(o[v], i) : t == 4 ? 1 : o_box(r + 0x34, r + 0x40, pl[v], np[v])) SX(2, vis[v], e); else all = 0;
            }
            if (all) o_off(WD(r, 0x74));
        }
    }
    for (at = 0, r = 0x1c0d224, n = (int)G(0x1c0d220); at < n; at++, r += 44) for (v = 0; v < 3; v++) { t = WD(r, 4); if (o_box(t, t + 16, pl[v], np[v])) SX(2, vis[v], HD(r, 2)); }
    for (i = 0, t = G(0x1c18e24); i < t; i++) SX(1, 0x1c22e28, i);
}

void lp_spot(u32 on, u32 view)
{
    u32 T[32]; u64 tb = (u32)T, E = G(0xe0be58), k = WX(E, 0xf1130), K = 0, L[4], va[4], V, base, cnt, tab, none = NONE, ns, client = (u64)(long long)(signed char)BD(view, 0x180), row = client * G(0x1975010), q, w, e, f, r, x, l0, l1, l2, l3, a0, a1, a2, a3; int kind, i;
    o_spots(on, view);
    if (k >= WX(E, 0xf1130)) return;                                                     /* no shadow light: the original asks for nothing below then (the pointers are 0 until a map is there) */
    ns = WD(G(0xe138d8), 8); V = G(0x198714c); base = WD(V, 0x104) + 1; cnt = WD(V, 0x108) - base; tab = WD(V, 0x2fc);
    for (; k < WX(E, 0xf1130); k++) {
        u64 a = E + 0xf1140 + 0x1d0 * k, light = BD(a, 0x190);
        if (light == WX(E, 0xf0ca4) || (light < ns && (K == 4 || light < base))) o_spot(client, light, WD(a, 0x194));      /* below base: a light of the last map that fades out, its bit lies in front of the table */
        else if (light < ns) { va[K] = WX(VIS + 12, 4 * k); L[K++] = light - base; }
    }
    if (!K) return;
    for (q = 0, x = 1; q < 32; q++, x += x) T[q] = x;                                    /* single bits: shifts by a register are microcode, they stop both hardware threads */
    for (q = K; q < 4; q++) { L[q] = L[0]; va[q] = va[0]; }                              /* always four: a light may come twice */
    l0 = L[0]; l1 = L[1]; l2 = L[2]; l3 = L[3]; a0 = va[0]; a1 = va[1]; a2 = va[2]; a3 = va[3];
    for (kind = 0; kind < 2; kind++) for (i = 0, r = kind ? MOD + 0x50 : FIG + 0x80; i < (kind ? (int)G(NMOD) : (int)G(NFIG)); i++, r += kind ? 92 : 140) {
        u32 p0, p1, p2, p3; u64 w0, w1, w2, w3;
        TOUCH(r, 420); w = WD(r, 0); e = w & 0xffff;
        if (w >> 16) {
            f = FLAGS(w);
            if (f & 1) continue;
            if (!kind && f & 8) { if (e != none) { SX(1, a0, e); SX(1, a1, e); SX(1, a2, e); SX(1, a3, e); } continue; }
        }
        if (e == none) continue;
        x = (row + e) * cnt; p0 = x + l0; p1 = x + l1; p2 = x + l2; p3 = x + l3;
        w0 = WX(tab, p0 >> 5 << 2); w1 = WX(tab, p1 >> 5 << 2); w2 = WX(tab, p2 >> 5 << 2); w3 = WX(tab, p3 >> 5 << 2);
        if (w0 & WX(tb, (p0 & 31) << 2)) SX(1, a0, e);
        if (w1 & WX(tb, (p1 & 31) << 2)) SX(1, a1, e);
        if (w2 & WX(tb, (p2 & 31) << 2)) SX(1, a2, e);
        if (w3 & WX(tb, (p3 & 31) << 2)) SX(1, a3, e);
    }
}

void lp_seen(u32 view)
{
    u64 client = CLIENT(), none = NONE, n, r, w, e, f, any, step, a0 = G(VIS), a1 = G(VIS + 4), a2 = G(VIS + 8), a3 = G(VIS + 12), a4 = G(VIS + 16), a5 = G(VIS + 20), a6 = G(VIS + 24), hid = WX(0x1971d20, 4 * client), mask = (u32)(0x19719bc + 864 * (int)client), s; int kind;
    for (kind = 0; kind < 2; kind++) for (r = kind ? MOD + 0x50 : FIG + 0x80, step = kind ? 92 : 140, n = r + step * (kind ? G(NMOD) : G(NFIG)), s = kind ? 0x1c0b620 : 0x1bf2a18; r != n; r += step, s++) {
        u64 x0, x1, x2, x3, x4, x5, x6;
        TOUCH(r, 420); w = WD(r, 0); e = w & 0xffff; f = w >> 16 ? FLAGS(w) : 0;
        if (e == none) {
            x0 = kind ? BD(s, 0) : 1; x1 = kind ? BD(s, 0x400) : 1; x2 = kind ? BD(s, 0x800) : 1; x3 = x4 = x5 = x6 = 0;
        } else {
            x0 = BX(a0, e); x1 = BX(a1, e); x2 = BX(a2, e); x3 = BX(a3, e); x4 = BX(a4, e); x5 = BX(a5, e); x6 = BX(a6, e);
            if (!BX(hid, e)) { x0 += !x0; x1 += !x1; x2 += !x2; }                                        /* not named by any cell: seen unless it is outside */
        }
        if (f) { if (WD(mask, 0) & f) x0 = 0; if (WD(mask, 288) & f) x1 = 0; if (WD(mask, 576) & f) x2 = 0; }
        any = x0 | x1 | x2 | x3 | x4 | x5 | x6;
        SB(x0, s, 0); SB(x1, s, 0x400); SB(x2, s, 0x800); SB(x3, s, 0xc00); SB(x4, s, 0x1000); SB(x5, s, 0x1400); SB(x6, s, 0x1800);
        if (!(any & 1)) continue;
        if (!kind) { if (WD(r, -0x50) >= 4 || o_fig(r - 0x80)) continue; }
        else if (o_mod(r - 0x50, WD(r, -0x4c), WD(r, -0x48), WD(r, -0x44), r - 0x40, w >> 16, w >> 16, (int)WD(view, 0x86c) >= 1, *(const float *)(u32)(r - 0x24))) continue;
        SB(0, s, 0); SB(0, s, 0x400); SB(0, s, 0x800); SB(0, s, 0xc00); SB(0, s, 0x1000); SB(0, s, 0x1400); SB(0, s, 0x1800);
    }
}

u32 lp_scan(u32 i, u32 n, u32 type, u32 a, u32 b, u32 c)
{
    u64 E = G(0xe0be58), V = G(0x198714c), base = WD(V, 0x104) + 1, cnt = WD(V, 0x108) - base, tab = WX(V + 0x300, 4 * type), nv = WX(E, 0xf1130), ns = nv ? WD(G(0xe138d8), 8) : 0, lim = 0, K, L[8], p, k, x, lit, j = i;
    for (K = 0; K < nv && K < 8; K++) { x = BX(E + 0xf12d0, 0x1d0 * K); if (x >= ns) { lim = HD(G(0xe138d0) + 2 * type, 0x102); break; } L[K] = x - base; }
    for (p = j * cnt; j < n; j++, p += cnt) {
        x = BX(a, j) | BX(b, j) | BX(c, j); lit = j < lim;
        for (k = 0; k < K; k++) { u32 q = p + L[k]; lit |= WX(tab, (u64)(long long)((int)q >> 5) << 2) >> (q & 31); }      /* signed like the original: a light of the last map may lie in front of the table */
        if (lit & 1) { SX(BX(a, j) | 4, a, j); break; }
        if (x & 1) break;
    }
    return j;
}
