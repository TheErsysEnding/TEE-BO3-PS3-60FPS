/* trimtab.c (second form): tables for trimspe.S: how much of an effect picture is empty at its borders, worked out from the pictures of the map that has just been loaded.
   trim_end() is called at the end of a batch of files (42ff70, inside the function 42ff40 that ends every batch); trim_set(0 / 1) takes all tables away / puts them back; trim_check() works them out again and counts differences.
   An effect element takes part when it is a sprite (type 0 to 4) and every material it can use
     - has only pixel programs of the family effect_simple.hlsl whose names stand in known(): of these it was checked that a pixel whose picture alpha times the alpha of the sprite's colour is below one half of 1/255 changes nothing,
     - is blended with 'source alpha / 1 - source alpha' or 'source alpha / one', writes no depth, no stencil and has no alpha test,
     - has a colour picture that stays in the chip's memory (not streamed), DXT1 or DXT5 with its alpha in the usual place, sides powers of two, cells of at least 8 texels, at most 16 columns, 16 rows, 64 cells (then all new edges are numbers a half float can hold exactly).
   The table lies in 44 bytes of the element definition that are 0 in every element and that nobody uses (rest of the 64 bytes of its only 'visual'):
     +e4 what the job looks at (0 = no table), +e8 8 words left / right / top / bottom in 1/128 of the cell, +108 the word for +e4 (1 = done, nothing to cut), +10c check number of the pictures.
   n cells >= 8: every n / 8 neighbours share a word.  n < 8: 8 / n words per cell, for 8 / n levels of brightness: level l is used when the alpha of the sprite's colour is below 2^(8 - l) (of 255);
   there a texel counts as empty when its alpha times that alpha is below one half of 1/255, so it changes nothing either: limits 0 1 2 4 8 18 42 127.
   Rule for one side of a cell (E = empty rows of texels at this side; rows of the 8 cells around that touch the cell count as well, because the filter reads one texel into them):
     level 0: E - 1/2;   level n: (E - 1/2 + 1.275) 2^n, because the chip reads level n only when a pixel covers more than 0.42 of its texels, and then the job keeps at least 1.275 * 2^n texels (3 pixels, and 0.3 for the two readings side by side of slanted pictures).
   No constants outside the code; about 12 KB of stack (loading thread: 128 KB).  Part of the BO3 PS3 60 FPS patcher. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;
#define GW(a) (*(volatile u32 *)(a))
#define GB(a) (*(volatile u8 *)(a))
#define PT 0x14f2780                                        /* asset pools: 24 bytes per type: address, size of an item, count, -, -, first free item */
#define CHIP 0xc0000000u                                    /* the chip's memory as the processor sees it */
#define MAXI 8192
#define FACTOR 0x3ee14800u                                  /* (the last 8 bits are used for something else) 0.44 = 3.3 pixels * 128 / (2 * 480): 480 = half the picture's width in pixels; the job multiplies it with the tangent of half the angle of its camera */
#define ST ((volatile u32 *)TRIMW)                          /* 0: 1 = switched off; then for looking: 1 runs, 2 sprite elements, 3 of them with a table, 4 pictures read, 5 blocks read, 6 ticks of the longest run, 7 differences found by trim_check */
struct bits { u8 b[MAXI / 8]; };
struct pic { u32 im, grid; u8 e[32]; };                     /* picture, log2 columns << 4 | log2 rows, 8 entries */
#define NPIC 192
#define MAXV 32                                             /* pictures an element can choose from */
struct work { u32 n; struct bits seen, good, fm, fx; struct pic p[NPIC]; };
static inline int in(u32 a) { return a >= 0x10000 && a < 0x40000000; }
static inline int bit(const struct bits *s, u32 i) { return s->b[i >> 3] >> (i & 7) & 1; }
static inline void set(struct bits *s, u32 i) { s->b[i >> 3] |= (u8)(1 << (i & 7)); }
static inline void clear(struct bits *s) { u32 i; for (i = 0; i < sizeof s->b / 4; i++) ((volatile u32 *)s->b)[i] = 0; }
static inline u32 now(void) { u32 t; __asm__ volatile("mftb %0" : "=r"(t)); return t; }
static inline u32 lg(u32 x) { return 31 - (u32)__builtin_clz(x); }
/* pool of a type: address, count; its free items -> f.  0 = not as expected */
static __attribute__((noinline)) int pool(u32 type, u32 size, u32 *p, struct bits *f)
{
    u32 q = GW(PT + 24 * type + 20), n = 0, i; p[0] = GW(PT + 24 * type); p[1] = GW(PT + 24 * type + 8); clear(f);
    if (GW(PT + 24 * type + 4) != size || p[1] > MAXI || !in(p[0])) return 0;
    while (q >= p[0] && n++ < p[1]) { i = (q - p[0]) / size; if (i >= p[1]) return 0; set(f, i); q = GW(q); }
    return 1;
}
/* a = name of a pixel program: effect_simple.hlsl# and 8 digits that depend on the contents of the program */
static __attribute__((noinline)) int known(u32 a)
{
    u32 i, x = 0;
    if (GW(a) != 0x65666665 || GW(a + 4) != 0x63745f73 || GW(a + 8) != 0x696d706c || GW(a + 12) != 0x652e686c || GW(a + 16) >> 8 != 0x736c23) return 0;
    for (i = 19; i < 27; i++) { u32 c = GB(a + i); x = x << 4 | ((c > 57 ? c - 87 : c - 48) & 15); }
    return x == 0x84eaf22a || x == 0xee56714d || x == 0xf8527630 || x == 0xdf736c10 || x == 0xba2b94b3 || x == 0xb40d2c2a;
}
/* colour picture of a material that may take part, or 0 */
static __attribute__((noinline)) u32 picture(u32 m)
{
    u32 tab = GW(m + 16), ts = GW(m + 24), t = GW(m + 28), end = t + 24 * (GW(m + 20) & 15), st = GW(m + 36), k, i, r = 0, any = 0;      /* +20: number of pictures, low 4 bits */
    if (!in(tab) || !in(ts) || !in(t) || !in(st)) return 0;
    for (k = 0; k < 37; k++) {
        u32 b = GB(tab + k), q, n, s0, s1; if (b == 255) continue;
        q = GW(ts + 12 + 4 * k); if (!in(q)) continue;
        s0 = GW(st + 8 * b); s1 = GW(st + 8 * b + 4);
        if (((s0 & 0x7ff) != 0x165 && (s0 & 0x7ff) != 0x125) || (s0 >> 16 & 0x7ff) != (s0 & 0x7ff) || (s0 & 0x1800) != 0x800 || s1 & ~0x3eu) return 0;
        n = GW(q + 4) & 0xffff; if (!n || n > 8) return 0;
        for (i = 0; i < n; i++) { u32 p = GW(q + 16 + 40 * i); if (!in(p) || !in(p = GW(p)) || !known(p)) return 0; }      /* passes of 40 bytes */
        any = 1;
    }
    if (!any) return 0;
    for (; t < end; t += 24) if (GW(t) == 0xa0ab1041) { if (r) return 0; r = GW(t + 12); }
    if (!in(r)) return 0;
    { u32 f = GW(r + 8), s = GW(r + 16), w = s >> 16, h = s & 0xffff;
      if (GW(r + 12) != 0x0001aae4 || GW(r + 28) >> 17 & 3) return 0;       /* alpha = alpha; not a streamed picture */
      if (!(f >> 16 & 0xff) || (f & 0xff) != 0x29 || ((f >> 8 & 0xff) != 0x86 && (f >> 8 & 0xff) != 0x88) || w < 8 || h < 8 || w > 2048 || h > 2048 || w & (w - 1) || h & (h - 1)) return 0; }
    return r;
}
/* the 16 texels of a block: bit = not empty.  (No shifts by a variable and no multiplication: slow on this processor.) */
struct last { u64 v; u32 r; };                              /* the block before: empty areas repeat */
static inline u32 texels(u32 a, u32 five, struct last *S)
{
    u64 v = *(volatile u64 *)a; u32 i, r = 0, x, one = 1; ST[5]++;
    if (v == S->v) return S->r;
    S->v = v;
    if (!five) {                                            /* DXT1: colour 0 <= colour 1 -> number 3 is empty */
        u32 c0 = (u32)(v >> 56) | (u32)(v >> 40 & 0xff00), c1 = (u32)(v >> 40 & 0xff) | (u32)(v >> 24 & 0xff00);
        if (c0 > c1) return S->r = 0xffff;
        x = (u32)v; x = x >> 24 | (x >> 8 & 0xff00) | (x & 0xff00) << 8 | x << 24;
        for (i = 0; i < 16; i++, x >>= 2, one += one) if ((x & 3) != 3) r |= one;
        return S->r = r;
    }
    {   u32 a0 = (u32)(v >> 56), a1 = (u32)(v >> 48) & 255; u8 z[8];               /* DXT5: z = which of the 8 alpha values of the block are not 0; a value between a0 and a1 is 0 only when both are */
        if (!(v << 16)) return S->r = a0 ? 0xffff : 0;
        z[0] = a0 != 0; z[1] = a1 != 0; z[2] = z[3] = z[4] = z[5] = z[0] | z[1]; z[6] = a0 > a1; z[7] = 1;
        if (z[0] & z[1] & z[6]) return S->r = 0xffff;
        x = (u32)(v >> 40 & 0xff) | (u32)(v >> 24 & 0xff00) | (u32)(v >> 8 & 0xff0000); for (i = 0; i < 8; i++, x >>= 3, one += one) r |= -(u32)z[x & 7] & one;
        x = (u32)(v >> 16 & 0xff) | (u32)(v & 0xff00) | (u32)(v << 16 & 0xff0000); for (i = 0; i < 8; i++, x >>= 3, one += one) r |= -(u32)z[x & 7] & one;
    }
    return S->r = r;
}
/* the same for the 8 / n levels of a DXT5 picture with n < 8 cells: m[l] = which texels count at level l */
struct lastl { u64 v; u32 m[8]; };
static __attribute__((noinline)) void levels(u32 a, u32 L, struct lastl *S)
{
    u64 v = *(volatile u64 *)a; u32 i, l, k, n, x, y, one, a0 = (u32)(v >> 56), a1 = (u32)(v >> 48) & 255, lim = 0x00010204, lim2 = 0x08122a7f; int t[8], d = (int)a1 - (int)a0, f; ST[5]++;
    if (v == S->v) return;
    S->v = v; for (l = 0; l < L; l++) S->m[l] = 0;
    if (!(v << 16) && !a0) return;
    f = a0 > a1 ? 7 : 5; t[0] = f * (int)a0; t[1] = f * (int)a1; t[6] = 0; t[7] = 5 * 255; for (k = 2; k < (u32)f + 1; k++) t[k] = t[0] + (int)(k - 1) * d;      /* the 8 alpha values, times 7 or 5 */
    x = (u32)(v >> 40 & 0xff) | (u32)(v >> 24 & 0xff00) | (u32)(v >> 8 & 0xff0000); y = (u32)(v >> 16 & 0xff) | (u32)(v & 0xff00) | (u32)(v << 16 & 0xff0000);
    for (l = 0; l < L; l++, lim = lim << 8 | lim2 >> 24, lim2 <<= 8) {
        int g = f * (int)(lim >> 24); u32 z[8], r = 0, p = x, q = y;
        for (k = 0, n = 0; k < 8; k++) { z[k] = -(u32)(t[k] > g); n -= z[k]; }
        if (!n) return;                                     /* higher levels: still less */
        if (n == 8) r = 0xffff; else for (i = 0, one = 1; i < 8; i++, p >>= 3, q >>= 3, one += one) r |= (z[p & 7] & one) | (z[q & 7] & one) << 8;
        S->m[l] = r;
    }
}
/* one picture level: empty texels at the left, right, top, bottom of every cell, for every level of brightness (o[cell * L + l]); left 0xffff = completely empty.
   Rows from outside to inside, so blocks in the middle need not be read. */
