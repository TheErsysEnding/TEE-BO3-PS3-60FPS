/* Shorter vertex programs for figures, models, walls and rain, made while a map is loaded.
 * 1. The program is followed step by step; every component of every output gets a number (hash) that stands for its formula, no matter in which order or registers it was calculated.
 * 2. When all outputs are formulas we know, the program is written anew out of our own list of instructions (table made by mktab2.py): it takes the instructions its outputs need.
 * 3. The new program is followed in the same way before it is used: every output must have the formula that belongs to the old one (the pairs old/new are proved on the PC), and no other output may be written.
 *    So a combination of outputs nobody has seen yet (other maps) can never give a wrong picture.
 * 4. Unknown output, unknown instruction, or more than two instructions longer: the program stays as it is.
 * 5. All passes over one figure must have the same depth in the last bit. So our list calculates the position of a figure in exactly the steps the game's programs have (every rounding the same): a new program fits to every old one,
 *    and it does not matter which of them could be changed. Figure programs with another position (decals: depth scaled with the angle of the surface) stay as they are.
 * The order of our list matters: the vertex unit loses a cycle when an instruction reads the result of the one right before it (not after MUL MOV MAX SLT SSG without a scalar half; measured with vpbench.py), sched2.py orders the list so that this does not happen.
 * The table holds only our own instructions and hash numbers. No global data, needs about 7 KB of stack. Part of the BO3 PS3 60 FPS patcher. */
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
struct st { u64 R[48][4], O[17][4], CC[2][4], A[2][4]; const u32 *B; u32 t, nw, bad, br, pc, way; };      /* br: 1 = the jump on branch bit 1 is there, way = value of this bit (1 = bones as constants) */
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
    for (c = 0; c < 4; c++) old[c] = s->CC[cr][w[0] >> (8 - 2 * c) & 3];        /* both units of one instruction never meet here with a condition or a condition write (refused in step) */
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
/* Forms no program of the game has (so nobody knows for sure what the chip makes of them) are refused: unknown bits, a scalar MOV, and with a calculation in BOTH units: saturate, a condition, writing the condition register,
 * a vector operation with a third source (the scalar unit reads the same field), both units writing to the same register, the scalar result in an output. */
