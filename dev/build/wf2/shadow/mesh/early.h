/* early.h (part of sim2.c, environment CHECK=1): is every shortened list complete in the memory before the command that uses it gets there, and is no list written over while the chip may still read it?
 * Every transfer into the memory has a number. For each block of 16 bytes: number of the last transfer that wrote it, and the last picture in which a draw read it. At the end of a job all commands that
 * the job has written are searched for "index address" (181c) that point into our memory, the ranges (1824) behind them are read like the chip does, and the numbers are compared. */
#define NB (166723584 / 16)
static u32 cworld, ccorn, ctwo; static u32 *whn, *usd, seqn, nputs, round_, chk, cdraw, cbad, cover, clate = ~0u; static struct { u32 e, n; } puts_[200000];
static u32 blk(u32 e) { return (e - 0x30000000u) >> 4; }
static void early_put(u32 e, u32 n) {
    u32 b; if (!chk) return; seqn++; if (e < 0x30000000u || e + n > 0x30000000u + 166723584u) return;
    for (b = blk(e); b <= blk(e + n - 1); b++) { if (own(e, n) && usd[b] && round_ + 1 - usd[b] == 2) ctwo++;      /* used two pictures ago: allowed, the game writes over its own commands of that picture, too */
        if (own(e, n) && usd[b] && round_ + 1 - usd[b] <= 1) { if (cover++ < 5) printf("  WRITTEN OVER: block %x of a list that picture %u has used, now picture %u\n", 0x30000000 + 16 * b, usd[b] - 1, round_); } whn[b] = seqn; }
    if (!own(e, n)) { if (nputs >= 200000) { printf("early.h: too many transfers\n"); exit(1); } puts_[nputs].e = e; puts_[nputs++].n = n; } }
static void early_job(void) {
    u32 i, a, k, b; if (!chk) return;
    for (i = 0; i < nputs; i++) for (a = (puts_[i].e + 3) & ~3u; a + 8 <= puts_[i].e + puts_[i].n + 4; a += 4) {
        u32 w = m32(a), l, x, c, steps = 0, on = 0, vb = 0; if (w != 0x0008181c && w != 0x0004181c) continue;
        l = 0x30000000u + (m32(a + 4) & 0x7fffffff); if (!own(l, 2)) continue;
        if (a >= puts_[i].e + 16 && m32(a - 16) == 0x41680 && m32(a - 8) == 0x41714) { vb = 0x30000000u + (m32(a - 12) & 0x7fffffff); if (!own(vb, 12)) vb = 0; }      /* mesh: finished corners in our memory */
        c = whn[blk(a)] < whn[blk(a + 4)] ? whn[blk(a)] : whn[blk(a + 4)];                     /* the first moment at which the chip could read this command */
        for (x = a + (w >> 18 & 0x7ff) * 4 + 4; steps < 4000; steps++) {
            u32 v = m32(x), n = v >> 18 & 0x7ff, me = v & 0xffff;
            if ((v & 0xe0000003u) == 0x20000000) { if (0x30000000u + (v & 0x1ffffffc) == x) break; x = 0x30000000u + (v & 0x1ffffffc); continue; }
            if ((v & 3) == 1) { x = 0x30000000u + (v & 0xfffffffc); continue; }
            if (v & 3) break;
            if (me == 0x181c) break;
            if (me == 0x1808) { if (!m32(x + 4) && on) break; on = 1; }
            if (me == 0x1824) for (k = 1; k <= n; k++) { u32 r = m32(x + 4 * k), f = l + 2 * (r & 0xffffff), z = f + 2 * ((r >> 24) + 1) - 1;
                for (b = blk(f); b <= blk(z); b++) { if (!whn[b] || whn[b] >= c) { if (cbad++ < 5) printf("  TOO EARLY: command at %x (transfer %u) uses block %x written by transfer %u\n", a, c, 0x30000000 + 16 * b, whn[b]); } else if (c - whn[b] < clate) clate = c - whn[b]; usd[b] = round_ + 1; }
                if (vb) for (; f < z; f += 2) { u8 *q_ = ea(f); u32 ix = q_[0] << 8 | q_[1], e0 = vb + 12 * ix; ccorn++; if (!own(e0, 12)) { if (cbad++ < 5) printf("  CORNER OUTSIDE: %x\n", e0); continue; } for (b = blk(e0); b <= blk(e0 + 11); b++) { if (!whn[b] || whn[b] >= c) { if (cbad++ < 5) printf("  CORNER TOO EARLY: %x\n", e0); } usd[b] = round_ + 1; } } }
            x += 4 + 4 * n; }
        cdraw++; if (vb) cworld++; }
    nputs = 0; }
