/* ndz.c: NO COPY OF THE DEPTH PICTURE (step 23, 0.42 ms of the graphics chip in every picture).
   Only the effect programs (effect_simple.hlsl: blood, smoke, sparks, muzzle flash, light sprites) read that copy in a normal picture, to fade out softly where they touch the scene.  Our own programs for them read the depth buffer itself.
   ndz_load() is called once at the end of a batch of files (24a86c, loading thread): all files of the batch are in memory, the main thread still waits, nothing is drawn with them yet:
   1. Every pass of every technique set whose pixel program is one of our eight names (and whose bytes are the ones we know: length and check sum) gets our program and the picture 15 (depth buffer) instead of 14 (copy).  Both words lie in the same pass, so they always fit together, whatever is loaded or thrown away later.
      Our programs and their pool entries lie in our own memory, the game's entries and programs stay as they are.  Only if the shortener is there and switched on: without it our programs are longer than the game's.
   2. All materials that still have a pass with the copy are written down (list + one bit per place in the sorted table of materials).
   3. Marks for the programs in the unused parts y, z, w of the material constant 'desaturation' (hash 5daffd11), as in fx's part (y: mask picture is plain white; z: one picture of the animation is enough; w: every state multiplies with alpha).
      New: w = 2 means the same as 1 and also: this material is never drawn in the depth range of the weapon in the hand, so the program need not look for depths of that range (one pass per pixel less).
   ndz_view() is called at the end of the front end for every view (41f0d8), when its surface lists are complete and before the SPE jobs that write the draws (r_draw_lit) start:
   it writes the number of the picture 15 (depth buffer of this view) into the block that every job copies, and every material that is drawn in the range of the weapon gets w = 1 again, for good.
   ndz_want() is called by the copy function 3cdba8 for the depth part (steps 23 and 30): is there anybody in this picture who reads the copy?  Depth of field, a full screen filter that is switched on, or a surface with one of the materials of the list.  Then the copy is made as always.
   No text or number constants outside the code.  Part of the BO3 PS3 60 FPS patcher. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
#define GW(a) (*(volatile u32 *)(a))
#define GB(a) (*(volatile u8 *)(a))
#define PT 0x14f2780                                        /* asset pools: 24 bytes per type: address, size of an item, count, -, -, first free item */
#define TABLE 0x1975580                                     /* sorted table: place -> material; bits 32..43 of the key of a surface */
#define ONE 0x3f800000u
#define TWO 0x40000000u
#define MAXI 8192
#define MAXF 64
#define NP 8
#define MODE GW(NDZW)                                       /* 1 = switched off (everything as the game), 2 = no marks z, 4 = no marks w, 8 = w stays 1 (all programs look for the range of the weapon), 16 = the copy is always made, 32 = wait in place of the copy until everything before is drawn (only for a test) */
#define ST ((volatile u32 *)NDZW)                           /* for looking: 1 runs, 2 passes exchanged (last run), 3 programs of ours that were found, 4 materials with a mark y, 5 z, 6 effect materials, 7 ticks of the last run, 8 marks w, 9 passes that still have the copy, 10 table of the shortener (0 = no shortener), 11 materials with a foreign program, 12 foreign materials in the list, 13 pictures without a copy, 14 pictures with, 15 reason of the last copy */
#define ITEM ((volatile u32 *)(NDZW + 64))                  /* the game's pool entries of our eight programs */
#define LIST ((volatile u32 *)(NDZW + 96))                  /* foreign materials: address, place in the table */
#define MAP ((volatile u32 *)(NDZW + 608))                  /* one bit per place in the table, 512 bytes */
#define SEEN GW(NDZW + 1120)                                /* for looking: how often a material has changed from w 2 to 1 because of that */
#define NEAR ((volatile u32 *)(NDZW + 1152))                /* one bit per material (item of the pool): it has been drawn in the range of the weapon, 512 bytes */
struct bits { u8 b[MAXI / 8]; };
extern u32 ndz_call(u32 a, u32 b, u32 code);                /* code(a, b) */
static inline int in(u32 a) { return a >= 0x10000 && a < 0x40000000; }
static inline int bit(const struct bits *s, u32 i) { return s->b[i >> 3] >> (i & 7) & 1; }
static __attribute__((noinline)) void set(struct bits *s, u32 i) { s->b[i >> 3] |= (u8)(1 << (i & 7)); }
static __attribute__((noinline)) void clear(volatile u32 *p, u32 n) { while (n--) *p++ = 0; }
static inline u32 now(void) { u32 t; __asm__ volatile("mftb %0" : "=r"(t)); return t; }
static __attribute__((noinline)) u32 four(const u8 *s) { return (u32)s[0] << 24 | (u32)s[1] << 16 | (u32)s[2] << 8 | s[3]; }
static __attribute__((noinline)) int ours(u32 a)            /* a name that begins with effect_simple.hlsl# */
{
    const u8 *s = (const u8 *)a; return in(a) && four(s) == 0x65666665 && four(s + 4) == 0x63745f73 && four(s + 8) == 0x696d706c && four(s + 12) == 0x652e686c && four(s + 15) == 0x6c736c23;
}
/* pool of a type: address, size, count; its free items -> f.  0 = not as expected */
static __attribute__((noinline)) int pool(u32 type, u32 size, u32 *p, struct bits *f)
{
    u32 q = GW(PT + 24 * type + 20), n = 0, i; p[0] = GW(PT + 24 * type); p[1] = GW(PT + 24 * type + 8); clear((u32 *)f, MAXI / 32);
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
/* d: our eight pool entries (16 bytes each: name, program, 0, length word), then per program 6 words: name (8 characters behind the #), length and check sum of the game's program, length and check sum of the form that version 20 writes over it (0 = none) */
static __attribute__((noinline)) void find(const u32 *d)
{
    struct bits fr; u32 p[2], i, j, k, tab = shortener(); ST[3] = 0; ST[10] = tab; for (k = 0; k < NP; k++) ITEM[k] = 0;
    if (!pool(7, 16, p, &fr)) return;
    for (i = 0; i < p[1]; i++) {
        u32 *x = (u32 *)(p[0] + 16 * i), a, b, len, c = 0x811c9dc5; const u32 *q = d + 4 * NP;
        if (bit(&fr, i) || !in(x[1]) || !ours(x[0])) continue;
        a = four((const u8 *)x[0] + 19); b = four((const u8 *)x[0] + 23); len = (x[3] >> 16) + 17;
        for (k = 0; k < NP; k++, q += 6) if (q[0] == a && q[1] == b && !x[2] && (u16)x[3] == (u16)d[4 * k + 3] && (len == q[2] || len == q[4])) {
            for (j = 0; j < len; j++) c = (c ^ GB(x[1] + j)) * 0x01000193;
            if (len == q[2] ? c != q[3] && (len != q[4] || c != q[5]) : c != q[5]) break;
            ITEM[k] = (u32)x; ST[3]++; if (tab > 1) { u32 t = d[4 * k + 1]; GB(tab + ((t >> 7 ^ t >> 17) & 511)) = 1; } break;
        }
    }
}
/* one technique set: exchange (on) or take back (off) in all its passes.  Returns 1 if a pass is left that gets the copy */
static __attribute__((noinline)) u32 swap(const u32 *d, u32 ts, u32 on)
{
    u32 i, t, n, p, k, r = 0;
    for (i = 0; i < 37; i++) {                              /* technique: +6 passes, +8 passes of 40 bytes: +8 pixel program, +c four counts of arguments, +24 arguments of 8 bytes */
        if (!in(t = GW(ts + 12 + 4 * i)) || (n = GW(t + 4) & 0xffff) > 16) continue;
        for (p = t + 8; n--; p += 40) {
            u32 x = GW(p + 8), a = GW(p + 36), m = GB(p + 12) + GB(p + 13) + GB(p + 14) + GB(p + 15), c = 0, w = on ? 0x14 : 0x15; if (!in(a) || !in(x)) continue;
            for (; m--; a += 8) if (GW(a) >> 16 == 0x0501 && (GW(a + 4) == 0x14 || GW(a + 4) == 0x15)) { if (GW(a + 4) == 0x14) r++; if (!c && GW(a) == 0x05010001 && GW(a + 4) == w) c = a; else if (GW(a + 4) == w) c = 1; }      /* c: the only argument with this picture, for unit 1 */
            if (c < 2) continue;
            for (k = 0; k < NP; k++) if (on ? ITEM[k] && ITEM[k] == x : (u32)(d + 4 * k) == x && ITEM[k]) {
                GW(c + 4) = 0x29 - w; GW(p + 8) = on ? (u32)(d + 4 * k) : ITEM[k]; ST[2]++; if (on) r--; else r++; break;
            }
        }
    }
    return r;
}
/* is one of our eight the only thing in a technique set? 1 = all pixel programs are effect_simple */
static __attribute__((noinline)) int only(u32 ts)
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
/* the mark w of a material: 1 -> 2 (new = TWO) or 2 -> 1 (new = ONE).  Returns 1 if it was changed */
static __attribute__((noinline)) u32 range(u32 g, u32 new)
{
    u32 k = GW(g + 20) >> 4 & 63, c = GW(g + 32);
    if (in(c)) for (; k--; c += 32) if (GW(c) == 0x5daffd11) { if (GW(c + 28) != (TWO ^ ONE ^ new)) return 0; GW(c + 28) = new; return 1; }
    return 0;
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
    struct mats M; struct bits f; u32 i, r, off = MODE, n[6]; int ok;
    if (!pool(6, 0x28, M.m, &f)) return;
    clear((u32 *)&M.used, MAXI / 32); clear((u32 *)&M.two, MAXI / 32); ok = !(off & 2) && elements(&M, &f); pool(6, 0x28, M.m, &f);
    for (r = 0; r < 2; r++) {                               /* second round: only zeros, for constants that several materials might share */
        for (i = 0; i < 6; i++) n[i] = 0;
        for (i = 0; i < M.m[1]; i++) {
            u32 x = M.m[0] + 0x28 * i, c = GW(x + 32), v = GW(x + 20), k = v >> 4 & 63, o, y, z, w;
            if (bit(&f, i) || !in(c)) continue;
            for (; k--; c += 32) if (GW(c) == 0x5daffd11) {
                o = only(GW(x + 24)); y = o && white(GW(x + 28), GW(x + 32)); z = o && ok && bit(&M.used, i) && !bit(&M.two, i); w = o && !(off & 4) && weighed(GW(x + 36), v >> 10 & 15);
                n[0] += y; n[1] += z; n[2]++; n[4] += w; n[5] += !o;
                y = y ? ONE : 0; z = z ? ONE : 0; w = w ? GW(c + 28) == TWO ? TWO : ONE : 0;
                if (GW(c + 20) != y && !(r && y)) GW(c + 20) = y;
                if (GW(c + 24) != z && !(r && z)) GW(c + 24) = z;
                if (GW(c + 28) != w && !(r && w)) GW(c + 28) = w;
                break;
            }
        }
    }
    ST[4] = n[0]; ST[5] = n[1]; ST[6] = n[2]; ST[8] = n[4]; ST[11] = n[5];
}
/* all technique sets, then the list of the materials that still need the copy.  More than fit, or a pool that looks different: ST[12] = MAXF + 1, the copy is always made */
static __attribute__((noinline)) void exchange(const u32 *d, u32 on)
{
    struct bits f, need; u32 t[2], m[2], i, n = 0; ST[2] = ST[9] = 0; ST[12] = MAXF + 1;
    if (!pool(9, 0xa0, t, &f)) return;
    clear((u32 *)&need, MAXI / 32);
    for (i = 0; i < t[1]; i++) if (!bit(&f, i)) { u32 r = swap(d, t[0] + 0xa0 * i, on); ST[9] += r; if (r) set(&need, i); }
    if (!pool(6, 0x28, m, &f)) return;
    for (i = 0; i < m[1]; i++) if (!bit(&f, i)) {
        u32 g = m[0] + 0x28 * i, j = (GW(g + 24) - t[0]) / 0xa0;
        if (j < t[1] && bit(&need, j)) { if (n < MAXF) { LIST[2 * n] = g; LIST[2 * n + 1] = 0xffffffff; } n++; }        /* the place is looked up at the first use */
    }
    ST[12] = n;
}
/* new materials: w 1 -> 2.  Which ones are new?  A material that has once been seen in the range of the weapon must keep its 1 (jobs of the last picture may still read it): those are the ones with a bit in NEAR */
static __attribute__((noinline)) void far(u32 on)
{
    struct bits f; u32 m[2], i; if (!pool(6, 0x28, m, &f)) return;
    for (i = 0; i < m[1]; i++) {
        u32 g = m[0] + 0x28 * i;
        if (bit(&f, i)) { if (i < 4096) NEAR[i >> 5] &= ~(1u << (i & 31)); }                /* a free place: the next material in it is another one */
        else if (!on) range(g, ONE);
        else if (!(i < 4096 && NEAR[i >> 5] >> (i & 31) & 1)) range(g, TWO);
    }
}
void ndz_load(const u32 *d)
{
    u32 a = now(), on = !(MODE & 1); ST[1]++; find(d);
    exchange(d, on && ST[10]);
    if (on) marks();
    far(on && ST[10] && !(MODE & 12));
    ST[7] = now() - a;
}
/* 41f0d8: end of the front end for the view v */
void ndz_view(u32 v)
{
    u32 i, k, q, x, last = 0xffffffff, p = GW(6 * 24 + PT);
    GW(GW(v + 1908) + 3960) = (u32)GB(v + 1916) << 24 | 0xa00061;                       /* the game itself writes this number only for the copy (3cdce0) */
    if (MODE & 13) return;
    for (i = 13; i < 23; i++) for (q = GW(v + 1904) + 48 * i, k = GW(q + 4), q = GW(q); k--; q += 8) if (GW(q + 4) & 0x10000) {      /* bit 16 of the key: range of the weapon */
        if ((x = GW(q) & 0xfff) == last) continue;
        last = x; x = GW(TABLE + 4 * x); if (!in(x) || !range(x, ONE)) continue;
        SEEN++; x = (x - p) / 0x28; if (x < 4096) NEAR[x >> 5] |= 1u << (x & 31);
    }
}
/* for a test in the running game: mode -> MODE, and everything is done anew (call it between two pictures: mcall) */
void ndz_mode(u32 mode, const u32 *d) { MODE = mode; ndz_load(d); }
static __attribute__((noinline)) u32 foreign(u32 g) { u32 i, n = ST[12]; for (i = 0; i < n; i++) if (LIST[2 * i] == g) return 1; return 0; }
/* who needs the copy in this picture?  0 = nobody */
static __attribute__((noinline)) u32 reader(u32 v)
{
    u32 e, q, i, k, n = ST[12], par = GW(v + 1884), new = 0;
    if (MODE & 17 || !ST[1] || n > MAXF) return 1;                                      /* before the first run of the loader too */
    if (ndz_call(v, 0, 0x3d5fb0)) return 2;                                             /* depth of field (3d4998) */
    if ((int)ndz_call(GW(0x1974678), 0, 0x621bd0) >= 0) return 3;                       /* a switch for developers forces one filter */
    for (e = 0xa7932c; e < 0xa7932c + 34 * 60; e += 60)                                 /* filters with fixed materials (3d6460): +8 switches, +c place in the picture, +1c is it on?, +38 gets the copy */
        if (GW(e + 56) && in(GW(e + 28)) && (!(GW(e + 8) & 1) || ndz_call(v, 0, 0x3ce05c)) && ndz_call(v, 0, GW(GW(e + 28)))) return 4;
    for (i = 0, q = par + 612; i < 8; i++, q += 600) {                                  /* filters of the scripts (3d9330): 8 with 4 passes */
        if (!GB(q) || GB(q + 2) || (GB(q + 1) && !GB(v + 2185))) continue;
        for (k = 0; k < 4; k++) if (GB(q + 148 * k + 8) && foreign(GW(q + 148 * k + 12))) return 5;
    }
    for (i = 0; i < n; i++) {                                                           /* place of every foreign material in the sorted table: still the same? */
        u32 g = LIST[2 * i], p = LIST[2 * i + 1]; if (p < 4096 && GW(TABLE + 4 * p) == g) continue;
        p = GW(g + 8) & 0xfff; if (GW(TABLE + 4 * p) != g) p = 0xffffffff; if (LIST[2 * i + 1] != p) { LIST[2 * i + 1] = p; new = 1; }
    }
    if (new) { clear(MAP, 128); for (i = 0; i < n; i++) if ((k = LIST[2 * i + 1]) < 4096) MAP[k >> 5] |= 1u << (k & 31); }
    for (i = 3; i < 23; i++) {                                                          /* surface lists: 48 bytes each: address of the keys, count.  13, 17, 18 are drawn before the copy: they read the one of the picture before.  3, 4, 5, 10, 11, 12 are drawn directly behind it: the front end moves everything with sort 16 to 55 out of 0, 1, 2, 7, 8, 9 into them (the screen of the thermal scope on a weapon that is not in the own hand) */
        if (i > 5 && i < 10) continue;                                                  /* 6 to 9 are drawn before the copy and do not get it */
        u32 a = GW(v + 1904) + 48 * i, last = 0xffffffff; q = GW(a); k = GW(a + 4);
        for (; k--; q += 8) { u32 x = GW(q) & 0xfff; if (x != last && MAP[x >> 5] >> (x & 31) & 1) return 6 + i; last = x; }
    }
    return 0;
}
/* 3cdc78: v = view, n = what the copy function has to do (1 colour, 2 depth) -> 2 = make the copy, 0 = leave it out */
u32 ndz_want(u32 v, u32 n)
{
    u32 r; if (!(n & 2)) return 0;
    r = reader(v); ST[15] = r; if (r) ST[14]++; else ST[13]++;
    return r ? 2 : 0;
}
