/* Quicker form of 3f1988 (PPE job r_dpvs_sceneent), same result: which figures, models and brushes stand in the cells that are seen.
 * The game cuts the view into cells and looks at a cell once for every portal through which it is seen, each time with other planes. The big outside cell with 250 entries comes 13 times
 * per picture, one after the other, and the original looks up every entry again each time (two tables, the record, one function call per test). Here the places and radii of a cell are
 * collected once and tested 32 at a time (balls.S); figures that pass are handled one by one, in the old order, by the old function. Cells without planes to test (all cells of the sun
 * shadows) are put together: 8 rows of bits become one, so that every entry is looked at once.
 * No shifts by a register (microcode, stops both hardware threads): lists are made from the end to the beginning, x & -x is the last bit.
 * ent.S holds the ways to the original functions. ENTSW (address of a word, 0 = original) is only there for measuring. */
#include <altivec.h>
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64; typedef long long s64; typedef __SIZE_TYPE__ up; typedef vector float vf; typedef vector unsigned int vu;
/* 64 bit addresses: the compiler would cut every address to 32 bits again and again */
#define LD_(op, b, i) ({ u64 x_; __asm__ volatile(op " %0,%1,%2" : "=r"(x_) : "b"((u64)(b)), "r"((u64)(i))); x_; })
#define LDD(op, b, d) ({ u64 x_; __asm__ volatile(op " %0,%1(%2)" : "=r"(x_) : "i"(d), "b"((u64)(b))); x_; })
#define DX(b, i) LD_("ldx", b, i)
#define WX(b, i) LD_("lwzx", b, i)
#define HX(b, i) LD_("lhzx", b, i)
#define BX(b, i) LD_("lbzx", b, i)
#define WD(b, d) LDD("lwz", b, d)
#define HD(b, d) LDD("lhz", b, d)
#define BD(b, d) LDD("lbz", b, d)
#define SDD(op, v, b, d) __asm__ volatile(op " %0,%1(%2)" : : "r"((u64)(v)), "i"(d), "b"((u64)(b)) : "memory")
#define SX(v, b, i) __asm__ volatile("stbx %0,%1,%2" : : "r"((u64)(v)), "b"((u64)(b)), "r"((u64)(i)) : "memory")
#define TOUCH(b, d) __asm__ volatile("dcbt %0,%1" : : "b"((u64)(b)), "r"((u64)(d)))
#define LVX(b, i) ({ vu x_; __asm__ volatile("lvx %0,%1,%2" : "=v"(x_) : "b"((u64)(b)), "r"((u64)(i))); x_; })
#define STVX(v, b, i) __asm__ volatile("stvx %0,%1,%2" : : "v"(v), "b"((u64)(b)), "r"((u64)(i)) : "memory")
#define G(a) ({ u64 y_; __asm__ volatile("lis %0,%1@ha\n lwz %0,%1@l(%0)" : "=b"(y_) : "i"(a)); y_; })                              /* word at a fixed address */
#define A32(p) ((u64)(u32)(up)(p))
#define FIG 0x1bcfa18u                                   /* records of the figures: 140 bytes, +1c centre, +2c radius, +30 state (2 and more: exact box is known), +34 / +40 box, +74 entity */
#define MOD 0x1bf4620u                                   /* records of the models: 92 bytes, +20 centre, +38 radius */
#define SLOTS 512                                        /* most figures and models of one cell, more: original */
#define BRUSH 256
#define TOP 0xff00000000000000ull
#define NO 0xffff                                        /* entity without figure / model */
typedef struct { vf g[SLOTS / 32][32]; u64 live[SLOTS / 8], box[SLOTS / 8], fresh[SLOTS / 8], out[SLOTS / 8], bt[8]; u32 l[SLOTS]; u16 br[BRUSH]; u64 bits, ncell, n, vis, mapf, mapm, lf, pb; u32 nf, nm, nfw, nw, nb; } work;
void o_job(u32 job); void o_cell(u32 client, u32 cell, u32 planes, u32 n, u32 first, u32 view); void o_hit(u32 rec, u32 planes, u32 n, u32 vis); void o_off(u32 cent);
u32 o_box(u32 lo, u32 hi, u32 planes, u32 n);            /* 1 = outside */
void balls(const vf *g, u32 blocks, const float *planes, u32 n, u64 *out);

