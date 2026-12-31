/* chip.h: my model of the graphics chip: follows jumps, calls and returns, keeps ALL registers, constants and the program memory, and copies the complete state at every draw. */
struct draw { u32 *st; u32 ad, ty, prim, at; int nr, cr; u32 *r; int ne, ce; u32 *e; int nc, cc; u32 *c; int used, bonehi, fig, key, own, lim; };        /* st: registers 0..7ff, constants 800..fff, program 1000..17ff */
struct run { struct draw *d; int n, cap; u32 *end; u32 words, jumps, calls, last, gates; int lost, nlate; int ne; u32 *e; }; static struct run RN[8];
#define ADD(p, n, c, v) do { if ((n) == (c)) (p) = realloc((p), 4 * ((c) = (c) ? 2 * (c) : 8)); (p)[(n)++] = (v); } while (0)
static void chipfree(int id) { struct run *q = &RN[id]; int i; for (i = 0; i < q->n; i++) { free(q->d[i].st); free(q->d[i].r); free(q->d[i].e); free(q->d[i].c); } free(q->d); free(q->end); free(q->e); memset(q, 0, sizeof *q); }
static int event(u32 r) { return r == 0x1714 || r == 0x1fd8 || r == 0x17c8 || r == 0x1800 || r == 0x110 || (r >= 0x1d6c && r <= 0x1d74) || (r >= 0x40 && r < 0x100) || r == 0x1d94 || r == 0x1ffc || r == 0x1710 || r == 0x1e98 || r == 0x1814 + 0x10000; }
/* arg: start of the job's commands, bone_lo, bone_hi, address of the list's record (+0 first piece, +8 write position; read after the job = end), begin of the whole list, lowest and highest address of commands. The part in front of start (recorded) only sets up the state */
static void chip(int id, u32 *arg, int narg) {
    struct run *q = &RN[id]; u32 *st = calloc(0x1800, 4), a = be(arg[0]), blo = be(arg[1]), bhi = be(arg[2]), back = 0, cslot = 0, vslot = 0, cad = 0, cty = 0; u32 start = a, end = ru(be(arg[3]) + 8), first = ru(be(arg[3])), lo = be(arg[5]), hi = be(arg[6]); int i, k, bh = -1, inb = 0, intab = 0, pre = be(arg[4]) != 0; if (pre) a = be(arg[4]); struct draw w; memset(&w, 0, sizeof w); chipfree(id); u32 guard = 0; for (i = 0; i < 0x1800; i++) st[i] = 0xdead0000 | i; for (i = 0; i < 4; i++) st[(0x90c + 32 * i) >> 2] = 0; for (i = 0; i < 16; i++) st[(0x1740 >> 2) + i] = 2;    /* textures of the corners off, no corner stream: every list of the game leaves it like this */
    int open = 0, lp = 0, su = -1, key = 0; struct lg *lg = LS_[id]; int nl = 0, z_; if (LGST) { lg = malloc(sizeof *lg * (NLS[id] + 1)); for (z_ = 0; z_ < NLS[id]; z_++) if (LS_[id][z_].a == LGST) lg[nl++] = LS_[id][z_]; } else nl = NLS[id]; cur = 0; w.fig = -1;
    for (;;) {
        if (pre && a == start && !back) { pre = 0; chipfree(id); w.nc = w.ne = w.nr = 0; w.fig = -1; }
        if (!pre && a == end && !back) { q->last = a; break; }
        if (!back && (a < lo || a >= hi)) die("the chip leaves the command memory", a, start);
        while (!pre && lp < nl && lg[lp].type != 3) { if (lg[lp].type == 1) su++, key = lg[lp].b & 0xffff; lp++; }
        if (!pre && lp < nl && lg[lp].d == a) { if (w.fig >= 0) die("two figure draws at one place", a, su); w.fig = su; w.key = key; w.lim = -1; if (narg > 7) { int nb = ru(be(arg[7]) + 4 * key + 12) >> 16 & 255; if (nb && nb <= 122) w.lim = 12 * nb - 1; } lp++; }
        u32 x = ru(a), n, me, ni; if (++guard > 4000000) die("the chip does not come to an end", a, 0); q->words++;
        if ((x & 0xe0000003) == 0x20000000) { u32 t = 0x30000000 + (x & 0x1ffffffc); if (getenv("JUMPS")) printf("jump %x -> %x (end %x)\n", a, t, end); if (t == a) { ADD(w.e, w.ne, w.ce, 0x20000); ADD(w.e, w.ne, w.ce, 0); q->gates++; a += 4; continue; } q->jumps++; if (!back && t >= first && t < first + 0x40) { q->last = a; break; } a = t; continue; }
        if ((x & 3) == 2) { u32 t = 0x30000000 + (x & 0x1ffffffc); if (back) die("call in a call", a, t); if (open) die("call inside of begin / end", a, t); back = a + 4; ADD(w.c, w.nc, w.cc, t); inb = t >= blo && t < bhi; if (inb) bh = -1, w.own = 1; intab = t >= hi + 0x2000 && t < hi + 0xa000; q->calls++; a = t; continue; }
        if (x == 0x20000) { if (!back) die("return without a call", a, 0); if (intab && w.fig >= 0) { w.fig = -1; w.key = 0; q->nlate++; } a = back; back = 0; inb = intab = 0; continue; }
        if (x & 0xa0030003 || ((x & 0x40000000) && !(x >> 18 & 0x7ff))) die("not a command", a, x);
        n = x >> 18 & 0x7ff; me = x & 0x1ffc; ni = x >> 30 & 1; q->words += n; if (!n && x) die("command without data", a, x);
        for (k = 0; k < (int)n; k++) { u32 r = ni ? me : me + 4 * k, v = ru(a + 4 + 4 * k); if (r >= 0x2000) die("register", r, a);
            if (r == 0x100) { if (v) die("no operation with a number", a, v); }
            else if (event(r)) { ADD(w.e, w.ne, w.ce, r); ADD(w.e, w.ne, w.ce, v); }
            else if (r == 0x181c) cad = v; else if (r == 0x1820) cty = v;
            else if (r == 0x1808) { if (v) { if (open) die("begin in begin", a, v); open = 1; w.prim = v; w.nr = 0; w.at = a; } else { if (!open) die("end without begin", a, 0); open = 0; w.st = malloc(0x6000); memcpy(w.st, st, 0x6000); w.ad = cad; w.ty = cty; w.bonehi = bh; w.used = 0; if (q->n == q->cap) q->d = realloc(q->d, sizeof w * (q->cap = q->cap ? 2 * q->cap : 256)); q->d[q->n++] = w; memset(&w, 0, sizeof w); w.fig = -1; } }
            else if (r == 0x1824 || r == 0x1814) { if (!open) die("list outside of begin / end", a, v); ADD(w.r, w.nr, w.cr, v); if (r == 0x1814) w.ty = 0x99; }
            else { if (open) die("state inside of begin / end", r, a);
                if (r == 0x1efc) { cslot = v; if (v >= 512) die("constant number", v, a); } else if (r >= 0x1f00 && r < 0x1f80) { u32 z = 4 * cslot + (r - 0x1f00) / 4; if (k == 0) die("constants without a number in front", a, r); if (z >= 2048) die("constant number", z, a); st[0x800 + z] = v; if (inb && z < 4 * 366 && (int)z > bh) bh = z; }
                else if (r == 0x1e9c) vslot = 4 * v; else if (r >= 0xb80 && r < 0xc00) { if (vslot >= 2048) die("program place", vslot, a); st[0x1000 + vslot++] = v; } else st[r >> 2] = v; } }
        a += 4 + 4 * n; }
    for (; lp < nl; lp++) q->lost += lg[lp].type == 3;
    if (open) die("no end", a, 0); if (LGST) free(lg); LGST = 0; q->end = st; q->ne = w.ne; q->e = w.e; }
