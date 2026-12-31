/* Which bones does a ray need (part bits), and one pose calculation instead of two. Second version of the part attack_fire_pose, takes its place (same five places in the program).
 * What it remembers, the key, the hand-over of both bone sets to the first pose request and the way for inverse kinematics are the same as before (see attack_fire_pose/pose.c):
 * 630100 (all bones with a hit location) and 630d74 (all bones with a collision model for these contents) depend only on the models of the object, the bones they hang on,
 * the hidden parts and the models switched off.
 * New: the old table had one place per hash value. In a horde under fire three pairs of zombie kinds had the same place and threw each other out at every ray, and objects with more
 * than 96 bones (zombies with four and more extra models have 97 to 108) were never kept: a third of all requests was calculated anew, with two walks through all parents each.
 * Now a hash value has a set of WAYS places, found by comparing the whole hash value (tag) first, and objects with up to 128 bones are kept.
 * No global data, no constants outside the code. Any thread may come here: an entry has a version that is odd while it is written, and a result is remembered
 * only when the object was the same in front of the calculation and behind it. The tags are only a hint where to look: the entry itself is always compared.
 * Symbols: WORK = 128 + SETS * WAYS * 132 bytes, zero at the start, starts at a multiple of 128 (16 sets of 4: 8576 bytes). STAT defined: counters. */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
