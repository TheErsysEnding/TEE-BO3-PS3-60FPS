/* Ray against one figure (5ef8c0 on the server, 191a78 on the client): is there anything on it that the ray can touch at all?
 * The original asks twice which bones the ray needs, asks twice for the pose, traces the collision models of the bones and then looks at the hit location of every bone. For 2 of 3
 * figures near a ray the answer is "nothing". Here: ONE look into a table (kind of figure = models, bones they hang on, models switched off), the same requests for the pose as before
 * (one for both sets of bones where the part pose does it too), then only the balls around the hit locations and around the collision models (21 of 67 bones of a zombie), eight at a
 * time (balls.S). Nothing touched: the original functions are left out. Otherwise 630ba8 and 630288 do their work (630288 only for the bones whose ball was touched, as the part hit).
 * The balls are larger than those of the original (at least 1/4 unit), so rounding never decides: a ball that the original could touch is always "touched" here.
 * Figures with hidden bones, with more than 192 bones, 6 models or 32 balls and figures with inverse kinematics go the original way.
 * No global data and no constants outside the code; everything that is remembered is checked against the object in every call. */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
#define NK 40u                                           /* kinds */
#define NL 16u                                           /* lists of balls */
#define NP 48u                                           /* groups of four balls, all lists together */
#define NH 512u                                          /* hints: object -> kind */
#define MM 6u                                            /* most models of a figure */
#define BB 192u                                          /* most bones (6 words of bits, as in the original) */
#define MB 32u                                           /* most balls of one list */
#ifndef WAITB
#define WAITB 40000u                                     /* time between two builds: 0.5 ms (79.8 ticks per microsecond) */
#endif
#ifndef WAITF
#define WAITF 79800000u                                  /* time between two times "table full, empty it": 1 s */
#endif
typedef struct { u32 name, a4[4], a20, base, a28[13], piece, contents, bones, box[7], shapes, a124[16]; u8 nb; } model;      /* +24 base pose, +80 pieces, +88 bones, +92 bounds, +120 shapes, +188 number of bones */
typedef struct { u32 a0, a4; const u32 *models; u32 hide[6], a36[2], skel, a48[20]; u16 dup, a130; u32 off, a136[4]; u16 bones; u8 n, b155; } object;     /* +8, +12, +44, +128, +132, +152, +154 */
typedef struct { float s[3], w0, e[3], w1; u32 a32[4]; u32 ignore, mask, flags, prio; } query;                                                            /* +48, +52, +56, +60 */
typedef struct { float x[4], y[4], z[4], r[4]; } group;                                                                     /* 64 bytes */
typedef struct { u16 off[8]; group *g; } round;                                                                             /* 20 bytes. eight balls: 32 * bone, center, limit */
typedef struct { round r[MB / 8]; } list;                                                                                   /* 80 bytes */
typedef struct { u32 ver, dup, off, chk, mod[MM]; u16 at[MM]; u8 n, l, nh, np; u32 all, gmask, bits[6], g[6], flags, pad[3]; } kind;      /* 128 bytes. n: 128 = the hit locations are wanted too, l: number of the list + 1, nh, np: balls of
                                                            the hit locations and (behind them) of the collision models, all: contents of all collision models, g: bones for the contents gmask, flags: 128 = original way, 1 = contents 0 need the root only */
