s=open('cut.c',encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
# ---- end of the map: the commands of the common draw
rep('''COLD void fini(void) {
    u32 *h;
    if (!spu_extract(*(vu *)FLAG_LS, 0)) return;
    *(vu *)FLAG_LS = spu_splats(0u); done();''','''/* mesh: writes the common draw to the place that was called: own program (slots 508..511, the game never uses more than 147), per corner address one BEGIN .. END, then everything back to what the game has written there */
static COLD void finish(void) {
    static const vu P[4] = { { 0x00009c6c, 0x0097502a, 0x8106c0c3, 0x6041fffc },        /* MUL R1, v0.y, c373      : the last four instructions of the game's calculation, */
        { 0x00009c6c, 0x01174000, 0x0106c0c3, 0x60a1fffc },                                /* MAD R1, v0.x, c372, R1  : with the world corner as input */
        { 0x00009c6c, 0x01176055, 0x0106c0c3, 0x60a1fffc },                                /* MAD R1, v0.z, c374, R1 */
        { 0x401f9c6c, 0x0117707f, 0x8106c0c3, 0x60a1ff81 } };                                /* MAD HPOS, v0.w (1), c375, R1; end */
    vu *o = (vu *)LS_OUT, *s; u32 *w = (u32 *)LS_W, i;
    if (!sub) return;
    o[0] = (vu){ 0, 0x41e9c, 508, 16 << 18 | 0xb80 }; for (i = 0; i < 4; i++) o[1 + i] = P[i];
    o[5] = (vu){ 0x41ea0, 508, 0x41740, 0x10c32 }; o += 6;                                 /* corners: 3 floats, 12 bytes */
#define GROUP(a, from, to) o[0] = spu_insert((a) + 0x50000000, ((vu){ 0x41680, 0, 0x41714, 0 }), 1); o[1] = spu_insert(low + 0x50000000, ((vu){ 2 << 18 | 0x181c, 0, 0x11, 0 }), 1); \\
        o[2] = (vu){ 0x41808, 5, 0, 0 }; o += 3; for (s = (vu *)&w[from]; s < (vu *)&w[to]; ) *o++ = *s++; *o++ = (vu){ 0x41808, 0, 0, 0 };
    if (na > 1) { w[0] = 0x40000000 | (na - 1) << 18 | 0x1824; for (i = na; i & 3; i++) w[i] = 0; GROUP(poolA + OFF_LIST, 0, i) }                 /* 0 = no command */
    if (nb < CAPW) { i = nb - 1; w[i] = 0x40000000 | (CAPW - nb) << 18 | 0x1824; while (i & 3) w[--i] = 0; GROUP(poolB + 0x80, i, CAPW) }
    o[0] = spu_insert(spos, ((vu){ 0x41680, 0, 0x41740, 0x10845 }), 1); o[1] = (vu){ 0x41714, 0, 0x41ea0, 0 }; o[2] = (vu){ 0x20000, 0, 0, 0 };
    ch(LS_OUT, sub, (u32)(o + 3) - LS_OUT, PUT); done(); sub = 0; }

/* mesh: first finished thing of the map: a piece of command memory for the common draw (like the game takes its own pieces), and the call of it in front of the command that comes next. 0: not possible here */
static COLD u32 begin(u32 ctx, u32 *cmd, u32 pos) {
    u32 o, cur = cmd[2];
    if (noway || cur + 16 > cmd[1] || plen > 0x2000000) return 0;                                            /* no room in this buffer: the next thing will do it */
    o = ((u32 (*)(u32, u32))0x179f0)(*(u32 *)0x26b20, 0x4000);                            /* the game's function: atomic addition, returns the old value */
    if ((int)o > (int)(*(u32 *)(*(u32 *)0x26b90 + 608) - 0x4000)) { noway = 1; return 0; }
    sub = *(u32 *)0x26b10 + o; *(u32 *)cur = (sub & 0x0fffffff) | 2; cmd[2] = cur + 4;
    st0 = *(vu *)(ctx + 1152); st1 = *(vu *)(ctx + 1216); spos = pos; low = poolA < poolB ? poolA : poolB; na = 1; nb = CAPW;
    fw_ = (vu){ (poolA + OFF_LIST - low) >> 1, ((poolB + 0x80 - low) >> 1) - UNIT / 2 * RA, 0, 0 }; return 1; }

/* mesh: a finished thing (t triangles at place p of the ring) comes into the common draw. Returns 0 = nothing to draw here, or n = the game's own list (other state of the chip than the first one, or no memory) */
static inline u32 same(u32 ctx) { return !spu_extract(spu_orx(spu_or(spu_xor(st0, *(vu *)(ctx + 1152)), spu_xor(st1, *(vu *)(ctx + 1216)))), 0); }
static inline __attribute__((always_inline)) u32 world(u32 p, u32 t, u32 n, u32 ctx, u32 *cmd, u32 pos) {
    u32 i = p & 0xffff, c = 3 * t, k; vu q, a, w, x;
    if (__builtin_expect(!sub, 0) && !begin(ctx, cmd, pos)) return n;
    if (__builtin_expect(!same(ctx), 0)) return n;
    if (__builtin_expect(na + 12 > nb, 0)) { finish(); if (!begin(ctx, cmd, pos)) return n; }
    q = cw_; a = spu_cmpgt(spu_splats((u32)RA), spu_promote(i, 0)); a = spu_shuffle(a, a, W4(0, 0, 0, 0));             /* all ones: first pool */
    w = spu_add(spu_sel(spu_rlqwbyte(fw_, 4), fw_, a), spu_promote(UNIT / 2 * i, 0));
    for (;;) {
        k = c > 255 ? 255 : c;                                                                                           /* whole triangles: the words of the second pool stand in reverse order */
        q = spu_add(q, spu_andc(((vu){ 0, ~0u, 0, 0 }), a)); x = spu_sel(spu_rlqwbyte(q, 4), q, a);                          /* number of the word: nb - 1 or na */
        *(u32 *)(LS_W + 4 * spu_extract(x, 0)) = (k - 1) << 24 | spu_extract(w, 0);
        q = spu_sub(q, spu_and(((vu){ ~0u, 0, 0, 0 }), a));
        if (__builtin_expect(!(c -= k), 1)) break;
        w = spu_add(w, spu_promote(k, 0)); }
    cw_ = spu_add(q, ((vu){ 0, 0, 1, n - 3 * t })); return 0; }
static __attribute__((noinline)) u32 world_(u32 p, u32 t, u32 n, u32 ctx, u32 *cmd, u32 pos) { return world(p, t, n, ctx, cmd, pos); }

COLD void fini(void) {
    u32 *h;
    if (!spu_extract(*(vu *)FLAG_LS, 0)) return;
    *(vu *)FLAG_LS = spu_splats(0u); finish(); done();''')
rep('    V = spu_extract(a4, 2); first = 1; miss = 0;','    V = spu_extract(a4, 2); first = 1; miss = 0; sub = noway = 0;')
# ---- making the finished corners
rep('static const vu F = { ~0u, ~0u, 0, 0xffff0000u };','''/* mesh: from the short list in LS_OUT (t triangles, one piece) to the finished form: numbers the corners that are used, in the order of the memory, and calculates their places in the world with the roundings of the chip.
 * Returns its place in the ring; 0: no room in this picture; 1: the corners lie too far apart */
#define NMAP (8 * NPOS / 2)
/* The arithmetic of the chip's vertex unit, found by comparing six recorded sun maps of the real chip with all sensible ways (round.py): every product is rounded to the nearest 32 bit number; in a sum the smaller number
 * is first cut off half a step below the last place of the larger one, and the result is cut off, too */
#define MU(a, b) spu_roundtf(spu_mul(a, b))
static __attribute__((noinline)) vf add1(vf x, vf y) {
    vu a = (vu)x, b = (vu)y, ea = spu_and(spu_rlmask(a, -23), 255), eb = spu_and(spu_rlmask(b, -23), 255), e = spu_sel(ea, eb, spu_cmpgt(eb, ea)), o = spu_splats(1u << 24), k = spu_splats((1u << 24) - 2), m;
    vi l = spu_splats(-31), d = (vi)spu_sub(ea, e), f = (vi)spu_sub(eb, e), sa = spu_rlmaska((vi)a, -31), sb = spu_rlmaska((vi)b, -31), s;
    d = spu_sel(d, l, spu_cmpgt(l, d)); f = spu_sel(f, l, spu_cmpgt(l, f));
    a = spu_andc(spu_sel(o, spu_sl(a, 1), k), spu_cmpeq(ea, 0)); b = spu_andc(spu_sel(o, spu_sl(b, 1), k), spu_cmpeq(eb, 0));          /* 25 bits: one more than the numbers have */
    s = spu_add(spu_sub(spu_xor((vi)spu_rlmask(a, d), sa), sa), spu_sub(spu_xor((vi)spu_rlmask(b, f), sb), sb));
    sa = spu_rlmaska(s, -31); m = (vu)spu_sub(spu_xor(s, sa), sa);
    m = spu_andc(m, spu_rlmask(spu_splats(~0u), spu_sub(-24, (vi)spu_cntlz(m))));                                                    /* the first 24 bits */
    a = spu_add((vu)spu_convtf((vi)m, 0), spu_sl(spu_add(e, (u32)-151), 23));
    return (vf)spu_or(spu_andc(a, spu_cmpeq(m, 0)), spu_and((vu)s, 0x80000000u)); }
static COLD u32 mesh(u32 tri, u32 t, u32 pea, vf xs, const vf *rows) {
    u16 *o = (u16 *)LS_OUT, *m = (u16 *)LS_POS; u32 i, j, k, n, lo = 65535, hi = 0, nv = 0, r1, p, e, c0, no = 0; float *w = (float *)(LS_IDX + 0x400); const short *v = (const short *)LS_IDX;
    vd S = spu_extend(spu_splats(spu_extract(xs, 3))), A[3], B[3], C[3];
    for (i = 0; i < 3 * t; i++) { u32 a = o[i]; if (a < lo) lo = a; if (a > hi) hi = a; }
    n = hi - lo + 1; if (n > NMAP) return 1;
    for (i = 0; i < n; i++) m[i] = 0;
    for (i = 0; i < 3 * t; i++) m[o[i] - lo] = 1;
    for (i = 0; i < n; i++) if (m[i]) m[i] = ++nv;
    r1 = UNITS(6 * t); if (!(p = alloc(r1 + UNITS(12 * nv), tri, t))) return 0;
    i = p & 0xffff; if (i >= RA) i -= RA; c0 = 4 * (i + r1) - 1; e = addr(p);
    for (i = 0; i < 3 * t; i++) o[i] = c0 + m[o[i] - lo];
    ch(LS_OUT, e, UNIT * r1, PUT); e += UNIT * r1;
    spu_mtfpscr(spu_splats(0u));
    for (k = 0; k < 3; k++) { A[k] = spu_extend(spu_splats(spu_extract(rows[0], k))); B[k] = spu_extend(spu_splats(spu_extract(rows[1], k))); C[k] = spu_extend(spu_splats(spu_extract(rows[2], k))); }
    for (i = lo & ~1u; i <= hi; i += 128) {
        k = hi + 1 - i; if (k > 128) k = 128;
        get(LS_IDX, pea + 8 * i, 8 * ((k + 1) & ~1u));
        for (j = 0; j < k; j += 2) {                                       /* two corners side by side */
            u32 a = i + j, u0 = a >= lo && m[a - lo], u1 = a + 1 <= hi && m[a + 1 - lo]; vd X, Y, Z; vf T, G[3]; vi q;
            if (!(u0 | u1)) continue;
            q = *(const vi *)&v[4 * j];                                     /* x0y0 z0w0 x1y1 z1w1 */
            X = spu_extend(add1(MU(spu_extend(spu_convtf(spu_rlmaska(spu_shuffle(q, q, W4(0, 0, 2, 2)), -16), 0)), S), spu_splats(spu_extract(xs, 0))));
            Y = spu_extend(add1(MU(spu_extend(spu_convtf(spu_rlmaska(spu_sl(spu_shuffle(q, q, W4(0, 0, 2, 2)), 16), -16), 0)), S), spu_splats(spu_extract(xs, 1))));
            Z = spu_extend(add1(MU(spu_extend(spu_convtf(spu_rlmaska(spu_shuffle(q, q, W4(1, 1, 3, 3)), -16), 0)), S), spu_splats(spu_extract(xs, 2))));
            for (n = 0; n < 3; n++) { T = MU(Y, B[n]); T = add1(MU(X, A[n]), T); T = add1(MU(Z, C[n]), T); G[n] = add1(spu_splats(spu_extract(rows[3], n)), T); }
            if (u0) { w[no++] = spu_extract(G[0], 0); w[no++] = spu_extract(G[1], 0); w[no++] = spu_extract(G[2], 0); }
            if (u1) { w[no++] = spu_extract(G[0], 2); w[no++] = spu_extract(G[1], 2); w[no++] = spu_extract(G[2], 2); }
            if (no >= 516) {                                               /* 2064 bytes: 43 units away, the rest to the front */
                ch((u32)w, e, 2064, PUT); done(); e += 2064; for (n = 516; n < no; n++) w[n - 516] = w[n]; no -= 516; } } }
    if (no) ch((u32)w, e, UNIT * UNITS(4 * no), PUT);
    return p; }

static const vu F = { ~0u, ~0u, 0, 0xffff0000u };''')
# ---- a hit
rep('#define HIT(e, no) t = spu_extract(e, 3) & 0xffff; p = spu_extract(e, 2); if (t == KEEP) { why(off, 3 << 16 | n / 3); return n; } if (!t || p >= tail) { nhit++;','#define HIT(e, no) t = spu_extract(e, 3) & 0xffff; p = spu_extract(e, 2); if (t == KEEP) { why(off, 3 << 16 | n / 3); return n; } if (!t || p >= tail) { if (t & WORLD) return W_(p, t & (WORLD - 1), n, ctx, cmd, pos); nhit++;')
rep('vu *w, u32 *noff, vu h, vu key, u32 pos, u32 prog, u32 cull) {','vu *w, u32 *noff, vu h, vu key, u32 pos, u32 prog, u32 cull, u32 ctx, u32 *cmd) {')
rep('    if (plain(prog) && !spu_extract','    k = plain(prog);\n    if (k && !spu_extract')
rep('''    if (t != KEEP && 8 * t > 7 * tri) t = KEEP; ''','''    if (t != KEEP && t && t <= TMAX && !nfl && k == 2 && sel < 2 && cull == 0x8000 && (!sub || same(ctx))) {                      /* mesh: finished corners */
        p = mesh(tri, t, pos + 0xb0000000, *(const vf *)xs, (const vf *)rows);
        if (!p) { bt = 0; return n; }
        if (p != 1) { *w = spu_or(key, ((vu){ 0, 0, p, WORLD | t })); done(); ch((u32)w, tab + (u32)w, 16, PUTF); done(); return world_(p, t, n, ctx, cmd, pos); } }
    if (t != KEEP && 8 * t > 7 * tri) t = KEEP; ''')
rep('u32 look(u32 n, u32 off, const vu *rows, const vu *xs, u32 ctx, u32 *noff) {','u32 look(u32 n, u32 off, const vu *rows, const vu *xs, u32 ctx, u32 *noff, u32 *cmd) {')
rep('return make(n, off, rows, (const u32 *)xs, w, noff, h, key, pos, prog, cull); }','return make(n, off, rows, (const u32 *)xs, w, noff, h, key, pos, prog, cull, ctx, cmd); }')
rep('if (tri > 8192 || bu != bu0 || sel == 2) return 1;','if (tri > 8192 || bu != bu0) return 1;')
rep('    *(vu *)FLAG_LS = spu_splats(~63u); }','    *(vu *)FLAG_LS = spu_splats(cb & 3 ? ~63u : MASKSUN); }')
rep('#define FULL 1024','#ifndef MASKSUN\n#define MASKSUN ~0u                          /* mesh: also the small things (the draw costs the chip more than the triangles) */\n#endif\n#define FULL 1024')
rep('/* not in the first set (or','#define W_ world_\n/* not in the first set (or')
rep('/* n indices at off; returns','#undef W_\n#define W_ world                          /* here the fast form */\n/* n indices at off; returns')
rep('static u32 V, first, on, sel, plo, plen, persp, sets, tail, mid, now, bt, bt0, bu, bu0, poolA, poolB, nhit, nsave, bigp,','static u32 V, first, on, sel, plo, plen, persp, sets, tail, mid, now, bt, bt0, bu, bu0, poolA, poolB, bigp,')
open('cut.c','w',encoding='utf8',newline='\n').write(s)