/* what the vertex program of this state really does: words that can be reached, constants with fixed numbers, relative numbers, branch bits */
struct use { u8 v[512], c[512]; int rel, brb, bad, txl; };
static void reach(const u32 *st, struct use *u) {
    u32 todo[600]; int n = 0; memset(u, 0, sizeof *u); u32 bits = st[0x1ff8 >> 2]; todo[n++] = st[0x1ea0 >> 2] & 0xffff;
    while (n) { u32 p = todo[--n], *w, so, t; if (p >= 512) { u->bad = 1; continue; } if (u->v[p]) continue; u->v[p] = 1; w = (u32 *)st + 0x1000 + 4 * p;
        u32 s0 = (w[1] & 0xff) << 9 | w[2] >> 23, s1 = w[2] >> 6 & 0x1ffff, s2 = (w[2] & 63) << 11 | w[3] >> 21, cn = w[1] >> 12 & 1023; int ix = w[3] >> 1 & 1;
        so = w[1] >> 27; if ((s0 & 3) == 3 || (s1 & 3) == 3 || (s2 & 3) == 3) { if (cn < 512) u->c[cn] = 1; else u->bad = 1; if (ix) u->rel = 1; }
        if ((w[1] >> 22 & 31) == 0x19) u->txl = 1;
        t = (w[2] & 63) << 3 | w[3] >> 29;
        if (so == 8 || so == 9 || so == 10 || so == 11) { if (so != 9) u->bad = 1; todo[n++] = t; if (so == 9 && (!(w[0] >> 13 & 1) || (w[0] >> 10 & 7) == 7)) continue; } else if (so == 0x11 || so == 0x12) { u32 b = w[3] >> 23 & 31, want = w[3] >> 28 & 1; u->brb = 1; if (so == 0x12) u->bad = 1; if ((bits >> b & 1) == want) { todo[n++] = t; continue; } } else if (so == 0x0c) u->bad = 1;
        if (!(w[3] & 1)) todo[n++] = p + 1; } }