typedef struct { u32 lock, gen, nl, ng, turn, last, lastf, a28, c[24]; u16 tag[NK]; u8 pad[128 - 2 * NK]; u8 hint[NH]; kind k[NK]; list l[NL]; group p[NP]; } work;      /* 128 + 128 + 512 + 5120 + 1280 + 3072 = 10240 bytes */
static inline work *wk(void) { work *t; __asm__("lis %0,WORK@ha\n\taddi %0,%0,WORK@l" : "=b"(t)); return t; }
#define W wk()
extern u32 a68c7cc(const object *o); extern void a630100(const object *o, u32 *b); extern void a630d74(const object *o, u32 mask, u32 *b);
extern void a38bec4(u32 ent, u32 *b); extern void a116a20(u32 cent, const object *o, u32 *b);
extern void a630ba8(const object *o, const float *s, const float *e, u32 mask, float *res); extern void a630288(const object *o, const float *s, const float *e, u32 prio, float *res);
extern void hit_m(const object *o, const float *s, const float *e, u32 prio, float *res, const list *l, const u32 *out, u32 n_gen); extern u32 balls(const float *s, const float *e, u32 sk, const list *l, u32 *out, u32 rounds);
#define C_(i) do { u32 r_; __asm__("\n\t.ifdef STAT\n\tlwz %0,%1\n\taddi %0,%0,1\n\tstw %0,%1\n\t.endif" : "=&b"(r_), "+m"(W->c[i])); } while (0)
#define sync_() __asm__ volatile("lwsync" ::: "memory")
#define VOL(x) (*(const volatile u32 *)&(x))
#define NO __attribute__((noinline))
#define UNL(x) __builtin_expect(!!(x), 0)
#define HIDE(x) __asm__("" : "+r"(x))                      /* the compiler must not remember what it knows about x (it would keep results of compares in slow ways) */
static inline float fl(u32 x) { union { u32 i; float f; } u; __asm__("" : "=r"(u.i) : "0"(x)); return u.f; }                 /* slow: only while building */
static inline u32 now(void) { u32 t; __asm__ volatile("mftb %0" : "=r"(t)); return t; }
static inline u32 take(volatile u32 *l)                    /* never waits: 0 = busy */
{
    u32 o; __asm__ volatile("lwarx %0,0,%1\n cmpwi %0,0\n bne- 1f\n stwcx. %2,0,%1\n bne- 1f\n li %0,1\n isync\n b 2f\n1: li %0,0\n2:" : "=&r"(o) : "b"(l), "r"(1) : "cr0", "memory");
    return o;
}
/* check value: where the bones and shapes of the models lie, two numbers of their bounds (all in one place of the model, so one cache line), and the collision world of the map: a new map has other models at the same addresses.
 * The address of the bones alone tells all 1884 models of a map apart */
