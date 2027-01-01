/* lists: which surfaces of the seen figures and models go into the drawing lists (two sun shadow lists, four camera lists; main thread, behind the last wait of the picture).
   Old: 3e8880 / 3e8d48 look at one byte per figure and model (540 per list, six lists) and call 41670c / 415ec4 for every seen one; each of them waits for 5 to 12 lines one after the other.
   New: 8 bytes at once, and the lines of up to 8 figures / 16 models are asked for together, level by level. Same entries in the same order. Only reads, apart from the list itself */
typedef unsigned char u8; typedef unsigned int u32; typedef unsigned long long u64; typedef signed char s8; typedef short s16; typedef int s32; typedef long long s64;
/* 64 bit addresses in registers: the compiler would cut every address to 32 bits again and again */
#define LX_(op, b, i) ({ u64 x_; __asm__ volatile(op " %0,%1,%2" : "=r"(x_) : "b"((u64)(b)), "r"((u64)(i))); x_; })
#define LD_(op, b, d) ({ u64 x_; __asm__ volatile(op " %0,%1(%2)" : "=r"(x_) : "i"(d), "b"((u64)(b))); x_; })
#define W(b, d) LD_("lwz", b, d)
#define H(b, d) LD_("lhz", b, d)
#define B(b, d) LD_("lbz", b, d)
#define D(b, d) LD_("ld", b, d)
#define WX(b, i) LX_("lwzx", b, i)
#define HX(b, i) LX_("lhzx", b, i)
#define BX(b, i) LX_("lbzx", b, i)
#define SDO(v, b) __asm__ volatile("std %0,0(%1)" : : "r"((u64)(v)), "b"((u64)(b)))
#define SW(v, b, d) __asm__ volatile("stw %0,%1(%2)" : : "r"((u64)(v)), "i"(d), "b"((u64)(b)))
#define T(b, d) __asm__ volatile("dcbt %0,%1" : : "b"((u64)(b)), "r"((u64)(d)))
#define G(a) ({ u64 y_; __asm__ volatile("lis %0,%1@ha\n lwz %0,%1@l(%0)" : "=b"(y_) : "i"(a)); y_; })
#define SB(x) ((s64)(s8)(x))
#define FIG 0x1bcfa18                       /* figures, 140 bytes each */
#define MOD 0x1bf4620                       /* models, 92 bytes each */
#define NF 8
#define NM 16
#define SMALL 0x40000                       /* +124 of a model: not drawn in these lists */
#define P1(k, b) SW(e + (k) * size, q, 0); q += x >> (b) & 4;
static inline __attribute__((always_inline)) u64 seen(u64 q, u64 v, s64 n, u64 e, u64 size)
{
    for (; n >= 8; n -= 8, v += 8, e += 8 * size) {
        u64 x = D(v, 0) & 0x0101010101010101ull;
        if (!x) continue;
        P1(0, 54) P1(1, 46) P1(2, 38) P1(3, 30) P1(4, 22) P1(5, 14) P1(6, 6) SW(e + 7 * size, q, 0); q += (x & 1) << 2;
    }
    for (; n > 0; n--, v++, e += size) { SW(e, q, 0); q += (B(v, 0) & 1) << 2; }
    return q;
}
#define LEN(v) (((-16 - (v)) << 5) + ((-16 - (v)) << 2) + 36)
u64 ls_go(u64 vf, u64 nf, u64 vm, u64 nm, u64 type, u64 out, u64 end)
{
    u32 list[1024 + 16]; u32 E[NM], S[NM], A[NM], X[NM], M[NM], N[NM]; u64 l0 = (u64)(u32)list, p, z, q, t, frame = G(0xe0be58); s64 i, j, m, n;
    T(vf, 0); T(vm, 0); T(vm, 128); T(vm, 256); T(vm, 384);
    /* ---- figures (was 3e896c.. and 3e8e48.. with 41670c) */
    z = seen(l0, vf, nf, FIG, 140);
    for (q = l0; q < z && q < l0 + 4 * NF; q += 4) { u64 e = W(q, 0); T(e, 72); T(e, 139); }
    for (p = l0; p < z; p = t) {
        t = p + 4 * NF; if (t > z) t = z;
        for (q = t; q < z && q < t + 4 * NF; q += 4) { u64 e = W(q, 0); T(e, 72); T(e, 139); }
        for (q = p, m = 0; q < t; q += 4) {
            u64 e = W(q, 0), k = B(e, 134), s, a;
            if (k != 255 && k != type) continue;
            s = W(e, 108); if (!s) continue;
            a = W(e, 116); T(s, 0); T(a, 4); E[m] = e; S[m] = s; A[m] = a; m++;
        }
        for (j = 0; j < m; j++) { s64 k = SB(B((u64)A[j], 4)); u64 a = 0x231e868 + 2 * (H((u64)E[j], 130) + (k << 11) - (k << 9) + k); A[j] = a; T(a, 0); }
        for (j = 0; j < m; j++) { s64 k = (s16)H((u64)A[j], 0); u64 d; if (k) d = 0x22ce060 + (k << 7) + (k << 5); else d = W((u64)E[j], 112); X[j] = d; T(d, 8); T(d, 154); }
        for (j = 0; j < m; j++) { u64 d = X[j], k = H((u64)E[j], 128), a = W(d, 8), c = 0; N[j] = B(d, 154); M[j] = a; T(a, 0); if (k) { c = frame + 12 * k + 0xca61c; T(c, 0); } A[j] = c; }
        for (j = 0; j < m; j++) { u64 e = (u64)E[j] + 76, a = M[j]; n = N[j]; if (n > 6) n = 6; for (i = 0; i < n; i++) { u64 x; if (BX(e, i) == 255) continue; x = WX(a, 4 * i); T(x, 56); T(x, 124); } }
        for (j = 0; j < m; j++) {
            u64 e = E[j], a = M[j], s = S[j], hi = A[j], prio = (B(e, 136) << 2 & 0x1fc) << 16; n = N[j];
            if (hi) hi = W(hi, 0) >> 30 & 1;
            for (i = 0; i < n; i++) {
                s64 lod = SB(BX(e + i, 76)); u64 x, mat, c;
                if (lod == -1) continue;
                x = WX(a, 4 * i); c = B(WX(x + 56, 4 * lod), 32);
                if (W(x, 124) & SMALL) {
                    for (; c; c--) { s64 v = (s32)W(s, 0); if (v > -16) s += v == -2 ? 4 : 36; else s += LEN(v); }
                    continue;
                }
                mat = WX(W(x, 72) + 4, 12 * lod);
                for (; c; c--, mat += 4) {
                    s64 v = (s32)W(s, 0), size; u64 kind, g, key;
                    if (v > -16) { if (v == -2) { s += 4; continue; } kind = 7ull << 52; size = 36; } else { kind = 5ull << 52; size = LEN(v); }
                    g = W(mat, 0);
                    if (W(W(g, 4), 8) & 0x40 && W(W(g, 24), 16)) {
                        if (out >= end) break;                   /* list full: the next model goes on from here, as before */
                        key = D(g, 8); key = (key & 0x030ffffffe00ffffull) | ((key >> 58) - hi) << 58 | kind | prio; __asm__("rldimi %0,%1,0,48" : "+r"(key) : "r"((s - frame) >> 2));
                        SDO(key, out); out += 8;
                    }
                    s += size;
                }
            }
        }
    }
    /* ---- models (was 3e8a08.. and 3e8ee4.. with 415ec4) */
    z = seen(l0, vm, nm, MOD, 92);
    for (q = l0; q < z && q < l0 + 4 * NM; q += 4) { u64 e = W(q, 0); T(e, 0); T(e, 85); }
    for (p = l0; p < z; p = t) {
        t = p + 4 * NM; if (t > z) t = z;
        for (q = t; q < z && q < t + 4 * NM; q += 4) { u64 e = W(q, 0); T(e, 0); T(e, 85); }
        for (q = p, m = 0; q < t; q += 4) {
            u64 e = W(q, 0), k = B(e, 85), x, s;
            if (k != 255 && k != type) continue;
            x = W(e, 4); s = frame + (H(e, 2) << 2); T(x, 56); T(x, 124); T(s, 0); E[m] = e; X[m] = x; S[m] = s; m++;
        }
        for (j = 0, i = 0; j < m; j++) {
            u64 x = X[j], a, b; s64 lod;
            if (W(x, 124) & SMALL) continue;
            lod = SB(B((u64)E[j], 1)); a = WX(x + 56, 4 * lod); b = W(x, 72) + 12 * lod + 4; T(a, 32); T(b, 0); A[i] = a; M[i] = b; S[i] = S[j]; i++;
        }
        for (j = 0, m = i, i = 0; j < m; j++) { u64 c = B((u64)A[j], 32), a = W((u64)M[j], 0); if (!c) continue; T(a, 0); N[i] = c; M[i] = a; S[i] = S[j]; i++; }
        for (j = 0, m = i; j < m; j++) { u64 g = 0; if ((s32)W((u64)S[j], 0) != -2) { g = W((u64)M[j], 0); T(g, 4); T(g, 24); } A[j] = g; }
        for (j = 0; j < m; j++) { u64 g = A[j]; if (g) { T(W(g, 4), 8); T(W(g, 24), 16); } }
        for (j = 0; j < m; j++) {
            u64 s = S[j], mat = M[j], c = N[j];
            for (; c; c--, mat += 4) {
                s64 v = (s32)W(s, 0); u64 g, s0 = s, key;
                if (v == -2) { s += 4; continue; }
                s += LEN(v); g = W(mat, 0);
                if (!(W(W(g, 4), 8) & 0x40) || !W(W(g, 24), 16)) continue;
                if (out >= end) break;
                key = (D(g, 8) & 0xff0ffffffe00ffffull) | 5ull << 52; __asm__("rldimi %0,%1,0,48" : "+r"(key) : "r"((s0 - frame) >> 2)); SDO(key, out); out += 8;
            }
        }
    }
    return out;
}
