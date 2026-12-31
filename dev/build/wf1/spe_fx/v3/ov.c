/* ov.c - common part for the effect programs of the SPE (fx_update_portalled, fx_update_remaining ...).
 * One block of code that every one of these programs loads behind its own image at the start of the job (LS 38b80).  It brings:
 *   a cache of 128 byte lines for data that nobody writes while the jobs run (definitions of effects and elements, planes and bounds of the portals),
 *   the test "is this box seen through the portals" with four planes at once, a fast memcpy.
 * Rules: the cache is empty at the start of every job (ov_start) and after every call of a module that is loaded at run time (its stack may reach down into the lines);
 * nothing that is written while the jobs run goes through it; it is only entered from places that are listed in mk.py. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
typedef vector float vf; typedef vector unsigned int vu; typedef vector signed int vi; typedef vector unsigned char vb; typedef vector unsigned short vh;
#define AT(t, a) (*(t *)(a))
#define NI __attribute__((noinline))
#define likely(x) __builtin_expect(!!(x), 1)
#define unlikely(x) __builtin_expect(!!(x), 0)
#define TAG 22                                  /* the library of the program uses 0..21 */
#define SETS 8                                  /* 8 sets of 3 lines */
typedef struct { u32 heap, heapend, sys, flag, nent, ents, pldef, plea, get, portal; u32 fill[2]; } adr;      /* where the program keeps these things (LS); get = its function "get and wait", portal = its old portal test */
extern u32 LINES;                               /* where the lines are */
extern vu tags[SETS];                           /* 3 line numbers (address >> 7), next one to throw out */
extern u32 boxes;                               /* 1 = the bounds of all entries of the portal list are in box, 2 = there are too many of them */
#define MAXE 40
#define DEFS 3
#define DEFLS (LINES + SETS * 384)              /* 3 definitions of 576 bytes */
extern vu dtag;
#define box ((vf *)(DEFLS + DEFS * 576))        /* lower and upper corner of the cell of every entry of the portal list */
extern adr A;
#define KEEP(x) asm("" : "+r"(x))                /* the compiler must not join a multiplication and an addition by itself */
typedef struct { adr a; u32 lines, img, size, n, list[2]; } prog;                            /* what is different from program to program: addresses, places of the lines, words to change (address, word) */
extern const u32 progs[];                       /* offsets of the records */
extern u32 which[4];                            /* set by the loader: number of the program, 1 = its image has to be fetched first */

static inline vu lu(u32 p) { return spu_or(spu_slqwbyte(AT(vu, p & ~15u), p & 15), spu_rlmaskqwbyte(AT(vu, (p & ~15u) + 16), (int)(p & 15) - 16)); }      /* 16 bytes from any address */

/* n quadwords from ea to ls (both multiples of 16) through the lines */
NI void copyq(u32 ls, u32 ea, int n)
{
    u32 l = ea >> 7, l1 = (ea + 16 * n - 16) >> 7, miss = 0, *a; u32 at[16] __attribute__((aligned(16)));
    a = at;
    do {
        u32 s = l & (SETS - 1); vu t = tags[s]; u32 e = spu_extract(spu_gather(spu_cmpeq(t, spu_splats(l))), 0), w;
        if (likely(e)) w = spu_extract(spu_cntlz(spu_promote(e, 0)), 0) - 28;
        else {
            w = spu_extract(t, 3); t = spu_insert(l, t, w); t = spu_insert(w == 2 ? 0 : w + 1, t, 3); tags[s] = t; miss = 1;
            spu_writech(16, LINES + ((s * 3 + w) << 7)); spu_writech(17, 0); spu_writech(18, l << 7); spu_writech(19, 128); spu_writech(20, TAG); spu_writech(21, 0x40); }
        *a++ = LINES + ((s * 3 + w) << 7);
    } while (l++ != l1);
    if (miss) { spu_writech(22, 1 << TAG); spu_writech(23, 2); spu_readch(24); }
    a = at;
    { u32 p = *a++ + (ea & 112); int k = 8 - (ea >> 4 & 7); vu *d = (vu *)ls;
      for (;;) {
        if (k > n) k = n; n -= k;
        for (; k >= 4; k -= 4, p += 64, d += 4) { vu x0 = AT(vu, p), x1 = AT(vu, p + 16), x2 = AT(vu, p + 32), x3 = AT(vu, p + 48); d[0] = x0; d[1] = x1; d[2] = x2; d[3] = x3; }
        for (; k > 0; k--, p += 16) *d++ = AT(vu, p);
        if (n <= 0) break;
        p = *a++; k = 8; } }
}

