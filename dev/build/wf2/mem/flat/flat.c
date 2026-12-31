/* flat.c - TEST PART (main processor, slow, only to measure the chip): writes every finished list of drawing commands of a picture again in ONE piece.
 * Blocks that the list calls stand in the stream itself (no call, no return), the pieces of 16 KB follow each other without jumps, empty words are gone, and commands that write a value which is there already are gone.
 * Called at the end of a picture, when all drawing jobs are finished and before the first command of the picture is given to the chip (instead of 61e7cc at 410700 and 410780).
 * The new lists lie in the free rest of the command memory of the picture (counter of the game). Only the first word of a list (jump to its first piece) is changed.
 * SW+0 mode: 0 = off, 8 = write the new lists but do not use them, 9 = use them (calls and jumps gone), +2 = without empty words, +4 = without repeated values,
 *            +10 (hex) = blocks that lie in the command memory of the picture (matrices of the figures) stay calls, +20 (hex) = without the 'condition off' that stands directly before the next condition
 * SW+4 mask: bit i = leave list i as it is
 * SW+8.. counters of the last picture: lists replaced, lists not finished, lists given up, words read, words written, ticks, bytes of the command memory before / after */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
#ifdef PC
extern u8 *MEM;
#define R(a) __builtin_bswap32(*(u32 *)(MEM + (u32)(a)))
#define W(a, v) (*(u32 *)(MEM + (u32)(a)) = __builtin_bswap32(v))
#define SYNC()
static u32 tick(void) { return 0; }
extern u32 SW;
static u32 add(u32 a, u32 n) { u32 o = R(a); W(a, o + n); return o; }
#define PTR(a) (MEM + (u32)(a))
#else
#define R(a) (*(volatile u32 *)(a))
#define W(a, v) (*(volatile u32 *)(a) = (v))
#define SYNC() __asm__ volatile("sync")
static inline u32 tick(void) { u32 t; __asm__ volatile("mftb %0" : "=r"(t)); return t; }
static u32 add(u32 a, u32 n) { u32 o, t; __asm__ volatile("1: lwarx %0,0,%2\n add %1,%0,%3\n stwcx. %1,0,%2\n bne- 1b" : "=&r"(o), "=&r"(t) : "b"(a), "r"(n) : "cr0", "memory"); return o; }
#define PTR(a) ((u8 *)(a))
#endif
#define JMP 0x20000000u
struct S { u32 reg[2048], cst[2048], vp[2048]; u16 rg[2048], cg[512], vg[512]; u32 fs[128], fe[128], ps[64], pe[64]; };
struct C { u32 o, oe, pool, cnt, lim, io, gen, mode, pend, at, out, bad, nf, np, off; struct S *s; };         /* fs/fe = memory of lists that are written again already; ps/pe = pieces of the list that is read now */
static u32 grab(struct C *c, u32 n) { if (R(c->cnt) + n > c->lim) return 0; return c->pool + add(c->cnt, n); }
static void old(struct C *c, u32 a, u32 e) { if ((c->mode & 1) && e - a >= 0x800 && c->np < 64) { c->s->ps[c->np] = a; c->s->pe[c->np++] = e; } }      /* commands of the old list from a to e were read: free when the whole list is done */
static int room(struct C *c, u32 n) {                      /* n words in one row, one word stays for a jump */
    while (c->o + 4 * n > c->oe) {
        u32 b = grab(c, 0x4000), e = b + 0x3ffc;
        if (!b) { if (!c->nf) { c->bad = 1; return 0; } b = c->s->fs[--c->nf]; e = c->s->fe[c->nf] - 4; }      /* the command memory is full: take the place of a list that is not used any more */
        if (b == c->oe + 4) c->oe = e; else { W(c->o, JMP | (b - c->io)); c->o = b; c->oe = e; }
    }
    return 1;
}
static void put(struct C *c, u32 h, u32 a, u32 n) {        /* head h, then n words from address a */
    u32 i; if (!room(c, n + 1)) return; W(c->o, h); for (i = 0; i < n; i++) W(c->o + 4 + 4 * i, R(a + 4 * i)); c->o += 4 + 4 * n; c->out += n + 1;
}
static void put1(struct C *c, u32 h, u32 v) { if (!room(c, 2)) return; W(c->o, h); W(c->o + 4, v); c->o += 8; c->out += 2; }
static int action(u32 r) {                                 /* commands that do something themselves or that are written twice on purpose: always stay */
    return r < 0x180 || r == 0x1a4 || r == 0x1a8 || (r >= 0xa20 && r < 0xa40) || r == 0x8e4 || (r >= 0x1700 && r < 0x1740) || (r >= 0x1800 && r < 0x1828) || (r >= 0x17c0 && r < 0x1800) || (r >= 0x1d6c && r < 0x1d78) || r == 0x1d94 || r == 0x1e98 || (r >= 0x1fd0 && r < 0x1fe0);
}
static void off(struct C *c) { if (c->off) { c->off = 0; put1(c, 0x41e98, 0x01000000); } }          /* a 'condition off' that was held back has a use */
static void cmd(struct C *c, u32 w, u32 a, u32 k) {        /* one command, its k words from address a on */
    struct S *s = c->s; u32 me = w & 0xfffc, i, lo, hi, g = c->gen, v;
    if (c->mode & 0x20) {
        if (me == 0x1e98 && k == 1) { c->off = R(a) == 0x01000000; if (c->off) return; }
        else if (me >= 0x2000 || (action(me) && me != 0x100 && me != 0x8e4 && me != 0x1710 && me != 0x1714 && !(me >= 0xa20 && me < 0xa40))) off(c);
    }
    if (!(c->mode & 4) || me >= 0x2000) { put(c, w, a, k); return; }
    if (w & 0x40000000) { s->rg[me >> 2] = 0; put(c, w, a, k); return; }
    if (me == 0x1efc) {
        u32 p = R(a), n = (k - 1) >> 2;
        if (((k - 1) & 3) || !n || p + n > 512) { for (i = 0; i < 512; i++) s->cg[i] = 0; put(c, w, a, k); return; }
        for (lo = n, hi = 0, i = 0; i < n; i++) {
            u32 *q = &s->cst[4 * (p + i)], x = a + 4 + 16 * i, v0 = R(x), v1 = R(x + 4), v2 = R(x + 8), v3 = R(x + 12);
            if (s->cg[p + i] == g && q[0] == v0 && q[1] == v1 && q[2] == v2 && q[3] == v3) continue;
            s->cg[p + i] = g; q[0] = v0; q[1] = v1; q[2] = v2; q[3] = v3; if (lo == n) lo = i; hi = i + 1;
        }
        if (lo == n) return;
        if (!room(c, 2 + 4 * (hi - lo))) return;
        W(c->o, (1 + 4 * (hi - lo)) << 18 | 0x1efc); W(c->o + 4, p + lo); for (i = 0; i < 4 * (hi - lo); i++) W(c->o + 8 + 4 * i, R(a + 4 + 16 * lo + 4 * i)); c->o += 8 + 16 * (hi - lo); c->out += 2 + 4 * (hi - lo); return;
    }
    if (me == 0x1e9c) {
        if (k > 2) { c->bad = 2; return; }
        c->pend = R(a); if (k == 2 && !(s->rg[0x1ea0 >> 2] == g && s->reg[0x1ea0 >> 2] == R(a + 4))) { s->rg[0x1ea0 >> 2] = g; s->reg[0x1ea0 >> 2] = R(a + 4); put1(c, 0x41ea0, R(a + 4)); }
        return;
    }
    if (me >= 0xb80 && me < 0xc00) {
        u32 p = c->pend, n = k >> 2, same = 1;
        if (me != 0xb80 || (k & 3) || p + n > 512) { c->bad = 3; return; }
        for (i = 0; i < n; i++) {
            u32 *q = &s->vp[4 * (p + i)], x = a + 16 * i, v0 = R(x), v1 = R(x + 4), v2 = R(x + 8), v3 = R(x + 12);
            if (s->vg[p + i] == g && q[0] == v0 && q[1] == v1 && q[2] == v2 && q[3] == v3) continue;
            s->vg[p + i] = g; q[0] = v0; q[1] = v1; q[2] = v2; q[3] = v3; same = 0;
        }
        c->pend = p + n; if (same) return;
        if (c->at != p) put1(c, 0x41e9c, p);
        c->at = p + n; put(c, w, a, k); return;
    }
    for (i = 0; i < k; i++) if (action(me + 4 * i)) { for (i = 0; i < k; i++) if (me + 4 * i < 0x2000) s->rg[(me >> 2) + i] = 0; put(c, w, a, k); return; }
    for (lo = k, hi = 0, i = 0; i < k; i++) {
        u32 x = (me >> 2) + i; if (x >= 2048) { c->bad = 4; return; } v = R(a + 4 * i);
        if (s->rg[x] == g && s->reg[x] == v) continue;
        s->rg[x] = g; s->reg[x] = v; if (lo == k) lo = i; hi = i + 1;
    }
    if (lo < k) put(c, (hi - lo) << 18 | (me + 4 * lo), a + 4 * lo, hi - lo);
}
static u32 flat(struct C *c, u32 h, u32 *rd) {             /* list with head h; returns the address of the new one or 0 */
    u32 a = h + 0x80, ret = 0, in = 0, start, n = 0, w, k, t, rs = a;
    c->bad = 0; c->off = 0; c->gen++; c->pend = c->at = ~0u; if (!room(c, 64)) return 0; c->o = (c->o + 15) & ~15u; start = c->o;
    for (;;) {
        if (++n > 2000000) { c->bad = 5; break; }
        w = R(a);
        if ((w & 0xe0000003) == JMP) {
            t = c->io + (w & 0x1ffffffc);
            if (t == h + 0x10 && !ret) { off(c); old(c, rs, a + 4); w = R(t); if ((w & 3) != 2) { c->bad = 6; break; } in = 1; ret = h + 0x14; a = c->io + (w & 0x1ffffffc); continue; }      /* the end: the block at the head, then the jump back */
            if (t == a) { c->bad = 7; break; }
            if (!ret) { old(c, rs, a + 4); rs = t; }
            a = t; continue;
        }
        if ((w & 3) == 2 && (c->mode & 0x10) && !ret && c->io + (w & 0x1ffffffc) - c->pool < 0x400000) {
            off(c); if (!room(c, 1)) break; W(c->o, w); c->o += 4; c->out++; a += 4;
            if (c->io + (w & 0x1ffffffc) - c->pool >= 0x379b00) for (k = 0; k < 372; k++) c->s->cg[k] = 0; else { c->gen++; c->pend = c->at = ~0u; }
            continue;
        }
        if ((w & 3) == 2) { if (ret) { c->bad = 8; break; } ret = a + 4; a = c->io + (w & 0x1ffffffc); (*rd)++; continue; }
        if (w == 0x20000) { if (!ret) { c->bad = 9; break; } a = ret; ret = 0; if (in) break; continue; }
        if (w & 0xa0030003) { c->bad = 10; break; }
        k = w >> 18 & 0x7ff; *rd += 1 + k;
        if (!k) { if (!(c->mode & 2)) { if (!room(c, 1)) break; W(c->o, 0); c->o += 4; c->out++; } a += 4; continue; }
        cmd(c, w, a + 4, k); if (c->bad) break; a += 4 + 4 * k;
    }
    if (c->bad || !room(c, 1)) return 0;
    W(c->o, JMP | (h + 0x14 - c->io)); c->o += 4; c->out++; return start;
}
void flat_all(void) {
    struct C c; u32 mode = R(SW), mask = R(SW + 4), pb, num, n, i, j, k = 0, done = 0, open = 0, bad = 0, rd = 0, t0, b, before, why = 0, pass, more;
    if (!(mode & 8)) return;
    t0 = tick(); pb = R(0xe0be58); c.io = R(0x1987480); if (!pb) return; c.pool = R(pb + 0xca508); c.cnt = pb + 0xda268; c.lim = R(0x1b7e508); num = R(pb + 0xca60c); if (!c.pool) return;
    if (c.lim > 0x36c000) c.lim = 0x36c000;
    c.lim -= 0x10000;                                      /* four pieces stay for the lists that the game writes later in this picture */
    before = R(c.cnt); n = before >> 14; if (n > 64) n = 64; b = grab(&c, 0x8000); if (!b) { W(SW + 16, 999); return; }
    c.s = (struct S *)PTR(b); for (i = 0; i < 2048; i++) c.s->rg[i] = 0; for (i = 0; i < 512; i++) c.s->cg[i] = c.s->vg[i] = 0;
    c.mode = mode; c.gen = 0; c.out = 0; c.nf = c.np = 0; b = grab(&c, 0x4000); if (!b) return; c.o = b; c.oe = b + 0x3ffc;
    for (pass = 0, more = 1; pass < 4 && more; pass++) for (more = 0, bad = 0, k = 0, i = 0; i < n; i++) {     /* a list that found no memory gets another chance when others are done */
        u32 h = c.pool + 0x4000 * i, f, o0 = c.o, e0 = c.oe, f0 = c.nf, c0 = R(c.cnt);
        if (R(h + 8) != pb || R(h + 12) != num || (R(h + 16) & 3) != 2) continue;
        j = k++; if (R(h) != (JMP | (h - c.io + 0x80)) || R(h + 4)) { open += !pass; continue; }
        if (mask >> (j & 31) & 1) continue;
        c.np = 0; if (!(mode & 1) && pass) continue; f = flat(&c, h, &rd);
#ifdef PC
        printf("pass %d list %d head %x new %x bad %d words read so far %d written %d\n", pass, j, h, f, c.bad, rd, c.out);
#endif
        if (!f) { bad++; why = c.bad; c.o = o0; c.oe = e0; c.nf = f0; if (R(c.cnt) > c0 && c.nf < 128) { c.s->fs[c.nf] = c.pool + c0; c.s->fe[c.nf++] = c.pool + R(c.cnt); } continue; }
        SYNC(); if (mode & 1) W(h, JMP | (f - c.io)); done++; more = 1;
        while (c.np && c.nf < 128) { c.np--; c.s->fs[c.nf] = c.s->ps[c.np]; c.s->fe[c.nf++] = c.s->pe[c.np]; }
    }
    SYNC(); if (!done && !bad) return; W(SW + 8, done); W(SW + 12, open); W(SW + 16, bad | why << 16); W(SW + 20, rd); W(SW + 24, c.out); W(SW + 28, tick() - t0); W(SW + 32, before); W(SW + 36, R(c.cnt)); W(SW + 40, R(SW + 40) + 1);
}
