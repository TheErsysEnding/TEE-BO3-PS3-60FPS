/* Shorter vertex programs for figures, models, walls and rain, made while a map is loaded.
 * 1. The program is followed step by step; every component of every output gets a number (hash) that stands for its formula, no matter in which order or registers it was calculated.
 * 2. When all outputs are formulas we know, the program is written anew out of our own list of instructions (table made by mktab.py): it takes the instructions its outputs need.
 * 3. Unknown output, unknown instruction, or more than two instructions longer: the program stays as it is.
 * The order of our list matters: the vertex unit loses a cycle when an instruction reads the result of the one right before it (not after MUL MOV MAX SLT SSG without a scalar half; measured with vpbench.py), sched2.py orders the list so that this does not happen.
 * The table holds only our own instructions and hash numbers. No global data, needs about 2.5 KB of stack. Part of the BO3 PS3 60 FPS patcher. */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef unsigned long long u64;
#define LITTAG 0xffffffffu
#define ISLIT(v) ((u32)((v) >> 32) == LITTAG)
#define LIT(b) ((u64)LITTAG << 32 | (u32)(b))
#define NONE 0ull                                        /* never written */
#define ONE 0x3f800000u
enum { MOV = 1, MUL, ADD, MAD, DP3, DPH, DP4, DST, MIN, MAX, SLT, SGE, ARL, FRC, FLR, SEQ, SFL, SGT, SLE, SNE, STR, SSG, ARR, ARA, TXL };
enum { S_MOV = 1, S_RCP, S_RCC, S_RSQ, S_EXP, S_LOG, S_LIT, S_BRA, S_BRI, S_CAL, S_CLI, S_RET, S_LG2, S_EX2, S_SIN, S_COS, S_BRB, S_CLB };
enum { K_IN = 40, K_C, K_BONE, K_NEG, K_ABS, K_SAT, K_SEL, K_SUM, K_ADD, K_MUL, K_MINMAX, K_TERM, K_OP, K_SOP, K_TXL, K_OUT };   /* kinds of nodes */
typedef union { u32 u; float f; } uf;