static __inline__ u64 clzd(u64 x) { u64 r; __asm__("cntlzd %0,%1" : "=r"(r) : "r"(x)); return r; }
/* all entries of a row of bits, from the last to the first: e = number, low = its bit, w = place of the 8 bytes; n = bytes of a row */
#define ROW(b, n) for (w = (n); w; ) for (w -= 8, x = DX(b, w); x; ) if (low = x & -x, x ^= low, e = 8 * w + clzd(low), BX(vis, e)) ; else

static __inline__ u32 planes_(u32 job, u32 k) { return k & 31 ? *(const u32 *)(up)(job + 4) : 0x1967940 + 0x7c + 20 * (k >> 10 & 0xfff); }

/* m cells in a row without planes to test: every entry is seen, only figures are looked at more closely, cell by cell */
static __attribute__((noinline)) void whole(work *c, u32 job, const u32 *list, u32 m)
{
    u64 a0 = 0, a1 = 0, n = c->n, vis = c->vis, mapf = c->mapf, mapm = c->mapm, q, w, x, low, e, f, r[8], F[32], I[32], B[32], J[32], nf = 0, nb = 0, p, end = A32(c->g) + 1024 + 16 * n;
    for (q = 0; q < m; q++) { r[q] = a0 = c->bits + 1024 * (u64)(list[q] >> 22); a1 = a0 + 1024 * c->ncell; TOUCH(a0, 0); TOUCH(a0, 128); TOUCH(a1, 0); TOUCH(a1, 128); }
    if (m > 1) for (a0 = A32(c->g), a1 = a0 + n, f = 0; f < 2; f++) for (w = 0; w < n; w += 64) {
        vu v0 = vec_splat_u32(0), v1 = v0, v2 = v0, v3 = v0;
        for (q = 0; q < m; q++) { p = r[q] + w; if (f) p += 1024 * c->ncell; v0 = vec_or(v0, LVX(p, 0)); v1 = vec_or(v1, LVX(p, 16)); v2 = vec_or(v2, LVX(p, 32)); v3 = vec_or(v3, LVX(p, 48)); }
        p = (f ? a1 : a0) + w; STVX(v0, p, 0); STVX(v1, p, 16); STVX(v2, p, 32); STVX(v3, p, 48);
    }
    for (w = n; w; ) {                                   /* brushes; an entity that is a figure as well (should not happen) has to wait for the turn of its cell */
        w -= 8; f = 0;
        for (x = DX(a1, w); x; ) {
            low = x & -x; x ^= low; e = 8 * w + clzd(low);
            if (BX(vis, e)) continue;
            if (HX(mapf, 2 * e) != NO) f |= low; else SX(1, vis, e);
        }
        if (f) { B[nb] = f; J[nb++] = w; }
    }
    for (w = n; w; ) {
        w -= 8; f = 0;
        for (x = DX(a0, w); x; ) {
            low = x & -x; x ^= low; e = 8 * w + clzd(low);
            if (BX(vis, e)) continue;
            if (HX(mapf, 2 * e) != NO) f |= low; else if (HX(mapm, 2 * e) != NO) SX(1, vis, e);
        }
        if (f) { F[nf] = f; I[nf++] = w; }
    }
    if (nf + nb) for (q = 0; q < m; q++) {
        for (p = end, f = 0; f < nf; f++) for (w = I[f], x = DX(r[q], w) & F[f]; x; ) { low = x & -x; x ^= low; p -= 2; SDD("sth", 8 * w + clzd(low), p, 0); }
        for (; p < end; p += 2) { e = HD(p, 0); if (!BX(vis, e)) o_hit(FIG + 140 * (u32)HX(mapf, 2 * e), planes_(job, list[q]), list[q] >> 5 & 31, (u32)vis); }
        for (f = 0; f < nb; f++) for (w = J[f], x = DX(r[q] + 1024 * c->ncell, w) & B[f]; x; ) { low = x & -x; x ^= low; e = 8 * w + clzd(low); if (!BX(vis, e)) SX(1, vis, e); }
    }
}