#ifndef SETS
#define SETS 16u                                         /* a power of 2 */
#endif
#define WAYS 4u
#define MM 6u                                            /* most models of an object that is remembered */
#define NP 15u                                           /* words of bone sets in an entry: hit locations + 3 different contents of 3 words, or + 2 of 4 words */
#define BB 128u                                          /* most bones of an object that is remembered (zombies have 67 to 108) */
typedef struct { u32 name, a4[21], bones, a92[7], shapes; } model;                                                                     /* +0, +88, +120 */
typedef struct { u32 a0, a4; const u32 *models; u32 hide[6], a36[23]; u16 dup, a130; u32 off, a136[4]; u16 bones; u8 n; } object;      /* +8, +12, +128, +132, +152, +154 */
typedef struct { u32 ver, dup, off, chk, hide[3], mod[MM]; u16 at[MM]; u8 n, have, next, full; u32 p[NP]; } ent;                       /* 128 bytes, one line. full: sets that contain all parents, bit 7 = hit locations */
typedef struct { u32 on, lock, hits, misses, merged, busy, parents, turn, out, pad[23]; u32 tag[SETS][WAYS]; ent e[SETS][WAYS]; } work;
static inline work *wk(void) { work *t; __asm__("lis %0,WORK@ha\n\taddi %0,%0,WORK@l" : "=b"(t)); return t; }
#define W wk()
extern u32 a68c7cc(const object *o);
extern void a633204(const object *o, u32 *b); extern void o_hit(const object *o, u32 *out); extern void o_geo(const object *o, u32 mask, u32 *out);          /* the originals */
#define C_(x) do { u32 r_; __asm__("\n\t.ifdef STAT\n\tlwz %0,%1\n\taddi %0,%0,1\n\tstw %0,%1\n\t.endif" : "=&b"(r_), "+m"(W->x)); } while (0)
#define sync_() __asm__ volatile("lwsync" ::: "memory")
#define VER(e) (*(const volatile u32 *)&(e)->ver)
static inline u32 take(volatile u32 *l)                    /* never waits: 0 = busy */
{
    u32 o; __asm__ volatile("lwarx %0,0,%1\n cmpwi %0,0\n bne- 1f\n stwcx. %2,0,%1\n bne- 1f\n li %0,1\n isync\n b 2f\n1: li %0,0\n2:" : "=&r"(o) : "b"(l), "r"(1) : "cr0", "memory");
    return o;
}
#define NW(o) ((o)->bones > 96 ? 4u : 3u)                  /* words per bone set */
#define NWE(e) (((const u16 *)&(e)->dup)[0] > 96 ? 4u : 3u)  /* the same out of the entry */
#define NS(nw) ((nw) == 3 ? 3u : 2u)                       /* different contents per entry */
#define H3(o) ((o)->bones > 96 ? (o)->hide[3] : 0)         /* hidden bones 96 to 127 */
#define EH(e) (e)->p[14]                                    /* they stand in the last word of an entry with 4 words per set (14 words are used by the sets) */
/* hash value of an object, 0 = this object goes the original way. The active inverse kinematics is the caller's business */
static inline u32 hash(const object *o)
{
    u32 n = o->n, h; const u32 *m = o->models;
    if (n - 1 >= MM || o->bones > BB) return 0;
    h = o->hide[0] + o->hide[1] + o->hide[2] + H3(o); do h = (h << 3 | h >> 29) + *m++; while (--n);
    h *= 0x85ebca6bu; return h | 1;
}
#define SET(h) ((h) >> 16 & (SETS - 1))
#define ROL(x, k) ((x) << (k) | (x) >> (32 - (k)))
#define CHK(c, m) (ROL(ROL((c) + (m)->name, 7) ^ (m)->bones, 11) + (m)->shapes)      /* the repaired one of attack_fire/pose: no two of the 1884 real models have the same value */
/* 1 = the entry belongs to an object like this one is now */
static __attribute__((noinline)) u32 same(const ent *e, const object *o)
{
    u32 n = o->n, x, c = 0; const u32 *m = o->models, *k = e->mod; const u16 *at = (const u16 *)(m + n), *t = e->at;
    x = (e->n ^ n) | (e->dup ^ ((u32)o->bones << 16 | o->dup)) | (e->off ^ o->off) | (e->hide[0] ^ o->hide[0]) | (e->hide[1] ^ o->hide[1]) | (e->hide[2] ^ o->hide[2]);
    if (o->bones > 96) x |= EH(e) ^ o->hide[3];
    if (x) return 0;
    do { u32 a = *m++; const model *p = (const model *)a; x |= (*k++ ^ a) | (*t++ ^ *at++); c = CHK(c, p); } while (--n);
    return !(x | (c ^ e->chk));
}
/* the entry of this object: 0 = none. *v = its version, read before the comparison; whoever takes something out of it has to look at the version once more afterwards */
static __attribute__((noinline)) const ent *find(const object *o, u32 h, u32 *v)
{
    const u32 *t = W->tag[SET(h)]; const ent *e = W->e[SET(h)]; u32 i = WAYS;
    do { if (*t++ == h) { u32 x = VER(e); sync_(); if (!(x & 1) && same(e, o)) { *v = x; return e; } } e++; } while (--i);
    return 0;
}
/* the key of an object: words 1 to 15, n and the word of the hidden bones from 96 on, the rest of the entry is not touched. n = 0: not to be remembered */
static __attribute__((noinline)) void key(ent *k, const object *o)
{
    u32 n = o->n, i, c = 0, *w = (u32 *)k; const u32 *m = o->models; const u16 *at = (const u16 *)(m + n); for (i = 1; i < 16; i++) w[i] = 0; k->n = 0; if (n - 1 >= MM) return;
    for (i = 0; i < n; i++) { u32 a = m[i]; const model *p = (const model *)a; k->mod[i] = a; k->at[i] = at[i]; c = CHK(c, p); }
    for (i = 0; i < 3; i++) k->hide[i] = o->hide[i];
    k->chk = c; k->n = n; k->dup = (u32)o->bones << 16 | o->dup; k->off = o->off; EH(k) = H3(o);
}
/* k = the key from before the calculation. Another thread may have changed the object meanwhile: then nobody knows to which key the result belongs, it is not remembered */
static __attribute__((noinline)) void store(u32 h, const object *o, u32 mask, const u32 *b, const ent *k)          /* mask 0: hit locations */
{
    u32 i, j, v, w, s = SET(h), nw = NW(o), ns = NS(nw), *q, t[6], f, x, *p; const u32 *r = (const u32 *)k; ent *e;
    for (i = 0; i < 6; i++) t[i] = b[i];
    a633204(o, t); f = 0; for (i = 0; i < 6; i++) f |= i < nw ? t[i] ^ b[i] : t[i]; f = !f;
    sync_(); if (!k->n || !same(k, o)) return;
    if (!take(&W->lock)) { C_(busy); return; }
    for (w = 0; w < WAYS; w++) { x = W->tag[s][w] ^ h; p = (u32 *)&W->e[s][w]; if (!x) { x = W->e[s][w].n ^ k->n; if (nw == 4) x |= EH(&W->e[s][w]) ^ EH(k); for (i = 1; i < 16; i++) x |= p[i] ^ r[i]; if (!x) break; } }
    if (w == WAYS) { for (w = 0; w < WAYS; w++) if (!W->tag[s][w]) break; if (w == WAYS) { w = W->turn++ & (WAYS - 1); C_(out); } x = 1; }          /* a free place, or the places in turn */
    e = &W->e[s][w]; p = (u32 *)e; v = e->ver; e->ver = v + 1; sync_();
    if (x) { for (i = 1; i < 16; i++) p[i] = r[i]; for (i = 0; i < ns; i++) e->p[nw + i * (nw + 1)] = 0; if (nw == 4) EH(e) = EH(k); e->n = k->n; e->have = e->next = e->full = 0; W->tag[s][w] = h; }
    if (mask) { j = e->next; e->next = j == ns - 1 ? 0 : j + 1; q = e->p + nw + j * (nw + 1); *q++ = mask; } else { j = 7; e->have = 1; q = e->p; }
    for (i = 0; i < nw; i++) q[i] = b[i];
    e->full = (e->full & ~(1 << j)) | f << j; C_(misses); sync_(); e->ver = v + 2; sync_(); W->lock = 0;
}
/* mask 0: all bones with a hit location (630100), otherwise the bones with a collision model for these contents (630d74). ik: inverse kinematics is active, the original way */
static __attribute__((noinline)) void look(const object *o, u32 mask, u32 *out, u32 ik)
{
    u32 h = ik ? 0 : hash(o), v, i, nw; const ent *e; ent k;
    if (h && (e = find(o, h, &v))) { const u32 *s = e->p; nw = NWE(e);
        if (mask) { s += nw; i = NS(nw); do { if (*s == mask) break; s += nw + 1; } while (--i); s++; } else i = e->have;
        if (i) { u32 a = s[0], b = s[1], c = s[2], d = nw == 4 ? s[3] : 0; sync_(); if (VER(e) == v) { out[0] = a; out[1] = b; out[2] = c; out[3] = d; out[4] = out[5] = 0; C_(hits); return; } } }
    if (h) { key(&k, o); sync_(); }
    if (mask) o_geo(o, mask, out); else o_hit(o, out);
    if (h) store(h, o, mask, out, &k);
}
/* instead of 630100 */
void pb_hit(const object *o, u32 *out) { look(o, 0, out, a68c7cc(o)); }
/* instead of 630d74 */
void pb_geo(const object *o, u32 mask, u32 *out) { if (mask) look(o, mask, out, a68c7cc(o)); else o_geo(o, mask, out); }
/* in front of the first pose request for an object whose hit locations are asked for next: both together. Server (5efcb4): only for zombies and other actors with the
 * control function 6aee50, that turns the root bone only. Client (191ec8): only for normal zombies */
