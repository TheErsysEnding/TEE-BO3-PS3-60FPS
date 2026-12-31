/* fxp.c: own, shorter pixel programs for all effects (effect_simple.hlsl: blood, smoke, sparks, muzzle flash, light sprites), put in while a map loads.
   Version of the checker (attack_fx) of build/wf2/fx/c/fxp.c, with marks PER DRAW (hooks.S, 17 changed words in the SPE job fx_draw) by fx.  fxp_pass() is called once at the end of a batch of files (24a86c, loading thread): all files of the batch are in memory, the main thread still waits
   (it may only go on after 5d7108 / 5d7078 behind the hook), so nothing is drawn with them yet.
   1. Every pixel program of the pool with one of our names whose bytes are the ones we know (check sum) gets our program, written over the old one (it never needs more bytes).  Inputs and texture settings of its head stay.
      Only if the shortener of version 19 is there and switched on: without it our programs are longer than the old ones.  Its table (one byte per template: 1 shorten, 2 leave alone, places shared by several templates) gets a 1 for them.
   2. Marks for the new programs in the three unused parts of the material constant 'desaturation' (hash 5daffd11, only effects have it, the old programs read x only):
      y = 1: the mask picture of the material is the plain white one ($white_reveal), it does not have to be read;
      z = 1: one picture of the animation is enough: at least one effect element uses the material, none of them blends between two pictures or plays backwards, and no decal, tracer, laser, beam or film points to it;
      w = 1: every state of the material multiplies the colour with the alpha before it reaches the picture, so the program needs no protection for alpha = 0.
             (w = -1, only written into the command state for one draw by hooks.S: that, and no corner of the draw asks for a soft edge.)
      Only for materials whose programs are all effect_simple (nobody else reads the constant).  All worked out anew at the end of every batch, for all materials and all effects that are in memory then.
   The shortener on the SPE sees the marks as known numbers and leaves out what is not needed.
   No text or number constants outside the code; about 5 KB of stack (the loading thread has 128 KB).  Part of the BO3 PS3 60 FPS patcher. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define GW(a) (*(volatile u32 *)(a))
#define PT 0x14f2780                                        /* asset pools: 24 bytes per type: address, size of an item, count, -, -, first free item */
#define ONE 0x3f800000u
#define MAXI 8192
#define ST ((volatile u32 *)FXPW)                           /* 0: 1 = switched off, 2 = no marks z, 4 = no marks w (and none per draw), 8 = no marks per draw; then for looking: 1 runs, 2 programs exchanged, 3 name known but other bytes (last run), 4 materials with a mark y, 5 z, 6 effect materials, 7 ticks of the last run, 8 marks w, 9 programs that are ours, 10 table of the shortener (0 = no shortener), 11 materials with a foreign program */
struct bits { u8 b[MAXI / 8]; };
static inline int in(u32 a) { return a >= 0x10000 && a < 0x40000000; }
static inline int bit(const struct bits *s, u32 i) { return s->b[i >> 3] >> (i & 7) & 1; }
static __attribute__((noinline)) void set(struct bits *s, u32 i) { s->b[i >> 3] |= (u8)(1 << (i & 7)); }
static __attribute__((noinline)) void clear(struct bits *s) { u32 i; for (i = 0; i < sizeof s->b / 4; i++) ((volatile u32 *)s->b)[i] = 0; }
static inline u32 now(void) { u32 t; __asm__ volatile("mftb %0" : "=r"(t)); return t; }
static __attribute__((noinline)) u32 four(const u8 *s) { return (u32)s[0] << 24 | (u32)s[1] << 16 | (u32)s[2] << 8 | s[3]; }
static __attribute__((noinline)) int ours(u32 a)            /* a name that begins with effect_simple.hlsl# */
{
    const u8 *s = (const u8 *)a; return in(a) && four(s) == 0x65666665 && four(s + 4) == 0x63745f73 && four(s + 8) == 0x696d706c && four(s + 12) == 0x652e686c && four(s + 15) == 0x6c736c23;
}
/* pool of a type: address, size, count; its free items -> f.  0 = not as expected */
static __attribute__((noinline)) int pool(u32 type, u32 size, u32 *p, struct bits *f)
{
    u32 q = GW(PT + 24 * type + 20), n = 0, i; p[0] = GW(PT + 24 * type); p[1] = GW(PT + 24 * type + 8); clear(f);
    if (GW(PT + 24 * type + 4) != size || p[1] > MAXI || !in(p[0])) return 0;
    while (q >= p[0] && n++ < p[1]) { i = (q - p[0]) / size; if (i >= p[1]) return 0; set(f, i); q = GW(q); }
    return 1;
}
/* the shortener: the stub in the job r_shaderpatch_ps3 (be8680 + 5900) loads the address of its code with ilhu / iohl into r4; its head: 2b0b3, switches (1 on), -, -, address of the table.  0 = not there or off, 1 = there without a table */
static __attribute__((noinline)) u32 shortener(void)
{
    u32 a, h;
    for (a = 0xbe8680 + 0x5900; a < 0xbe8680 + 0x5990; a += 4) if ((GW(a) & 0xff80007f) == 0x41000004 && (GW(a + 4) & 0xff80007f) == 0x60800004) {
        h = (GW(a) >> 7 & 0xffff) << 16 | (GW(a + 4) >> 7 & 0xffff); if (!in(h) || GW(h) != 0x2b0b3 || !(GW(h + 4) & 1)) return 0;
        return in(GW(h + 16)) ? GW(h + 16) : 1;
    }
    return 0;
}
/* d: count of programs | per program: name (8 characters behind the #), check sum and bytes of the old one, bytes of the new part, units << 16 | registers << 8 | rows of the table - 1, then the new part (table, program) */
static __attribute__((noinline)) void programs(const u32 *d)
{
    struct bits fr; u32 p[2], i, k, n = *d++, tab = shortener(); ST[3] = ST[9] = 0; ST[10] = tab;
    if (!tab || !pool(7, 16, p, &fr)) return;
    for (i = 0; i < p[1]; i++) {
        u32 *x = (u32 *)(p[0] + 16 * i); const u32 *q = d; u32 a, b, key = x[1];
        if (bit(&fr, i) || !in(key) || !ours(x[0])) continue;
        a = four((const u8 *)x[0] + 19); b = four((const u8 *)x[0] + 23);
        for (k = 0; k < n; k++, q += 6 + (q[4] + 3) / 4) {
            u8 *t = (u8 *)key; u32 h = x[3], len = (h >> 16) + 17, c = 0x811c9dc5, j; const u8 *w = (const u8 *)(q + 6);
            if (q[0] != a || q[1] != b) continue;
            if (x[2] || !(h >> 15 & 1)) { ST[3]++; break; }                             /* a finished program in the chip's memory or not packed: not the form we know */
            if (len == q[3] && 16 + q[4] <= len) {
                for (j = 0; j < len; j++) c = (c ^ t[j]) * 0x01000193;
                if (c != q[2]) { ST[3]++; break; }
                for (j = 0; j < q[4]; j++) t[16 + j] = w[j];
                t[2] = (u8)(q[5] >> 8); t[14] = (u8)q[5]; *(u16 *)(t + 6) = (u16)(q[5] >> 16);
                x[3] = (q[4] - 1) << 16 | (h & 0xffff); ST[2]++;                        /* length word: 16 + new part - 17 */
            } else {                                                                    /* ours already? */
                for (j = 0; len == 16 + q[4] && j < q[4] && t[16 + j] == w[j]; j++) ;
                if (j != q[4]) { ST[3]++; break; }
            }
            if (tab != 1) ((volatile u8 *)tab)[(key >> 7 ^ key >> 17) & 511] = 1;
            ST[9]++; break;
        }
    }
}
static __attribute__((noinline)) int only(u32 ts)           /* technique set: +c 37 techniques; technique: +6 passes, +8 passes of 40 bytes, +8 of a pass = pixel program.  1 = all pixel programs are effect_simple */
{
    u32 i, p, t, n; if (!in(ts)) return 0;
    for (i = 0; i < 37; i++) {
        if (!(t = GW(ts + 12 + 4 * i))) continue;
        if (!in(t) || (n = GW(t + 4) & 0xffff) > 16) return 0;
        for (p = t + 8; n--; p += 40) if (!in(GW(p + 8)) || !ours(GW(GW(p + 8)))) return 0;
    }
    return 1;
}
static __attribute__((noinline)) int white(u32 t, u32 end)  /* textures of a material: 24 bytes each: hash, ..., +12 picture, its first word = name */
{
    u32 n = (end - t) / 24, r = 0; if (end <= t || n > 32) return 0;
    for (; n--; t += 24) if (GW(t) == 0x34614347) {         /* the mask picture */
        u32 s = GW(t + 12); if (!in(s) || !in(s = GW(s))) return 0;
        if (four((const u8 *)s) != 0x24776869 || four((const u8 *)s + 4) != 0x74655f72 || four((const u8 *)s + 8) != 0x65766561 || ((const u8 *)s)[12] != 'l' || ((const u8 *)s)[13]) return 0;      /* $white_reveal */
        r = 1;
    }
    return r;
}
static __attribute__((noinline)) int weighed(u32 s, u32 n)  /* states of a material: 8 bytes each, first word: factors of the colour (low half) and of alpha (high half): 165 = alpha, 1 - alpha; 125 = alpha, 1 */
{
    if (!n || !in(s)) return 0;
    for (; n--; s += 8) { u32 a = GW(s) & 0x7ff, b = GW(s) >> 16 & 0x7ff; if ((a != 0x165 && a != 0x125) || (b != 0x165 && b != 0x125)) return 0; }
    return 1;
}
struct mats { u32 m[2]; struct bits used, two; };
static __attribute__((noinline)) void mat(struct mats *M, u32 g, u32 t)               /* somebody uses the material g; t: with two pictures, or we do not know */
{
    u32 j = (g - M->m[0]) / 0x28; if (g < M->m[0] || j >= M->m[1] || M->m[0] + 0x28 * j != g) return;
    set(&M->used, j); if (t) set(&M->two, j);
}
static __attribute__((noinline)) int others(struct mats *M, struct bits *f, u32 type, u32 size)     /* every word of the items of another pool that points to a material */
{
    u32 e[2], i, n, a; if (!pool(type, size, e, f)) return 0;
    for (i = 0; i < e[1]; i++) if (!bit(f, i)) for (a = e[0] + size * i, n = size / 4; n--; a += 4) mat(M, GW(a), 1);
    return 1;
}
static __attribute__((noinline)) int elements(struct mats *M, struct bits *f)
{
    u32 e[2], i, k; if (!pool(39, 0x50, e, f)) return 0;
    for (i = 0; i < e[1]; i++) {                            /* effects: +8 counts of the elements (4 half words), +1c elements of 21c bytes */
        u32 x = e[0] + 0x50 * i, a = GW(x + 0x1c), n = (GW(x + 8) >> 16) + (GW(x + 8) & 0xffff) + (GW(x + 12) >> 16) + (GW(x + 12) & 0xffff);
        if (bit(f, i) || !in(a)) continue;
        for (; n--; a += 0x21c) {                           /* element: +bc flags (4 play over its life, 10 blend, 20 backwards: the pictures are exchanged and the weight is 255 - weight, so without 10 the SECOND picture stands alone), +be pictures per second, +c0 / +c1 columns and rows of the picture, +c8 kind, +c9 number of pictures, +e0 the one or a table of 40 bytes each */
            u32 h = GW(a + 0xbc), q = GW(a + 0xc8), v = q >> 16 & 255, o = GW(a + 0xe0), d = q >> 24 == 13, t = q >> 24 > 6 || (GW(a + 0xc0) >> 16 && (h & 0x20000000 || (h & 0x10000000 && h & 0x0400ff00)));
            if (d) v *= 4;                                  /* decal: a table with four materials per picture */
            for (k = 0; k < v; k++) mat(M, v == 1 ? o : in(o) ? GW(o + (d ? 4 : 0x40) * k) : 0, t);
        }
    }
    return others(M, f, 28, 0x240) && others(M, f, 60, 0x88) && others(M, f, 102, 0x64) && others(M, f, 103, 0x288);      /* films, tracers, lasers, beams */
}
static __attribute__((noinline)) void marks(void)
{
    struct mats M; struct bits f; u32 i, r, off = ST[0], n[6]; int ok;
    if (!pool(6, 0x28, M.m, &f)) return;
    clear(&M.used); clear(&M.two); ok = !(off & 2) && elements(&M, &f); pool(6, 0x28, M.m, &f);
    for (r = 0; r < 2; r++) {                               /* second round: only zeros, for constants that several materials might share */
        for (i = 0; i < 6; i++) n[i] = 0;
        for (i = 0; i < M.m[1]; i++) {
            u32 x = M.m[0] + 0x28 * i, c = GW(x + 32), v = GW(x + 20), k = v >> 4 & 63, o, y, z, w;
            if (bit(&f, i) || !in(c)) continue;
            for (; k--; c += 32) if (GW(c) == 0x5daffd11) {
                o = only(GW(x + 24)); y = o && white(GW(x + 28), GW(x + 32)); z = o && ok && bit(&M.used, i) && !bit(&M.two, i); w = o && !(off & 4) && weighed(GW(x + 36), v >> 10 & 15);
                n[0] += y; n[1] += z; n[2]++; n[4] += w; n[5] += !o;
                y = y ? ONE : 0; z = z ? ONE : 0; w = w ? ONE : 0;
                if (GW(c + 20) != y && !(r && y)) GW(c + 20) = y;
                if (GW(c + 24) != z && !(r && z)) GW(c + 24) = z;
                if (GW(c + 28) != w && !(r && w)) GW(c + 28) = w;
                break;
            }
        }
    }
    ST[4] = n[0]; ST[5] = n[1]; ST[6] = n[2]; ST[8] = n[4]; ST[11] = n[5];
}
void fxp_pass(const u32 *d)
{
    u32 a = now(); ST[1]++;
    if (ST[0] & 1) return;
    programs(d); marks(); ST[7] = now() - a;
}
