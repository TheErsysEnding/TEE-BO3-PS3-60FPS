/* early.c: the figures and models of the scene are prepared and their jobs are started BEFORE the main thread waits for the effects that are cut by portals (41e8cc) instead of
   behind them.  The effects only ADD models to the scene (cartridges, belt links: 3eace8 out of the PPE job fx_post_update); these come in a second pass behind the waits.
 * first(view)   41e8cc, in front of the wait: waits for figures and skeletons like 41e978..41e9ac, then the loops of 3e93ec for all figures and for the models that were there when
                 fx_post_update was issued (NMOD0, stored by main itself in h_post), 3e8050 (starts of the lists), jobs r_sceneents_dobj / r_sceneents_model for them
 * second(view)  41e9b4 instead of 3e93ec: the loops for the rest of the models, then brushes and glass by the original code
 * rest(view)    41e9f0 instead of 3e8480: jobs for the rest of the models, dynents, brushes, glass, dynbrushes */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;
#define LD_(op, b, i) ({ u64 x_; __asm__ volatile(op " %0,%1,%2" : "=r"(x_) : "b"((u64)(b)), "r"((u64)(i))); x_; })
#define LDD(op, b, d) ({ u64 x_; __asm__ volatile(op " %0,%1(%2)" : "=r"(x_) : "i"(d), "b"((u64)(b))); x_; })
#define WX(b, i) LD_("lwzx", b, i)
#define BX(b, i) LD_("lbzx", b, i)
#define WD(b, d) LDD("lwz", b, d)
#define BD(b, d) LDD("lbz", b, d)
#define SB(v, b, d) __asm__ volatile("stb %0,%1(%2)" : : "r"((u64)(v)), "i"(d), "b"((u64)(b)) : "memory")
#define TOUCH(b, i) __asm__ volatile("dcbt %0,%1" : : "b"((u64)(b)), "r"((u64)(i)))
#define G(a) ({ u64 y_; __asm__ volatile("lis %0,%1@ha\n lwz %0,%1@l(%0)" : "=b"(y_) : "i"(a)); y_; })                              /* word at a fixed address */
#define FIG 0x1bcfa18u                                   /* records of the figures: 140 bytes, +30 state, +80 flags and number */
#define MOD 0x1bf4620u                                   /* records of the models: 92 bytes, +38 radius, +50 flags and number */
#define NFIG 0x1bcfa14
#define NMOD 0x1bf461c
#define VIS 0x1c23284                                    /* seven pointers: one byte per entity for every view (3 cascades of the sun, 4 shadow lights) */
#define NONE G(0x1975014)                                /* number that means "belongs to no entity" */
#define CLIENT() ((u64)(long long)(signed char)BD(0x1c20000, 0x3280))
#define FLAGS(w) WX(G(0xe0be58) + 0xca61c, 12 * ((w) >> 16))
#define LISTS 0x1c24cd0u                                 /* starts and ends of the lists of the draw jobs, 0x30 bytes each */
#define GROUP 0x19741a0u
struct work { u32 sw, nmod0, act, f0, m0, f1, m1; };     /* sw: 0 = original way.  nmod0: number of models + 1 when fx_post_update was issued, 0 = not issued, -1 = issued twice (two views).  act: the first pass of this picture is done */
#define K ((volatile struct work *)WORK)
u32 o_fig(u32 rec); u32 o_mod(u32 rec, u32 a, u32 b, u32 c, u32 d, u32 k, u32 l, u32 e, float f);                                     /* 40adb0, 40ad5c */
void o_wait(u32 def); void o_lists(u32 a, u32 n, u32 b, u32 m); u32 o_flag(u32 dvar); void o_add(u32 def, const void *arg, u32 group, u32 cond);           /* 61e640, 3e8050, 621b54, 61e514 */