static int nmsg; static void msg(const char *t, int i, int j, u32 r, u32 x, u32 y) { if (nmsg++ < 40) printf("DIFFERENT draw %d / %d: %s %x: %08x / %08x\n", i, j, t, r, x, y); }
static void vtx(struct draw *d, int i) { int k; printf("  draw %d figure %d key %x program %x inputs %x corner texture 0:", i, d->fig, d->key, d->st[0x1ea0 >> 2], d->st[0x1ff0 >> 2]); for (k = 0; k < 8; k++) printf(" %08x", d->st[(0x900 >> 2) + k]); printf(" calls:"); for (k = 0; k < d->nc && k < 6; k++) printf(" %x", d->c[k]); printf(" streams 14 15: %08x %08x %08x %08x bits %x own bones %d calls %d\n", d->st[0x1778 >> 2], d->st[0x177c >> 2], d->st[0x16b8 >> 2], d->st[0x16bc >> 2], d->st[0x1ff8 >> 2], d->own, d->nc); }
/* all what can make a difference between two states. strict = also what no program reads. bone = highest constant word of the bones (-1: none) */
static u32 IGN[64]; static int nign; static u32 cntign[64];
/* 1 = this register has no effect in both states: address and type of a corner stream with size 0, everything of a corner texture that is switched off */
static u32 cntoff; static int off_(const u32 *x, const u32 *y, u32 r) {
    if (r >= 0x1680 && r < 0x16c0) { u32 k = (r - 0x1680) / 4 + (0x1740 >> 2); return !(x[k] & 0xf0) && !(y[k] & 0xf0); } if (r >= 0x1740 && r < 0x1780) return !(x[r >> 2] & 0xf0) && !(y[r >> 2] & 0xf0);
    if (r >= 0x900 && r < 0x980) { u32 k = (0x90c + (r - 0x900) / 32 * 32) >> 2; return !(x[k] >> 31) && !(y[k] >> 31); } return 0; }