static __attribute__((noinline)) void boxes(u32 a, u32 five, u32 w, u32 h, u32 lc, u32 lr, u32 L, u16 (*o)[4])
{
    int cw = (int)(w >> lc), ch = (int)(h >> lr), bw = (int)(w + 3) >> 2; u32 k, q; struct last S1; struct lastl S; S1.r = 0; S1.v = S.v = ~*(volatile u64 *)a;
    for (k = 0; k < 1u << (lc + lr); k++) {
        int X = (int)(k & ((1u << lc) - 1)) * cw, Y = (int)(k >> lc) * ch, b0 = Y >> 2, b1 = (Y + ch - 1) >> 2, r, bx, i, B[8][4];
        for (q = 0; q < L; q++) { B[q][0] = cw; B[q][1] = -1; B[q][2] = ch; B[q][3] = -1; }
        for (r = 0; r <= b1 - b0; r++) {
            int by = r & 1 ? b1 - (r >> 1) : b0 + (r >> 1);
            for (bx = X >> 2; bx <= (X + cw - 1) >> 2; bx++) {
                int l = 4 * bx - X, t = 4 * by - Y, l0 = l < 0 ? 0 : l, l1 = l + 3 >= cw ? cw - 1 : l + 3, t0 = t < 0 ? 0 : t, t1 = t + 3 >= ch ? ch - 1 : t + 3, *b = B[L - 1]; u32 c;
                if (l0 >= b[0] && l1 <= b[1] && t0 >= b[2] && t1 <= b[3]) continue;                /* inside of the smallest box */
                if (L == 1) S.m[0] = texels(a + (u32)(by * bw + bx) * (five ? 16 : 8), five, &S1); else levels(a + (u32)(by * bw + bx) * 16, L, &S);
                for (q = 0, b = B[0]; q < L; q++, b += 4) {
                    u32 m = S.m[q]; if (!m) break;
                    if (l0 >= b[0] && l1 <= b[1] && t0 >= b[2] && t1 <= b[3]) continue;
                    if (cw < 4) { i = X & 3; m &= (cw == 2 ? 0x3333u : 0x1111u) << i; }             /* cells smaller than a block: only their own texels */
                    if (ch < 4) { i = Y & 3; m &= (ch == 2 ? 0x00ffu : 0x000fu) << (4 * i); }
                    if (!m) continue;
                    c = (m | m >> 4 | m >> 8 | m >> 12) & 15; c = c & -c; i = l + 31 - __builtin_clz(c); if (i < b[0]) b[0] = i;
                    c = (m | m >> 4 | m >> 8 | m >> 12) & 15; i = l + 31 - __builtin_clz(c); if (i > b[1]) b[1] = i;
                    c = m & -m; i = t + ((31 - __builtin_clz(c)) >> 2); if (i < b[2]) b[2] = i;
                    i = t + ((31 - __builtin_clz(m)) >> 2); if (i > b[3]) b[3] = i;
                }
            }
        }
        for (q = 0; q < L; q++, o++) { o[0][0] = B[q][1] < 0 ? 0xffff : (u16)B[q][0]; o[0][1] = (u16)(cw - 1 - B[q][1]); o[0][2] = (u16)B[q][2]; o[0][3] = (u16)(ch - 1 - B[q][3]); }
    }
}
/* the 8 entries of a picture: the smallest cut of all cells of an entry.  A cell with nothing in level 0 counts too, with its coarser levels and with what the cells around show at its border */
static __attribute__((noinline)) void table(u32 im, u32 lc, u32 lr, u8 *e)
{
    u16 b[64][4]; u8 T[64][4]; u32 f = GW(im + 8), w = GW(im + 16) >> 16, h = GW(im + 16) & 0xffff, a = CHIP + GW(im + 4), five = (f >> 8 & 0xff) == 0x88, mips = f >> 16 & 0xff, n, k, i, j, l, c = 1u << (lc + lr), sh = lc + lr > 3 ? lc + lr - 3 : 0;
    u32 lb = lc + lr < 3 ? 3 - lc - lr : 0, L = five ? 1u << lb : 1; u64 some = 0;
    for (i = 0; i < 32; i++) e[i] = 127;
    ST[4]++;
    for (n = 0; n < mips && w >> lc && h >> lr; n++) {
        boxes(a, five, w, h, lc, lr, L, b);
        for (k = 0; k < c; k++) for (l = 0; l < L; l++) {
            u32 x = k & ((1u << lc) - 1), y = k >> lc, g = k * L + l, em = b[g][0] == 0xffff, q[4], dx, dy; const u16 *o;
            if (!n && !em) some |= 1ull << g;
            for (i = 0; i < 4; i++) q[i] = em ? (i < 2 ? w >> lc : h >> lr) : b[g][i];
            for (dy = 0; dy < 3; dy++) for (dx = 0; dx < 3; dx++) {     /* the filter reads one texel into the 8 cells around: what stands there at the common border counts too */
                if (dx == 1 && dy == 1) continue;
                o = b[(((y + dy - 1) & ((1u << lr) - 1)) << lc | ((x + dx - 1) & ((1u << lc) - 1))) * L + l];
                if (o[0] == 0xffff || (dx == 0 && o[1]) || (dx == 2 && o[0]) || (dy == 0 && o[3]) || (dy == 2 && o[2])) continue;
                if (dx == 0) q[0] = 0; else if (dx == 2) q[1] = 0; else { if (o[0] < q[0]) q[0] = o[0]; if (o[1] < q[1]) q[1] = o[1]; }
                if (dy == 0) q[2] = 0; else if (dy == 2) q[3] = 0; else { if (o[2] < q[2]) q[2] = o[2]; if (o[3] < q[3]) q[3] = o[3]; }
            }
            for (i = 0; i < 4; i++) {
                u32 s = (i < 2 ? w >> lc : h >> lr), v = !n ? (q[i] ? (q[i] - 1) * 128 / s : 0) : ((q[i] ? 2 * q[i] - 1 : 0) * 500 + 1275) * 16 / (125 * s);
                if (v > 127) v = 127; if (!n || v < T[g][i]) T[g][i] = (u8)v;
            }
        }
        a += ((w + 3) >> 2) * ((h + 3) >> 2) * (five ? 16 : 8); w = w > 1 ? w >> 1 : 1; h = h > 1 ? h >> 1 : 1;
    }
    for (k = 0; k < c; k++) for (j = 0; j < 1u << lb; j++) {
        u32 g = L == 1 ? k : k * L + j, to = 4 * (((k << lb) | j) >> sh);
        for (i = 0; i < 4; i++) { u32 v = T[g][i]; if (!(some >> g & 1) && v > 63) v = 63; if (v < e[to + i]) e[to + i] = (u8)v; }      /* nothing in level 0: a small rest in the middle stays, so that left + right is below 128 */
    }
}
static const u8 *entries(struct work *W, u32 im, u32 grid)
{
    u32 i; struct pic *p;
    for (i = 0; i < W->n && i < NPIC; i++) if (W->p[i].im == im && W->p[i].grid == grid) return W->p[i].e;
    p = &W->p[W->n % NPIC]; W->n++; p->im = im; p->grid = grid; table(im, grid >> 4, grid & 15, p->e); return p->e;
}
/* log2 columns << 4 | log2 rows as the job sees them: an element without the flag 80 at +bc shows the whole picture, whatever stands at +c0 */
#define NOGRID 0xff
static inline u32 grid(u32 a)
{
    u32 g = GW(a + 0xc0), lc = g >> 24, lr = g >> 16 & 255; if (!(GW(a + 0xbc) >> 31)) return 0;
    return lc > 4 || lr > 4 || lc + lr > 6 ? NOGRID : lc << 4 | lr;
}
/* pictures of an element -> im, their check number -> c, long side : short side of the cells as a power of two -> r; number of pictures, 0 = the element does not take part */
static __attribute__((noinline)) u32 pictures(struct work *W, const u32 *mp, u32 a, u32 *im, u32 *c, u32 *r)
{
    u32 g = grid(a), v = GW(a + 0xc8) >> 16 & 255, o = GW(a + 0xe0), lc = g >> 4, lr = g & 15, k, i, w, h, s = 0x54524d33;
    *r = 0; if (g == NOGRID || v > MAXV || (v > 1 && !in(o))) return 0;
    for (k = 0; k < v; k++) {
        u32 m = v == 1 ? o : GW(o + 0x40 * k), j = (m - mp[0]) / 0x28, q, z;
        if (m < mp[0] || j >= mp[1] || mp[0] + 0x28 * j != m || bit(&W->fm, j)) return 0;
        if (!bit(&W->seen, j)) { set(&W->seen, j); if (picture(m)) set(&W->good, j); }
        if (!bit(&W->good, j)) return 0;
        for (q = GW(m + 28), z = q + 24 * (GW(m + 20) & 15), im[k] = 0; q < z; q += 24) if (GW(q) == 0xa0ab1041) im[k] = GW(q + 12);
        w = GW(im[k] + 16) >> 16 >> lc; h = (GW(im[k] + 16) & 0xffff) >> lr; if (w < 8 || h < 8) return 0;
        i = w > h ? lg(w) - lg(h) : lg(h) - lg(w); if (i > *r) *r = i;
        s = (s << 5 | s >> 27) ^ GW(im[k] + 4) ^ GW(im[k] + 8) ^ GW(im[k] + 16);
    }
    *c = s ^ FACTOR; return v;                              /* a table of another version of this part is made again */
}
/* how: 0 = tables for new elements, 1 = take all away, 2 = put them back, 3 = work out again and compare */
static __attribute__((noinline)) void walk(u32 how)
{
    struct work W; u32 mp[2], ep[2], im[MAXV], i, n, a, n0 = 0, n1 = 0, bad = 0; u32 t[8];
    W.n = 0; clear(&W.seen); clear(&W.good);
    if (!pool(6, 0x28, mp, &W.fm) || !pool(39, 0x50, ep, &W.fx)) return;
    for (i = 0; i < ep[1]; i++) {                           /* effects: +8 counts of the elements (4 half words), +1c elements of 21c bytes */
        u32 x = ep[0] + 0x50 * i; if (bit(&W.fx, i)) continue;
        a = GW(x + 0x1c); n = (GW(x + 8) >> 16) + (GW(x + 8) & 0xffff) + (GW(x + 12) >> 16) + (GW(x + 12) & 0xffff);
        if (!in(a) || n > 1024) continue;
        for (; n--; a += 0x21c) {
            u32 k, j, z = 0, c, r, v, h, g, sh; if (GW(a + 0xc8) >> 24 > 4 || !(GW(a + 0xc8) >> 16 & 255)) continue;
            h = GW(a + 0x108); n0++; if (h > 1 && h - 0x3e800000u > 0x05000000u) continue;      /* not a word of ours: hands off */
            if (how == 1 || how == 2) { if (h > 1) { GW(a + 0xe4) = how == 2 ? h : 0; n1++; } continue; }
            if (!h) { for (k = 0xe4; k < 0x120; k += 4) z |= GW(a + k); if (z) continue; }      /* somebody else uses these bytes: hands off */
            v = pictures(&W, mp, a, im, &c, &r);
            if (how == 0 && h && v && GW(a + 0x10c) == c) { n1 += h > 1; continue; }            /* done before, still the same pictures */
            if (how == 0 && h) GW(a + 0xe4) = 0;
            if (!v && h && how != 3) {                                                          /* does not take part any more: leave no old table behind that trim_set(1) could put back */
                __asm__ volatile("lwsync"); for (k = 0xe8; k < 0x110; k += 4) GW(a + k) = 0; continue;
            }
            z = 0; g = grid(a); sh = (g >> 4) + (g & 15); sh = sh > 3 ? 35 - sh : ((1u << (3 - sh)) - 1) << 5 | (3 - sh); for (k = 0; k < 8; k++) t[k] = 0x7f7f7f7f;      /* turn left of the cell number, levels - 1 */
            for (j = 0; j < v; j++) { const u8 *e = entries(&W, im[j], g); for (k = 0; k < 32; k++) if (e[k] < ((u8 *)t)[k]) ((u8 *)t)[k] = e[k]; }
            for (k = 0; k < 32; k += 4) { u8 *q = (u8 *)t + k; if (q[0] + q[1] > 127 || q[2] + q[3] > 127) t[k >> 2] = 0; }      /* cannot happen; such a sprite stays as it is */
            for (k = 0; k < 8; k++) z |= t[k];
            z = !v ? 0 : z ? FACTOR + (r << 23) + sh : 1; n1 += z > 1;                          /* the word for +e4 */
            if (how == 3) { if (z != h) bad++; else if (z > 1) for (k = 0; k < 8; k++) if (t[k] != GW(a + 0xe8 + 4 * k)) { bad++; break; } continue; }
            if (!z) continue;
            __asm__ volatile("lwsync"); for (k = 0; k < 8; k++) GW(a + 0xe8 + 4 * k) = t[k]; GW(a + 0x10c) = c; GW(a + 0x108) = z;
            __asm__ volatile("lwsync"); if (z > 1 && !(ST[0] & 1)) GW(a + 0xe4) = z;            /* last: from now on the job uses it */
        }
    }
    ST[2] = n0; ST[3] = n1; if (how == 3) ST[7] = bad;
}
u32 trim_end(u32 r3) { u32 a = now(); walk(0); a = now() - a; ST[1]++; if (a > ST[6]) ST[6] = a; return r3; }
void trim_set(u32 on) { ST[0] = !on; walk(on ? 2 : 1); }
void trim_check(void) { walk(3); }
