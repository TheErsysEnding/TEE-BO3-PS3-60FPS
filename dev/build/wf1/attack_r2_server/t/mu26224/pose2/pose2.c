/* Which bones does a ray need (part bits), and one pose calculation instead of two. Second version of the part attack_fire_pose, takes its place (same five places in the program).
 * What it remembers, the hand-over of both bone sets to the first pose request and the way for inverse kinematics are the same as before (see attack_fire_pose/pose.c):
 * 630100 (all bones with a hit location) and 630d74 (all bones with a collision model for these contents) depend only on the models of the object, the bones they hang on,
 * the hidden bones and the models switched off. (The handle "dup" belongs to a text that 62ea74 makes out of the models and the bones they hang on.)
 * New: the old table had one place per hash value. In a horde under fire three pairs of zombie kinds had the same place and threw each other out at every ray, and objects with more
 * than 96 bones (zombies with four and more extra models have 97 to 108) were never kept: a third of all requests was calculated anew, with two walks through all parents each.
 * Now a hash value has a set of WAYS places, found by comparing the whole hash value (tag) first, and objects with up to 128 bones are kept.
 * No global data, no constants outside the code. Any thread may come here: an entry has a version that is odd while it is written, and a result is remembered
 * only when the object was the same in front of the calculation and behind it. The tags are only a hint where to look: the entry itself is always compared.
 * attack_r2_server: (1) check value of the models with rotations again, as in the part that is replaced. (2) The key holds the fourth word of hidden bones (96 to 127) of objects with more
 * than 96 bones. (3) What is remembered is calculated from a copy of the object in which the inverse kinematics is switched off (flag 128): when another thread changes the time of the
 * picture between the question of the caller (68c7cc) and the calculation, the original would add bones for the feet, and they would stay in the table for all objects of this kind.
 * Symbols: WORK = 128 + SETS * WAYS * 132 bytes, zero at the start, starts at a multiple of 128 (16 sets of 4: 8576 bytes). STAT defined: counters. */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
#ifndef SETS
#define SETS 16u                                         /* a power of 2 */
#endif
#define WAYS 4u
#define MM 6u                                            /* most models of an object that is remembered */
#define NP 15u                                           /* words of bone sets in an entry: hit locations + 3 different contents of 3 words, or + 2 of 4 words (then the last word is free: hidden bones 96 to 127) */
#define BB 128u                                          /* most bones of an object that is remembered (zombies have 67 to 108) */
typedef struct { u32 name, a4[21], bones, a92[7], shapes; } model;                                                                     /* +0, +88, +120 */
typedef struct { u32 a0, a4; const u32 *models; u32 hide[6], a36[23]; u16 dup, a130; u32 off, a136[4]; u16 bones; u8 n, a155; u16 flags, a158; } object;      /* +8, +12, +128, +132, +152, +154, +156; 160 bytes */
typedef struct { u32 ver, dup, off, chk, hide[3], mod[MM]; u16 at[MM]; u8 n, have, next, full; u32 p[NP]; } ent;                       /* 128 bytes, one line. full: sets that contain all parents, bit 7 = hit locations */
#define HID3(e) (e)->p[NP - 1]                             /* hidden bones 96 to 127, only when an entry has 4 words per set (otherwise the last word of the third set) */
typedef struct { u32 on, lock, hits, misses, merged, busy, parents, turn, out, pad[23]; u32 tag[SETS][WAYS]; ent e[SETS][WAYS]; } work;
static inline work *wk(void) { work *t; __asm__("lis %0,WORK@ha\n\taddi %0,%0,WORK@l" : "=b"(t)); return t; }
#define W wk()
extern u32 a68c7cc(const object *o);
extern void a633204(const object *o, u32 *b); extern void o_hit(const object *o, u32 *out); extern void o_geo(const object *o, u32 mask, u32 *out);          /* the originals */
#define C_(x) do { u32 r_; __asm__("\n\t.ifdef STAT\n\tlwz %0,%1\n\taddi %0,%0,1\n\tstw %0,%1\n\t.endif" : "=&b"(r_), "+m"(W->x)); } while (0)
#define sync_() __asm__ volatile("lwsync" ::: "memory")
#define VER(e) (*(const volatile u32 *)&(e)->ver)
#define HIDE(x) __asm__("" : "+r"(x))                    /* the compiler must not keep the result of a compare with x in a condition register over calls (mfcr is slow) */
static inline u32 take(volatile u32 *l)                    /* never waits: 0 = busy */
{
    u32 o; __asm__ volatile("lwarx %0,0,%1\n cmpwi %0,0\n bne- 1f\n stwcx. %2,0,%1\n bne- 1f\n li %0,1\n isync\n b 2f\n1: li %0,0\n2:" : "=&r"(o) : "b"(l), "r"(1) : "cr0", "memory");
    return o;
}
#define BIG(bones) ((bones) > 96)                          /* 4 words per bone set and HID3, otherwise 3 words */
#define NWE(e) (BIG(((const u16 *)&(e)->dup)[0]) ? 4u : 3u)  /* words per bone set, out of the entry */
#define NS(nw) ((nw) == 3 ? 3u : 2u)                       /* different contents per entry */
/* hash value of an object, 0 = this object goes the original way. The active inverse kinematics is the caller's business */
static inline u32 hash(const object *o)
{
    u32 n = o->n, h, b = o->bones; const u32 *m = o->models;
    if (n - 1 >= MM || b > BB) return 0;
    h = o->hide[0] + o->hide[1] + o->hide[2]; if (BIG(b)) h += o->hide[3];
    do h = (h << 3 | h >> 29) + *m++; while (--n);
    h *= 0x85ebca6bu; return h | 1;
}
#define SET(h) ((h) >> 16 & (SETS - 1))
/* the check value of the models. The models of a new map stand at the same addresses with other contents: then the addresses of name, bone information and shapes are others. Rotations instead
 * of a plain xor: name and bone information lie close together, their xor is a small number and was the same for 1 of 700 pairs of models with the same number of bones (1884 models, now 0 pairs) */