static u32 odd(const u32 *w, u32 vo, u32 so)
{
    u32 cw = (w[0] >> 14 & 1) | (w[0] >> 29 & 1), cond = (w[0] >> 10 & 7) != 7, two = vo && so && so != S_BRI && so != S_BRB, vd = w[0] >> 15 & 63, sd = w[3] >> 7 & 63, out = w[3] >> 2 & 31, vr = w[0] >> 30 & 1;
    if (w[0] & 0x98000000u || so == S_MOV || (vr && (!vo || out == 31)) || (out != 31 && !vr && (vo || !so))) return 1;
    if ((w[0] >> 14 & 1) != (w[0] >> 29 & 1) || (cw && !vo)) return 1;
    if (vo == ARL && (cond || cw || vr || out != 31)) return 1;
    if (so == S_BRB && cond) return 1;
    if (two && (w[0] >> 26 & 1 || cond || cw || vo == MAD || vo == ADD || (vd == sd && vd != 63))) return 1;
    return 0;
}
/* one step of the program; 0 = something unknown in it, 1 = go on, 2 = end */
static u32 step(struct st *s, u32 n)
{
    u32 pc = s->pc, c; const u32 *w; u32 vo, so, vm, sm, out, vout, dosat, jump = 0, have = 0; u64 a, b, r[4], q[4];
    if (pc >= n) return 0;
    w = INS(s->B, pc); vo = w[1] >> 22 & 31; so = w[1] >> 27; vm = bits(w[3] >> 13 & 15); sm = bits(w[3] >> 17 & 15); out = w[3] >> 2 & 31; vout = w[0] >> 30 & 1; dosat = w[0] >> 26 & 1;
    if (odd(w, vo, so) || (vo && !(0x25ffefeu >> vo & 1))) return 0;                /* operations we know */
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
        else if (vo == TXL) { u32 k; a = 1 + (w[2] >> 8 & 3); for (k = 0; k < 4; k++) a = mix(a, get(s, w, 0, k)); r[c] = node(K_TXL, c, a, 0, 0); }
        else if (vo == ARL || vo == FRC || vo == FLR || vo == SSG || (vo >= SLT && vo <= SGE) || (vo >= SEQ && vo <= SNE)) r[c] = node(K_OP, vo, a, b, 0);
        else return 0;
    }
    if (vo && dosat) for (c = 0; c < 4; c++) r[c] = sat(r[c]);
    if (so == S_BRB) { if (pc || (w[3] >> 23 & 31) != 1) return 0; s->br = 1; jump = (w[3] >> 28 & 1) == s->way; }                     /* only our own jump of the figures, only as the first instruction */
    else if (so == S_BRI) { if ((w[0] >> 10 & 7) != 7) return 0; jump = 1; }
    else if (so) {
        if (so == S_RCP || so == S_RSQ || (so >= S_LG2 && so <= S_COS)) { a = node(K_SOP, so, get(s, w, 2, 0), 0, 0); if (dosat) a = sat(a); q[0] = q[1] = q[2] = q[3] = a; }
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
static void clear(struct st *s, const u32 *B, u32 t, u32 nw) { u32 i; u64 *p = (u64 *)s; for (i = 0; i < sizeof(s->R) + sizeof(s->O) + sizeof(s->CC) + sizeof(s->A); i += 8) *p++ = NONE; s->B = B; s->t = t; s->nw = nw; s->bad = s->br = s->pc = 0; s->way = 1; }
/* number of the instructions, *t = first word behind them; 0 = not the form we know: instructions, inputs, number of registers (32 or more), only constants until the return, last word a return */
static u32 count(const u32 *B, u32 nw, u32 *t)
{
    u32 n = 0, k, i;
    if (nw < 12 || nw > 4000 || B[0] != 0x00081e9cu || B[1] || B[2] || B[nw - 1] != 0x20000) return 0;
    for (i = 3; i < nw && (B[i] & 0x3ffff) == 0xb80; i += 1 + k) { k = B[i] >> 18; if ((n & 7) || (k & 3) || !k || k > 32) return 0; n += k >> 2; }
    *t = i; if (i + 5 > nw || n > 512 || B[i] != 0x00041ff0u || B[i + 2] != 0x00041ef8u || B[i + 3] != 0x0020ffffu) return 0;
    for (i += 4; i < nw && B[i] != 0x20000; i += 1 + k) { k = B[i] >> 18; if ((B[i] & 0x3ffff) != 0x1efc || (k & 3) != 1 || k < 5 || k > 33) return 0; }
    return i < nw ? n : 0;
}
static u32 target(const u32 *w) { return (w[2] & 63) << 3 | w[3] >> 29; }
/* figure program as version 19 leaves it: jump at 0 to the way over the texture (15), jump at 14 over it (46) */
static u32 figure(const u32 *B, u32 n)
{
    const u32 *w = INS(B, 0), *q = INS(B, 14);
    return n > 47 && w[1] >> 27 == S_BRB && target(w) == 15 && (w[3] >> 23 & 63) == 1 && q[1] >> 27 == S_BRI && target(q) == 46;
}
static u32 unused(const u64 *o) { return o[0] == NONE && o[1] == NONE && o[2] == NONE && o[3] == NONE; }
/* writes a finished program over the old one */
static void take(u32 *B, u32 nw, const u32 *N, u32 m)
{
    u32 i; for (i = 0; i < m; i++) B[i] = N[i];
    for (; i < nw - 1; i++) B[i] = 0;                    /* behind the return only empty commands and a second return */
}
/* table: [0] number of formulas, [1..3] places of the lists for fixed models, figures, rain, [4] bone rows, [5] way over the texture, [6..7] number of the bone lines from the texture, [8..9] from the constants, [10..11] from the texture in our list (there with the matrix of the object in them);
 * formulas: hash of the old formula (2 words), kind << 28 | output << 24 | features, hash of the new formula (2 words); list: number, literals (vectors), literals from c368, then per instruction 4 words + features of the vector half (output feature + 1 in the top byte) + features of the scalar half */
#define NMAX 720                                         /* words of the longest program we write: 14 + 97 + 48 instructions and the constants need 678 */
/* writes the program for the features f to N. Returns the number of words (0 = does not fit), *len = instructions, *tex = those of the way over the texture, *t = first word behind them */
static u32 emit(u32 *N, u32 max, const u32 *T, u32 kind, u32 f, u32 inputs, u32 regs, u32 *plen, u32 *ptex, u32 *t)
{
    const u32 *L = T + T[kind], *l, *q; u32 m = L[0], nl = L[1], bone = kind == 2 ? T[T[4]] : 0, tex = kind == 2 ? T[T[5]] : 0, len, i, j, k = 0, *d = N + 3;
    l = L + 2 + 4 * nl; for (i = len = 0; i < m; i++) if ((l[6 * i + 4] | l[6 * i + 5]) & f & 0xffffff) len++;
    len += bone + tex; *plen = len; *ptex = tex; if (3 + 4 * len + ((len + 7) >> 3) + 4 + 2 + 4 * nl + 1 > max) return 0;
    N[0] = 0x00081e9c; N[1] = N[2] = 0;
    #define PUT(a, b, c, e) do { if (!(k & 7)) { j = len - k < 8 ? len - k : 8; *d++ = j << 20 | 0xb80; } d[0] = (a); d[1] = (b); d[2] = (c); d[3] = (e); d += 4; k++; } while (0)
    for (i = 0, q = T + T[4] + 1; i < bone; i++, q += 4) { u32 w2 = q[2], w3 = q[3]; if (!i) { u32 to = len - tex; w2 = (w2 & ~63u) | to >> 3; w3 = (w3 & 0x1fffffff) | to << 29; } PUT(q[0], q[1], w2, w3); }
    for (i = 0; i < m; i++, l += 6) {
        u32 a = l[0], b = l[1], c = l[2], e = l[3], v = l[4] & f, z = l[5] & f, o = l[4] >> 24;
        if (!(v | z)) continue;
        if (o && !(f >> ((o - 1) & 31) & 1)) { a &= ~(1u << 30); e |= 31 << 2; }
        if (!v && b >> 22 & 31) { b = (b & ~(31u << 22 | 0xff)) | 0x0d; a = (a & ~(3u << 21)) | 63 << 15; c = (c & 63) | 0x81000000u | 0x1b02 << 6; e &= ~(15u << 13); }
        if (!z && b >> 27) { b &= ~(31u << 27); a &= ~(1u << 23); e = (e & ~(15u << 17)) | 63 << 7; c = (c & ~63u) | 3; e = (e & 0x1fffff) | 0x302u << 21; }
        PUT(a, b, c, e | (k == len - tex - 1));
    }
    for (i = 0, q = T + T[5] + 1; i < tex; i++, q += 4) PUT(q[0], q[1], q[2], q[3]);
    *t = d - N; d[0] = 0x00041ff0; d[1] = inputs; d[2] = 0x00041ef8; d[3] = regs; d[4] = (4 * nl + 1) << 18 | 0x1efc; d[5] = 368; d += 6;
    for (i = 0; i < 4 * nl; i++) *d++ = L[2 + i];
    *d++ = 0x20000; return d - N;
}
/* entry of the table for output r with the formula h in a program of this kind (0 = any, then only output 0) */
static const u32 *known_formula(const u32 *T, u32 kind, u32 r, u64 h)
{
    const u32 *e = T + 12; u32 i;
    for (i = 0; i < T[0]; i++, e += 5) if (e[0] == (u32)(h >> 32) && e[1] == (u32)h && (e[2] >> 24 & 15) == r && (!kind || e[2] >> 28 == kind)) return e;
    return 0;
}
/* Follows a figure program N of m words with the branch bit = way and compares all outputs with want[]. rows = registers of the three bone lines (6 bits each); at instruction "bones" they have to be the known ones (T[k], T[k + 1]).
 * Those from the texture are then replaced by the ones from the constants (line[], from the run with way = 1, which has to come first): from there on both ways are one, so all outputs have to be the same */
static u32 way_ok(struct st *s, const u32 *N, u32 m, const u32 *T, u32 k, u32 bones, u32 rows, u32 way, u64 *line, const u64 *want)
{
    u32 t, n = count(N, m, &t), i, cnt; u64 h = 0;
    if (!n) return 0;
    clear(s, N, t, m); s->way = way;
    for (cnt = 0; s->pc != bones; cnt++) if (cnt > 100 || step(s, n) != 1) return 0;
    for (i = 0; i < 12; i++) { u32 r = rows >> 6 * (i / 4) & 63; u64 *p; if (r > 47) return 0; p = &s->R[r][i & 3]; h = mix(h, *p); if (way) line[i] = *p; else *p = line[i]; }
    if (T[k] != (u32)(h >> 32) || T[k + 1] != (u32)h || follow(s, n) != 2) return 0;
    for (i = 0; i < 17; i++) if ((unused(s->O[i]) ? NONE : formula(s->O[i], i)) != want[i]) return 0;
    return 1;
}
/* registers the instructions a, a + 1, a + 2 write (vector half) */
static u32 dest3(const u32 *B, u32 a) { return (INS(B, a)[0] >> 15 & 63) | (INS(B, a + 1)[0] >> 15 & 63) << 6 | (INS(B, a + 2)[0] >> 15 & 63) << 12; }
/* makes the program for the features f in N and proves it: every output has to have the formula want[], nothing else may be written. Returns the number of words, 0 = not possible */
static u32 make(struct st *s, u32 *N, u32 max, const u32 *T, u32 kind, u32 f, const u64 *want, u32 inputs, u32 regs, u32 *len, u32 *tex)
{
    u32 t, r, m = emit(N, max, T, kind, f, inputs, regs, len, tex, &t);
    if (!m) return 0;
    if (kind == 2) { u64 line[12]; u32 b = T[T[4]]; return way_ok(s, N, m, T, 8, b, dest3(N, b - 3), 1, line, want) && way_ok(s, N, m, T, 10, b, dest3(N, b - 3), 0, line, want) ? m : 0; }
    clear(s, N, t, m); if (follow(s, *len) != 2 || s->br) return 0;
    for (r = 0; r < 17; r++) if ((unused(s->O[r]) ? NONE : formula(s->O[r], r)) != want[r]) return 0;
    return m;
}
/* returns 0 = left as it was, else the new number of instructions (kind << 16) */
u32 vp_regen(u32 *B, u32 nw, const u32 *T)
{
    struct st s; u32 t, n = count(B, nw, &t), r, f = 0, kind = 0, m, tex = 0, len = 0, max = nw < NMAX ? nw : NMAX, N[NMAX]; u64 want[17], old[17], line[12];
    if (!n) return 0;
    clear(&s, B, t, nw); if (follow(&s, n) != 2) return 0;
    for (r = 0; r < 17; r++) {
        const u32 *e;
        want[r] = old[r] = NONE;
        if (unused(s.O[r])) { if (!r) return 0; continue; }
        if (r == 16) return 0;                           /* TEX9: no formula known */
        old[r] = formula(s.O[r], r); e = known_formula(T, kind, r, old[r]); if (!e) return 0;
        if (!r) kind = e[2] >> 28;
        f |= e[2] & 0xffffff; want[r] = (u64)e[3] << 32 | e[4];
    }
    if (kind - 1 > 2 || s.br != (kind == 2)) return 0;
    if (kind == 2 && (!figure(B, n) || !way_ok(&s, B, nw, T, 8, 46, dest3(B, 11), 1, line, old) || !way_ok(&s, B, nw, T, 6, 46, dest3(B, 11), 0, line, old))) return 0;     /* the old program has to be right on both ways too */
    m = make(&s, N, max, T, kind, f, want, B[t + 1], B[t + 3], &len, &tex);
    if (!m || len - tex > n - (kind == 2 ? 31 : 0) + 2) return 0;     /* the old way over the texture is 31 instructions; the old programs lose 10 to 25 cycles by reading a result in the very next instruction, ours none, so two instructions more are still faster */
    take(B, nw, N, m); return kind << 16 | len;
}
/* program block of a vertex program { name, program, .. }: 0 = none, else its words and their number */
static u32 *block(const u32 *vs, u32 *nw)
{
    u8 *P = (u8 *)vs[1]; u32 *B;
    if (!P || *P != 15) return 0;
    B = (u32 *)(P + *(u16 *)(P + 8)); *nw = *(u16 *)(P + 10); return *nw < 12 || *nw > 4000 ? 0 : B;
}
/* 1 = this program was changed before (two files share it): instruction 0 has the jump on branch bit 1, which no program of the game has. Nobody may count or change it a second time */
u32 vp_again(const u32 *vs)
{
    u32 nw, *B = block(vs, &nw); return B && B[0] == 0x00081e9cu && (B[3] & 0x3ffff) == 0xb80 && B[5] >> 27 == S_BRB && (B[7] >> 23 & 31) == 1;
}
/* called behind vp_loaded with the same freshly loaded vertex program { name, program, .. }. st: number of programs left alone, new models/walls, new figures, new rain */
static void vp_better_(u32 *vs, const u32 *T, u32 *st)
{
    u32 nw, *B = block(vs, &nw); if (B) st[vp_regen(B, nw, T) >> 16]++;
}

/* for the own index lists of the figures (order): the converter of the vertex programs (vpregen.c, unchanged) with one more check.
 * The culling program calculates where the corners of a figure lie: bones, then the matrix of the view. All figure programs seen so far do exactly this. A program of another map that moves the corners in another way
 * (wind, blowing up ...) would not fit to the shortened lists. So every figure program is followed when it is loaded (before it is changed): the formula of x, y and w of its position has to be the known one.
 * If it is not, the limit of the command memory (1b7e508 and its copy 2552460) is lowered a little, exactly as vpconv.c of version 19 does it for a figure program it cannot change: the drawing jobs then take the bones out of the
 * texture (every program can do that) and the main program part (view.S) leaves the shortened lists off. Slower, but always right. */
#define FIGPOS1 0x64f39859u                              /* number of the formula that all 61 figure programs of zm_zod have (t_figpos.c) */
#define FIGPOS2 0x79de8b98u
#define LIMIT (*(volatile u32 *)0x1b7e508)               /* normal value 379b00 (or 36fb00 with the shortened lists), lowered 379a80 (36fa80) */
#define LIMIT2 (*(volatile u32 *)0x2552460)
static u64 figxyw(const u32 *B, u32 nw)                  /* 0 = no figure program, 1 = can not be followed, else the number of the formula of x, y, w */
{
    struct st s; u32 t, n = count(B, nw, &t);
    if (nw < 80 || !figure(B, n ? n : 48)) return 0;     /* instructions 0 and 14 are the two jumps version 19 puts into every figure program it changes */
    if (!n) return 1;                                    /* version 19 takes blocks count() does not know (another command behind the program): bones out of the constants, but nobody has looked at the position */
    clear(&s, B, t, nw); if (follow(&s, n) != 2 || !s.br) return 1;
    return mix(mix(mix(K_OUT, s.O[0][0]), s.O[0][1]), s.O[0][3]);
}
void vp_better(u32 *vs, const u32 *T, u32 *st)
{
    u32 nw, *B = block(vs, &nw); u64 h = B ? figxyw(B, nw) : 0;
    if (h && ((u32)(h >> 32) != FIGPOS1 || (u32)h != FIGPOS2)) { u32 l = LIMIT; if (!(l & 0x80)) LIMIT = LIMIT2 = l - 0x80; }
    vp_better_(vs, T, st);
}
