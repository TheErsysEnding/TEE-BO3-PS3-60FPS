/* glow.c (post, repaired by attack_rep on 31 Dec): the finished glow (160x90, half float) is read by the colour correction for every pixel of the picture, and a two-way linear reading of a half float picture costs the chip about 4 cycles,
   of an 8 bit picture 1.  So one small extra pass (14400 pixels) behind the last glow pass splits it into two 8 bit pictures (high and low part, together 16 bits of glow / 4), side by side in the
   memory of the glow pass before (610000, nobody needs it any more), and the colour correction reads these two (units 0 and 3) and adds them.
   glow_split stands behind the draw call of the last glow pass (3d580c, was nop), glow_apply behind the draw call of the colour correction (3d5908, was nop; the call itself may belong to the part fixp).
   Whatever does not look exactly as expected stays as the game drew it: the half float glow is still there, so every picture is complete with or without the change.
   Both programs lie in the place of the game's program "cg_bloom_apply_thermal" (material pointer 1987248, 56 units), which no code of this game draws.
   REPAIRED: (1) the split pass keeps the vertices of the last blur pass, and that one hands TEX0.zw = own pixel (-0.5, +0.5) in texels to the pixel program (the pass before has the opposite shift, together they are none).
   Our program adds (0.5, -0.5) first; without it every pixel was the mean of four and the glow stood half a glow pixel beside its place.  (2) both passes also look at the size and the pitch of the glow picture (160 x 90, a00):
   with another size (two players?) everything stays as the game draws it.
   GLOWW: work memory, 128 bytes; word 0: 1 = as the game; words 9..20: distances found last time (the game writes the same words in the same order in every picture, so nothing has to be searched) */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned long long u64; typedef volatile u32 vu32;