static u64 mix(u64 h, u64 x) { __asm__("" : "+r"(h)); h = (h ^ x) * 0x5e3779b1u; return h ^ h >> 29; }      /* the empty line keeps the compiler from making big constants, there is no place for them */
static u64 fin(u64 h) { return mix(h, 0x5bd1) >> 2 << 1; }              /* lowest bit = sign, highest bit 0: never looks like a literal */
static u64 node(u32 kind, u32 a, u64 x, u64 y, u64 z) { return fin(mix(mix(mix(mix(kind, a), x), y), z)); }
static u64 term(u64 a) { return mix(K_TERM, a); }        /* for sums whose order does not matter */
static u64 neg(u64 a) { return ISLIT(a) ? a ^ 0x80000000u : a ^ 1; }
static u32 same(u64 a, u32 bits) { return ISLIT(a) && (u32)a == bits; }
static u32 zero(u64 a) { return ISLIT(a) && !((u32)a << 1); }
static u64 mul(u64 a, u64 b)
{
    u32 k; u64 s;
    if (ISLIT(a) && ISLIT(b)) { uf x, y, z; x.u = (u32)a; y.u = (u32)b; z.f = x.f * y.f; return LIT(z.u); }
    for (k = 0; k < 2; k++, s = a, a = b, b = s) { if (zero(a)) return LIT(0); if (same(a, ONE)) return b; if (same(a, ONE | 0x80000000u)) return neg(b); }
    s = 0; if (!ISLIT(a)) { s ^= a & 1; a &= ~1ull; } if (!ISLIT(b)) { s ^= b & 1; b &= ~1ull; }
    return node(K_MUL, 0, term(a) + term(b), 0, 0) ^ s;
}
static u64 add(u64 a, u64 b)
{
    if (ISLIT(a) && ISLIT(b)) { uf x, y, z; x.u = (u32)a; y.u = (u32)b; z.f = x.f + y.f; return LIT(z.u); }
    if (zero(a)) return b;
    if (zero(b)) return a;
    return node(K_ADD, 0, term(a) + term(b), 0, 0);
}
struct st { u64 R[48][4], O[17][4], CC[2][4], A[2][4]; const u32 *B; u32 t, nw, bad, br, pc; };      /* br: 1 = jumps on a branch bit are there */
#define INS(B, i) ((B) + 4 + 4 * (i) + ((i) >> 3))
static u64 constant(struct st *s, u32 c, u32 q)
{
    const u32 *B = s->B; u32 t = s->t;
    while (t < s->nw && B[t] != 0x20000) { u32 n = B[t] >> 18 & 0x7ff; if ((B[t] & 0xe003ffff) == 0x1efc && n > 4 && c >= B[t + 1] && (c - B[t + 1]) * 4 + 4 < n) return LIT(B[t + 2 + (c - B[t + 1]) * 4 + q]); t += 1 + n; }
    return node(K_C, c * 4 + q, 0, 0, 0);
}
static u64 get(struct st *s, const u32 *w, u32 k, u32 c)
{
    u32 v = k == 0 ? (w[1] & 0xff) << 9 | w[2] >> 23 : k == 1 ? w[2] >> 6 & 0x1ffff : (w[2] & 63) << 11 | w[3] >> 21, q = v >> (14 - 2 * c) & 3; u64 x;
    if ((v & 3) == 1) { u32 r = v >> 2 & 63; if (r > 47 || s->R[r][q] == NONE) { s->bad = 1; return LIT(0); } x = s->R[r][q]; }
    else if ((v & 3) == 2) x = node(K_IN, (w[1] >> 8 & 15) * 4 + q, 0, 0, 0);
    else if ((v & 3) == 3) x = w[3] & 2 ? node(K_BONE, (w[1] >> 12 & 1023) * 4 + q, s->A[w[0] >> 24 & 1][w[0] & 3], 0, 0) : constant(s, w[1] >> 12 & 1023, q);
    else { s->bad = 1; return LIT(0); }
    if (w[0] >> (21 + k) & 1) x = ISLIT(x) ? x & ~0x80000000ull : node(K_ABS, 0, x & ~1ull, 0, 0);
    return v >> 16 & 1 ? neg(x) : x;
}
static u64 sat(u64 v) { return node(K_SAT, 0, v, 0, 0); }
/* writes the result r of one unit to register rd (63 none), output od (31 none) and the condition register */
static void put(struct st *s, const u32 *w, u32 m, u32 rd, u32 od, u32 cw, const u64 *r)
{
    u32 c, cond = w[0] >> 10 & 7, cr = w[0] >> 25 & 1; u64 old[4];
    for (c = 0; c < 4; c++) old[c] = s->CC[cr][w[0] >> (8 - 2 * c) & 3];
    for (c = 0; c < 4; c++) {
        u32 j; if (!(m >> c & 1)) continue;
        for (j = 0; j < 2; j++) {
            u64 *d = j ? od < 17 ? &s->O[od][c] : 0 : rd < 48 ? &s->R[rd][c] : 0; if (!d) continue;
            if (!(w[0] >> 13 & 1) || cond == 7) *d = r[c]; else *d = node(K_SEL, cond, old[c], r[c], *d);
        }
        if (cw) s->CC[cr][c] = r[c];
    }
}
static u32 bits(u32 m) { return (m >> 3 & 1) | (m >> 1 & 2) | (m << 1 & 4) | (m << 3 & 8); }       /* mask of the chip (x = highest bit) -> x = bit 0 */
/* one step of the program with the branch bit 1 set (bones as constants); 0 = something unknown in it, 1 = go on, 2 = end */
static u32 step(struct st *s, u32 n)
{
    u32 pc = s->pc, c; const u32 *w; u32 vo, so, vm, sm, out, vout, dosat, jump = 0, have = 0; u64 a, b, r[4], q[4];
    if (pc >= n) return 0;
    w = INS(s->B, pc); vo = w[1] >> 22 & 31; so = w[1] >> 27; vm = bits(w[3] >> 13 & 15); sm = bits(w[3] >> 17 & 15); out = w[3] >> 2 & 31; vout = w[0] >> 30 & 1; dosat = w[0] >> 26 & 1;
    r[0] = r[1] = r[2] = r[3] = LIT(0);
    if (vo == DP3 || vo == DPH || vo == DP4) {
        u32 k = vo == DP4 ? 4 : 3; a = 0; for (c = 0; c < k; c++) a += term(mul(get(s, w, 0, c), get(s, w, 1, c)));
        if (vo == DPH) { a += term(get(s, w, 1, 3)); k = 4; }
        a = node(K_SUM, k, a, 0, 0); r[0] = r[1] = r[2] = r[3] = a;
    } else if (vo) for (c = 0; c < 4; c++) {
        if (!(vm >> c & 1)) continue;
        a = vo == SFL || vo == STR ? LIT(0) : get(s, w, 0, c); b = 0;
        if (vo == MUL || vo == MAD || (vo >= MIN && vo <= SGE) || (vo >= SEQ && vo <= SNE)) b = get(s, w, 1, c);
        if (vo == MOV) r[c] = a; else if (vo == MUL) r[c] = mul(a, b); else if (vo == ADD) r[c] = add(a, get(s, w, 2, c)); else if (vo == MAD) r[c] = add(mul(a, b), get(s, w, 2, c));
        else if (vo == MIN || vo == MAX) r[c] = node(K_MINMAX, vo, term(a) + term(b), 0, 0);
        else if (vo == TXL) { u32 k; a = 1; for (k = 0; k < 4; k++) a = mix(a, get(s, w, 0, k)); r[c] = node(K_TXL, c, a, 0, 0); }
        else if (vo == ARL || vo == FRC || vo == FLR || vo == SSG || (vo >= SLT && vo <= SGE) || (vo >= SEQ && vo <= SNE)) r[c] = node(K_OP, vo, a, b, 0);
        else return 0;
    }
    if (vo && dosat) for (c = 0; c < 4; c++) r[c] = sat(r[c]);
    if (so == S_BRB) { if ((w[3] >> 23 & 31) != 1) return 0; s->br = 1; jump = w[3] >> 28 & 1; }                     /* only our own jump of the figures */
    else if (so == S_BRI) { if ((w[0] >> 10 & 7) != 7) return 0; jump = 1; }
    else if (so) {
        if (so == S_MOV) for (c = 0; c < 4; c++) q[c] = get(s, w, 2, c);
        else if (so == S_RCP || so == S_RSQ || (so >= S_LG2 && so <= S_COS)) { a = node(K_SOP, so, get(s, w, 2, 0), 0, 0); if (dosat) a = sat(a); q[0] = q[1] = q[2] = q[3] = a; }
        else return 0;
        have = 1;
    }
    if (s->bad || (out > 16 && out < 31)) return 0;
    if (vo == ARL) { if ((w[0] >> 15 & 63) > 1) return 0; for (c = 0; c < 4; c++) if (vm >> c & 1) s->A[w[0] >> 15 & 1][c] = r[c]; }
    else if (vo) put(s, w, vm, w[0] >> 15 & 63, vout ? out : 31, (w[0] >> 14 & 1) | (w[0] >> 29 & 1), r);
    if (have) put(s, w, sm, w[3] >> 7 & 63, vout ? 31 : out, 0, q);
    if (jump) s->pc = (w[2] & 63) << 3 | w[3] >> 29; else if (w[3] & 1) return 2; else s->pc = pc + 1;
    return 1;
}
static u32 follow(struct st *s, u32 n) { u32 cnt, r; for (cnt = 0; cnt < 1000; cnt++) if ((r = step(s, n)) != 1) return r; return 0; }       /* 2 = done */
static u64 formula(const u64 *o, u32 r)
{
    u64 w = o[3]; if (r >= 8 && r <= 12 && r != 11 && zero(w)) w = NONE;     /* TEX1, 2, 3, 5: a zero in .w is read by no pixel program */
    return mix(mix(mix(mix(K_OUT, o[0]), o[1]), o[2]), w);
}
static void clear(struct st *s, const u32 *B, u32 t, u32 nw) { u32 i; u64 *p = (u64 *)s; for (i = 0; i < sizeof(s->R) + sizeof(s->O) + sizeof(s->CC) + sizeof(s->A); i += 8) *p++ = NONE; s->B = B; s->t = t; s->nw = nw; s->bad = s->br = s->pc = 0; }
/* number of the instructions, *t = first word behind them; 0 = not the form we know */
static u32 count(const u32 *B, u32 nw, u32 *t)
{
    u32 n = 0, k, i;
    if (nw < 12 || nw > 4000 || B[0] != 0x00081e9cu || B[1] || B[2]) return 0;
    for (i = 3; i < nw && (B[i] & 0x3ffff) == 0xb80; i += 1 + (B[i] >> 18)) { k = B[i] >> 18; if ((n & 7) || (k & 3) || !k || k > 32) return 0; n += k >> 2; }
    *t = i; return i + 5 < nw && B[i] == 0x00041ff0u && B[i + 2] == 0x00041ef8u ? n : 0;
}
/* table: [0] number of formulas, [1..3] places of the lists for fixed models, figures, rain, [4] bone rows, [5] way over the texture;
 * formulas: hash (2 words), kind << 28 | output << 24 | features; list: number, literals (vectors), literals from c368, then per instruction 4 words + features of the vector half (output feature + 1 in the top byte) + features of the scalar half
 * returns 0 = left as it was, else the new number of instructions (kind << 16) */