/* like memcpy, any alignment */
void *ov_memcpy(void *dst, const void *src, u32 n)
{
    u32 d = (u32)dst, s = (u32)src, h = d & 15; vb sh; vu a, b, x0, x1, x2, x3; int left;
    if (!n) return dst;
    s -= h; d -= h; left = n + h;                                                       /* now d is a multiple of 16; the first h bytes are not ours */
    sh = (vb)spu_add((vu)((vb){0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15}), spu_splats((s & 15) * 0x01010101u)); s &= ~15u;
    a = AT(vu, s); b = AT(vu, s + 16); x0 = spu_shuffle(a, b, sh);
    if (h) { x0 = spu_sel(AT(vu, d), x0, spu_rlmaskqwbyte(spu_splats(~0u), -(int)h)); }
    while (left >= 64) {
        vu c = AT(vu, s + 32), e = AT(vu, s + 48), f = AT(vu, s + 64); x1 = spu_shuffle(b, c, sh); x2 = spu_shuffle(c, e, sh); x3 = spu_shuffle(e, f, sh);
        AT(vu, d) = x0; AT(vu, d + 16) = x1; AT(vu, d + 32) = x2; AT(vu, d + 48) = x3; b = AT(vu, s + 80); x0 = spu_shuffle(f, b, sh); s += 64; d += 64; left -= 64; }
    while (left >= 16) { vu c = AT(vu, s + 32); AT(vu, d) = x0; x0 = spu_shuffle(b, c, sh); b = c; s += 16; d += 16; left -= 16; }
    if (left > 0) AT(vu, d) = spu_sel(AT(vu, d), x0, spu_slqwbyte(spu_splats(~0u), 16 - left));
    return dst;
}

/* one line of 128 bytes; answer = where it is */
static inline u32 look(u32 l, int fetch)
{
    u32 s = l & (SETS - 1); vu x = tags[s]; u32 e = spu_extract(spu_gather(spu_cmpeq(x, spu_splats(l))), 0), w;
    if (likely(e)) return LINES + ((s * 3 + spu_extract(spu_cntlz(spu_promote(e, 0)), 0) - 28) << 7);
    if (!fetch) return 0;
    w = spu_extract(x, 3); x = spu_insert(l, x, w); x = spu_insert(w == 2 ? 0 : w + 1, x, 3); tags[s] = x; w = LINES + ((s * 3 + w) << 7);
    spu_writech(16, w); spu_writech(17, 0); spu_writech(18, l << 7); spu_writech(19, 128); spu_writech(20, TAG); spu_writech(21, 0x40); return w;
}
static inline void done(void) { spu_writech(22, 1 << TAG); spu_writech(23, 2); spu_readch(24); }

/* the definition number i (540 bytes) of the effect definition at o, to dst.  DEFS of them stay in the local store (dtag = address, 0 = empty; the last word = next one to throw out) */
void ov_def(u32 dst, u32 o, u32 i)
{
    u32 ea = AT(u32, o + 28) + i * 540, q = ea & ~15u, e = spu_extract(spu_gather(spu_cmpeq(dtag, spu_splats(q))), 0), w, b;
    if (likely(e)) b = DEFLS + 576 * (spu_extract(spu_cntlz(spu_promote(e, 0)), 0) - 28);
    else {
        w = spu_extract(dtag, 3); dtag = spu_insert(w == DEFS - 1 ? 0 : w + 1, spu_insert(q, dtag, w), 3); b = DEFLS + 576 * w;
        spu_writech(16, b); spu_writech(17, 0); spu_writech(18, q); spu_writech(19, ((ea & 15) + 540 + 15) & ~15u); spu_writech(20, TAG); spu_writech(21, 0x40); done(); }
    ov_memcpy((void *)dst, (void *)(b + (ea & 15)), 540);
}

/* like the function "get n bytes to buf and wait"; the answer has the same low 7 bits as ea */
u32 ov_rd(u32 ea, u32 n, u32 buf)
{
    if (!n) return buf;
    copyq(buf + (ea & 112), ea & ~15u, ((ea & 15) + n + 15) >> 4); return buf + (ea & 127);
}
u32 ov_rd16(u32 ea) { vu b; copyq((u32)&b, ea & ~15u, 1); return AT(u16, (u32)&b + (ea & 14)); }

/* like the function "take room from the heap of the job, get n bytes" (r5 = tag there, the data are already here now) */
u32 ov_ag(u32 ea, u32 n)
{
    u32 h = AT(u32, A.heap), q = ((ea & 15) + n + 15) & ~15u, p = h + (((ea & ~15u) - h) & 127); spu_hcmpeq(n, 0); spu_hcmpgt(p + q, AT(u32, A.heapend));
    AT(u32, A.heap) = p + q; copyq(p, ea & ~15u, q >> 4); return p + (ea & 15);
}

