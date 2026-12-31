/* keep.c: THE SHADOW MAPS OF THE LAMPS STAY IN THE CHIP AS LONG AS NOTHING IN THEIR LIGHT MOVES.
   The game draws the shadow maps of up to four lamps (1 MB each, 17b0000 to 1baffff) anew in every picture, although nobody else writes there and most lamps show the same things for minutes.
   lk_same is asked before the jump into the finished command list of a lamp is written.  It makes a sum of everything the list is made of
   (record of the lamp, list of things with their entries, places of movable things) and compares it with what was drawn last; bones are relative to the eye, so their places are compared with a tolerance.
   The same as in the last picture = no jump, the map stays.  Before a map is kept for the first time the finished list of the last picture is read:
   its vertex programs may read only the matrix of the lamp, the place of the thing, the size of the mesh, bones and their own fixed numbers (no time, no wind), otherwise it is drawn every time.
   Every map is drawn anew once in 128 pictures anyway, and always when a picture was left out, a new map was loaded or the kind of a thing is not known.
   While something moves in the light of a lamp it is compared only in 2 of 9 pictures (time of the main processor).
   Work memory: LK words 0 switch (0 as the game, 1 keep, 2 keep without the refresh once in 128 pictures: only for tests), 1 lists left out, 2 lists drawn, 3 last reason for drawing (1 other things, 2 turn of the refresh, 3 unknown or too much, 4 list not finished, 5 list may not be kept), 4 last unknown key, 5 number of comparisons, 6 number of lists read, 7 free; from +32 on one block per lamp */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef unsigned long long u64;
#define W ((u32 *)LK)
#define NSET 8                                              /* things with bones for each lamp */
#ifndef NB
#define NB 64                                               /* bones for each lamp */
#endif
#define POOL 0x402000                                       /* command memory of one picture */
struct set { u64 id; u32 nb, at; };                         /* thing with bones: sum of its surfaces and turns, number of bones, first bone in t */
struct look { u64 sum, id; u32 nset, nb; struct set set[NSET]; float t[NB][3]; };
struct slot { u32 pic, ok, list, pool; u64 good, bad; u32 diff, wait; struct look l; };      /* ok: 0 nothing known, 1 drawn, 2 drawn and checked, 3 may not be kept; good, bad = id of the last list that was found right, wrong; diff = pictures in a row that showed something else, wait = pictures without a comparison */
#define SLOT ((struct slot *)(LK + 32))
#define R(a) (*(const volatile u32 *)(a))
static inline u64 add(u64 h, u32 w) { return (h << 11 | h >> 53) + w; }
static inline u64 mix(u64 h) { h ^= h >> 31; h *= 0x9e3779b97f4a7c15ULL; return h ^ h >> 29; }
static inline u64 turn(u64 h) { return h << 11 | h >> 53; }