u32 T_FORCE, T_HIT[17], T_KIND;
u32 vp_regen(u32 *B, u32 nw, const u32 *T)
{
    struct st s; u32 t, n = count(B, nw, &t), i, r, f = 0, kind = 0, m, nl, bone, tex, len, *d; const u32 *L, *l;
    if (!n) return 0;
    clear(&s, B, t, nw); if (follow(&s, n) != 2) return 0;
    for (r = 0; r < 17; r++) {
        u64 h; const u32 *e = T + 6;
        if (s.O[r][0] == NONE && s.O[r][1] == NONE && s.O[r][2] == NONE && s.O[r][3] == NONE) { if (!r) return 0; continue; }
        if (r == 16) return 0;                           /* TEX9: no formula known */
        h = formula(s.O[r], r);
        for (i = 0; i < T[0]; i++, e += 3) if (e[0] == (u32)(h >> 32) && e[1] == (u32)h && (e[2] >> 24 & 15) == (r & 15) && (!r || !(e[2] >> 28) || e[2] >> 28 == kind)) break;
        if (i == T[0]) return 0; T_HIT[r] = i + 1;
        if (!r) kind = e[2] >> 28;
        f |= e[2] & 0xffffff;
    }
    if (s.br != (kind == 2)) return 0; T_KIND = kind; if (T_FORCE) f = T_FORCE;
    L = T + T[kind]; m = L[0]; nl = L[1]; l = L + 2 + 4 * nl; bone = kind == 2 ? T[T[4]] : 0; tex = kind == 2 ? T[T[5]] : 0;
    for (i = len = 0; i < m; i++) if ((l[6 * i + 4] | l[6 * i + 5]) & f & 0xffffff) len++;
    len += bone + tex;
    if (len - tex > n - (kind == 2 ? 31 : 0) + 2 || 3 + 4 * len + ((len + 7) >> 3) + 4 + 2 + 4 * nl + 1 > nw) return 0;     /* the old way over the texture is 31 instructions; the old programs lose 10 to 25 cycles by reading a result in the very next instruction, ours none, so two instructions more are still faster */
    {
        u32 k = 0, mask = B[t + 1], regs = B[t + 3], j; const u32 *q; d = B + 3;
        #define PUT(a, b, c, e) do { if (!(k & 7)) { j = len - k < 8 ? len - k : 8; *d++ = j << 20 | 0xb80; } d[0] = (a); d[1] = (b); d[2] = (c); d[3] = (e); d += 4; k++; } while (0)
        for (i = 0, q = T + T[4] + 1; i < bone; i++, q += 4) { u32 w2 = q[2], w3 = q[3]; if (!i) { u32 to = len - tex; w2 = (w2 & ~63u) | to >> 3; w3 = (w3 & 0x1fffffff) | to << 29; } PUT(q[0], q[1], w2, w3); }
        for (i = 0; i < m; i++, l += 6) {
            u32 a = l[0], b = l[1], c = l[2], e = l[3], v = l[4] & f, z = l[5] & f, o = l[4] >> 24;
            if (!(v | z)) continue;
            if (o && !(f >> (o - 1) & 1)) { a &= ~(1u << 30); e |= 31 << 2; }
            if (!v && b >> 22 & 31) { b = (b & ~(31u << 22 | 0xff)) | 0x0d; a = (a & ~(3u << 21)) | 63 << 15; c = (c & 63) | 0x81000000u | 0x1b02 << 6; e &= ~(15u << 13); }
            if (!z && b >> 27) { b &= ~(31u << 27); a &= ~(1u << 23); e = (e & ~(15u << 17)) | 63 << 7; c = (c & ~63u) | 3; e = (e & 0x1fffff) | 0x302u << 21; }
            PUT(a, b, c, e | (k == len - tex - 1));
        }
        for (i = 0, q = T + T[5] + 1; i < tex; i++, q += 4) PUT(q[0], q[1], q[2], q[3]);
        d[0] = 0x00041ff0; d[1] = mask; d[2] = 0x00041ef8; d[3] = regs; d[4] = (4 * nl + 1) << 18 | 0x1efc; d[5] = 368; d += 6;
        for (i = 0; i < 4 * nl; i++) *d++ = L[2 + i];
        *d++ = 0x20000; while (d < B + nw - 1) *d++ = 0; if (d < B + nw) *d = 0x20000;                  /* behind the return only empty commands and a second return */
    }
    return kind << 16 | len;
}
static u32 jumps(u32 so) { return (so >= S_BRA && so <= S_CLI) || so == S_BRB || so == S_CLB; }
/* A figure program we do not know as a whole (vp_convert has already given it the new bone part): only its position is calculated in the same way as in the new programs,
 * three DPH with the bone rows, so that all passes over one figure keep exactly the same depth. 1 = done, 0 = left as it was */
