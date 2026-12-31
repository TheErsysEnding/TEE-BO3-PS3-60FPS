"""mkfilt.py: base_a.c (author's filter + the corrections of attack_models_a) + the guards of attack_models_b -> filt.c. Every replaced text must be there exactly once."""
s = open('base_a.c', encoding='utf8').read(); assert '\r' not in s
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100]); s = s.replace(a, b)
# ---- the end of the memory for commands
r('''#define LIMIT 0x280000                       /* take no command memory behind this place, the rest stays for the game (it uses up to 174000 of 36fb00 in the largest horde) */
#endif
''', '''#define LIMIT 0x300000                       /* take no command memory behind this place */
#endif
#define FDS 0x3422080u                       /* 1997400 + 1a8ac80: the two picture blocks take turns, so this minus our block = block of the picture before */
#define NOTE 0x36f000                        /* 128 bytes at the end of each of the two command memories: pieces taken by our lists in its last picture, one word per kind of list. Everybody takes pieces of 16 KB, the last one ends at 36c000; behind 36fa80 other parts have their places */
#define ROOM 0x35c000                        /* game + our lists together shall end here (36c000 without 4 pieces) */
#define TOP 0x39f00000u                      /* end of the mapped main memory */
''')
r('#define ND 80                                /* draws per round (4 KB of commands hold 73) */', '#define ND 74                                /* draws per round (4 KB of commands hold 73) */')
r('static vf C[24], cam[4]; static vu tmpq[1]; static vu lows[2];', 'static vf C[24], cam[4]; static vu tmpq[1]; static vu lows[2];')
r('VAR(u32, S_nd, 0)', 'VAR(u32, S_cap, 0) VAR(u32, S_got, 0) VAR(u32, S_nd, 0)')
r('''static COLD u32 grab(u32 n) {                                                        /* takes n bytes (multiple of 16 KB), returns the place or ~0 */
    u32 ea = S_fd + 0xda268, o; volatile u32 *p = (volatile u32 *)(line + (ea & 124));
    if (!S_pool) { dma(tmpq, S_fd + 0xca500, 16, T_CMD, GET); done(1 << T_CMD); S_pool = spu_extract(tmpq[0], 2); }
    do { dma(line, ea & ~127, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); o = *p; if (o + n > head[3]) return ~0u; *p = o + n; spu_dsync(); dma(line, ea & ~127, 128, 0, PUTLLC); } while (spu_readch(MFC_RdAtomicStat) & 1);
    return S_pool + o;
}''', '''static COLD u32 kind(void) { u32 k = *(u8 *)(JOB + 60); return k < 29 ? *(u8 *)(JOB + 67) : k; }          /* number of the list: r_draw_depth has it here; the other jobs have an address there and the list 7 bytes behind */
static COLD void cmd(const void *ls, u32 ea, u32 n, u32 c) { dma(ls, ea, n, T_CMD, c); done(1 << T_CMD); }
static COLD int word2(u32 ea) { cmd(tmpq, ea, 16, GET); return spu_extract(tmpq[0], 2); }
/* takes n bytes (multiple of 16 KB), returns the place or ~0. The memory is shared with all commands of the picture; when it is full the game's own lists lose their end. Most of our lists are made before the last jobs of the game ask,
 * so the counter alone does not protect them: every job has a limit (20, 12 or 4 pieces, 56 for all jobs together), and the limits shrink when the picture before left less than 64 pieces beside our lists */
static COLD u32 grab(u32 n) {
    u32 k = kind() & 31, o; vu q;
    if (!S_pool) {
        int b, i; q = spu_splats(0u); S_pool = word2(S_fd + 0xca500); b = (int)(ROOM - word2(FDS - S_fd + 0xda260)) >> 14; cmd(line, word2(FDS - S_fd + 0xca500) + NOTE, 128, GET);
        for (i = 0; i < 128; i += 16) q = spu_add(q, *(vu *)(line + i));
        q = spu_add(q, spu_rlqwbyte(q, 8)); q = spu_add(q, spu_rlqwbyte(q, 4)); o = spu_extract(q, 0); if (o <= 64) b += o;                       /* a larger number is not ours */
        if (b > 64) b = 64; if (b < 0) b = 0; S_cap = (k == 29 ? 20 : k == 1 ? 12 : 4) * b >> 6;
    }
    o = ~0u;
    if (S_got + (n >> 14) <= S_cap) {
        for (;;) {                                                              /* the counter = word 2 of piece 6 of its line (S_fd is a multiple of 128) */
            dma(line, S_fd + 0xda200, 128, 0, GETLLAR); (void)spu_readch(MFC_RdAtomicStat); q = ((vu *)line)[6]; o = spu_extract(q, 2); if (o + n > head[3]) { o = ~0u; break; }
            ((vu *)line)[6] = spu_insert(o + n, q, 2); spu_dsync(); dma(line, S_fd + 0xda200, 128, 0, PUTLLC); if (!(spu_readch(MFC_RdAtomicStat) & 1)) { o += S_pool; S_got += n >> 14; break; }
        }
    }
    tmpq[0] = spu_splats(S_got); cmd((u32 *)tmpq + (k & 3), S_pool + NOTE + 4 * k, 4, PUT); return o;
}''')
r('static void clear(struct draw *d)','static COLD void clear(struct draw *d)'); r('__attribute__((noinline, used)) void go(','__attribute__((noinline, used, optimize("Os"))) void go(')
# ---- corners outside of the memory
r('''    p->n0 = p->n1 = 0;
    if (p->first ||''', '''    p->n0 = p->n1 = 0;
    if (d->vb + ((p->hi + 4) << sh) > TOP) goto wide;                           /* numbers that lead out of the memory (never seen): the draw stays as it is */
    if (p->first ||''')