static int same(const u32 *x, const u32 *y, int bone, int i, int j, int *left) {
    struct use a, b; int k, r, bad = 0; reach(x, &a); reach(y, &b);
    for (r = 0; r < 0x800; r++) if (x[r] != y[r]) { for (k = 0; k < nign; k++) if (IGN[k] == (u32)r * 4) break; if (k < nign) { cntign[k]++; continue; } if (off_(x, y, 4 * r) || !a.txl && !b.txl && 4 * r >= 0x900 && 4 * r < 0x980 && (4 * r & 0x1f) != 12) { cntoff++; continue; } if (4 * r == 0x1ff8 && !a.brb && !b.brb) { ++*left; continue; } if (4 * r == 0x1efc || 4 * r == 0x1e9c) continue; msg("register", i, j, 4 * r, x[r], y[r]); bad++; }
    if (x[0x1ea0 >> 2] >> 16 == 0xdead && x[0x1ea0 >> 2] == y[0x1ea0 >> 2]) { for (r = 0x800; r < 0x1800; r++) if (x[r] != y[r]) { msg("word (program not known)", i, j, r, x[r], y[r]); bad++; } return bad; }
    if (a.bad || b.bad) { msg("program that I cannot follow", i, j, x[0x1ea0 >> 2], a.bad, b.bad); bad++; }
    for (r = 0; r < 512; r++) { if (a.v[r] != b.v[r]) { msg("reachable program", i, j, r, a.v[r], b.v[r]); bad++; } else if (a.v[r]) for (k = 0; k < 4; k++) if (x[0x1000 + 4 * r + k] != y[0x1000 + 4 * r + k]) { msg("program word", i, j, 4 * r + k, x[0x1000 + 4 * r + k], y[0x1000 + 4 * r + k]); bad++; } }
    for (r = 0; r < 512; r++) for (k = 0; k < 4; k++) if (x[0x800 + 4 * r + k] != y[0x800 + 4 * r + k]) { if (a.c[r] || b.c[r] || (a.rel || b.rel) && (bone < 0 || 4 * r + k <= bone)) { msg("constant", i, j, r, x[0x800 + 4 * r + k], y[0x800 + 4 * r + k]); bad++; } else ++*left; }
    return bad; }