/* the look of lamp i in this picture; 0 = there is something in it that we do not know */
static u32 look(u32 data, u32 view, u32 i, struct look *l)
{
    const u32 *rec = (const u32 *)(R(view + 1904) + 48 * (25 + i)), *key = (const u32 *)rec[0], *p, *stop; const u64 *q; const float *eye = (const float *)(data + 0x85100);
    u32 n = rec[1], j, k, m, hi, lo, nset = 0, nb = 0, off[NSET]; const u32 pool = R(data + 0xca508); u64 h, sum, id = 1;
    if (n > 600) return 0;
    h = add(add(add(add(add(n, rec[2]), rec[4]), rec[5]), rec[6]), rec[7]);
    q = (const u64 *)(data + 0xf1140 + 464 * i);
    for (j = 0; j < 58; j += 2) h = turn(turn(h) + (j != 50 ? q[j] : q[j] >> 32)) + q[j + 1];      /* word 194 points into the data of this picture */
    sum = mix(h);
    for (stop = key + 2 * n; key != stop; key += 2) {
        hi = key[0]; lo = key[1]; m = hi >> 20 & 15;
        if (key + 8 < stop) __builtin_prefetch((void *)(key[8] >> 22 & 1 ? data + 4 * (key[9] & 0xffff) : data + 0x44000 + 4 * key[9]));
        if (m == 5) {                                                                   /* movable thing without bones: type, surface, turn, place, size, mark */
            p = (const u32 *)(data + 4 * (lo & 0xffff)); h = add(add(add(add(add(hi, lo >> 16), p[0]), p[1]), p[16]), p[17]); id += mix(h);
            h = add(add(add(add(add(add(add(h, p[9]), p[10]), p[11]), p[12]), p[13]), p[14]), p[15]);
        } else if (m == 0 || m == 3) {                                                  /* surfaces of the world; fixed models */
            const u16 *c; p = (const u32 *)(data + 0x44000 + 4 * lo); j = p[0]; if (j > 4000) goto unknown;
            h = add(hi, j); c = (const u16 *)(p + 1); if (m) { h = add(h, p[1]); c += 2; }
            for (; j; j--, c++) h = add(h, *c);
            id += mix(h);
        } else if (m == 7) {                                                            /* thing with bones */
            u32 o, c, x; p = (const u32 *)(data + 4 * (lo & 0xffff)); o = p[0]; c = p[3] >> 16;
            h = mix(add(add(hi, lo >> 16), p[1])); id += h;
            for (x = 0; x < nset && (off[x] != o || l->set[x].nb != c); x++);
            if (x == nset) {
                u64 r = c; float *t = l->t[nb];
                if (nset == NSET || nb + c > NB || c > 122 || !c || o & 127) goto unknown;
                off[x] = o; l->set[x].nb = c; l->set[x].at = nb; nset++; nb += c;
                p = (const u32 *)(pool + 0x379b08 + o / 8 * 9);                         /* commands: 8 rows of 4 numbers in 144 bytes, 3 rows for each bone */
                for (j = 0, k = 0; j < 3 * c; j++, p += 4) {
                    if (!(j & 7)) { if (j) p += 2; if (p[0] != 0x841efc || p[1] != j) goto unknown; p += 2; __builtin_prefetch((void *)(p + 72)); __builtin_prefetch((void *)(p + 104)); }
                    r = add(add(add(r, p[0]), p[1]), p[2]);
                    t[j] = (p[0] | p[1] | p[2]) << 1 ? ((const float *)p)[3] + eye[k] : ((const float *)p)[3];      /* hidden bones are 0 and not relative */
                    k = k == 2 ? 0 : k + 1;
                }
                l->set[x].id = mix(r);
            }
            l->set[x].id += h; continue;
        } else {
unknown:    W[4] = hi; return 0;
        }
        sum += mix(h);
    }
    l->sum = sum; l->id = id; l->nset = nset; l->nb = nb; return 1;
}
/* do both show the same?  Things with bones may stand in another order */
static u32 same(const struct look *a, const struct look *b)
{
    u32 i, j, k, used = 0; union { u32 u; float f; } far, none; far.u = 0x37800000; none.u = 0; __asm__("" : "+m"(far), "+m"(none));    /* 0.0039 squared, 0: not as constants beside the code */
    if (a->sum != b->sum || a->nset != b->nset || a->nb != b->nb) return 0;
    for (i = 0; i < a->nset; i++) {
        for (j = 0; j < b->nset; j++) {
            const float *p = a->t[a->set[i].at], *q = b->t[b->set[j].at]; float d = none.f, x, y, z;
            if (used >> j & 1 || a->set[i].id != b->set[j].id || a->set[i].nb != b->set[j].nb) continue;
            for (k = a->set[i].nb; k; k--, p += 3, q += 3) { x = p[0] - q[0]; y = p[1] - q[1]; z = p[2] - q[2]; d += x * x + y * y + z * z; }
            if (d < far.f) break;                           /* sum of all squares: no bone may be further away than 0.0039 */
        }
        if (j == b->nset) return 0;
        used |= 1 << j;
    }
    return 1;
}
/* does this address lie in the command memory of the picture?  v = address for the chip, main = it means the main memory */
static inline u32 inside(u32 v, u32 main, u32 pool) { return main && v + 0x30000000 - pool < POOL; }
/* the short index lists of the shadows (part cut) lie at the start of the command memory behind this mark: they hang only on things that we compare (index data, placement, lamp), so they are allowed */
static inline u32 shortlist(u32 v, u32 pool) { return R(pool) == 0x53434c31 && R(pool + 4) == 0x5a7e11b0 && v + 0x30000000 - pool < R(pool + 12); }
/* a piece of commands that is called: 0 = its vertex program reads numbers that we do not know */
static u32 piece(u32 a, u32 pool)
{
    u32 rd[16], up[16], w, n, m, j, k, c = 0, b[4], left = 4000;
    for (j = 0; j < 16; j++) rd[j] = 0, up[j] = 0;
    for (j = 372; j < 380; j++) up[j >> 5] |= 1 << (j & 31);
    up[392 >> 5] |= 1 << (392 & 31);
    while (left--) {
        w = R(a); a += 4;
        if (w == 0x20000) break;
        if (w & 0xa0030003) return 0;
        n = w >> 18 & 2047; m = w & 0xfffc;
        if (m == 0xb80) for (j = 0; j < n; j++) {
            b[c++ & 3] = R(a + 4 * j);
            if (!(c & 3) && !(b[3] & 2) && ((b[2] >> 23 & 3) == 3 || (b[2] >> 6 & 3) == 3 || (b[3] >> 21 & 3) == 3)) { k = b[1] >> 12 & 511; rd[k >> 5] |= 1 << (k & 31); }
        }
        if (m == 0x1efc) for (j = R(a), k = (n - 1) / 4; k; k--, j++) if (j < 512) up[j >> 5] |= 1 << (j & 31);
        if (m == 0x8e4 && inside(R(a) & ~3, (R(a) & 3) == 2, pool)) return 0;
        a += 4 * n;
    }
    if (!(left + 1)) return 0;
    for (j = 0; c && j < 16; j++) if (rd[j] & ~up[j]) return 0;
    return 1;
}
/* finished list of the last picture: 1 not finished, 2 may be kept, 3 not */
static u32 check(u32 list, u32 pool)
{
    u32 a = list + 128, w, n, m, j, v, left = 40000;
    if (list - pool >= POOL || R(list) != (0x20000000 | (a - 0x30000000))) return 1;
    while (left--) {
        if (a - pool >= POOL) return 3;
        w = R(a);
        if ((w & 0xe0000003) == 0x20000000) { a = 0x30000000 + (w & 0x1ffffffc); if (a == list + 16) return 2; continue; }
        a += 4; if (!w) continue;
        if ((w & 3) == 2) { if (!piece(0x30000000 + (w & 0x1ffffffc), pool)) return 3; continue; }
        n = w >> 18 & 2047; m = w & 0xfffc;
        if (w & 0xa0030003 || m == 0xb80 || m == 0x1800) return 3;
        v = R(a);
        if (m >= 0x1680 && m < 0x16c0) for (j = 0; j < n; j++) { v = R(a + 4 * j); if (inside(v & 0x7fffffff, v >> 31, pool)) return 3; }
        else if (m == 0x8e4 ? inside(v & ~3, (v & 3) == 2, pool) : m == 0x181c ? inside(v, R(a + 4) & 15, pool) && !shortlist(v, pool) : m >= 0x1a00 && m < 0x1c00 && !(m & 31) && n > 1 && inside(v, (R(a + 4) & 3) == 2, pool)) return 3;
        a += 4 * n;
    }
    return 3;
}
u32 lk_same(u32 data, u32 view, u32 i, u32 buf)
{
    struct slot *s = SLOT + i; struct look l; u32 pic = R(data + 0xca60c), why = 1, j, now; const u32 *p; u32 *q;
    if (W[0] - 1 > 1 || i > 3) { if (i < 4) s->ok = 0; return 0; }
    if (s->pic + 1 != pic) s->ok = s->diff = s->wait = 0, s->good = s->bad = 0;                 /* a picture was left out: nothing is known */
    now = W[0] == 1 && !((pic + 32 * i) & 127);                                                 /* turn of the refresh */
    if (now) s->good = s->bad = 0;
    if (s->wait) s->wait--, s->ok = 0;
    else {
        W[5]++;
        if (!look(data, view, i, &l)) s->ok = 0, s->wait = 7, why = 3;
        else if (s->ok && same(&l, &s->l)) {
            s->diff = 0;
            if (s->ok == 1) {
                if (s->good != l.id) { W[6]++; j = check(s->list, s->pool); if (j == 2) s->good = l.id; if (j == 3) s->bad = l.id; s->ok = j; }
                else s->ok = 2;
            }
            why = s->ok == 1 ? 4 : s->ok == 3 ? 5 : 2;
            if (s->ok == 2 && !now) { s->pic = pic; W[1]++; return 1; }
        } else {
            if (s->ok && ++s->diff > 2) s->wait = 7;                                            /* something moves all the time */
            s->ok = 1; s->l.sum = l.sum; s->l.id = l.id; s->l.nset = l.nset; s->l.nb = l.nb;
            for (j = 0; j < l.nset; j++) s->l.set[j] = l.set[j];
            for (j = 0, p = (const u32 *)l.t, q = (u32 *)s->l.t; j < 3 * l.nb; j++) q[j] = p[j];
            if (s->bad == l.id) s->ok = 3, why = 5;
        }
        if (s->ok == 3) s->wait = 7;
    }
    s->pic = pic; s->list = R(buf + 20); s->pool = R(data + 0xca508); W[2]++; W[3] = why; return 0;
}