r('if (p->hi + 4 - low > RING) { p->wide = 1; S_low = 0x7fffffff; S_top = 0; ps++; st[7]++; return 1; }', '''if (p->hi + 4 - low > RING) {
wide:       p->wide = 1; S_low = 0x7fffffff; S_top = 0; ps++; st[7]++; return 1; }''')
# ---- indices outside of the memory; draws and commands that go on behind the end of the piece
r('static u32 *draw(u32 *w) {', 'static u32 *draw(u32 *w, u32 *end) {')
r('    x = w[8]; if (x & 0xffffff) return z - 2;', '    if (z > end) return z; x = w[8]; if (x & 0xffffff) return z - 2;')
r('if (!S_ok || n < head[2] || S_full || n > 65000 || (int)S_pos >= 0 || (S_pos & (S_sz - 1))) return z;', 'if (!S_ok || n < head[2] || S_full || n > 65000 || (int)S_pos >= 0 || (S_pos & (S_sz - 1)) || spu_extract(a, 3) > TOP - IO - 2 * n) return z;')
r('if (x == 0x41714) { w = draw(w); if (w[0] == 0x417c8) w += 2; if (w[0] == 0x41800) w += 2; continue; }', 'if (x == 0x41714) { w = draw(w, e); continue; }')
r('''        w += n;
    }
}''', '''        w += n;
    }
    if (w > e) S_dead = S_chk = 1;                                              /* a command goes on behind the end of the piece (never seen): the next piece begins in the middle of it, nothing is known any more */
}''')
r('0); continue; }          /* zero words: up to four at once */', '0); if (w > e) w = e; continue; }          /* zero words: up to four at once */')
# ---- the number of the list
r('k = *(u8 *)(JOB + 60); if (k < 29) k = *(u8 *)(JOB + 67); S_on = head[1] & (k >= 29 ? 1 : k == 0 || k == 7 ? 8 : 4);                 /* r_draw_depth: kind of the list; the other jobs have an address there and the list 7 bytes behind */', 'k = kind(); S_on = head[1] & (k >= 29 ? 1 : k == 0 || k == 7 ? 8 : 4);')
# ---- a draw inside of a called block: its words lie in the buffer of the indices here and nobody would write them back
r('if (k == 2) { walk((u32 *)(ib + (a & 127)), (u32 *)(ib + cend)); return; }', 'if (k == 2) { u32 f = S_full; S_full = 1; walk((u32 *)(ib + (a & 127)), (u32 *)(ib + cend)); S_full = f; return; }        /* a draw in there (never seen) stays as it is: this copy lies in the buffer for the indices, nobody writes it back */')
# ---- from attack_models_a (READY 02:09, his fix/call.c): no reading at an address that nobody knows
r('u32 k; S_chk = 1; for (k = 0; k < S_npg; k++) if (pg[k].ea == a) { S_prog = pg[k].ok; return; }', 'u32 k; S_chk = 1; if (S_dead || a > TOP - IBS) { S_dead = 1; return; }          /* nothing is known any more (maybe these words are no commands at all), or no mapped memory: do not read there */\n    for (k = 0; k < S_npg; k++) if (pg[k].ea == a) { S_prog = pg[k].ok; return; }')
# ---- the stack of the job: seen down to 3c570 at this place, the way of this program needs 2,144 bytes below its caller, its last buffer ends at 3b000
r('    if (S_on) { walk((u32 *)b, (u32 *)e); run(); if (S_oe) swap(1); }', '    { register u32 sp asm("$sp"); if (sp < 0x3b900) S_on = 0; }                   /* the stack of the job is much deeper here than ever seen (another kind of draw on another map?): it would meet the end of ring, so the rest of this list stays as it is. What must live between two pieces lies far below */\n    if (S_on) { walk((u32 *)b, (u32 *)e); run(); if (S_oe) swap(1); }')
open('filt.c', 'w', encoding='utf8', newline='\n').write(s); print('filt.c', len(s))