#define ROL(x, k) ((x) << (k) | (x) >> (32 - (k)))
static inline u32 map(void) { const u32 *c = *(const u32 **)0xe138d0u; return c[21] * 0x9e37u + c[22]; }                     /* number and place of the static models */
#define CHK(c, m) (ROL(ROL(ROL((c) + (m)->bones, 7) ^ (m)->shapes, 11) + (m)->box[1], 5) ^ (m)->box[5])
static inline u32 same(const kind *e, const object *o, u32 hits)
{
    u32 n = o->n, x, c; const u32 *m = o->models, *k = e->mod; const u16 *at = (const u16 *)(m + n), *t = e->at;
    x = (e->n ^ (n | hits << 7)) | (e->dup ^ ((u32)o->bones << 16 | o->dup)) | (e->off ^ o->off);
    if (x) return 0;
    c = map(); do { u32 a = *m++; const model *p = (const model *)a; x |= (*k++ ^ a) | (*t++ ^ *at++); c = CHK(c, p); } while (--n);
    return !(x | (c ^ e->chk));
}
static NO u32 same_(const kind *e, const object *o, u32 hits) { return !(o->hide[0] | o->hide[1] | o->hide[2] | o->hide[3] | o->hide[4] | o->hide[5]) && same(e, o, hits); }
static inline u32 mark(const object *o, u32 hits) { u32 h = o->off + hits, n = o->n; const u32 *m = o->models; do h = ROL(h, 3) + *m++; while (--n); h *= 0x85ebca6bu; return h >> 17 | 0x8000; }
typedef struct { u32 i[MB]; float x[MB], y[MB], z[MB], r[MB]; u32 n; } heap;
static inline void put(heap *b, u32 i, float x, float y, float z, float r) { u32 n = b->n; if (n < MB) { b->i[n] = 32 * i; b->x[n] = x; b->y[n] = y; b->z[n] = z; b->r[n] = r; } b->n = n + 1; }
/* a list of balls into the table (the lock is held): number + 1, 0 = no room. The balls of all zombies are the same, only the numbers of the bones and the collision models (helmet) differ */
static NO u32 keep(work *w, heap *b)
{
    list t; u32 i, j, n = b->n, r, k; const u32 *a = (const u32 *)&t;
    for (i = 0; i < sizeof(list) / 4; i++) ((u32 *)&t)[i] = 0;
    for (i = 0; i < MB / 8; i++) t.r[i].g = w->p;                                           /* never 0: a reader may still count the rounds of the old list while this one is written over it (it sees the new generation afterwards) */
    for (r = 0; 8 * r < n; r++) {
        group g[2]; const u32 *c = (const u32 *)g;
        for (i = 0; i < 8; i++) { group *q = &g[i >> 2]; u32 l = i & 3, m = 8 * r + i; if (m < n) { t.r[r].off[i] = b->i[m]; q->x[l] = b->x[m]; q->y[l] = b->y[m]; q->z[l] = b->z[m]; q->r[l] = b->r[m]; } else { q->x[l] = q->y[l] = q->z[l] = fl(0); q->r[l] = fl(0xbf800000); } }
        for (k = 0; k < w->ng; k += 2) { const u32 *p = (const u32 *)&w->p[k]; for (j = 0; j < 32 && p[j] == c[j]; j++); if (j == 32) break; }
        if (k == w->ng) { if (k + 2 > NP) return 0; for (j = 0; j < 32; j++) ((u32 *)&w->p[k])[j] = c[j]; w->ng = k + 2; }
        t.r[r].g = &w->p[k];
    }
    for (k = 0; k < w->nl; k++) { const u32 *p = (const u32 *)&w->l[k]; for (j = 0; j < sizeof(list) / 4 && p[j] == a[j]; j++); if (j == sizeof(list) / 4) return k + 1; }
    if (k == NL) return 0;
    for (j = 0; j < sizeof(list) / 4; j++) ((u32 *)&w->l[k])[j] = a[j];
    w->nl = k + 1; return k + 1;
}
/* a figure of a kind that is not in the table: collect everything and remember it */
static NO void build(const object *o, u32 mask, u32 hits, u32 tg, u8 *hint)
{
    kind t, *e; heap h; u32 b[6], i, j, n = o->n, g0, all = 0, ok = 1; work *w = W; const u32 *m = o->models; const u16 *at = (const u16 *)(m + n); u32 c = map();
    for (i = 0; i < 32; i++) ((u32 *)&t)[i] = 0;
    for (i = 0; i < n; i++) { t.mod[i] = m[i]; t.at[i] = at[i]; c = CHK(c, (const model *)m[i]); }
    t.chk = c; t.n = n | hits << 7; t.dup = (u32)o->bones << 16 | o->dup; t.off = o->off; sync_();
    h.n = 0;
    if (hits) for (i = g0 = 0; i < n; i++) {                                                /* 630100: the bones with a hit location */
        const model *p = (const model *)t.mod[i]; u32 nb = p->nb, q = p->bones;
        if (!(t.off >> i & 1)) for (j = 0; j < nb; j++, q += 44) {
            float r2 = *(float *)(q + 36); if (*(u32 *)(q + 36) && !(r2 < fl(0x40800000))) put(&h, g0 + j, *(float *)(q + 24), *(float *)(q + 28), *(float *)(q + 32), r2 + r2 * fl(0x3d800000) + fl(0x3f880000));      /* (r + 1/4)^2 <= r^2 * 17/16 + 17/16 */
        }
        g0 += nb;
    }
    t.nh = h.n;
    for (i = g0 = 0; i < n; i++) {                                                          /* 640708: the bones with a collision model */
        const model *p = (const model *)t.mod[i]; u32 sh = p->shapes;
        if (sh && !(*(float *)(sh + 40) <= fl(0))) {
            u32 nl = *(u8 *)(sh + 32), l, pr = *(u32 *)(sh + 72), a = p->piece;
            for (l = 0; l < nl; l++, pr += 112) { u32 np = *(u8 *)(pr + 21);
                for (j = 0; j < np; j++, a += 36) {
                    u32 lb = *(u32 *)(a + 24); const float *q = (const float *)(p->base + 32 * lb), *v = (const float *)a; float hf = fl(0x3f000000), x, y, z, dx, dy, dz, ux, uy, uz, r2, sc = q[7];
                    if (lb >= p->nb) { ok = 0; continue; }
                    all |= *(u32 *)(a + 28);
                    x = (v[0] + v[3]) * hf - q[4]; y = (v[1] + v[4]) * hf - q[5]; z = (v[2] + v[5]) * hf - q[6]; dx = (v[3] - v[0]) * hf; dy = (v[4] - v[1]) * hf; dz = (v[5] - v[2]) * hf; r2 = dx * dx + dy * dy + dz * dz;
                    /* seen from the bone: v + sc * (q x (q x v) - w * (q x v)) */
                    ux = q[1] * z - q[2] * y - q[3] * x; uy = q[2] * x - q[0] * z - q[3] * y; uz = q[0] * y - q[1] * x - q[3] * z;
                    put(&h, g0 + lb, x + sc * (q[1] * uz - q[2] * uy), y + sc * (q[2] * ux - q[0] * uz), z + sc * (q[0] * uy - q[1] * ux), r2 + r2 * fl(0x3d800000) + fl(0x41880000));     /* (r + 1)^2 <= r^2 * 17/16 + 17 */
                }
            }
        }
        g0 += p->nb;
    }
    if (g0 != o->bones || g0 > BB || h.n > MB) ok = 0;
    t.np = h.n - t.nh; t.all = all; t.gmask = mask & all;
    a630100(o, b); for (i = 0; i < 6; i++) t.bits[i] = b[i];
    a630d74(o, 0, b); if (b[0] == 0x80000000u && !(b[1] | b[2] | b[3] | b[4] | b[5])) t.flags = 1;
    a630d74(o, mask, b); for (i = 0; i < 6; i++) t.g[i] = b[i];
    sync_(); if (!same_(&t, o, hits)) return;                                               /* somebody changed the object meanwhile */
    if (!take(&w->lock)) { C_(5); return; }
    if (ok && h.n) for (i = 0; i < 2; i++) {
        t.l = keep(w, &h); if (t.l) break;
        if (i || now() - w->lastf < WAITF) { ok = 0; break; }
        w->lastf = now(); w->gen++; sync_(); for (j = 0; j < NK; j++) { w->tag[j] = 0; w->k[j].ver++; sync_(); w->k[j].n = 0; sync_(); w->k[j].ver++; } w->nl = w->ng = 0; C_(6); sync_(); w->gen++; sync_();      /* the table is full (other map): empty it */
    }
    if (!ok) t.flags = 128;
    for (i = 0; i < NK && w->tag[i]; i++); if (i == NK) { C_(8); i = w->turn; w->turn = i + 1 < NK ? i + 1 : 0; } e = &w->k[i];
    j = e->ver; e->ver = j + 1; sync_(); t.ver = j + 1; for (j = 1; j < 32; j++) ((u32 *)e)[j] = ((u32 *)&t)[j]; w->tag[i] = tg; *hint = i; sync_(); e->ver = t.ver + 1; sync_(); w->lock = 0; C_(4);
}
/* the hint of the object was wrong: search the kind, or make it (then this figure goes the original way once more) */
static NO kind *find(const object *o, u32 mask, u32 hits, u8 *hint)
{
    work *w = W; u32 tg = mark(o, hits), i, t; const u16 *p = w->tag;
    for (i = 0; i < NK; i++) if (*p++ == tg && same_(&w->k[i], o, hits)) { *hint = i; C_(7); return &w->k[i]; }
    t = now(); if (t - w->last < WAITB) { C_(9); return 0; }                                /* more kinds than places: not the whole time busy with this */
    w->last = t; build(o, mask, hits, tg, hint); return 0;
}
/* the same kind with other contents of the ray */
static NO void more(kind *e, const object *o, u32 mask, u32 hits)
{
    u32 b[6], i; kind t; u32 v = VOL(e->ver); work *w = W; i = now(); if (i - w->last < WAITB) return;
    w->last = i; sync_(); for (i = 0; i < 32; i++) ((u32 *)&t)[i] = ((u32 *)e)[i]; sync_(); if (v & 1 || VOL(e->ver) != v || !same_(&t, o, hits)) return;
    a630d74(o, mask, b); sync_(); if (!same_(&t, o, hits)) return;
    if (!take(&w->lock)) { C_(5); return; }
    if (e->ver == v) { e->ver = v + 1; sync_(); e->gmask = mask & t.all; for (i = 0; i < 6; i++) e->g[i] = b[i]; sync_(); e->ver = v + 2; C_(10); }
    sync_(); w->lock = 0;
}
static inline __attribute__((always_inline)) void ask(const object *o, u32 ent, u32 *b, u32 server) { if (server) a38bec4(ent, b); else a116a20(ent, o, b); }
/* s, e: the ray as the bones see it (server: seen from the figure), r1, r2: the results of the collision models and of the hit locations; the fraction that a hit has to beat stands in r1[0].
 * mode: 1 = server, 2 = the hit locations are wanted too, 4 = both sets of bones may be asked for at once.
 * 0 = the ray touches nothing on this figure, 1 = the original way from the start, 2 = r1 and r2 are finished */