#define ROL(x, k) ((x) << (k) | (x) >> (32 - (k)))
#define CHK(c, m) (ROL(ROL((c) + (m)->name, 7) ^ (m)->bones, 11) + (m)->shapes)
/* 1 = the entry belongs to an object like this one is now */
static __attribute__((noinline)) u32 same(const ent *e, const object *o)
{
    u32 n = o->n, b = o->bones, x, c = 0; const u32 *m = o->models, *k = e->mod; const u16 *at = (const u16 *)(m + n), *t = e->at;
    x = (e->n ^ n) | ((e->dup ^ (b << 16 | o->dup)) >> 16) | (e->off ^ o->off) | (e->hide[0] ^ o->hide[0]) | (e->hide[1] ^ o->hide[1]) | (e->hide[2] ^ o->hide[2]);
    if (x) return 0;
    if (BIG(b)) x = HID3(e) ^ o->hide[3];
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
/* the key of an object: words 1 to 15, n and HID3, the rest of the entry is not touched. n = 0: not to be remembered */
static __attribute__((noinline)) void key(ent *k, const object *o)
{
    u32 n = o->n, i, c = 0, *w = (u32 *)k; const u32 *m = o->models; const u16 *at = (const u16 *)(m + n); for (i = 1; i < 16; i++) w[i] = 0; k->n = 0; if (n - 1 >= MM) return;
    for (i = 0; i < n; i++) { u32 a = m[i]; const model *p = (const model *)a; k->mod[i] = a; k->at[i] = at[i]; c = CHK(c, p); }
    for (i = 0; i < 3; i++) k->hide[i] = o->hide[i];
    HID3(k) = o->hide[3]; k->chk = c; k->n = n; k->dup = (u32)o->bones << 16 | o->dup; k->off = o->off;
}
/* o = the object, c = its copy the result b was calculated from, k = the key of the copy. Another thread may have changed the list of models or the models meanwhile: then nobody knows to which
 * key the result belongs, it is not remembered */
static __attribute__((noinline)) void store(const object *o, const object *c, u32 mask, const u32 *b, const ent *k)          /* mask 0: hit locations */
{
    u32 h = hash(c), i, j, v, w, s = SET(h), big = BIG(c->bones), nw = big ? 4 : 3, ns = NS(nw), *q, t[6], f, x, *p; const u32 *r = (const u32 *)k; ent *e;
    if (!h) return;
    for (f = 0, i = nw; i < 6; i++) f |= b[i];
    if (f) return;                                         /* cannot be: bones behind the last word that is kept */
    for (i = 0; i < 6; i++) t[i] = b[i];
    a633204(c, t); f = 0; for (i = 0; i < 6; i++) f |= t[i] ^ b[i]; f = !f;
    sync_(); if (!same(k, o)) return;
    if (!take(&W->lock)) { C_(busy); return; }
    for (w = 0; w < WAYS; w++) { x = W->tag[s][w] ^ h; if (!x) { e = &W->e[s][w]; p = (u32 *)e; x = e->n ^ k->n; if (big) x |= HID3(e) ^ HID3(k); for (i = 1; i < 16; i++) x |= p[i] ^ r[i]; if (!x) break; } }
    if (w == WAYS) { for (w = 0; w < WAYS; w++) if (!W->tag[s][w]) break; if (w == WAYS) { w = W->turn++ & (WAYS - 1); C_(out); } x = 1; }          /* a free place, or the places in turn */
    e = &W->e[s][w]; p = (u32 *)e; v = e->ver; e->ver = v + 1; sync_();
    if (x) { for (i = 1; i < 16; i++) p[i] = r[i]; for (i = 0; i < ns; i++) e->p[nw + i * (nw + 1)] = 0; if (big) HID3(e) = HID3(k); e->n = k->n; e->have = e->next = e->full = 0; W->tag[s][w] = h; }
    if (mask) { j = e->next; e->next = j == ns - 1 ? 0 : j + 1; q = e->p + nw + j * (nw + 1); *q++ = mask; } else { j = 7; e->have = 1; q = e->p; }
    for (i = 0; i < nw; i++) q[i] = b[i];
    e->full = (e->full & ~(1 << j)) | f << j; C_(misses); sync_(); e->ver = v + 2; sync_(); W->lock = 0;
}
/* not in the table: calculated from a copy of the object without inverse kinematics (the caller has asked 68c7cc, it is not active), so key and result belong together and nothing but the key decides the result */
static __attribute__((noinline)) void miss(const object *o, u32 mask, u32 *out)
{
    object c; ent k; u32 i; const u32 *s = (const u32 *)o; u32 *d = (u32 *)&c; for (i = 0; i < 40; i++) d[i] = s[i];
    c.flags |= 128; key(&k, &c); sync_(); HIDE(mask);
    if (mask) o_geo(&c, mask, out); else o_hit(&c, out);
    if (k.n) store(o, &c, mask, out, &k);
}
/* mask 0: all bones with a hit location (630100), otherwise the bones with a collision model for these contents (630d74). asked: the caller knows already that the inverse kinematics is not
 * active. The question comes behind the hash value: an object that is never remembered (the player has 147 bones and more) is asked once only, by the original function */
static __attribute__((noinline)) void look(const object *o, u32 mask, u32 *out, u32 asked)
{
    u32 h = hash(o), v, i, nw; const ent *e; HIDE(mask);
    if (!h || (!asked && a68c7cc(o))) { if (mask) o_geo(o, mask, out); else o_hit(o, out); return; }
    e = find(o, h, &v); HIDE(mask);
    if (e) { const u32 *s = e->p; nw = NWE(e);
        if (mask) { s += nw; i = NS(nw); do { if (*s == mask) break; s += nw + 1; } while (--i); s++; } else i = e->have;
        if (i) { u32 a = s[0], b = s[1], c = s[2], d = nw == 4 ? s[3] : 0; sync_(); if (VER(e) == v) { out[0] = a; out[1] = b; out[2] = c; out[3] = d; out[4] = out[5] = 0; C_(hits); return; } } }
    miss(o, mask, out);
}
/* instead of 630100 */
void pb_hit(const object *o, u32 *out) { look(o, 0, out, 0); }
/* instead of 630d74 */
void pb_geo(const object *o, u32 mask, u32 *out) { if (mask) look(o, mask, out, 0); else o_geo(o, mask, out); }
/* in front of the first pose request for an object whose hit locations are asked for next: both together. Server (5efcb4): only for zombies and other actors with the
 * control function 6aee50, that turns the root bone only. Client (191ec8): only for normal zombies */
void pb_both(const object *o, u32 *b)
{
    u32 t[6], i;
    if (a68c7cc(o)) return;
    look(o, 0, t, 1); for (i = 0; i < 6; i++) b[i] |= t[i]; C_(merged);
}
/* client, instead of 633204 at 116a8c: are the parents of these bones there already? Two complete sets are complete together */
void pb_par(const object *o, u32 *b)
{
    u32 h = b[4] | b[5] ? 0 : hash(o), v; const ent *e;
    if (h && !a68c7cc(o) && (e = find(o, h, &v))) {
        u32 nw = NWE(e), ns = NS(nw), f = e->full, i, j, k = 0, x, y, hf = f >> 7, w = 0; const u32 *s = e->p + nw + 1;
        for (j = nw; j < 4; j++) w |= b[j];                /* a bone behind the last word that is kept: the original function */
        if (hf) { for (x = 0, j = 0; j < nw; j++) x |= e->p[j] ^ b[j]; k = !x; }
        for (i = 0; i < ns; i++, s += nw + 1, f >>= 1) if (f & 1) { for (x = y = 0, j = 0; j < nw; j++) { x |= s[j] ^ b[j]; y |= (s[j] | (hf ? e->p[j] : 0)) ^ b[j]; } if (!x || !y) k = 1; }
        sync_(); if (k && !w && VER(e) == v) { C_(parents); return; }
    }
    a633204(o, b);
}
