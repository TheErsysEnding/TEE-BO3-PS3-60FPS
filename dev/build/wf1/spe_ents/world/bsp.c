/* bsp.c: new main loop of the SPE program r_add_bsp (which surfaces of the map are drawn, sorted into runs of the same material).
   The old loop looked at every bit of the visibility by itself, tested one light after the other and fetched windows of 64 records that nobody needed.
   Same answers, same order of the results. */
#include "world.h"
#define BITSB ((u32 *)0xfe00)
#define BITSC ((u32 *)0x11e00)
#define GLOB (*(u8 **)0x165d0)
#define PLANES (*(u32 *)0x13fa0)
extern u32 old_cull(u32 planes, u32 n, u32 mins, u32 maxs);                            /* 61c8 */
extern void flushw(vu key, u32 run, u32 n, u32 a, u32 b);                              /* waits until the flags are written (tag 22), then the old 48d0: like before nobody can see a run whose flag is missing */
asm(".section .text.c,\"ax\"\n.globl flushw\nflushw: ilhu $2,0x40\n wrch $ch22,$2\n il $2,2\n wrch $ch23,$2\n rdch $2,$ch24\n br old_flush\n .previous\n");
static const vu ONES __attribute__((aligned(16))) = { 0x01010101, 0x01010101, 0x01010101, 0x01010101 };
SEC("b") NI vu fetch2(u32 n, u32 h) { u32 a = fetch(0x13ff0, n, h), b = fetch(0x13fb0, n, h); return spu_insert(b, spu_promote(a, 0), 1); }
STUBS("exit")
SEC("a") __attribute__((naked)) void n_loop(void)
{
    register u32 i asm("$83"), end asm("$95"), runs asm("$93"), lights asm("$96"), nl asm("$97"), two asm("$94");
    vf X, Y, Z, R; vu T, cur, nxt; vu z = spu_splats(0u); vb s0 = SPL(0), s1 = SPL(1), s2 = SPL(2), s3 = SPL(3); u32 have = ~0u, next = ~0u, half = 0, w;       /* half: the half of the present window */
    asm volatile("" : "=r"(i), "=r"(end), "=r"(runs), "=r"(lights), "=r"(nl), "=r"(two));
    HOIST(s0); HOIST(s1); HOIST(s2); HOIST(s3); HOIST(z);
    {   /* the lights (never more than four: the job loads 4 x 352 bytes) turned into x, y, z, radius and kind */
        vb p = pat(lights), H = HI, L = LO; vu a, b, c, d; HOIST(H); HOIST(L);
#define FOUR(o) a = spu_shuffle(Q(lights + o), Q(lights + o + 16), p); b = spu_shuffle(Q(lights + o + 352), Q(lights + o + 368), p); c = spu_shuffle(Q(lights + o + 704), Q(lights + o + 720), p); d = spu_shuffle(Q(lights + o + 1056), Q(lights + o + 1072), p);
        FOUR(32) { vu e = spu_shuffle(a, c, H), f = spu_shuffle(b, d, H), g = spu_shuffle(a, c, L), h = spu_shuffle(b, d, L); X = (vf)spu_shuffle(e, f, H); Y = (vf)spu_shuffle(e, f, L); Z = (vf)spu_shuffle(g, h, H); R = (vf)spu_shuffle(g, h, L); R = FM(R, R); }
        FOUR(0) T = spu_shuffle(spu_shuffle(a, c, H), spu_shuffle(b, d, H), H); T = spu_cmpeq(spu_and(T, spu_splats(0xff000000u)), spu_splats(0x05000000u));
        T = spu_and(spu_add(T, 2), spu_cmpgt(spu_splats(nl), ((vu){0, 1, 2, 3})));     /* 1 = kind 5, 2 = another kind */
    }
    clean_tags(); cur = nxt = z;
    while (i < end) {
        u32 n, found, r = runs, rec; vu key, hit, st, k2; vf a, b;
        w = BITS[i >> 5] << (i & 31); if (!w) { i = (i | 31) + 1; continue; }
        i += spu_extract(spu_cntlz(spu_promote(w, 0)), 0); if (!(i < end)) break;
        if (i >> 6 != have) {
            have = i >> 6; half ^= 1;
            if (next != have) nxt = fetch2(have, half);
            cur = nxt;
            for (next = have + 1; next << 6 < end; next++) { u32 q = (u32)BITS + 8 * next; vu v = spu_rlqwbyte(Q(q), q); if (spu_extract(spu_or(v, spu_rlqwbyte(v, 4)), 0)) { nxt = fetch2(next, half ^ 1); break; } }
            wait_tag(TW + half);
        }
        { u32 q = 8 * i + spu_extract(cur, 0); key = spu_rlqwbyte(Q(q), q); }
        if (two && !((BITSB[i >> 5] | BITSC[i >> 5]) & 0x80000000u >> (i & 31))) { vb m = spu_maskb(0x4040); key = spu_sel(key, (vu)spu_and(m, 0x10), (vu)spu_and(m, 0xf0)); r += 2688; }
        rec = mul16(i, 96) + spu_extract(cur, 1) + 68; { vb p = pat(rec); vf q = (vf)Q(rec + 16); a = spu_shuffle((vf)Q(rec), q, p); b = spu_shuffle(q, (vf)Q(rec + 32), p); }
        {   /* distance of the box from the four lights, squared (old: 40f8) */
            vf o = (vf)z, a0 = FS(spu_shuffle(a, a, s0), X), a1 = FS(X, spu_shuffle(a, a, s3)), b0 = FS(spu_shuffle(a, a, s1), Y), b1 = FS(Y, spu_shuffle(b, b, s0)), c0 = FS(spu_shuffle(a, a, s2), Z), c1 = FS(Z, spu_shuffle(b, b, s1));
#define SQ(q) spu_sel(FM(q, q), o, spu_cmpgt(o, q))
            vf d = FA(FA(FA(SQ(c0), SQ(b0)), SQ(b1)), FA(FA(SQ(a0), SQ(a1)), SQ(c1)));
            hit = spu_andc(T, spu_cmpgt(d, R));
        }
        hit = spu_orx(hit); found = spu_extract(hit, 0);
        if (__builtin_expect(found & 2, 0)) if (!old_cull(PLANES, 6, rec, rec + 12)) found &= 1;
        key = spu_sel(key, spu_shuffle(spu_sl(spu_promote(found, 0), 30), z, ((vb){16,16,16,16,0,1,2,3,16,16,16,16,16,16,16,16})), ((vu){0, 0xc0000000u, 0, 0}));
        st = Q(r + 2560); n = spu_extract(st, 0); k2 = spu_rlqwbyte(key, 8);
        if ((spu_extract(spu_gather(spu_cmpeq(st, k2)), 0) & 3) != 3) {
            u32 k0 = spu_extract(key, 0);
            if (n) flushw(spu_rlqwbyte(st, 8), r, n, r + 256, r + 2432);
            if ((k0 & 0x00fff000) != 0x00101000) { u32 ea = *(u32 *)(GLOB + 372) + 0x39800 + (k0 >> 12 & 255); dma((u32)&ONES + (ea & 15), ea, 1, TW + 2, 0x20); }       /* the flag "this probe is used" */
            n = 0;
        }
        ((u16 *)r)[n++] = i;
        if (n > 127) { flushw(key, r, n, r + 256, r + 2432); n = 0; }
        Q(r + 2560) = spu_insert(n, k2, 0); i++;
    }
    clean_tags(); asm volatile("br n_exit" : : "r"(runs));
}