u32 vp_figpos(u32 *B, u32 nw)
{
    struct st s; u32 t, n = count(B, nw, &t), i, k, c, L, row[3], ip = 0, len; u64 p[3]; u32 *w;
    if (n < 60) return 0;
    w = INS(B, 0); if (w[1] >> 27 != S_BRB || ((w[2] & 63) << 3 | w[3] >> 29) != 15 || (w[3] >> 23 & 63) != 1) return 0;
    w = INS(B, 14); if (w[1] >> 27 != S_BRI || ((w[2] & 63) << 3 | w[3] >> 29) != 46) return 0;
    for (k = 0; k < 3; k++) row[k] = INS(B, 11 + k)[0] >> 15 & 63;
    w = INS(B, 46); L = w[0] >> 15 & 63; if ((w[1] >> 12 & 1023) != 392 || (w[1] >> 22 & 31) != MAD || (w[1] >> 8 & 15) || (w[3] >> 14 & 7) != 7 || L > 30) return 0;
    clear(&s, B, t, nw); for (i = 0; i < 100 && s.pc != 47; i++) if (step(&s, n) != 1) return 0;
    if (s.pc != 47) return 0;
    for (k = 0; k < 3; k++) {
        const u64 *r = s.R[row[k]], *l = s.R[L]; if (row[k] > 30) return 0;
        p[k] = add(r[3], add(mul(l[2], r[2]), add(mul(l[0], r[0]), mul(l[1], r[1]))));
    }
    for (i = 47; i < n; i++) {                           /* no jumps in the rest, register 31 free */
        w = INS(B, i); if (jumps(w[1] >> 27)) return 0;
        for (k = 0; k < 3; k++) { c = k == 0 ? (w[1] & 0xff) << 9 | w[2] >> 23 : k == 1 ? w[2] >> 6 & 0x1ffff : (w[2] & 63) << 11 | w[3] >> 21; if ((c & 3) == 1 && (c >> 2 & 63) == 31) return 0; }
        c = w[0] >> 15 & 63; if (c >= 31 && c != 63) return 0;
        c = w[3] >> 7 & 63; if (c >= 31 && c != 63) return 0;
    }
    while (s.pc < n) {
        u32 q = s.pc, e, d; w = INS(B, q); d = w[0] >> 15 & 63; e = step(&s, n); if (!e) return 0;
        if (d < 48 && s.R[d][0] == p[0] && s.R[d][1] == p[1] && s.R[d][2] == p[2]) { ip = q; break; }
        if (e == 2) break;
    }
    if (!ip) return 0;
    w = INS(B, ip); if (w[1] >> 27 || (w[3] >> 13 & 15) != 14 || w[0] >> 30 & 1 || w[0] >> 13 & 1 || w[0] >> 26 & 1 || (w[1] >> 22 & 31) != ADD) return 0;
    for (i = nw - 2; i > t && !B[i]; i--) ;              /* i = first return */
    len = 3 + 4 * (n + 3) + ((n + 10) >> 3); i++; if (B[i - 1] != 0x20000 || len + (i - t) >= nw) return 0;
    #define NOSRC 0x1b02u
    c = 1 | 31 << 2 | 0x1800; w[0] = (w[0] & 63 << 15) | 0x1c6c; w[1] = MOV << 22 | c >> 9; w[2] = c << 23 | NOSRC << 6 | NOSRC >> 11; w[3] = NOSRC << 21 | 7 << 14 | 63 << 7 | 31 << 2;      /* MOV Rp.xyz, R31.xyzx */
    { u32 q = len + (i - t); while (i > t) B[--q] = B[--i]; }
    for (i = n; i-- > 47;) for (k = 4; k--;) INS(B, i + 3)[k] = INS(B, i)[k];
    for (i = 0; i < n + 3; i += 8) B[3 + 33 * (i >> 3)] = (n + 3 - i < 8 ? n + 3 - i : 8) << 20 | 0xb80;
    for (k = 0; k < 3; k++) {                            /* DPH R31.x, L.xyzx, row */
        u32 a = 1 | L << 2 | 0x1800, b = 1 | row[k] << 2 | 0x1b00; w = INS(B, 47 + k);
        w[0] = 31 << 15 | 0x1c6c; w[1] = DPH << 22 | a >> 9; w[2] = a << 23 | b << 6 | NOSRC >> 11; w[3] = NOSRC << 21 | 1u << (16 - k) | 63 << 7 | 31 << 2;
    }
    return 1;
}
/* called behind vp_loaded with the same freshly loaded vertex program { name, program, .. }. st: number of programs left alone, new models/walls, new figures, new rain, figures with only the position new, figures that keep their old position (should stay 0) */
void vp_better(u32 *vs, const u32 *T, u32 *st)
{
    u8 *P = (u8 *)vs[1]; u32 *B, nw, r;
    if (!P || *P != 15) return;
    B = (u32 *)(P + *(u16 *)(P + 8)); nw = *(u16 *)(P + 10); r = vp_regen(B, nw, T) >> 16;
    if (!r && nw > 12 && B[5] >> 27 == S_BRB) r = vp_figpos(B, nw) ? 4 : 5;
    st[r]++;
}
