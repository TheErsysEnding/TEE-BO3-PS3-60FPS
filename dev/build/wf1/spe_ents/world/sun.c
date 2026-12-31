/* sun.c: new loop of the SPE program r_add_bsp_sun (which surfaces of the map throw a shadow of the sun, sorted into runs of the same material).
   The old function looked at every surface by itself; here 128 surfaces at once, then the set bits by counting zeros. Same answers, same order. */
#include "world.h"
#define SEEN ((vu *)0xae80)                          /* surface 0 = top bit of the first word */
#define CAST ((vu *)0x8e80)                          /* surface 0 = LOWEST bit of the first word */
extern void old_flush(vu key, u32 list, u32 n, u32 a, u32 b);                          /* 4a08 */
static const vu CONSTS[2] = { { 0x0008040cu, 0x020a060eu, 0x0109050du, 0x030b070fu }, { 0x03020100, 0x07060504, 0x0b0a0908, 0x0f0e0d0c } };
IN vu turn(vu a) { vb t = (vb)CONSTS[0], q = (vb)spu_shuffle(a, a, (vb)CONSTS[1]), m = spu_splats((u8)15); return spu_or(spu_sl((vu)spu_shuffle(t, t, spu_and(q, m)), 4), (vu)spu_shuffle(t, t, spu_and((vb)spu_rlmask((vu)q, -4), m))); }       /* the bits of every word the other way round */
STUBF("exit", 464)
SEC("a") __attribute__((naked)) void n_loop(void)
{
    register u32 a asm("$84"), i asm("$81"), end asm("$90");
    vu last = spu_splats(~0u), key; u32 list, n = 0, have = ~0u, next = ~0u, half = 0, cur = 0, nxt = 0, g;
    asm volatile("ai %0,$1,304+32" : "=r"(list), "=r"(a), "=r"(i), "=r"(end));         /* the same place on the stack as in the old function */
    clean_tags();
    for (g = i >> 7; g << 7 < end; g++) {
        vu q = spu_and(SEEN[g], turn(CAST[g])); u32 k, base = (g << 7) - 1;
        if (!spu_extract(spu_orx(q), 0)) continue;
        for (k = 0; k < 4; k++, base += 32, q = spu_rlqwbyte(q, 4)) {
            vu w = q; u32 s = base;
            while (spu_extract(w, 0)) {
                vu c = spu_add(spu_cntlz(w), 1); s += spu_extract(c, 0); w = spu_sl(w, c);
                if (s < i) continue; if (s >= end) goto done;
                if (__builtin_expect(s >> 6 != have, 0)) {
                    have = s >> 6; half ^= 1; if (next != have) nxt = fetch(0x8910, have, half);
                    cur = nxt;
                    for (next = have + 1; next << 6 < end; next++) {
                        vu v = spu_and(SEEN[next >> 1], turn(CAST[next >> 1])); v = spu_rlqwbyte(v, 8 * (next & 1));
                        if (spu_extract(v, 0) | spu_extract(v, 1)) { nxt = fetch(0x8910, next, half ^ 1); break; }
                    }
                    wait_tag(TW + half);
                }
                { u32 p = 8 * s + cur; key = spu_rlqwbyte(Q(p), p); }
                if ((spu_extract(spu_gather(spu_cmpeq(key, last)), 0) & 12) != 12) { if (n) old_flush(last, list, n, a, a + 2176); last = key; n = 0; }
                ((u16 *)list)[n++] = s;
                if (n > 127) { old_flush(last, list, n, a, a + 2176); n = 0; }
            }
        }
    }
done:
    if (n) old_flush(last, list, n, a, a + 2176);
    clean_tags(); asm volatile("br n_exit");
}