#ifndef NOPORTAL
/* the box mn..mx against the portals of the picture: 1 = something of it can be seen.  Same tests and same order of the arithmetic as the old function.
 * list of n entries: cell (10 bits), first plane (12), number of planes (5), 0 = planes of the portals, else planes of the camera */
NI static void cellboxes(u32 *e, int n)
{
    u32 b[8] __attribute__((aligned(16))), v = AT(u32, AT(u32, A.sys) + 208) + 392, cells; int i, k = 0; u8 used[SETS];
    copyq((u32)b, v & ~15u, 1); cells = AT(u32, (u32)b + (v & 15));
    for (i = 0; i < SETS; i++) used[i] = 0;
    for (i = 0; i < n; i++) { u32 l = (cells + 48 * (e[i] >> 22)) >> 7; if (used[l & (SETS - 1)] < 3 && !look(l, 0)) { used[l & (SETS - 1)]++; look(l, 1); k = 1; } }      /* lines of this round are never thrown out by this round: at most 3 per set */
    if (k) done();
    for (i = 0; i < n; i++) { u32 ea = cells + 48 * (e[i] >> 22); copyq((u32)b, ea & ~15u, ((ea & 15) + 24 + 15) >> 4); box[2 * i] = (vf)lu((u32)b + (ea & 15)); box[2 * i + 1] = (vf)lu((u32)b + (ea & 15) + 12); }
}
int ov_portal(u32 mn, u32 mx)
{
    u32 *e, m; int n, i; vf lo, hi, lx, ly, lz, hx, hy, hz, zero = spu_splats(0.0f); vu b[42]; const vf *q; vu t0, t1, t2, t3;
    if (!AT(u8, A.flag)) return 1;
    lo = (vf)lu(mn); hi = (vf)lu(mx); e = AT(u32 *, A.ents); n = AT(int, A.nent); if (n <= 0) return 0;
    if (unlikely(!boxes)) { if (n <= MAXE) { cellboxes(e, n); boxes = 1; } else boxes = 2; }
    if (unlikely(boxes == 2)) return ((int (*)(u32, u32))A.portal)(mn, mx);
    lx = spu_splats(spu_extract(lo, 0)); ly = spu_splats(spu_extract(lo, 1)); lz = spu_splats(spu_extract(lo, 2)); hx = spu_splats(spu_extract(hi, 0)); hy = spu_splats(spu_extract(hi, 1)); hz = spu_splats(spu_extract(hi, 2));
    for (q = box, i = 0; i < n; i += 4, q += 8, e += 4) {
        const vb S = {3, 7, 11, 11, 19, 23, 27, 27, 128, 128, 128, 128, 128, 128, 128, 128};
#define IN(k) spu_and(spu_cmpgt(zero, spu_sub(lo, q[2 * k + 1])), spu_cmpgt(zero, spu_sub(q[2 * k], hi)))
        t0 = IN(0); t1 = IN(1); t2 = IN(2); t3 = IN(3);
        t0 = spu_shuffle(t0, t1, S); t2 = spu_shuffle(t2, t3, S); t0 = spu_cmpeq(spu_shuffle(t0, t2, ((vb){0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19, 20, 21, 22, 23})), spu_splats(~0u)); m = spu_extract(spu_gather(t0), 0);
        if (i + 4 > n) m &= ~0u << (i + 4 - n) & 15;
        while (m) {
            int k = spu_extract(spu_cntlz(spu_promote(m, 0)), 0) - 28, np; u32 w = e[k], p; m &= ~(8u >> k); np = w >> 5 & 31;
            if (!(w & 31)) { u32 ea = AT(u32, A.plea) + (w >> 10 & 4095) * 20; copyq((u32)b, ea & ~15u, ((ea & 15) + np * 20 + 15) >> 4); p = (u32)b + (ea & 15); } else p = AT(u32, A.pldef);
            for (; np > 0; np -= 4, p += 80) {
                vf p0 = (vf)lu(p), p1 = (vf)lu(p + 20), p2 = (vf)lu(p + 40), p3 = (vf)lu(p + 60), t0, t1, t2, t3, X, Y, Z, W, zz, d; vu out;
                const vb S0 = {0, 1, 2, 3, 16, 17, 18, 19, 4, 5, 6, 7, 20, 21, 22, 23}, S1 = {8, 9, 10, 11, 24, 25, 26, 27, 12, 13, 14, 15, 28, 29, 30, 31};
                t0 = spu_shuffle(p0, p2, S0); t1 = spu_shuffle(p1, p3, S0); t2 = spu_shuffle(p0, p2, S1); t3 = spu_shuffle(p1, p3, S1);
                X = spu_shuffle(t0, t1, S0); Y = spu_shuffle(t0, t1, S1); Z = spu_shuffle(t2, t3, S0); W = spu_shuffle(t2, t3, S1);
                zz = spu_mul(Z, spu_sel(hz, lz, spu_cmpgt(zero, Z))); KEEP(zz); X = spu_madd(X, spu_sel(hx, lx, spu_cmpgt(zero, X)), zz); Y = spu_madd(Y, spu_sel(hy, ly, spu_cmpgt(zero, Y)), W); d = spu_add(Y, X);
                out = spu_nor(spu_cmpgt(d, zero), spu_splats(0u)); if (np < 4) out = spu_and(out, spu_cmpgt(spu_splats(np), ((vi){0, 1, 2, 3})));
                if (spu_extract(spu_gather(out), 0)) goto next; }
            return 1;
        next:;
        }
    }
    return 0;
}