/* the loops of lp_seen (part attack_render_loops) for a range */
static void seen(u32 view, int kind, u32 lo, u32 hi)
{
    u64 client = CLIENT(), none = NONE, n, r, w, e, f, any, step = kind ? 92 : 140, a0 = G(VIS), a1 = G(VIS + 4), a2 = G(VIS + 8), a3 = G(VIS + 12), a4 = G(VIS + 16), a5 = G(VIS + 20), a6 = G(VIS + 24), hid = WX(0x1971d20, 4 * client), mask = (u32)(0x19719bc + 864 * (int)client), s;
    if (lo >= hi) return;
    r = kind ? MOD + 0x50 : FIG + 0x80; n = r + step * hi; r += step * lo; s = (kind ? 0x1c0b620 : 0x1bf2a18) + (u64)lo;
    for (; r != n; r += step, s++) {
        u64 x0, x1, x2, x3, x4, x5, x6;
        TOUCH(r, 420); w = WD(r, 0); e = w & 0xffff; f = w >> 16 ? FLAGS(w) : 0;
        if (e == none) {
            x0 = kind ? BD(s, 0) : 1; x1 = kind ? BD(s, 0x400) : 1; x2 = kind ? BD(s, 0x800) : 1; x3 = x4 = x5 = x6 = 0;
        } else {
            x0 = BX(a0, e); x1 = BX(a1, e); x2 = BX(a2, e); x3 = BX(a3, e); x4 = BX(a4, e); x5 = BX(a5, e); x6 = BX(a6, e);
            if (!BX(hid, e)) { x0 += !x0; x1 += !x1; x2 += !x2; }                                            /* not named by any cell: seen unless it is outside */
        }
        if (f) { if (WD(mask, 0) & f) x0 = 0; if (WD(mask, 288) & f) x1 = 0; if (WD(mask, 576) & f) x2 = 0; }
        any = x0 | x1 | x2 | x3 | x4 | x5 | x6;
        SB(x0, s, 0); SB(x1, s, 0x400); SB(x2, s, 0x800); SB(x3, s, 0xc00); SB(x4, s, 0x1000); SB(x5, s, 0x1400); SB(x6, s, 0x1800);
        if (!(any & 1)) continue;
        if (!kind) { if (WD(r, -0x50) >= 4 || o_fig(r - 0x80)) continue; }
        else if (o_mod(r - 0x50, WD(r, -0x4c), WD(r, -0x48), WD(r, -0x44), r - 0x40, w >> 16, w >> 16, (int)WD(view, 0x86c) >= 1, *(const float *)(u32)(r - 0x24))) continue;
        SB(0, s, 0); SB(0, s, 0x400); SB(0, s, 0x800); SB(0, s, 0xc00); SB(0, s, 0x1000); SB(0, s, 0x1400); SB(0, s, 0x1800);
    }
}

struct arg { u32 lights, p710, x9b4, view, starts, ends, rec, vis[3], lod, first, n; u8 flag, pad[3]; };                                      /* 0x38 bytes, the same block as in 3e8480 */
static void head(struct arg *a, u32 view)
{
    a->lights = view + 0x190; a->p710 = *(u32 *)(view + 0x710); a->x9b4 = 0x1bcf9b4; a->view = view; a->starts = LISTS; a->ends = LISTS + 0x30; a->lod = 0x1c232ac; a->flag = o_flag(*(u32 *)0x197435c); a->pad[0] = a->pad[1] = a->pad[2] = 0;
}
static void jobs(struct arg *a, u32 def, u32 rec, u32 v0, u32 v1, u32 v2, u32 at, u32 end, u32 size)
{
    a->rec = rec; a->vis[0] = v0; a->vis[1] = v1; a->vis[2] = v2;
    for (; at < end; at += size) { a->first = at; a->n = end - at < size ? end - at : size; o_add(def, a, GROUP, 0); }
}
static void seenjobs(struct arg *a, u32 f0, u32 f1, u32 m0, u32 m1, u32 size)
{
    jobs(a, 0xe0b900, FIG, 0x1bf2a18, 0x1bf2e18, 0x1bf3218, f0, f1, 16); jobs(a, 0xe0b930, MOD, 0x1c0b620, 0x1c0ba20, 0x1c0be20, m0, m1, size);
}

void first(u32 view)
{
    struct arg a[1]; u32 n = K->nmod0, f;
    K->nmod0 = 0; if ((int)n <= 0 || --n > *(volatile u32 *)NMOD || n > 1024) return;                                   /* not known, two views, scene emptied in between: the original way */
    o_wait(0xe0ceb0); o_wait(0xe0d030); o_wait(0xe0d000); o_wait(0xe0d060); f = *(volatile u32 *)NFIG;                  /* figures, skins, skeletons: 41e978..41e9ac */
    seen(view, 0, 0, f); seen(view, 1, 0, n); o_lists(LISTS, 0x30, LISTS + 0x30, 0x30); head(a, view); seenjobs(a, 0, f, 0, n, 16); K->f0 = f; K->m0 = n; K->act = 1;
}
void second(u32 view)
{
    u32 f = *(volatile u32 *)NFIG, m = *(volatile u32 *)NMOD; K->f1 = f; K->m1 = m; seen(view, 0, K->f0, f); seen(view, 1, K->m0, m);
}
void rest(u32 view)
{
    struct arg a[1]; u32 V = *(u32 *)0x198714c, x; head(a, view); K->act = 0; seenjobs(a, K->f0, K->f1, K->m0, K->m1, SMALL);
    if ((x = *(u32 *)0x1c23228)) jobs(a, 0xe0b960, *(u32 *)(V + 0x2f4), *(u32 *)(V + 0x3a4), *(u32 *)(V + 0x3a8), *(u32 *)(V + 0x3ac), 0, x, x);
    if ((x = *(u32 *)0x1c0d220)) jobs(a, 0xe0b990, 0x1c0d224, 0x1c18224, 0x1c18624, 0x1c18a24, 0, x, x);
    x = a->flag; a->flag = 0; if (*(u32 *)0x1c18e24) jobs(a, 0xe0b9c0, 0x1c18e28, 0x1c22e28, 0, 0, 0, *(u32 *)0x1c18e24, *(u32 *)0x1c18e24); a->flag = x;
    if ((x = *(u32 *)0x1c2322c)) jobs(a, 0xe0b9f0, *(u32 *)(V + 0x2f8), *(u32 *)(V + 0x3b0), *(u32 *)(V + 0x3b4), *(u32 *)(V + 0x3b8), 0, x, x);
}