struct ctx { u32 begin, end, cur; int (*cb)(struct ctx *, u32); };
struct work { vu32 off, split, drawn, left, installed, unknown, head, place, wait, far[12]; };
#define R(a) (*(vu32 *)(a))
#define W ((struct work *)GLOWW)
#define UNITS 56
#define CCAT 192                                               /* the colour correction stands behind the split program (144 bytes, a program begins at 64 byte steps) */
#define NEW 74                                                  /* 8 byte words of our two programs (192 + 400 bytes) */
#define MARK 0x7e47
#define OLDA ((u64)(u32)OA1 << 32 | (u32)OA0)                    /* sums of the game's program (only sums, nothing of the program itself) */
#define OLDB ((u64)(u32)OB1 << 32 | (u32)OB0)
#define NI __attribute__((noinline))
static NI void sum(const volatile u64 *p, u32 n, u64 *s) { u64 a = 0, b = 0, v; while (n--) { v = *p++; a = a * 3 + v; b ^= v; b = b << 7 | b >> 57; } s[0] = a; s[1] = b; }
/* entry of the pixel program of a material pointer: +4 head in main memory, +8 place in the chip's memory, +12 number of units - 1 (upper half) */
static NI u32 entry(u32 a) { u32 p = R(a); if (!p || !(p = R(p + 24)) || !(p = R(p + 20))) return 0; return R(p + 16); }
/* place of our programs in the chip's memory, 0 = not there */
static NI u32 place(const u32 *prog)
{
    struct work *w = W; u32 p = entry(0x1987248), h, c, i; u64 s[2], t[2]; const u64 *q = (const u64 *)prog; volatile u64 *d;
    if (!p) return 0;
    h = R(p + 4); c = R(p + 8); if (!h || !c) return 0;
    if (h == w->head && c == w->place && *(volatile u16 *)(h + 14) == MARK) return c;
    if (h == w->head && w->place == (c | 1) && (++w->wait & 1023)) return 0;                    /* unknown program: look again now and then */
    w->head = h; w->place = c | 1; d = (volatile u64 *)c;
    if ((R(p + 12) >> 16) + 1 != UNITS || c < 0xc0000000 || c >= 0xcff00000 || c & 63) goto no;
    sum(d, 2 * UNITS, s);
    if ((s[0] != OLDA || s[1] != OLDB) && *(volatile u16 *)(h + 14) != MARK) {      /* neither the game's program nor marked as ours (an earlier load of this part, also of another version) */
        sum(d, NEW, s); sum(q, NEW, t); if (s[0] != t[0] || s[1] != t[1]) goto no;
    }
    for (i = 0; i < NEW; i++) d[i] = q[i];
    __asm__ volatile ("sync" : : : "memory");
    *(volatile u16 *)(h + 14) = MARK; w->place = c; w->installed++; return c;
no: w->unknown++; return 0;
}
/* backwards from p, at most n words: header a with the first value v (only the bits of m count); first where it was last time (k) */
static NI u32 *find(u32 *p, u32 *lo, u32 n, u32 a, u32 m, u32 v, u32 k)
{
    vu32 *f = &W->far[k]; u32 *q = p - *f; if (q > lo && q <= p && q[0] == a && (q[1] & m) == v) return q;
    for (q = p; n && q > lo; n--, q--) if (q[0] == a && (q[1] & m) == v) { *f = p - q; return q; }
    return 0;
}
static NI u32 *room(struct ctx *x, u32 n) { if (x->cur + 4 * n > x->end && (x->cb(x, n) || x->cur + 4 * n > x->end)) return 0; return (u32 *)x->cur; }
#define ALL 0xffffffff
/* behind the place and the format of a texture the game always writes size and pitch: 160 x 90, a00 */
#define SMALL(g) ((g)[3] == 0x00041a18 && (g)[4] == 0x00a0005a && (g)[5] == 0x00041840 && (g)[6] == 0x00100a00)
#define C1(a, v) (*o++ = 0x00040000 | (a), *o++ = (v))
#define C2(a, v, z) (*o++ = 0x00080000 | (a), *o++ = (v), *o++ = (z))
/* change of the target exactly as the game writes it before every pass (first word: throw old texels out of the chip's picture memory); 160 x 90, pitch a00 */
static NI u32 *target(u32 *o, u32 fmt, u32 a, u32 b, u32 pb, u32 n)
{
    C1(0x1fd8, 1); C1(0x194, 0xfeed0000); C1(0x18c, 0xfeed0000); C2(0x1b4, 0xfeed0000, 0xfeed0000); C1(0x198, 0xfeed0000);
    *o++ = 0x00180208; *o++ = fmt; *o++ = 0xa00; *o++ = a; *o++ = 0; *o++ = b; *o++ = pb;
    C1(0x22c, 0x40); *o++ = 0x00100280; *o++ = 0x40; *o++ = 0x40; *o++ = 0; *o++ = 0; C1(0x220, n); C1(0x2b8, 0); return o;
}
void glow_c(const u32 *prog, u32 apply)
{
    struct work *w = W; struct ctx *x = (struct ctx *)R(R(0xa79bd4) + 160); u32 *e = (u32 *)x->cur, *lo = (u32 *)x->begin, *b, *f, *g, *o, d[40], n, i, c, p, was = w->split, fp, ct;
    w->split = 0;
    if (apply ? !was : w->off == 1) return;
    /* the triangle that was just put into the list, the words of its program */
    if (e < lo + 60 || e[-2] != 0x00041808 || e[-1] || !(b = find(e - 4, lo, 36, 0x00041808, ALL, 5, 0 + 6 * apply))) goto out;
    n = e - b; for (i = 0; i < n; i++) d[i] = b[i];
    if (!(p = entry(apply ? 0x198723c : 0x1987224)) || !(g = find(b, lo, 60, 0x000408e4, ALL, (R(p + 8) & 0x0fffffff) | 1, 1 + 6 * apply)) || !(f = find(b, lo, 40, 0x00041d60, 0x00ffffff, 0x400, 2 + 6 * apply))) goto out;
    fp = g[1]; ct = f[1];
    if (!apply) {
        /* target 64c000, half float, 160 x 90; source 610000, half float */
        if (!(g = find(b, lo, 260, 0x00180208, ALL, 0x0607014b, 3)) || g[2] != 0xa00 || g[3] != 0x0064c000 || !(g = find(b, lo, 200, 0x00081a00, ALL, 0x00610000, 4)) || g[2] != 0x0001fa29 || !SMALL(g)) goto out;
        if (!(c = place(prog)) || !(o = room(x, n + 80))) goto out;
        o = target(o, 0x06070148, 0x00610000, 0x00610280, 0xa00, 0x13); C1(0x370, 0xf0);        /* two targets, 8 bit */
        C1(0x1a00, 0x0064c000); C1(0x8e4, (c & 0x0fffffff) | 1); C1(0x1d60, 0x03000400);
        for (i = 0; i < n; i++) *o++ = d[i];
        o = target(o, 0x0607014b, 0x0064c000, 0, 0x40, 1); C1(0x370, 0); C1(0x1a00, 0x00610000); C1(0x8e4, fp); C1(0x1d60, ct);
        x->cur = (u32)o; w->split = 1; return;
    }
    /* colour correction: unit 0 = glow 64c000 half float, 1 = colour cube, 2 = scene; unit 3 is free (the game switches it off behind this draw, together with the others) */
    if (!(g = find(b, lo, 240, 0x00081a00, ALL, 0x0064c000, 9)) || g[2] != 0x0001ba29 || !SMALL(g) || !find(b, lo, 240, 0x00081a40, ALL, 0x00f80000, 10) || !(c = place(prog))) goto out;
    x->cur = (u32)b;                                            /* nothing of this list has been given to the chip yet: our draw takes the place of the game's */
    if (!(o = room(x, n + 80))) { x->cur = (u32)e; goto out; }
    C2(0x1a00, 0x00610000, 0x0001a529);
    *o++ = 0x001c1a60; *o++ = 0x00610280; *o++ = 0x0001a529; *o++ = 0x10010303; *o++ = 0x80060000; *o++ = 0x0000aae4; *o++ = 0x02024000; *o++ = 0x00a0005a; C1(0x184c, 0x00100a00);
    C1(0x8e4, ((c + CCAT) & 0x0fffffff) | 1); C1(0x1d60, 0x03000400);
    for (i = 0; i < n; i++) *o++ = d[i];
    C2(0x1a00, 0x0064c000, 0x0001ba29); C1(0x1a6c, 0); C1(0x8e4, fp); C1(0x1d60, ct);
    x->cur = (u32)o; w->drawn++; return;
out:
    w->left++;
}