/* compare: arg: A, B, number of draws of A, then for every draw of A the number of the draw of B or -1 = left out; result 0 = good. Lists of the indices are not compared here (python does it), only first index, type and number when a flag 40000000 stands in the number of B (whole list) */
static int compare(u8 *d, u32 n) {
    u32 *w = (u32 *)d; struct run *A = &RN[be(w[0])], *B = &RN[be(w[1])]; int na = be(w[2]), i, j, k, bad = 0, left = 0, m = 0, out = 0, last = -1; u32 *ev = 0; int ne = 0, ce = 0; nmsg = 0; (void)n;
    if (na != A->n) { printf("WRONG: %d draws, %d in the list\n", A->n, na); return 1; }
    for (i = 0; i < na; i++) { u32 t = be(w[3 + i]); struct draw *a = &A->d[i], *b; for (k = 0; k < a->ne; k += 2) if (a->e[k] != 0x1714) { ADD(ev, ne, ce, a->e[k]); ADD(ev, ne, ce, a->e[k + 1]); }
        if (t == ~0u) { out++; continue; } j = t & 0xffffff; if (j >= B->n || j != last + 1) { printf("WRONG: draw %d belongs to %d of %d, last one %d\n", i, j, B->n, last); bad++; break; } last = j; b = &B->d[j]; b->used = 1; m++;
        { int o_ = bad;
        bad += same(a->st, b->st, a->fig >= 0 ? a->lim : -1, i, j, &left) != 0; if (bad > o_ && bad == 1) { FILE *z = fopen("st_ab.bin", "wb"); if (z) { fwrite(a->st, 1, 0x6000, z); fwrite(b->st, 1, 0x6000, z); fclose(z); } }
        if (bad > o_ && bad < 3) { if (i) vtx(a - 1, i - 1); vtx(a, i); if (j) vtx(b - 1, j - 1); vtx(b, j); } } if (a->prim != b->prim) { msg("kind", i, j, 0, a->prim, b->prim); bad++; } if (a->fig >= 0 && a->own && a->bonehi != b->bonehi) { msg("bones", i, j, 0, a->bonehi, b->bonehi); bad++; }
        if (t & 0x40000000) { if (a->ad != b->ad || a->ty != b->ty || a->nr != b->nr || memcmp(a->r, b->r, 4 * a->nr)) { msg("list", i, j, a->nr, a->ad, b->ad); bad++; } }
        { int inv = 0, p = 0; for (k = 0; k < b->ne; k += 2) { if (b->e[k] == 0x1714) { inv++; continue; } if (p >= ne || ev[p] != b->e[k] || ev[p + 1] != b->e[k + 1]) { msg("event", i, j, b->e[k], p < ne ? ev[p] : 0, p < ne ? ev[p + 1] : 0); bad++; break; } p += 2; } if (k >= b->ne && p != ne) { msg("event is missing", i, j, ev[p], ev[p + 1], 0); bad++; } for (k = 0; k < a->ne; k += 2) if (a->e[k] == 0x1714) break; if (k < a->ne && !inv) { msg("corner memory not emptied", i, j, 0, 0, 0); bad++; } ne = 0; } }
    if (last != B->n - 1) { printf("WRONG: %d draws of B, last used %d\n", B->n, last); bad++; }
    { int e = 0; for (k = 0; k < 0x800; k++) if (A->end[k] != B->end[k] && 4 * k != 0x1efc && 4 * k != 0x1e9c) { if (e++ < 12) printf("  at the end: register %x %x / %x\n", 4 * k, A->end[k], B->end[k]); } int cc = 0, vv = 0; for (k = 0x800; k < 0x1000; k++) cc += A->end[k] != B->end[k]; for (; k < 0x1800; k++) vv += A->end[k] != B->end[k];
      printf("%s: %d draws the same, %d left out (%d of them by the chip), words that differ but nobody reads %d; words %d / %d, jumps %d / %d, calls %d / %d, gates %d / %d; at the end registers %d constants %d program %d different\n", bad ? "WRONG" : "good", m, out, B->nlate, left, A->words, B->words, A->jumps, B->jumps, A->calls, B->calls, A->gates, B->gates, e, cc, vv); }
    if (cntoff) printf("  switched off corner streams / corner textures with another left-over address or type: %d\n", cntoff); cntoff = 0;
    for (k = 0; k < nign; k++) if (cntign[k]) printf("  register %x allowed to differ: %d times\n", IGN[k], cntign[k]);
    free(ev); return bad; }
