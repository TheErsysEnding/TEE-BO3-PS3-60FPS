/* Checked version of build/wf1/scene/anim.c (attack_scene_a), used with the unchanged scene/anim.S. Changes: 1. numbers from 2^20 up go the original way (their product could become infinite, and infinite * 0 is
 * not a number); 2. no shifts by a register (microcode) */
/* Animation time of all objects of the picture (16b87c): the game walks through the animation tree of every object and advances it. Five out of six objects have no tree or one that
 * stands still (an animation that is over, speed 0), and advancing those writes back exactly what is there already: 'still' recognizes them from the tree itself, nothing is remembered.
 * Everything else goes the original way (e5d20) in the original order. The memory is asked for ahead in groups of up to 32 objects.
 * Switch word ANIMW: 0 = original way. No data outside the code. */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef unsigned long long u64;
void o_anim(int); void o_step(u8 *cg, u32 dobj, u8 *ent, int); const char *o_string(int);               /* anim.S: 16b87c, e5d20, 1c9280 */
typedef volatile struct {                                /* node of an animation tree, 64 bytes, table at 27b38f0 */
    u32 f0; union { u32 data; u16 mix; } k;              /* +4: data of the animation or kind of mix */
    u64 time;                                            /* +8 time, +12 time before (floats) */
    u64 goal;                                            /* +16 time until the weight is reached, +20 this weight */
    u64 weight;                                          /* +24 weight, +28 speed */
    u32 round;                                           /* +32 rounds, +34 rounds before */
    u8 changed, f37[3];
    u64 anim;                                            /* +40 number of the animation (0 = mix of the children), +42 name for the scripts, +46 next mark */
    u16 f48, f50, prev, next, child, parent; u32 f60; } node;
typedef volatile struct { u32 w0, w4; u16 h8; } any;
#define W(a) (*(volatile u32 *)(a))
#define H(a) (*(volatile u16 *)(a))
#define DCBT(p) __asm__ volatile("dcbt 0,%0" : : "b"(p))
#define NODE(i) ((node *)0x27b38f0 + (i))
#define DOBJ(h) (0x22ce060 + 160 * (h))
#define ONE 0x3f800000
#define LEAST 0x35800000                                 /* 2^-20: products of a few numbers from here up and the time step are never 0 */
#define MOST 0x49800000                                  /* 2^20: and never infinite below it (four speeds * pictures per time * 2^21 s). Infinite times speed 0 is not a number, and the step would write that */
static __inline__ u32 clz(u32 x) { u32 r; __asm__("cntlzw %0,%1" : "=r"(r) : "r"(x)); return r; }

/* would the step (637fd0) leave everything as it is? time step > 0; range = MOST - LEAST */
static __inline__ int still(u32 dobj, u32 range)
{
    any *t = (any *)W(dobj); u32 r; int d; node *n;
    if (!t) return 1;
    r = *(volatile u16 *)&t->w4; if (!r) return 1;       /* tree without nodes */
    n = NODE(r);
    for (d = 4; d; d--) {
        u64 g = n->goal, v = n->weight, s = n->time, a = n->anim; u32 c = n->round, w = v >> 32, x = v;
        if ((g ^ w) | (s ^ (s << 32 | s >> 32)) | (c ^ (c << 16 | c >> 16)) | n->changed) return 0;              /* weight on its way, time moved in the last step */
        if (w - LEAST >= range) return 0;
        if (a >> 48) {                                   /* an animation */
            struct { u32 f0, p4, f8[10], freq; } volatile *p = (void *)n->k.data;
            if (p->freq - LEAST >= range) return 0;      /* pictures per time */
            if (x == 0) return 1;                        /* speed 0 */
            if (((u32)s ^ ONE) | ((u32)(a >> 32) & 0xffff) | (u16)~(u32)a || x - LEAST >= range) return 0;    /* over and nobody wants to know */
            if (((volatile u8 *)p->p4)[41] & 1) return 0;    /* starts again. Only now: the step follows this pointer only when the time is up */
            t = (any *)W(0xf244c8); return !t || t->w0 != dobj;               /* the weapon in the hand tells the scripts about its end */
        }
        if (n->k.mix || x - LEAST >= range) return 0;    /* mixed animations with common time */
        r = n->child; if (!r) return 0;
        n = NODE(r); if (n->next) return 0;              /* more than one child */
    }
    return 0;
}
/* fetches what 'still' needs for up to 32 objects, a = addresses of their numbers, h = object handles of this player */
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
void anim_all(int client)
{
    u32 a[32], i, j, k, n, x, range = MOST - LEAST; u8 *cg = (u8 *)W(0xf373f4), *e; u16 *h; client = (signed char)client; h = (u16 *)0x231e868 + 1537 * client;
    if (!W(ANIMW) || (int)(W(cg + 0x8eb8c) - W(cg + 0x8eb90)) <= 0 || *o_string(15) != '0') { o_anim(client); return; }       /* time stands still for some objects */
    n = W(W(cg + 36) + 11920);                           /* objects of the server's picture */
    for (i = 0; (int)i < (int)n; i += 32) {
        k = n - i < 32 ? n - i : 32; x = W(cg + 36) + 11936 + 376 * i;
        for (j = 0; j < k; j++, x += 376) a[j] = x;
        ahead(a, k, h);
        for (j = 0; j < k; j++) {
            u32 num = W(W(cg + 36) + 11936 + 376 * (i + j)); x = h[num]; if (!x) continue;
            x = DOBJ(x); if (still(x, range)) continue;
            e = (W(cg + 0x8ebd0) & 6) && num == W(cg + 0x8ebb0) ? cg + 0x91a38 : (u8 *)W(0xf373fc + 4 * client) + 1592 * num;
            o_step(cg, x, e, 4);
        }
    }
    for (i = 0; i < 16; i++) {                           /* 512 objects of the client's own, one bit each */
        u32 bits = 0xf36780 + 64 * client + 4 * i, b = W(bits); if (!b) continue;
        x = W(0xf373fc + 4 * client) + 0x18e000 + 1592 * 32 * i + 592;
        for (k = 0; b; b &= b - 1) a[k++] = x + 1592 * (31 - clz(b & -b));         /* from the last bit to the first, only for the hints. No shifts by a register here: they run from the microcode memory */
        ahead(a, k, h);
        for (k = 0xffffffff; ; ) {
            b = W(bits) & k; if (!b) break;              /* asked again every time: a script may have changed them */
            j = clz(b); b |= b >> 1; b |= b >> 2; b |= b >> 4; b |= b >> 8; b |= b >> 16; k = b >> 1;                 /* k = all bits behind number j */
            e = (u8 *)W(0xf373fc + 4 * client) + 0x18e000 + 1592 * (32 * i + j);
            x = h[W(e + 592)]; if (!x) continue;
            x = DOBJ(x); if (!still(x, range)) o_step(cg, x, e, 4);
        }
    }
}
