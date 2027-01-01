/* down.c (post): the first two passes of the post-processing in ONE pass.
   The game copies the scene (f80000, 960 x 720) to 320 x 360 (520000) and that picture to 320 x 180 (610000), both with one linear read per pixel.  Both passes are limited by the picture memory; nobody else ever reads the picture in between.
   Here the second pass reads the scene itself, twice (the two rows of the first copy that it needs), makes the same 8 bit numbers out of them and mixes them with the same weights; the first pass is left out.
   down_c stands behind the draw call of the second copy (3d52ac, was nop).  Nothing of this list has been handed to the chip yet, so the two draws can still be changed in the list:
     - BEGIN .. END of the first copy becomes empty words,
     - the 14 words that give the second copy its picture become the place of our program (the picture and the way of reading stay as the first copy has set them),
     - behind the second copy 4 words set the program back: the third pass of the game uses it without naming it again.
   Whatever does not look word for word as expected stays as the game drew it.  No room in this piece of the list: this picture stays as the game draws it.
   The program lies in the place of a program of the game that no code of the game draws (cg_bloom_downsample_convolution_hq, 27 units; the second one for the test: cg_bloom_apply_hq, 28 units).
   DOWNW: work memory, 64 bytes; word 0: 0 = on (the chip's own filter with given steps), 1 = as the game, 2 = on, four plain reads; word 14 (only in the form for the test): number of registers that the pass announces, 0 = NREG
   (more registers = fewer pixels at the same time in the pipes: both reads of a pixel then find their neighbours still in the texture cache) */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned long long u64; typedef volatile u32 vu32;