/* rest: the commands behind a list (as they were recorded), once for both states: A and B begin with the states at the end of their lists. Every draw must work the same with both. Stops at the end of the picture (the first list comes again), at a place that was not recorded, or after max draws */
static int there(u32 ea) { int i; for (i = 0; i < nm; i++) if (ea >= M[i].a && ea + 4 <= M[i].a + M[i].n) return 1; return 0; }
static int rest(int ia, int ib, u32 *arg) {
    u32 *x = malloc(0x6000), *y = malloc(0x6000), a = be(arg[0]), stop = be(arg[1]), max = be(arg[2]), blo = be(arg[3]), bhi = be(arg[4]), back = 0, cslot = 0, vslot = 0; int draws = 0, bad = 0, left = 0, k, bh = -1, inb = 0, calls = 0, lists = 0, other = 0, d0 = 0, c0 = 0, clear = 0; const char *why = "number of draws"; u32 skip = getenv("SKIP") ? strtoul(getenv("SKIP"), 0, 16) : 1;      /* deliberate mistake: a register that the rest of the picture would not set again */
    memcpy(x, RN[ia].end, 0x6000); memcpy(y, RN[ib].end, 0x6000); nmsg = 0;
    for (k = 0; k < 0x800; k++) d0 += x[k] != y[k]; for (; k < 0x1000; k++) c0 += x[k] != y[k];
    { u32 z[2048]; int n = 0; for (k = 0; k < 0x800; k++) if (x[k] != y[k]) z[n++] = 4 * k; printf("  rest from %x: %d registers", a, n); for (k = 0; k < n && k < 24; k++) printf(" %x", z[k]); printf(", %d constants different\n", c0); }
    while (draws < (int)max) {
        if (!there(a)) { why = "place that was not recorded"; break; } u32 w = ru(a), n, me, ni, sub;
        if ((w & 0xe0000003) == 0x20000000) { u32 t = 0x30000000 + (w & 0x1ffffffc); if (t == stop) { why = "next picture"; break; } if (t == a) { a += 4; continue; } if ((t >> 24) != (a >> 24)) lists++; a = t; continue; }
        if ((w & 3) == 2) { u32 t = 0x30000000 + (w & 0x1ffffffc); if (back) { why = "call in a call"; break; } back = a + 4; if (t == stop) { why = "next picture"; break; } inb = t >= blo && t < bhi; if (inb) bh = -1; calls++; a = t; continue; }
        if (w == 0x20000) { if (!back) { why = "return without a call"; break; } a = back; back = 0; inb = 0; continue; }
        if (w & 0xa0030003) { why = "not a command"; break; }
        n = w >> 18 & 0x7ff; me = w & 0x1ffc; sub = w >> 13 & 7; ni = w >> 30 & 1; if (!there(a + 4 * n + 4)) { why = "place that was not recorded"; break; }
        if (sub) other++; else for (k = 0; k < (int)n; k++) { u32 r = ni ? me : me + 4 * k, v = ru(a + 4 + 4 * k); if (r >= 0x2000 || event(r) || r == 0x100 || r == 0x181c || r == 0x1820 || r == 0x1824 || r == 0x1814 || (r >= 0x1818 && r < 0x1820)) { clear += r == 0x1d94; continue; }
            if (r == 0x1808) { if (!v) { int m0 = bad; bad += same(x, y, bh, draws, draws, &left) != 0; if (bad > m0 && bad < 4) printf("  draw %d of the rest at %x\n", draws, a); draws++; } }
            else if (r == 0x1efc) cslot = v; else if (r >= 0x1f00 && r < 0x1f80) { u32 z = 4 * cslot + (r - 0x1f00) / 4; if (z < 2048) { x[0x800 + z] = y[0x800 + z] = v; if (inb && z < 4 * 366 && (int)z > bh) bh = z; } }
            else if (r == 0x1e9c) vslot = 4 * v; else if (r >= 0xb80 && r < 0xc00) { if (vslot < 2048) { x[0x1000 + vslot] = y[0x1000 + vslot] = v; } vslot++; } else { x[r >> 2] = v; if (r != skip) y[r >> 2] = v; } }
        a += 4 + 4 * n; }
    { int d1 = 0, c1 = 0; for (k = 0; k < 0x800; k++) d1 += x[k] != y[k]; for (; k < 0x1000; k++) c1 += x[k] != y[k]; printf("%s: rest of the picture: %d draws, %d of them different, %d clears; stopped at %x (%s); calls %d, commands for other parts of the chip %d; registers different %d -> %d, constants %d -> %d\n", bad ? "WRONG" : "good", draws, bad, clear, a, why, calls, other, d0, d1, c0, c1); }
    free(x); free(y); return bad; }
static void w4(FILE *g, u32 x) { x = be(x); fwrite(&x, 4, 1, g); }
/* writes for every draw: address in the stream, list address, type, number of pieces, pieces, number of calls, calls, highest bone word, start of the program */
static void chipout(int id, FILE *g) { struct run *q = &RN[id]; int i, k; w4(g, q->n); w4(g, q->words); w4(g, q->jumps); w4(g, q->calls); w4(g, q->last); for (i = 0; i < q->n; i++) { struct draw *d = &q->d[i]; w4(g, d->at); w4(g, d->ad); w4(g, d->ty); w4(g, d->bonehi); w4(g, d->st[0x1ea0 >> 2]); w4(g, d->nr); for (k = 0; k < d->nr; k++) w4(g, d->r[k]); w4(g, d->nc); for (k = 0; k < d->nc; k++) w4(g, d->c[k]); } }
