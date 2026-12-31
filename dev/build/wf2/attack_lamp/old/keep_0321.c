/* keep.c: THE SHADOW MAPS OF THE LAMPS STAY IN THE CHIP AS LONG AS NOTHING IN THEIR LIGHT MOVES.   (idea and first form: sim; this form: attack_lamp, corrected)
   The game draws the shadow maps of up to four lamps (1 MB each, 17b0000 to 1baffff) anew in every picture, although nobody else writes there and most lamps show the same things for minutes.
   lk_same is asked before the jump into the finished command list of a lamp is written.  It makes a sum of everything the list is made of
   (record of the lamp, list of things with their entries, places of movable things with all their rigid parts) and compares it with what was drawn last; bones are relative to the eye, so their places are compared with a tolerance.
   The same as in the last drawing = no jump, the map stays (the clearing of the map stands in the same list and is left out with it).
   A map is trusted only after the finished list of its drawing was read from the first to the last command:
     its vertex programs may read only the matrix of the lamp, the place of the thing, the size of the mesh, bones and their own fixed numbers (no time, no wind); no pixel program, picture or index list that is made anew in every picture;
     the list must be complete (it is cut short when the command memory of the picture is full); its memory must still belong to its picture (the main processor fills the same memory again two pictures later: number and piece counter are looked at before and after reading).
     When the memory of the last list is already in use again, the list of this picture is read instead (if its job is finished) and then drawn.
   16 pictures after its drawing and then once in 64 pictures the finished list is read again and a sum of its commands is compared with the one of the drawing (textures and meshes that arrive later, everything that the look does not see).  Never more than two lists are read in a picture.
   Every map is drawn anew once in 128 pictures anyway, and always when a picture was left out, a new map was loaded or the kind of a thing is not known.
   While something moves in the light of a lamp it is compared only in 2 of 9 pictures (time of the main processor).
   Work memory: LK words 0 switch (0 as the game, 1 keep, 2 keep without the drawing once in 128 pictures: only for tests), 1 maps kept, 2 maps drawn, 3 last reason for drawing (1 other things, 2 turn of the refresh, 3 unknown or too much, 4 drawing not verified yet, 5 may not be kept, 6 commands changed),
   4 last unknown key, 5 number of comparisons, 6 number of lists read, 7 picture in which a list was read last (inverted: the list of a kept map); from +32 on one block per lamp */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef unsigned long long u64;