void pb_both(const object *o, u32 *b)
{
    u32 t[6], i;
    if (a68c7cc(o)) return;
    look(o, 0, t, 0); for (i = 0; i < 6; i++) b[i] |= t[i]; C_(merged);
}
/* client, instead of 633204 at 116a8c: are the parents of these bones there already? Two complete sets are complete together */
void pb_par(const object *o, u32 *b)
{
    u32 h = b[4] | b[5] || a68c7cc(o) ? 0 : hash(o), v; const ent *e;
    if (h && (e = find(o, h, &v))) {
        u32 nw = NWE(e), ns = NS(nw), f = e->full, i, j, k = 0, x, y, hf = f >> 7, w = 0; const u32 *s = e->p + nw + 1;
        for (j = nw; j < 4; j++) w |= b[j];                /* a bone behind the last word that is kept: the original function */
        if (hf) { for (x = 0, j = 0; j < nw; j++) x |= e->p[j] ^ b[j]; k = !x; }
        for (i = 0; i < ns; i++, s += nw + 1, f >>= 1) if (f & 1) { for (x = y = 0, j = 0; j < nw; j++) { x |= s[j] ^ b[j]; y |= (s[j] | (hf ? e->p[j] : 0)) ^ b[j]; } if (!x || !y) k = 1; }
        sync_(); if (k && !w && VER(e) == v) { C_(parents); return; }
    }
    a633204(o, b);
}