static __inline__ u64 filled(u32 i, u32 n) { return 8 * i + 8 <= n ? ~0ull : 8 * i >= n ? 0 : ~0ull << (64 - 8 * (n & 7)); }      /* a byte ff for every entry below n in the 8 entries from 8i on */

/* collects the entries of a cell: figures at the end of l, models at the beginning; 0 = too many. Words are written once and as a whole: the PPE stalls when it reads what it has just written */
static __attribute__((noinline)) u32 collect(work *c, u64 b0)
{
    u64 b1 = b0 + 1024 * c->ncell, n = c->n, vis = c->vis, mapf = c->mapf, mapm = c->mapm, w, x, low, e, k, r, q, i, bit, l0 = A32(c->l), lf = l0 + 4 * SLOTS, lm = l0, pb = A32(c->br) + 2 * BRUSH; u32 nf, nm, m;
    ROW(b1, n) { if (pb == A32(c->br)) return 0; pb -= 2; SDD("sth", e, pb, 0); }
    ROW(b0, n) {
        if (lf - lm < 36) return 0;
        if ((k = HX(mapf, 2 * e)) != NO) { lf -= 4; SDD("stw", e << 16 | k, lf, 0); r = FIG + 140 * k; TOUCH(r, 0x1c); TOUCH(r, 0x30); }
        else if ((k = HX(mapm, 2 * e)) != NO) { SDD("stw", e << 16 | k, lm, 0); lm += 4; r = MOD + 92 * k; TOUCH(r, 0x20); TOUCH(r, 0x38); }
    }
    c->pb = pb; c->nb = (u32)(A32(c->br) + 2 * BRUSH - pb) >> 1; c->lf = lf; c->nf = nf = (u32)(l0 + 4 * SLOTS - lf) >> 2; nm = (u32)(lm - l0) >> 2; c->nfw = (nf + 7) >> 3; c->nw = c->nfw + ((nm + 7) >> 3);
    for (m = 0; m < c->nfw; m++) c->live[m] = c->fresh[m] = filled(m, nf);
    for (; m < c->nw; m++) c->live[m] = filled(m - c->nfw, nm);
    q = A32(c->g); x = 0; bit = TOP; w = A32(c->box);
    for (i = 0; i < nf; i++) {
        k = HD(lf, 2); lf += 4; r = FIG + 140 * k; TOUCH(WD(r, 0x74), 0x24);            /* the note about "seen" at the entity is written later */
        SDD("stw", WD(r, 0x20), q, 0); SDD("stw", WD(r, 0x1c), q, 128); SDD("stw", WD(r, 0x24), q, 256); SDD("stw", WD(r, 0x2c), q, 384); q += 4; if ((i & 31) == 31) q += 384;
        x |= bit & (u64)((s64)(1 - WD(r, 0x30)) >> 63); bit >>= 8;                       /* state 2 and more: the exact box counts */
        if (!bit) { SDD("std", x, w, 0); w += 8; x = 0; bit = TOP; }
    }
    if (bit != TOP) SDD("std", x, w, 0);
    m = 8 * c->nfw; q = A32(c->g) + (m >> 5 << 9) + 4 * (m & 31);
    for (i = m, lm = l0, e = m + nm; i < e; i++) {
        k = HD(lm, 2); lm += 4; r = MOD + 92 * k;
        SDD("stw", WD(r, 0x24), q, 0); SDD("stw", WD(r, 0x20), q, 128); SDD("stw", WD(r, 0x28), q, 256); SDD("stw", WD(r, 0x38), q, 384); q += 4; if ((i & 31) == 31) q += 384;
    }
    return 1;
}