u32 fg_test(const object *o, const query *q, u32 ent, const float *s, const float *e, float *r1, float *r2, u32 mode)
{
    work *w = W; kind *k; const list *l; u32 n = o->n, v, gen, i, mask, sk, a = 0, b = 0, hits = mode >> 1 & 1, nh, np, tot, rounds, need[6], b2[6], out[MB] __attribute__((aligned(16))); u8 *hint;
    if (UNL(n - 1 >= MM || (o->hide[0] | o->hide[1] | o->hide[2] | o->hide[3] | o->hide[4] | o->hide[5]))) return 1;
    if (UNL(a68c7cc(o))) return 1;
    hint = &w->hint[(((u32)o - 0x22ce060u) >> 5) * 0xcccccccdu & (NH - 1)]; k = &w->k[*hint]; gen = VOL(w->gen); v = VOL(k->ver); sync_();
    if (UNL(v & 1 || !same(k, o, hits))) { k = find(o, q->mask, hits, hint); if (!k) return 1; v = VOL(k->ver); sync_(); if (v & 1 || !same_(k, o, hits)) return 1; }
    mask = q->mask & k->all; n = k->flags; if (UNL((gen & 1) | (n & 128))) return 1;
    if (mask == k->gmask) { need[0] = k->g[0]; need[1] = k->g[1]; need[2] = k->g[2]; need[3] = k->g[3]; need[4] = k->g[4]; need[5] = k->g[5]; }
    else { if (mask || !(n & 1)) { more(k, o, q->mask, hits); return 1; } need[0] = 0x80000000u; need[1] = need[2] = need[3] = need[4] = need[5] = 0; }
    HIDE(mode); if (mode & 4) { need[0] |= k->bits[0]; need[1] |= k->bits[1]; need[2] |= k->bits[2]; need[3] |= k->bits[3]; need[4] |= k->bits[4]; need[5] |= k->bits[5]; }
    else if (hits) { b2[0] = k->bits[0]; b2[1] = k->bits[1]; b2[2] = k->bits[2]; b2[3] = k->bits[3]; b2[4] = k->bits[4]; b2[5] = k->bits[5]; }
    n = k->l; l = &w->l[n - 1]; nh = k->nh; tot = k->np; np = mask ? tot : 0;
    sync_(); if (UNL(VOL(k->ver) != v)) return 1;                                           /* nothing is read out of the entry behind this line */
    rounds = (nh + tot + 7) >> 3; sk = o->skel;
    if (sk && n) { const round *p = l->r; u32 j = rounds; do { u32 x = p->off[0], y = p->off[2], z = p->off[4], t = p->off[6]; p++; __asm__ volatile("dcbt %0,%1\n\tdcbt %0,%2\n\tdcbt %0,%3\n\tdcbt %0,%4" :: "b"(sk), "r"(x), "r"(y), "r"(z), "r"(t)); } while (--j); }
    HIDE(mode); ask(o, ent, need, mode & 1); HIDE(mode);
    r2[0] = r1[0]; sk = o->skel;
    if (!(mode & 4) && hits) { HIDE(np); if (np) { a630ba8(o, s, e, q->mask, r1); np = 0; b = 2; } HIDE(mode); ask(o, ent, b2, mode & 1); sk = o->skel; }      /* the original order: collision models between the two requests */
    HIDE(sk); if (UNL(!sk)) return b;
    HIDE(n); if (n && balls(s, e, sk, l, out, rounds)) {
        const u32 *p = out; for (i = nh; i; i--) if (!*p++) { a = 1; break; }
        p = out + nh; for (i = np; i; i--) if (!*p++) { b |= 1; break; }
    }
    sync_(); if (UNL(VOL(w->gen) != gen)) { a = nh ? 2 : 0; b |= np ? 1 : 0; }             /* the lists were made anew meanwhile: the original functions decide everything */
    if (b & 1) { C_(3); a630ba8(o, s, e, q->mask, r1); }
    if (a) { C_(2); if (UNL(a == 2)) a630288(o, s, e, q->prio, r2); else hit_m(o, s, e, q->prio, r2, l, out, nh | gen << 8); }
    HIDE(a); if (a | b) return 2;
    C_(1); return 0;
}