#endif

#ifdef E160
/* fx_update: the words + 160, + 180 and the half word + 262 of an effect with one transfer; the program asks for them one after the other, always + 160 first */
extern vu eb[8]; extern u32 eoff;
u32 ov_e160(u32 ea) { spu_writech(16, (u32)eb); spu_writech(17, 0); spu_writech(18, ea & ~15u); spu_writech(19, 128); spu_writech(20, TAG); spu_writech(21, 0x40); eoff = (u32)eb + (ea & 15); done(); return AT(u32, eoff); }
u32 ov_e180(u32 ea) { return AT(u32, eoff + 20); }
u32 ov_e262(u32 ea) { return AT(u16, eoff + 102); }
#endif

/* b6b0: 48 bytes of the effect system that only one kind of element needs (definition word 0, bits 448: not 0, 64, 128); r80 = state of the element, its word 2 = definition.  All others do not look at them */
u32 ov_axis(u32 ea, u32 n, u32 buf, u32 max)
{
    register u32 st asm("80"); u32 f; asm("" : "=r"(st)); f = AT(u32, AT(u32, st + 8)) & 448; if (f == 0 || f == 64 || f == 128) return buf;
    return ((u32 (*)(u32, u32, u32, u32))A.get)(ea, n, buf, max);
}

/* 10568: the wait for the put of the element before it (same buffer, same tag) is not needed when the get that fills the buffer again carries a fence.  ea, size, buffer, max, tag */
u32 ov_getf(u32 ea, u32 n, u32 buf, u32 max, u32 tag)
{
    u32 ls = buf + (ea & 112), q = ((ea & 15) + n + 15) & ~15u; spu_hcmpgt(q + (ea & 112), 16384); spu_writech(16, ls); spu_writech(17, 0); spu_writech(18, ea & ~15u); spu_writech(19, q); spu_writech(20, tag); spu_writech(21, 0x42); return buf + (ea & 127);
}

/* once per job, before the program itself starts: everything empty, the places in the program that lead to the new functions.  The kernel does not load the program again when the next job has the same one: all this is simply written again */
void ov_start(void)
{
    const prog *p = (const prog *)((u32)progs + progs[which[0]]); const u32 *l = p->list; int n; vu z = spu_splats(0u);
    if (which[1]) { u32 a = p->img, ls = 0x4000, s = p->size, k;
        for (; s; s -= k, a += k, ls += k) { k = s > 16384 ? 16384 : s; spu_writech(16, ls); spu_writech(17, 0); spu_writech(18, a); spu_writech(19, k); spu_writech(20, TAG); spu_writech(21, 0x40); }
        spu_writech(22, 1 << TAG); spu_writech(23, 2); spu_readch(24); which[1] = 0; }
    for (n = 0; n < SETS; n++) tags[n] = z;
    A = p->a; boxes = 0; dtag = z; LINES = p->lines;
    for (n = p->n; n; n--, l += 2) AT(u32, l[0]) = l[1];
    spu_sync();
}

/* after a call of a module that was loaded at run time (called instead of "give back the room of the heap", which it does too): its stack can have been where the lines are */
void ov_drop(u32 m) { int n; vu z = spu_splats(0u); for (n = 0; n < SETS; n++) tags[n] = z; dtag = z; boxes = 0; if (AT(u8, m + 4)) AT(u32, A.heap) = AT(u32, m); }

#ifdef CHECK
int ov_portalc(u32 mn, u32 mx) { int a = ov_portal(mn, mx), b = ((int (*)(u32, u32))A.portal)(mn, mx); if (a != b) { *(volatile u32 *)0x100 = mn; *(volatile u32 *)0x104 = mx; *(volatile u32 *)0x108 = a; *(volatile u32 *)0x10c = b; spu_stop(0x123); } return b; }
#endif