#define W ((u32 *)LK)
#define NSET 8                                              /* things with bones for each lamp */
#ifndef NB
#define NB 64                                               /* bones for each lamp */
#endif
#define POOL 0x402000                                       /* command memory of one picture */
#define BONES 0x379b00                                      /* in it: from here on the bones, as commands */
#define EVERY 64                                            /* pictures between two readings of the list of a kept map */
#define FIRST 16                                            /* pictures between its drawing and the first of these readings */
struct set { u64 id; u32 nb, at; };                         /* thing with bones: sum of its surfaces and turns, number of bones, first bone in t */
struct look { u64 sum, id; u32 nset, nb; struct set set[NSET]; float t[NB][3]; };
struct slot {
    u32 pic, ok;                                            /* number of the last picture; 0 nothing known, 1 drawn in the last picture, its list was not read yet, 2 the map is right, 3 may not be kept */
    u32 list, pool, data;                                   /* finished list of the last picture, its command memory, its block */
    u32 age, diff, wait;                                    /* pictures since the list was read; pictures in a row that showed something else; pictures without a comparison */
    u64 sig, bad;                                           /* sum of the commands of the map; id of the last things that may not be kept */
    u32 cnt[4];                                             /* only for looking at: no list could be read, other commands, read before the drawing, list without a place in the memory */
    struct look l;                                          /* what the map in the chip shows */
};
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
    h = add(add(add(add(add(add(n, rec[2]), rec[4]), rec[5]), rec[6]), rec[7]), rec[8]);       /* number of things, place of the lamp, a switch of the job */
    q = (const u64 *)(data + 0xf1140 + 464 * i);
    for (j = 0; j < 58; j += 2) h = turn(turn(h) + (j != 50 ? q[j] : q[j] >> 32)) + q[j + 1];      /* word 194 points into the data of this picture */
    sum = mix(h);
    for (stop = key + 2 * n; key != stop; key += 2) {
        hi = key[0]; lo = key[1]; m = hi >> 20 & 15;
        if (key + 8 < stop) __builtin_prefetch((void *)(key[8] >> 22 & 1 ? data + 4 * (key[9] & 0xffff) : data + 0x44000 + 4 * key[9]));
        if (m == 5) {                                                                   /* movable thing of 1 to 200 rigid parts: word 0 = -16 - number of parts, surface; for each part turn, place, size, range */
            p = (const u32 *)(data + 4 * (lo & 0xffff)); k = -16 - p[0]; if (k - 1 > 199) goto unknown;
            h = mix(add(add(add(hi, lo >> 16), p[0]), p[1])); id += h;
            for (p += 9; k; k--, p += 9) { h = mix(h); for (j = 0; j < 9; j++) h = add(h, p[j]); }
        } else if (m == 0 || m == 3) {                                                  /* surfaces of the world; fixed models: a chain of blocks (how many, for models the surface, the numbers, one word that does not matter), 0 ends it */
            p = (const u32 *)(data + 0x44000 + 4 * lo); h = hi;
            for (k = 0; (j = p[0]) != 0; k++) {
                const u16 *c = (const u16 *)(p + 1); if (j > 4000 || k > 200) goto unknown;
                h = add(mix(h), j); if (m) { h = add(h, p[1]); c += 2; p++; }
                p += 2 + (j + 1) / 2;
                for (; j; j--, c++) { h = add(h, *c); if (!(j & 31)) h = mix(h); }
            }
            id += mix(h);
        } else if (m == 7) {                                                            /* thing with bones */
            u32 o, c, x; p = (const u32 *)(data + 4 * (lo & 0xffff)); o = p[0]; c = p[3] >> 16;
            h = mix(add(add(hi, lo >> 16), p[1])); id += h;
            for (x = 0; x < nset && (off[x] != o || l->set[x].nb != c); x++);
            if (x == nset) {
                u64 r = c; float *t = l->t[nb];
                if (nset == NSET || nb + c > NB || c > 122 || !c || o & 127) goto unknown;
                off[x] = o; l->set[x].nb = c; l->set[x].at = nb; nset++; nb += c;
                p = (const u32 *)(pool + BONES + 8 + o / 8 * 9);                        /* commands: 8 rows of 4 numbers in 144 bytes, 3 rows for each bone */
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
/* do both show the same?  Things with bones may stand in another order; no bone may be further away than 0.0039 in any direction (a number that is no number counts as far away) */
static u32 same(const struct look *a, const struct look *b)
{
    u32 i, j, k, used = 0; union { u32 u; float f; } far, none, one; far.u = 0x3b800000; none.u = 0; one.u = 0x3f800000; __asm__("" : "+m"(far), "+m"(none), "+m"(one));    /* not as constants beside the code */
    if (a->sum != b->sum || a->nset != b->nset || a->nb != b->nb) return 0;
    for (i = 0; i < a->nset; i++) {
        for (j = 0; j < b->nset; j++) {
            const float *p = a->t[a->set[i].at], *q = b->t[b->set[j].at]; float d = none.f, x; const float f = far.f, o = one.f;
            if (used >> j & 1 || a->set[i].id != b->set[j].id || a->set[i].nb != b->set[j].nb) continue;
            for (k = 3 * a->set[i].nb; k; k--, p++, q++) { x = f - __builtin_fabsf(*p - *q); __asm__("fsel %0,%1,%2,%3" : "=f"(d) : "f"(x), "f"(d), "f"(o)); }
            if (d < f) break;
        }
        if (j == b->nset) return 0;
        used |= 1 << j;
    }
    return 1;
}
/* does this address lie in the command memory of one of the two picture blocks (po = their beginnings)?  v = address for the chip, main = it means the main memory */
static inline u32 inside(u32 v, u32 main, const u32 *po) { v += 0x30000000; return !main ? 0 : v - po[0] < POOL ? po[0] : v - po[1] < POOL ? po[1] : 0; }
/* the short index lists of the shadows (part cut) lie at the start of both command memories behind this mark, every picture may use all of them: they hang only on things that we compare (index data, placement, lamp), so they are allowed */
static inline u32 shortlist(u32 v, u32 p) { return R(p) == 0x53434c31 && R(p + 4) == 0x5a7e11b0 && v + 0x30000000 - p < R(p + 12); }
/* a pixel program that the game makes anew in every picture (material numbers that change, for example things that dissolve): rings of the job r_shaderpatch in the chip's memory, dfa0000 and e3a0000, 148000 each */
static inline u32 fresh(u32 v, const u32 *po) { return inside(v & ~3, (v & 3) == 2, po) || ((v & 3) == 1 && (v - 0xdfa0000 < 0x148000 || v - 0xe3a0000 < 0x148000)); }
/* a piece of commands that is called: 0 = its vertex program reads numbers that we do not know */
static u32 piece(u32 a, const u32 *po)
{
    u32 rd[16], up[16], w, n, m, j, k, c = 0, b[4], left = 4000;
    for (j = 0; j < 16; j++) rd[j] = 0, up[j] = 0;
    for (j = 372; j < 380; j++) up[j >> 5] |= 1 << (j & 31);
    up[392 >> 5] |= 1 << (392 & 31);
    while (left--) {
        if (a - 0x30000000 > 0x9ef0000) return 0;                                       /* the game's memory ends at 39f00000 */
        w = R(a); a += 4;
        if (w == 0x20000) break;
        if (w & 0xa0030003) return 0;
        n = w >> 18 & 2047; m = w & 0xfffc;
        if (m == 0xb80) for (j = 0; j < n; j++) {
            b[c++ & 3] = R(a + 4 * j);
            if (!(c & 3) && !(b[3] & 2) && ((b[2] >> 23 & 3) == 3 || (b[2] >> 6 & 3) == 3 || (b[3] >> 21 & 3) == 3)) { k = b[1] >> 12 & 511; rd[k >> 5] |= 1 << (k & 31); }
        }
        if (m == 0x1efc) for (j = R(a), k = (n - 1) / 4; k; k--, j++) if (j < 512) up[j >> 5] |= 1 << (j & 31);
        if (m == 0x8e4 && fresh(R(a), po)) return 0;
        a += 4 * n;
    }
    if (!(left + 1)) return 0;
    for (j = 0; c && j < 16; j++) if (rd[j] & ~up[j]) return 0;
    return 1;
}
/* does the memory still hold the finished list of picture no?  The new picture writes its number into the block (+ca60c) first, then sets the counter of the command memory back (+da268), then gives out pieces from the start on */
static u32 there(u32 list, u32 data, u32 pool, u32 no)
{
    return list - pool < POOL && R(list) == (0x20000000 | (list + 128 - 0x30000000)) && R(list + 12) == no && (R(data + 0xca60c) == no || R(data + 0xda268) <= list - pool);
}
/* reads the finished list of picture no: 1 not now (not finished, memory in use again, cut short), 2 may be kept, 3 not, 4 as 2, but perhaps cut short; *sig = sum of its commands
   (without the numbers that no allowed program reads, the bones and the places of the short index lists; things in another order give the same sum); first = also look into the vertex programs */
static u32 finished(u32 list, u32 data, u32 pool, u32 no, u64 *sig, u32 first)
{
    u32 a = list + 128, from = list, w, n, m, j, v, left = 40000, k = 3, cut = 0, p0 = 0, p1 = 0; u64 h = 1, sum = 0, at = 0;
    const u32 po[2] = { R(0x1997400 + 0xca508), R(0x1a8ac80 + 0xca508) };
    if (!there(list, data, pool, no)) return 1;
    __asm__ volatile("lwsync" : : : "memory");
    while (left--) {
        if (a - pool >= POOL) break;
        w = R(a); __builtin_prefetch((void *)(a + 384));
        if ((w & 0xe0000003) == 0x20000000) { v = 0x30000000 + (w & 0x1ffffffc); if (v == list + 16) { k = 2; break; } a = from = v; continue; }
        a += 4; if (!w) continue;
        if ((w & 3) == 2) {
            v = 0x30000000 + (w & 0x1ffffffc);
            if (v - pool - BONES < POOL - BONES) { at = 0; h = add(h, 2); continue; }   /* bones: their placement is the eye; both are compared in look */
            if (inside(v - 0x30000000, 1, po)) break;
            if (first && v != p0 && v != p1) { if (!piece(v, po)) break; p1 = p0; p0 = v; }
            h = add(h, w); continue;
        }
        n = w >> 18 & 2047; m = w & 0xfffc;
        if (w & 0xa0030003 || m == 0xb80 || m == 0x1800) break;
        v = R(a);
        if (m == 0x1efc) {
            if (v == 376) { sum += mix(at); at = 3; for (j = 1; j < n; j++) at = add(at, R(a + 4 * j)); h = add(h, v); }        /* place of a thing: summed on its own, things with the same mesh change their order from picture to picture */
            else if (v - 372 < 8 || v == 392) for (j = 0; j < n; j++) h = add(h, R(a + 4 * j));
            else h = add(h, v);
            a += 4 * n; continue;
        }
        if (m >= 0x1680 && m < 0x16c0) { for (j = 0; j < n; j++) { v = R(a + 4 * j); if (inside(v & 0x7fffffff, v >> 31, po)) break; } if (j < n) break; }
        else if (m == 0x8e4) { if (fresh(v, po)) break; }
        else if (m == 0x181c) { h = mix(h); cut = 0; if ((j = inside(v, R(a + 4) & 15, po))) { if (!shortlist(v, j)) break; cut = 1; a += 4 * n; continue; } }
        else if (m == 0x1824) { if (cut) { a += 4 * n; continue; } }
        else if (((m >= 0x1a00 && m < 0x1c00) || (m >= 0x900 && m < 0x980)) && !(m & 31) && n > 1 && inside(v, (R(a + 4) & 3) == 2, po)) break;
        for (h = add(h, w), j = 0; j < n; j++) h = add(h, R(a + 4 * j));
        a += 4 * n;
        if (m == 0x1808 && !v) sum += mix(h), h = 1;                                    /* end of a draw */
    }
    if (k == 2) {                                                                       /* was there room for all of it?  Without room the list ends in front of the draw that did not fit */
        w = R(data + 0xda268); __asm__ volatile("lwsync" : : : "memory");
        if (R(data + 0xca60c) == no) { if (w > R(0x1b7e508)) return 1; }                /* the counter of its picture is still there: it is above the end of the memory when anybody got no room */
        else if (((a - from) & 0x3fff) > 0x2ff0) k = 4;                                   /* less than 4 KB (more than the largest draw needs) before the end of a piece of 16 KB: perhaps */
    }
    __asm__ volatile("lwsync" : : : "memory");
    if (!there(list, data, pool, no)) return 1;
    *sig = sum + mix(h) + mix(at); return k;
}
u32 lk_same(u32 data, u32 view, u32 i, u32 buf)
{
    struct slot *s = SLOT + i; struct look l; u64 sig = 0; const u32 *p; u32 *q;
    u32 pic = R(data + 0xca60c), list = R(buf + 20), pool = R(data + 0xca508), ok = 0, keep = 0, mine = 0, why = 1, j, k = 0;
    if (W[0] - 1 > 1 || i > 3) { if (i < 4) s->ok = 0; return 0; }
    if (s->pic + 1 != pic) s->ok = s->diff = s->wait = 0, s->sig = s->bad = 0;                  /* a picture was left out: nothing is known */
    if (s->wait) s->wait--;
    else {
        const u32 turn = W[0] == 1 && !((pic + 32 * i) & 127);                                  /* turn of the refresh */
        if (turn) s->bad = 0;
        W[5]++;
        if (!look(data, view, i, &l)) s->wait = 7, why = 3;
        else if (s->ok && same(&l, &s->l)) {
            ok = s->ok; s->diff = 0;
            if (ok == 1 ? W[7] != pic : ok == 2 && ++s->age >= EVERY && W[7] != pic && W[7] != ~pic) {      /* in one picture: one list of a new drawing, before it perhaps one of a kept map */
                k = finished(s->list, s->data, s->pool, pic - 1, &sig, ok == 1);
                if (k == 1) mine = 1, k = finished(list, data, pool, pic, &sig, ok == 1);
                if (k == 1) s->cnt[0]++; else W[6]++, W[7] = ok == 1 ? pic : ~pic;
            } else if (ok == 1) k = 1;
            if (ok == 1) {
                why = 4;
                j = EVERY - FIRST + 2 * i;                                              /* not all lamps in the same picture */
                if (k == 4) { if (s->sig == sig) k = 2, j = EVERY - 4; else s->sig = sig; }     /* perhaps cut short: right when another list was the same; looked at again soon */
                if (k == 2) ok = 2, keep = !mine, s->sig = sig, s->age = j, s->cnt[2] += mine;
                if (k == 3) ok = 3, s->bad = l.id;
            } else if (ok == 2) {
                keep = 1;
                if (k == 1 && s->age >= 2 * EVERY) keep = 0, ok = 1, why = 4;                   /* it could not be read for a long time */
                if (k > 1 && k != 3 && s->sig == sig) s->age = k == 4 ? EVERY - 4 : 0;
                else if (k > 1) keep = 0, ok = 1, why = 6, s->cnt[1]++;                 /* its vertex programs were not looked at here: that happens in the next picture */
            }
            if (ok == 3) why = 5;
            if (keep && turn) keep = 0, ok = 1, why = 2;
        } else {
            if (s->ok && ++s->diff > 2) s->wait = 7;                                            /* something moves all the time */
            ok = 1; if (s->bad == l.id) ok = 3, why = 5;
        }
        if (ok == 3) s->wait = 7;
    }
    if (keep) W[1]++;
    else {
        W[2]++; W[3] = why;
        if (!list) ok = 0, s->cnt[3]++;                                                         /* the command memory was full when the list was begun: the game draws nothing, the map stays old */
        if (ok) {
            s->l.sum = l.sum; s->l.id = l.id; s->l.nset = l.nset; s->l.nb = l.nb;
            for (j = 0; j < l.nset; j++) s->l.set[j] = l.set[j];
            for (j = 0, p = (const u32 *)l.t, q = (u32 *)s->l.t; j < 3 * l.nb; j++) q[j] = p[j];
        }
    }
    s->ok = ok; s->pic = pic; s->list = list; s->pool = pool; s->data = data; return keep;
}