void ent_new(u32 job)
{
    work c[1] __attribute__((aligned(16))); u32 i, k, q, r, n, client, cell, first, key = ~0u, ok = 0, pn, cnt, table, world, n32; const u32 *list; u64 t, bit, e, lf, l0; int np; const float *pl;
#ifdef ENTSW
    if (!*(const volatile u32 *)(up)ENTSW) { o_job(job); return; }
#endif
    n32 = (u32)G(0x1975010) >> 5; world = (u32)G(0x198714c); c->bits = WD(world, 0x180); 
    if (*(const u8 *)(up)job != 1 || n32 != 48 || c->bits & 15) { o_job(job); return; }  /* a single cell, another number of entities: does not come this way in the game */
    client = (u32)(int)*(const signed char *)(up)(0x1b8fb80 + 0x93700); c->n = 4 * n32; c->ncell = WD(world, 0x174); c->bits = (u32)(c->bits + client * c->n);
    c->vis = WX(0x1b8fb80 + 0x93704, 4 * BD(job, 1)); c->mapm = G(0x1c232a0); c->mapf = G(0x1c232a4); table = (u32)WX(0x1b8fb80 + 0x93728, (s64)(int)(4 * client));
    list = (const u32 *)(up)(0x1967940 + 0xb964 + 4 * (u32)HD(job, 12)); n = (u32)HD(job, 14); l0 = A32(c->l);
    for (i = 0; i < 64 * n32; i += 128) { TOUCH(c->mapf, i); TOUCH(c->mapm, i); TOUCH(c->vis, i >> 1); }
    for (bit = TOP, i = 0; i < 8; i++, bit >>= 8) c->bt[i] = bit;
    for (; n; n--) {
        k = *list++; cell = k >> 22; cnt = k >> 5 & 31; first = k & 31; np = (int)cnt - (int)first;
        if (np <= 0) {                                   /* also the next ones without planes */
            for (i = 1; i < n && i < 8 && (list[i - 1] >> 5 & 31) <= (list[i - 1] & 31); i++) ;
            whole(c, job, list - 1, i); list += i - 1; n -= i - 1; key = ~0u; continue;  /* the old function may have found exact boxes: collect again */
        }
        pn = planes_(job, k); pl = (const float *)(up)(pn + 20 * first);
        if (cell != key) { key = cell; ok = collect(c, c->bits + 1024 * (u64)cell); }
        if (!ok) { o_cell(client, cell, pn, cnt, first, (u32)BD(job, 1)); continue; }
        if (c->nw) balls(c->g[0], (c->nw + 3) >> 2, pl, np, c->out);
        for (k = 0, lf = c->lf; k < c->nw; k++) {
            t = c->live[k] & c->out[k];
            if (k < c->nfw) t = c->live[k] & (c->out[k] | c->box[k] | c->fresh[k]); else c->live[k] &= ~t;
            while (t) {
                q = (u32)clzd(t) >> 3; bit = c->bt[q]; t &= ~bit; q += 8 * k;
                if (k >= c->nfw) { e = HD(l0 + 4 * (q - 8 * c->nfw), 0); if (!BX(c->vis, e)) SX(1, c->vis, e); continue; }
                e = HD(lf + 4 * q, 0); r = FIG + 140 * (u32)HD(lf + 4 * q, 2);
                if (BX(c->vis, e)) { c->live[k] &= ~bit; continue; }
                if (c->box[k] & bit ? !o_box(r + 0x34, r + 0x40, (u32)(up)pl, np) : (c->out[k] & bit) != 0) {
                    o_hit(r, pn, cnt, (u32)c->vis); if (BX(c->vis, e)) c->live[k] &= ~bit; else if (WD(r, 0x30) >= 2) c->box[k] |= bit;       /* its exact box is known now and counts from here on */
                } else if (c->fresh[k] & bit) { o_off((u32)WD(r, 0x74)); c->fresh[k] &= ~bit; }
            }
        }
        {   u64 a = c->pb, z = a + 2 * c->nb, o = a;
            for (; a < z; a += 2) { e = HD(a, 0); if (BX(c->vis, e)) continue; r = (u32)WX(table, 4 * e); if (!o_box(r, r + 16, (u32)(up)pl, np)) SX(1, c->vis, e); else { SDD("sth", e, o, 0); o += 2; } }
            c->nb = (u32)(o - c->pb) >> 1;
        }
    }
}
