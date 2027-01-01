/* anw.c: the animation step of all objects (16b87c, own version attack_scene_a/anim.c) is done in pieces while the main thread waits for the SPE jobs of the physics (1f37c, 20b28), which run a little earlier in the
 * same picture. Between these waits and the old place (16e7a8) nothing reads or writes the animation trees, the objects or the time of the step, with one exception: physics can break an entity (b8c94 takes its object away
 * and a new one is made); such an entity is stepped again at the old place, like before.
 * The step also starts script notifies (9c0c4) and notes = sounds and effects (98e90). They have to come behind the sounds and effects of the physics as before: while the step runs early they are only written down, the
 * old place starts them in the old order. The functions read the fields +4, +42 and +60 of the animation node; these are written down too, because the step can give a node back. */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef unsigned long long u64;
#ifndef NREC
#define NREC 86                                          /* how many starts can be written down */
#endif
#ifndef RES
#define RES 24                                           /* so many must be free before an object is stepped early */
#endif
struct rec { u32 note, obj, data, f60; u16 n42, name, pos; u8 flags, k8; };           /* 24 bytes. flags: 1 note (98e90), 2 its r7, 4 no node, 8 dropped. pos: number in the server's picture, or 0x8000 + number of the own object */
struct st { u32 run, on, main, next, n, snap, time, nrec, pos, nbrk, brk[12], done[16], stat[4]; struct rec r[NREC]; };
#define S ((volatile struct st *)AN)
void o_anim(int); void o_step(u32 cg, u32 dobj, u32 ent, int); const char *o_string(int); void o_wait(void);
void o_n1(u32 obj, u32 note, u32 node, u32 name); void o_n2(u32 obj, u32 note, u32 node, u32 name, u32 a7, u32 a8);
#define W(a) (*(volatile u32 *)(a))
#define H(a) (*(volatile u16 *)(a))
#define D(a) (*(volatile u64 *)(a))
#define CG W(0xf373f4)
#define HND ((u16 *)0x231e868)                           /* handles of the objects by entity number, player 0 */
#define OWN(i) (W(0xf373fc) + 0x18e000 + 1592 * (i))     /* the client's own entities */
static __inline__ u32 self(void) { u32 x; __asm__("rldicl %0,13,0,32" : "=r"(x)); return x; }
/* ---- from attack_scene_a/anim.c, unchanged ---- */
typedef volatile struct { u32 f0; union { u32 data; u16 mix; } k; u64 time; u64 goal; u64 weight; u32 round; u8 changed, f37[3]; u64 anim; u16 f48, f50, prev, next, child, parent; u32 f60; } node;
typedef volatile struct { u32 w0, w4; u16 h8; } any;
#define DCBT(p) __asm__ volatile("dcbt 0,%0" : : "b"(p))
#define NODE(i) ((node *)0x27b38f0 + (i))
#define DOBJ(h) (0x22ce060 + 160 * (h))
#define ONE 0x3f800000
#define LEAST 0x35800000
#define MOST 0x49800000
static __inline__ u32 clz(u32 x) { u32 r; __asm__("cntlzw %0,%1" : "=r"(r) : "r"(x)); return r; }
static __attribute__((noinline)) int still(u32 dobj, u32 range)
{
    any *t = (any *)W(dobj); u32 r; int d; node *n;
    if (!t) return 1;
    r = *(volatile u16 *)&t->w4; if (!r) return 1;
    n = NODE(r);
    for (d = 4; d; d--) {
        u64 g = n->goal, v = n->weight, s = n->time, a = n->anim; u32 c = n->round, w = v >> 32, x = v;
        if ((g ^ w) | (s ^ (s << 32 | s >> 32)) | (c ^ (c << 16 | c >> 16)) | n->changed) return 0;
        if (w - LEAST >= range) return 0;
        if (a >> 48) {
            struct { u32 f0, p4, f8[10], freq; } volatile *p = (void *)n->k.data;
            if (p->freq - LEAST >= range) return 0;
            if (x == 0) return 1;
            if (((u32)s ^ ONE) | ((u32)(a >> 32) & 0xffff) | (u16)~(u32)a || x - LEAST >= range) return 0;
            if (((volatile u8 *)p->p4)[41] & 1) return 0;
            t = (any *)W(0xf244c8); return !t || t->w0 != dobj;
        }
        if (n->k.mix || x - LEAST >= range) return 0;
        r = n->child; if (!r) return 0;
        n = NODE(r); if (n->next) return 0;
    }
    return 0;
}
static __attribute__((noinline)) void ahead(u32 *a, u32 n, u16 *h)
{
    u32 *e = a + n, *i, *k, x; node *p;
    for (i = a; i != e; i++) DCBT(*i);
    for (i = k = a; i != e; i++) { x = h[W(*i)]; if (x) { x = DOBJ(x); *k++ = x; DCBT(x); } }
    e = k; for (i = k = a; i != e; i++) { x = W(*i); if (x) { *k++ = x; DCBT(x); } }
    e = k; for (i = k = a; i != e; i++) { x = *(volatile u16 *)&((any *)*i)->w4; if (x) { p = NODE(x); *k++ = (u32)p; DCBT(p); DCBT(&p[1].f60); } }
    e = k; for (i = a; i != e; i++) { p = (node *)*i; if (!(p->anim >> 48)) { p = NODE(p->child); DCBT(&p->goal); if (!(p->anim >> 48)) { p = NODE(p->child); DCBT(&p->goal); } *i = (u32)p; } }
    for (i = a; i != e; i++) { p = (node *)*i; if (p->anim >> 48) { u32 *q = (u32 *)p->k.data; DCBT(q + 1); DCBT(q + 12); } }
}
/* ---- one object: entity number -> object -> step. The entity itself is only looked at when the clock of some objects stands still (string 15 is not "0"), that case never comes here */
static __inline__ void step(u32 num) { u32 x = HND[num]; if (x) { x = DOBJ(x); if (!still(x, MOST - LEAST)) o_step(CG, x, 0, 4); } }
static void ahead_srv(u32 sn, u32 i, u32 k) { u32 a[32], j, x = sn + 11936 + 376 * i; for (j = 0; j < k; j++, x += 376) a[j] = x; ahead(a, k, HND); }
static void ahead_own(u32 i, u32 b) { u32 a[32], k, x = OWN(32 * i) + 592; for (k = 0; b; b &= b - 1) a[k++] = x + 1592 * (31 - clz(b & -b)); ahead(a, k, HND); }
/* ---- starts of scripts and notes ---- */
static __attribute__((noinline)) void start(volatile struct rec *q)
{
    u64 nd[8]; u32 f = q->flags;
    if (f & 8) return;
    ((volatile u32 *)nd)[1] = q->data; ((volatile u16 *)nd)[21] = q->n42; ((volatile u32 *)nd)[15] = q->f60;
    if (f & 1) o_n2(q->obj, q->note, f & 4 ? 0 : (u32)nd, q->name, f >> 1 & 1, q->k8); else o_n1(q->obj, q->note, (u32)nd, q->name);
}
void an_rec(u32 obj, u32 note, u32 nd, u32 name, u32 a7, u32 a8, u32 kind)            /* instead of 9c0c4 / 98e90 while the step runs early */
{
    u32 p = S->nrec, i; volatile struct rec *q = &S->r[p];
    if (p >= NREC) {                                     /* more than RES starts of one object in one picture: never seen. Everything that is written down starts now, the rest of this object at once */
        S->run = 0; S->nrec = 0; for (i = 0; i < p; i++) start(&S->r[i]);
        if (kind) o_n2(obj, note, nd, name, a7, a8); else o_n1(obj, note, nd, name);
        return;
    }
    q->note = note; q->obj = obj; q->name = name; q->pos = S->pos; q->k8 = a8; q->flags = kind | (a7 & 255 ? 2 : 0) | (nd ? 0 : 4);
    if (nd) { q->data = W(nd + 4); q->f60 = W(nd + 60); q->n42 = H(nd + 42); }
    S->nrec = p + 1;
}
static int broken(u32 num) { u32 i, n = S->nbrk; for (i = 0; i < n; i++) if (S->brk[i] == num) return 1; return 0; }
void an_broken(u32 num)                                  /* the object of entity num goes, between the early step and the old place */
{
    u32 p, x;
    if (S->nbrk < 12 && !broken(num)) { x = S->nbrk; S->brk[x] = num; S->nbrk = x + 1; }
    for (p = 0; p < S->nrec; p++) {
        volatile struct rec *q = &S->r[p]; x = q->pos;
        if (q->flags & 8 || (x & 0x8000 ? W(OWN(x & 0x7fff) + 592) : W(S->snap + 11936 + 376 * x)) != num) continue;
        if (q->flags & 2) start(q);                      /* a node that the step gave back: its last notes start when the object goes, as before */
        q->flags |= 8;                                   /* the other ones would not have been: the old step came later and saw the new object */
    }
}
/* ---- the early part ---- */
static __inline__ int busy(void) { return D(W(0xe13880) + 24) || D(W(0xe138b0) + 24); }                /* queued or running jobs of the two groups that 2552c waits for */
static int ready(void)
{
    u32 cg = CG, sn = W(cg + 36), i;
    if (self() != S->main) return 0;                     /* not yet known, or another thread */
    if (S->on && S->snap == sn && S->time == W(cg + 0x8eb8c)) return 1;
    S->on = 0;
    /* does the picture reach the old place? The same questions as at 16e2e0, 16e390 and 16e450; then those of the step */
    if (!W(cg + 20) || !sn || W(sn) & 2 || *(volatile u8 *)0x11cf6d1 || (int)(W(cg + 0x8eb8c) - W(cg + 0x8eb90)) <= 0 || *o_string(15) != '0') return 0;
    S->next = 0; S->n = W(sn + 11920); S->snap = sn; S->time = W(cg + 0x8eb8c); S->nrec = 0; S->nbrk = 0;
    for (i = 0; i < 16; i++) S->done[i] = 0;
    S->pos = 0x8000; S->on = 1; S->stat[0]++; return 1;
}
int an_piece(void);
/* the next up to 32 objects; 0 = nothing left (or no room for more starts). S->pos while nothing runs: next word of the own objects */
__attribute__((noinline)) int an_piece(void)
{
    u32 i = S->next, n = S->n, k, j, b, d, sn = S->snap, r = 1, me = self();
    if ((int)i < (int)n) {
        k = n - i < 32 ? n - i : 32; ahead_srv(sn, i, k); b = S->pos; S->run = me;
        for (j = i; j < i + k; j++) {
            if (S->nrec > NREC - RES || !S->run) { r = 0; break; }
            S->pos = j; step(W(sn + 11936 + 376 * j));
        }
        S->run = 0; S->next = j; S->pos = b; S->stat[1] += j - i; return r;
    }
    for (i = S->pos & 0x7fff; i < 16 && !(b = W(0xf36780 + 4 * i)); i++) ;
    if (i >= 16) { S->pos = 0x8000 | i; return 0; }
    ahead_own(i, b); d = 0; S->run = me;
    while (b) {
        if (S->nrec > NREC - RES || !S->run) { r = 0; break; }
        j = clz(b); k = b; k |= k >> 1; k |= k >> 2; k |= k >> 4; k |= k >> 8; k |= k >> 16; k ^= k >> 1; b ^= k; d |= k;         /* k = bit number j */
        S->pos = 0x8000 | (32 * i + j); step(W(OWN(32 * i + j) + 592));
    }
    S->run = 0; S->done[i] = d; S->pos = r ? 0x8000 | (i + 1) : 0x8010; S->stat[2]++; return r;
}
void an_wait(void)                                       /* instead of 2552c at 1f37c and 20b28 */
{
    if ((int)W(0xe490d4) > 0 && ready()) while (busy() && an_piece()) ;
    o_wait();
}
/* ---- the old place ---- */
void an_main(int client)
{
    u32 i, j, k, n, b, d, p = 0, nrec, cg = CG, sn = W(cg + 36), nb;
    S->main = self();
    if (!S->on || S->snap != sn || S->time != W(cg + 0x8eb8c)) { S->on = 0; o_anim(client); return; }
    S->on = 0; nrec = S->nrec; n = S->next; nb = S->nbrk; S->stat[3] += nrec;
#define PLAY(to) while (p < nrec && S->r[p].pos <= (to)) start(&S->r[p++])
#define SKIP(to) while (p < nrec && S->r[p].pos < (to)) p++
    if (nb) for (j = 0; j < n; j++) { PLAY(j); k = W(sn + 11936 + 376 * j); if (broken(k)) step(k); }
    PLAY(0x7fff);
    for (n = W(sn + 11920), i = S->next; (int)i < (int)n; i += k) {
        k = n - i < 32 ? n - i : 32; ahead_srv(sn, i, k);
        for (j = i; j < i + k; j++) step(W(sn + 11936 + 376 * j));
    }
    for (i = 0; i < 16; i++) {
        u32 bits = 0xf36780 + 4 * i, first = 0x8000 | 32 * i;
        b = W(bits); d = S->done[i]; k = 0xffffffff; SKIP(first);
        if (b == d && !nb) {                             /* all of them have been stepped: only the starts. The word is asked again behind every start, as in the old loop */
            while (p < nrec && (j = S->r[p].pos) <= (first | 31)) { start(&S->r[p++]); if (W(bits) != d) { k = 0x7fffffffu >> (j & 31); goto rest; } }
            continue;
        }
rest:   b = W(bits) & k & ~d; if (b) ahead_own(i, b);
        for (;;) {
            b = W(bits) & k; if (!b) break;
            j = clz(b); b |= b >> 1; b |= b >> 2; b |= b >> 4; b |= b >> 8; b |= b >> 16; k = b >> 1; SKIP(first | j);
            n = W(OWN(32 * i + j) + 592);
            if ((b ^ k) & d && !(nb && broken(n))) { PLAY(first | j); continue; }
            step(n);
        }
    }
}