struct ctx { u32 begin, end, cur; int (*cb)(struct ctx *, u32); };
struct work { vu32 mode, done, left, why, installed, unknown, head[2], place[2], wait, far[3], regs, res; };
#define R(a) (*(vu32 *)(a))
#define W ((struct work *)DOWNW)
#define MARK 0x7e48
#define NI __attribute__((noinline))
#ifndef TEST
#define TEST 0
#endif
struct prog { u32 mat, units, words, first; u64 a, b; };       /* pointer to the material, size of the game's program and of ours (8 byte words), begin of ours, sums of the game's program (nothing of the program itself) */
/* down.S: the words of the two draws as the game writes them (triangle, picture, target), then our programs */
struct data { u32 tri0[23], tri1[23], tex0[14], tex1[14], tar0[8], tar1[8]; struct prog pr[1 + TEST]; u64 code[1]; };
static NI void sum(const volatile u64 *p, u32 n, u64 *s) { u64 a = 0, b = 0, v; while (n--) { v = *p++; a = a * 3 + v; b ^= v; b = b << 7 | b >> 57; } s[0] = a; s[1] = b; }
/* entry of the pixel program of a material pointer: +4 head in main memory, +8 place in the chip's memory, +12 number of units - 1 (upper half) */
static NI u32 entry(u32 a) { u32 p = R(a); if (!p || !(p = R(p + 24)) || !(p = R(p + 20))) return 0; return R(p + 16); }
/* place of our program k in the chip's memory, 0 = not there */
static NI u32 place(const struct data *D, u32 k)
{
    struct work *w = W; const struct prog *q = &D->pr[k]; u32 p = entry(q->mat), h, c, i; u64 s[2], t[2]; const u64 *n = D->code + q->first; volatile u64 *d;
    if (!p) return 0;
    h = R(p + 4); c = R(p + 8); if (!h || !c) return 0;
    if (h == w->head[k] && c == w->place[k] && *(volatile u16 *)(h + 14) == MARK) return c;
    if (h == w->head[k] && w->place[k] == (c | 1) && (++w->wait & 1023)) return 0;              /* unknown program: look again now and then */
    w->head[k] = h; w->place[k] = c | 1; d = (volatile u64 *)c;
    if ((R(p + 12) >> 16) + 1 != q->units || c < 0xc0000000 || c >= 0xcff00000 || c & 63) goto no;
    sum(d, 2 * q->units, s);
    if ((s[0] != q->a || s[1] != q->b) && *(volatile u16 *)(h + 14) != MARK) {     /* neither the game's program nor marked as ours (an earlier load of this part) */
        sum(d, q->words, s); sum(n, q->words, t); if (s[0] != t[0] || s[1] != t[1]) goto no;
    }
    for (i = 0; i < q->words; i++) d[i] = n[i];
    __asm__ volatile ("sync" : : : "memory");
    *(volatile u16 *)(h + 14) = MARK; w->place[k] = c; w->installed++; return c;
no: w->unknown++; return 0;
}
/* backwards from p, at most n words: header a with the first value v; first where it was last time (k) */
static NI u32 *find(u32 *p, u32 *lo, u32 n, u32 a, u32 v, u32 k)
{
    vu32 *f = &W->far[k]; u32 *q = p - *f; if (q > lo && q <= p && q[0] == a && q[1] == v) return q;
    for (q = p; n && q > lo; n--, q--) if (q[0] == a && q[1] == v) { *f = p - q; return q; }
    return 0;
}
static NI u32 other(const u32 *p, const u32 *q, u32 n) { u32 d = 0; while (n--) d |= *p++ ^ *q++; return d; }
void down_c(const struct data *D)
{
    struct work *w = W; struct ctx *x = (struct ctx *)R(R(0xa79bd4) + 160); u32 *e = (u32 *)x->cur, *lo = (u32 *)x->begin, *a, *b, *t, *g, *s, i, c, k = w->mode, y = 1;
    if (k == 1) return;
#if TEST
    k = k == 2;
#else
    k = 0;
#endif
    if (e < lo + 400) goto out;
    /* second copy: its triangle was just put into the list; its picture, exactly 118 words before (so no other program is named between), its target */
    y = 2; b = e - 23; if (other(b, D->tri1, 23)) goto out;
    y = 3; t = b - 118; if (other(t, D->tex1, 14) || t[14] != 0x00041740 || t[78] != 0x00441efc || t[96] != 0x00441efc || t[114] != 0x400c1714) goto out;
    y = 4; if (!(g = find(t, lo, 90, D->tar1[0], D->tar1[1], 0)) || other(g, D->tar1, 8)) goto out;
    /* first copy: its triangle ends directly before the words of the next target; its picture, its target, its program */
    y = 5; a = g - 11 - 23; if (a <= lo + 200 || g[-11] != 0x00041fd8 || other(a, D->tri0, 23)) goto out;
    y = 6; if (!(s = find(a, lo, 140, D->tex0[0], D->tex0[1], 1)) || other(s, D->tex0, 14)) goto out;
    y = 7; if (!(g = find(s, lo, 160, D->tar0[0], D->tar0[1], 2)) || other(g, D->tar0, 8)) goto out;
    y = 8; if (!(c = entry(0x1987204)) || a[-12] != 0x000408e4 || a[-11] != ((R(c + 8) & 0x0fffffff) | 1) || a[-6] != 0x00041d60 || a[-5] != 0x02000400) goto out;
    y = 9; if (x->cur + 16 > x->end) goto out;
    y = 10; if (!(c = place(D, k))) goto out;
    for (i = 0; i < 23; i++) a[i] = 0;
    for (i = 0; i < 14; i++) t[i] = 0;
    t[0] = 0x000408e4; t[1] = (c & 0x0fffffff) | 1; t[2] = 0x00041d60; t[3] = (TEST && w->regs ? w->regs : NREG) << 24 | 0x400;
    if (k) { t[4] = 0x00041a0c; t[5] = 0x80060000; }           /* four plain reads: one probe each */
    e[0] = 0x000408e4; e[1] = a[-11]; e[2] = 0x00041d60; e[3] = 0x02000400; x->cur = (u32)(e + 4); w->done++; return;
out:
    w->left++; w->why = y;
}
