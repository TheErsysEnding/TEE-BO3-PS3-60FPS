/* models: copy of attack_models_b/sim/spe.c with a fourth job, r_draw_lit (lists 2 and 13: filter driver lit.bin at the end of the job); its program lies in main memory too (job + 120, + 124), because the driver loads a piece of it again */
/* spe.c - runs a whole drawing job of the game (r_draw_depth, r_draw_lit_static_model, r_draw_lit_bsp) on the recorded memory of the running game, first as the game has it, then with the filter,
 * and again and again with other times of the transfers, other jobs that take command memory in between, failing atomic writes, random registers and random local store. After every run both command lists are followed and compared.
 *   spe regions.txt job(depth|sm|bsp) kind[,kind..] fd(0|1) image_old image_new blob@address runs [name=value ..]
 * regions.txt: "file address length offset" or "- address length 0" */
#include "spu.h"
static struct { u32 a, n; u8 *p; } M[64]; static int nm; static u8 *hot; static u32 hota, hotn;
static u8 *mem(u32 ea, u32 n) { int i; if (ea >= hota && ea - hota + n <= hotn) return hot + (ea - hota); for (i = 0; i < nm; i++) if (ea >= M[i].a && ea - M[i].a + n <= M[i].n) { hot = M[i].p; hota = M[i].a; hotn = M[i].n; return hot + (ea - hota); } return 0; }
static u32 u(u32 a) { u8 *p = mem(a, 4); if (!p) { printf("no memory at %x\n", a); exit(2); } return BE(*(u32 *)p); }
static void su(u32 a, u32 v) { *(u32 *)mem(a, 4) = BE(v); }
/* ---- the job ---- */
static const struct job { const char *n; u32 rcd, hook, hookn, flag, kinds; } JB[] = { { "depth", 0xe0cdf0, 0x14d80, 216, 0x268e0, 0 }, { "sm", 0xe0cdc0, 0x12918, 104, 0x21250, 0 }, { "bsp", 0xe0cd90, 0x11510, 104, 0x1fe70, 0 }, { "lit", 0xe0cd60, 0x1f1f8, 208, 0x26ff0, 0 } };
#define LIT (J_ == JB + 3)
static u32 exea = 0xb81e80; static const struct job *J_;
static int hooked; static int isfilt(u32 pc) { return pc >= FILT && pc < FEND && hooked ? 1 : hooked && pc >= J_->hook && pc < J_->hook + J_->hookn ? 2 : 0; }
static void oncall(u32 pc, u32 to) { (void)pc; (void)to; }
static u32 lsu(u32 a) { return BE(*(u32 *)(LS + (a & 0x3fffc))); }
static u32 pieces, piecemax, badpiece, splitdraw, drawsin, trverb; static u32 A0_, A1_, minroom = ~0u;
static void piece(u32 pc) {                                                    /* does every piece consist of whole commands, and every draw of one piece? */
    u32 a = R[3].w[0] & 0x3fff0, b = lsu(a), e = lsu(a + 8), end = lsu(a + 4), w = b, open_ = 0; pieces++; if (e - b > piecemax) piecemax = e - b; A0_ = b; A1_ = end; if (R[3].w[0] & 15 || b & 15 || R[4].w[0] & 15) { badpiece++; printf("    place of the piece %x %x at %x\n", R[3].w[0], b, pc); }
    while (w < e) { u32 x = lsu(w), n; if (x == 0x41714) open_ = 1; if (x >> 29 == 1 && !(x & 3)) { w += 4; continue; } if ((x & 3) == 2 || x == 0x20000 || !x) { w += 4; continue; } n = x >> 18 & 0x7ff; if (x == 0x41808 && lsu(w + 4) == 0) { open_ = 0; drawsin++; } w += 4 + 4 * n; }
    if (w != e) { badpiece++; if (badpiece < 5) printf("    piece %x..%x: the last command ends at %x (hook %x)\n", b, e, w, pc); } if (open_) { splitdraw++; if (splitdraw < 5) printf("    piece %x..%x ends inside of a draw\n", b, e); } }
static void ontrace(u32 pc) { int i; if (pc == J_->hook) { piece(pc); if (!trverb) return; } printf("    %05x: r0 %x r1 %x r2 %x r3 %x %x %x r4 %x flag %08x %08x %08x %08x, at 27020 %08x, open %d, waiting %d; A", pc, R[0].w[0], R[1].w[0], R[2].w[0], R[3].w[0], R[3].w[1], R[3].w[2], R[4].w[0], lsu(J_->flag), lsu(J_->flag + 4), lsu(J_->flag + 8), lsu(J_->flag + 12), lsu(0x27020), no_, np); for (i = 0; i < 4; i++) printf(" %x", lsu(R[3].w[0] + 4 * i)); for (i = 0; i < np; i++) printf(" [cmd %x tag %d ls %x ea %x n %x from %x]", P[i].cmd, P[i].tag, P[i].l, P[i].ea, P[i].n, P[i].pc); printf(" ninst %llu late %d\n", (unsigned long long)ninst, late); }
/* ---- changes of the main memory are taken back after every run ---- */
static struct { u32 ea, n; u32 off; } *U; static u32 nu; static u8 *ub; static u32 un; static u32 *seqm; static u32 seq; static u32 pool, cnt, lim_ = 0x3c0000; static u8 own[0x4000]; /* per 256 bytes of the pool: 1 = belongs to this job, 2 = to another one */
static u32 hd, zs, other, putbytes, nopen;
static void save(u32 ea, u32 n) { if (nu >= 2000000 || un + n > 64000000) { printf("undo memory is full\n"); exit(2); } U[nu].ea = ea; U[nu].n = n; U[nu].off = un; memcpy(ub + un, mem(ea, n), n); un += n; nu++; }
static void undo(void) { while (nu) { nu--; memcpy(mem(U[nu].ea, U[nu].n), ub + U[nu].off, U[nu].n); if (U[nu].ea >= 0x30000000 && U[nu].ea < 0x39f00000) { u32 i; for (i = U[nu].ea >> 4; i <= (U[nu].ea + (U[nu].n ? U[nu].n - 1 : 0)) >> 4; i++) seqm[i - 0x3000000] = 0; } } un = 0; }
#define NOTE 0x36f000u
static u32 notes, kind;
static struct { u32 ea, n, pc; } W[4096]; static int nw;                                   /* writes outside of the command memory */
static void onput(u32 ea, u32 n, u32 pc) {
    u32 i; save(ea, n); putbytes += n; seq++; if (ea >= 0x30000000 && ea < 0x39f00000) for (i = ea >> 4; i <= (ea + n - 1) >> 4; i++) seqm[i - 0x3000000] = seq;
    if (isfilt(pc) == 1 && ea - pool - NOTE < 128) { if (n != 4 || ea != pool + NOTE + 4 * (kind & 31)) err(E_FOREIGN, pc, ea, n, "note of another list"); notes++; }
    else if (ea >= pool && ea < pool + lim_) { for (i = (ea - pool) >> 8; i <= (ea + n - 1 - pool) >> 8; i++) if (own[i] != 1) { char s[60]; snprintf(s, 60, "pool + %x, %s", ea - pool, own[i] ? "belongs to another job" : "taken by nobody"); err(E_FOREIGN, pc, ea, n, s); break; } }
    else if (nw < 4096) { W[nw].ea = ea; W[nw].n = n; W[nw++].pc = pc; } }
static FILE *galog; static u32 forp = 0; static void onget(u32 ea, u32 n, u32 pc, u32 tag) { if (galog && isfilt(pc) == 1) fprintf(galog, "%x %x %u %u\n", ea, n, tag, kind); }
static u32 flimit = ~0u; static u32 oldcnt, foreign, ownsum[3]; static int opened;
static void take(u32 a, u32 b, int who) { u32 i; for (i = a >> 8; i < (b + 255) >> 8 && i < 0x4000; i++) own[i] = who; }
static void others(void) { u32 k = (1 + rnd() % 3) << 14, o = u(cnt); if (o + k > 0x36fb00 - 0x4000) return; su(cnt, o + k); take(o, o + k, 2); foreign += k; }
static u32 headbefore; static int capchk = 1;
static int onatomic(int put, u32 ea, u32 pc) {
    if (put != 1) { if (!put) save(ea, 128); if ((cnt & ~127u) == ea) { if (put == 2 || rnd() % 100 < forp) others(); if (!put) oldcnt = u(cnt); } return 0; }
    /* a successful write: the new content still lies in the local store */
    { u32 l = mfc[0] & 0x3ff80, i; u8 *m = mem(ea, 128); save(ea, 128); seq++;
      if ((cnt & ~127u) == ea) { u32 v = BE(*(u32 *)(LS + l + (cnt & 127))); if (v != oldcnt) { take(oldcnt, v, 1); ownsum[isfilt(pc)] += v - oldcnt; if (isfilt(pc) == 1 && v > flimit) err(E_OTHER, pc, oldcnt, v, "over the limit"); } }
      if ((hd & ~127u) == ea) { u32 a = BE(*(u32 *)(m + (hd & 127))), b = BE(*(u32 *)(LS + l + (hd & 127))); if (a != b) { opened++; { int i_; for (i_ = 0; i_ < np; i_++) if (!(P[i_].cmd & 0x40)) { char s_[90]; snprintf(s_, 90, "transfer %x of ls %x to %x + %x from %x is still under way", P[i_].cmd, P[i_].l, P[i_].ea, P[i_].n, P[i_].pc); err(E_OPEN, pc, np, b, s_); break; } } } }
      memcpy(m, LS + l, 128); for (i = 0; i < 8 && ea >= 0x30000000 && ea < 0x39f00000; i++) seqm[(ea >> 4) + i - 0x3000000] = seq; } return 0; }
/* ---- command lists ---- */
struct cmd { u32 h, n, a, vi, z, s; }; struct list { struct cmd *c; int n; u32 *v; u32 nv; u32 end; };
static void follow(struct list *L) {
    u32 a = hd + 0x80, z = 0, steps = 0; L->n = L->nv = 0;
    for (;;) { u32 x = u(a), n, i, r = 0; if (++steps > 3000000 || L->n >= 200000) { printf("list without end\n"); exit(2); }
        if (!x) { a += 4; z++; continue; }
        if (x >> 29 == 1 && !(x & 3)) { u32 t = 0x30000000 + (x & 0x1ffffffc); if (t == a) { a += 4; continue; } if (t < pool || t >= pool + lim_ || own[(t - pool) >> 8] != 1 || (t >= hd && t < hd + 128)) { L->end = t; return; } a = t; z = 0; continue; }
        if (x & 0xa0030003 && !((x & 3) == 2) && x != 0x20000) { printf("unknown word %08x at %x\n", x, a); L->end = 0; return; }
        n = (x & 3) == 2 || x == 0x20000 ? 0 : x >> 18 & 0x7ff; { struct cmd *c = &L->c[L->n++]; c->h = x; c->n = n; c->a = a; c->vi = L->nv; c->z = z; z = 0; for (i = 0; i <= n; i++) { u32 s = seqm[((a + 4 * i) >> 4) - 0x3000000]; if (i) L->v[L->nv++] = u(a + 4 * i); if (!i || s < r) r = s; } c->s = r; } a += 4 + 4 * n; } }
static int isdraw(struct list *L, int k) { struct cmd *c = L->c + k; u32 *v = L->v; return k + 4 < L->n && c[0].h == 0x41714 && c[1].h == 0x8181c && c[2].h == 0x41808 && v[c[2].vi] == 5 && (c[3].h & ~(0x7ffu << 18)) == 0x40001824 && c[4].h == 0x41808 && v[c[4].vi] == 0; }
static int same(struct list *P_, int i, struct list *N, int j) { struct cmd *a = P_->c + i, *b = N->c + j; return j < N->n && a->h == b->h && !memcmp(P_->v + a->vi, N->v + b->vi, 4 * a->n); }
static u32 count(struct list *L, int k, int *bad) { u32 i, n = 0, *v = L->v + L->c[k + 3].vi; for (i = 0; i < L->c[k + 3].n; i++) { if ((v[i] & 0xffffff) != n) *bad = 1; n += (v[i] >> 24) + 1; } return n; }
static struct dr { u32 n, keep, nw; u64 h; } *base; static int nbase; static u8 *keepb; static u32 nkeep;
static struct { u32 draws, tri, left, same, all, empty, lists, notyet, chip, miss, bytes; } S;
/* compares the new list with the old one; first = this is the run that the others must be like */
static void compare(struct list *A, struct list *B, int first) {
    int i = 0, j = 0, k, d = 0; memset(&S, 0, sizeof S);
    while (i < A->n) {
        if (isdraw(A, i)) {
            int s = 1, bad = 0; u32 n = count(A, i, &bad), ty = A->v[A->c[i + 1].vi + 1], ad = A->v[A->c[i + 1].vi] + 0x30000000; struct dr r = { n / 3, n / 3, A->c[i + 3].n, 0 }; S.draws++; S.tri += n / 3;
            for (k = 0; k < 5; k++) if (!same(A, i + k, B, j + k)) s = 0;
            if (s) { S.same++; S.left += n / 3; j += 5; if (ty != 0x11) S.chip++; }
            else { int ok = 0; u16 *p = (u16 *)mem(ad, 2 * n);
                if (bad || n % 3 || ty != 0x11 || !p) err(E_SUB, 0, A->c[i].a, n, "a draw that must stay as it is was changed");
                if (isdraw(B, j)) { int b2 = 0; u32 m = count(B, j, &b2), t2 = B->v[B->c[j + 1].vi + 1], e = B->v[B->c[j + 1].vi] + 0x30000000, x, y; u16 *q = (u16 *)mem(e, 2 * m); u64 h = 1469598103934665603ull;
                    if (!b2 && m % 3 == 0 && m <= n && t2 == 0x11 && q && e >= pool && e < pool + lim_) {
                        for (x = y = 0; x < n && y < m; x += 3) if (p[x] == q[y] && p[x + 1] == q[y + 1] && p[x + 2] == q[y + 2]) { y += 3; h = (h ^ x) * 1099511628211ull; }
                        if (y == m) { u32 mx = 0, mn = ~0u, w, c1 = B->c[j + 3].n, r1, *v = B->v + B->c[j + 3].vi; ok = 1; r.keep = m / 3; r.h = h; S.left += m / 3; S.lists++; S.bytes += 2 * m; if (m == n) S.all++;
                            for (w = (e - pool) >> 8; w <= (e + 2 * m - 1 - pool) >> 8; w++) if (own[w] != 1) { err(E_FOREIGN, 0, e, m, "list outside of own memory"); break; }
                            for (w = e >> 4; w <= (e + 2 * m - 1) >> 4; w++) { u32 z = seqm[w - 0x3000000]; if (z > mx) mx = z; if (z < mn) mn = z; }
                            if (!LIT) for (k = 0; k < 5; k++) if (B->c[j + k].s <= mx || !mn) { err(E_SEQ, 0, B->c[j + k].a, e, ""); break; }
                            r1 = ((0u - e) & 127) >> 1; if (!r1 || r1 >= m) r1 = 256; if (r1 > m) r1 = m; if ((v[0] >> 24) + 1 != r1) err(E_PARTS, 0, B->c[j].a, v[0], "first range"); for (w = 1; w < c1; w++) if ((v[w] >> 24) + 1 != (w == c1 - 1 ? (v[w] >> 24) + 1 : 256)) err(E_PARTS, 0, B->c[j].a, v[w], "range"); if (e & 15) err(E_PARTS, 0, B->c[j].a, e, "place of the list"); if (c1 > r.nw) err(E_PARTS, 0, B->c[j].a, c1, "more ranges than room"); } } }
                if (ok) j += 5; else { S.empty++; r.keep = 0; if (B->c[j].a > B->c[j - 1].a && B->c[j].a - B->c[j - 1].a < 0x1000 && B->c[j].z < 10 + r.nw) err(E_CMD, 0, B->c[j].a, B->c[j].z, "an empty draw did not leave enough zero words"); } }
            if (first) base[d] = r; else if (d < nbase && (base[d].keep != r.keep || base[d].h != r.h)) { if (r.h == 0 && r.keep == r.n) S.notyet++; else { S.miss++; } }
            d++; i += 5; continue; }
        if (!same(A, i, B, j)) { char s[80]; snprintf(s, 80, "command %d of %d: old %08x %08x new %08x %08x", i, A->n, A->c[i].h, A->c[i].n ? A->v[A->c[i].vi] : 0, j < B->n ? B->c[j].h : 0, j < B->n && B->c[j].n ? B->v[B->c[j].vi] : 0); err(E_CMD, 0, A->c[i].a, j < B->n ? B->c[j].a : 0, s); return; }
        i++; j++; }
    if (j != B->n) err(E_CMD, 0, j, B->n, "the new list goes on"); if (A->end != B->end) err(E_CMD, 0, A->end, B->end, "end of the list"); if (first) nbase = d; }
/* ---- one run ---- */
static u8 *img[2]; static u32 imgn, bloba; static u32 fd, view; static u8 keepls[0x40000]; static int keep_, noload; static u32 cnt0; static u64 maxinst = 400000000ull;
static u32 sp0 = 0x3fdc0; static u32 pprev = 0, pnote = ~0u; static int capn;
/* my own calculation of the limit for this job (pieces of 16 KB) */
static int capof(void) { u32 of = 0x3422080 - fd, op = u(of + 0xca508), i; long m = 0, b; int k = kind & 31; for (i = 0; i < 32; i++) m += u(op + NOTE + 4 * i); m = (u32)m; if (m > 64) m = 0; b = (long)((int)(0x35c000 - u(of + 0xda268)) >> 14) + m; if (b > 64) b = 64; if (b < 0) b = 0; return (k == 29 ? 20 : k == 1 ? 12 : 4) * b / 64; }
static int one(int which, u32 seed) {
    int i, r; u32 D[32] = { 0 }, z; rs = seed * 2654435761u | 1; for (i = 0; i < 4; i++) rnd(); hooked = which; if (keep_) memcpy(LS, keepls, 0x40000); else for (i = 0; i < 0x40000; i += 4) *(u32 *)(LS + i) = rnd(); for (i = 0; i < 128; i++) { int k; for (k = 0; k < 4; k++) R[i].w[k] = rnd(); }
    if (!noload || !keep_) memcpy(LS + 0x4000, img[which], imgn); memset(LS + 0x3e00, 0, 32); D[7] = J_->rcd; D[9] = 0x2552200; D[10] = 0xe13740; D[11] = 0xe137c0; D[12] = fd; D[13] = fd + 0xda2d0 + 1872 * u(view + 388); D[14] = view; if (J_ == JB) D[15] = kind << 24; else { D[15] = u(view + 1904) + 48 * kind; D[16] = 1 << 16 | (kind & 255) << 8 | (kind & 255); }
    if (LIT) { D[30] = exea; D[31] = imgn; memcpy(mem(exea, imgn), img[which], imgn); }
    for (i = 0; i < 32; i++) *(u32 *)(LS + 0x3f80 + 4 * i) = BE(D[i]); for (i = 0; i < 4; i++) R[1].w[i] = sp0; R[0].w[0] = 0x3fffc;
    memset(dec, 0, sizeof dec); memset(getn, 0, sizeof getn); memset(putn, 0, sizeof putn); memset(wep, 0, sizeof wep); memset(tg, 0, sizeof tg); np = no_ = 0; syncep = 1; cyc = ninst = lastcyc = hintt = busfree = dn = db = waitcyc = 0; memset(rdy, 0, sizeof rdy); hintat = ~0u; minsp = mingame = 0x40000; nw = 0; seq = 0; memset(evout, 0, sizeof evout); atomstat = 0; maskpc = which ? 0 : 0; mfc[1] = 0;
    if (vb) { memset(VLS, 255, sizeof VLS); memset(VLS + 0x4000, 0, imgn); memset(VLS + 0x3f80, 0, 128); memset(VLS + 0x3e00, 0, 32); memset(VR, 255, sizeof VR); memset(&VR[1], 0, 16); memset(&VR[0], 0, 16); }
    memset(own, 0, sizeof own); zs = D[13] + 128 + 48 * kind; hd = u(zs); cnt = fd + 0xda268; pool = u(fd + 0xca508); foreign = ownsum[0] = ownsum[1] = ownsum[2] = 0; opened = 0; putbytes = 0;
    save(zs, 48); save(hd, 128); save(cnt & ~127u, 128); su(zs + 4, hd + 0x3ff0); su(zs + 8, hd + 0x80); su(hd, 0x20000000 | (hd - 0x30000000)); su(hd + 4, 1); if (cnt0) su(cnt, cnt0); { u32 of = 0x3422080 - fd, op = u(of + 0xca508), i_; save(of + 0xda260, 16); save(op + NOTE, 128); save(pool + NOTE, 128); if (pprev) su(of + 0xda268, pprev); if (pnote != ~0u) { for (i_ = 0; i_ < 32; i_++) su(op + NOTE + 4 * i_, 0); su(op + NOTE + 4 * 29, pnote / 2); su(op + NOTE + 4 * 7, pnote - pnote / 2); } } notes = 0; capn = capof(); take(hd - pool, hd - pool + 0x4000, 1);
    r = run(0x4000, maxinst); nopen = no_; if (np) { err(E_END, lastpc, np, no_, "job is over, transfers are not through"); finmask(~0u); } else if (no_) { int f = 0; for (i = 0; i < no_; i++) if (isfilt(O_[i].pc) == 1) f = 1; if (f) err(E_END, lastpc, no_, O_[0].pc, "nobody waited"); }
    if (which && capchk) { if ((int)(ownsum[1] >> 14) > capn) err(E_OTHER, 0, ownsum[1], capn, "more pieces than the limit"); if (ownsum[1] && !notes) err(E_OTHER, 0, ownsum[1], 0, "no note"); if (notes && u(pool + NOTE + 4 * (kind & 31)) != ownsum[1] >> 14) err(E_OTHER, 0, u(pool + NOTE + 4 * (kind & 31)), ownsum[1] >> 14, "wrong note"); }
    if (r) { printf("    stopped at %x (result %d), sp %x\n", stopat, r, R[1].w[0]); errs[E_STOP][isfilt(stopat)]++; } z = 0; (void)z; return r; }
static int prevk = -1;                                                        /* the job of this kind ran on the same SPE just before; the program is not loaded again (the job kernel does not do it when the program is the same) */
static int runone(int which, u32 seed) { int r; u32 k = kind; if (prevk < 0) return one(which, seed); kind = prevk; r = one(which, seed ^ 0x5a5a); (void)r; memcpy(keepls, LS, 0x40000); undo(); kind = k; keep_ = noload = 1; r = one(which, seed); keep_ = noload = 0; return r; }
static u64 hash(const u8 *p, u32 n) { u64 h = 1469598103934665603ull; while (n--) h = (h ^ *p++) * 1099511628211ull; return h; }
static u32 opt(char **v, int c, const char *n, u32 def) { int i; size_t l = strlen(n); for (i = 0; i < c; i++) if (!strncmp(v[i], n, l) && v[i][l] == '=') return strtoul(v[i] + l + 1, 0, 0); return def; }
static u8 *file(const char *n, u32 *len) { FILE *f = fopen(n, "rb"); long l; u8 *p; if (!f) { printf("%s?\n", n); exit(2); } fseek(f, 0, SEEK_END); l = ftell(f); rewind(f); p = malloc(l + 256); memset(p, 0, l + 256); if (fread(p, 1, l, f) != (size_t)l) exit(2); fclose(f); *len = l; return p; }
static void mklist(struct list *L) { L->c = malloc(200000 * sizeof *L->c); L->v = malloc(4 * 4000000); L->n = 0; }
static void errsum(const char *t) { int k, c, i, any = 0; for (k = 0; k < NE; k++) for (c = 0; c < 3; c++) if (errs[k][c]) { if (!any) printf("  %s errors:\n", t); any = 1; printf("    %u x %s in the %s;", errs[k][c], EN[k], c == 0 ? "game" : c == 1 ? "filter" : "hook"); for (i = 0; i < 12 && errpcn[k][i]; i++) if (isfilt(errpc[k][i]) == c) printf(" %x:%u", errpc[k][i], errpcn[k][i]); printf("\n"); } if (!any) printf("  %s errors: none\n", t); memset(errs, 0, sizeof errs); memset(errpcn, 0, sizeof errpcn); }
int main(int c, char **v) {
    char nn[300], *q; u32 a, n, o, runs, i, blen; FILE *f; struct list A, B; u8 *blob; init(); setvbuf(stdout, 0, _IOLBF, 0); if (c < 9) return 2; f = fopen(v[1], "r"); if (!f) return 2;
    while (fscanf(f, "%299s %x %x %x", nn, &a, &n, &o) == 4) { M[nm].a = a; M[nm].n = n; if (nn[0] == '-') M[nm].p = mmap(0, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); else { int h = open(nn, O_RDONLY); u8 *p = mmap(0, n + (o & 4095), PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, h, o & ~4095u); if (h < 0 || p == MAP_FAILED) { printf("%s?\n", nn); return 2; } close(h); M[nm].p = p + (o & 4095); } nm++; } fclose(f);
    { int x, y; for (x = 0; x < nm; x++) for (y = x + 1; y < nm; y++) { u32 lo = M[x].a > M[y].a ? M[x].a : M[y].a, e1 = M[x].a + M[x].n, e2 = M[y].a + M[y].n, hi = e1 < e2 ? e1 : e2; if (lo < hi) { if (hi - lo != M[x].n) { printf("regions overlap in part\n"); return 2; } memcpy(M[y].p + (lo - M[y].a), M[x].p + (lo - M[x].a), hi - lo); for (o = x; o < (u32)nm - 1; o++) M[o] = M[o + 1]; nm--; x--; break; } } }          /* what is named first lies on top */
    for (i = 0; i < 4; i++) if (!strcmp(v[2], JB[i].n)) J_ = &JB[i]; if (J_ && LIT) FILT = 0x24800; if (!J_) return 2; img[0] = file(v[5], &imgn); img[1] = file(v[6], &imgn); q = strchr(v[7], '@'); *q = 0; bloba = strtoul(q + 1, 0, 16); blob = file(v[7], &blen); runs = strtoul(v[8], 0, 0); v += 9; c -= 9;
    if (opt(v, c, "sw", ~0u) != ~0u) *(u32 *)(blob + 4) = BE(opt(v, c, "sw", 13)); if (opt(v, c, "small", 0)) *(u32 *)(blob + 8) = BE(opt(v, c, "small", 3)); if (opt(v, c, "limit", 0)) *(u32 *)(blob + 12) = BE(opt(v, c, "limit", 0)); if (opt(v, c, "count", 0)) *(u32 *)(blob + 16) = BE(opt(v, c, "count", 0));
    flimit = BE(*(u32 *)(blob + 12)); if (!mem(bloba, blen)) { printf("no memory for the filter at %x\n", bloba); return 2; } memcpy(mem(bloba, blen), blob, blen);
    U = mmap(0, 2000000 * sizeof *U, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); ub = mmap(0, 64000000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); seqm = mmap(0, 0x9f00000 / 4, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); base = malloc(20000 * sizeof *base); mklist(&A); mklist(&B);
    su(0x2552460, opt(v, c, "glim", 0x36fb00)); su(0x1b7e508, opt(v, c, "glim", 0x36fb00));     /* end of the command memory as the complete build sets it (the recordings still have 379b00) */
    fd = u(0xe0be58); if (strtoul(v[-5], 0, 0)) fd = fd == 0x1a8ac80 ? 0x1997400 : 0x1a8ac80; view = u(fd + 0xda2cc); errpr = opt(v, c, "print", 6); wsv = opt(v, c, "ws", 0); trpc = opt(v, c, "tr", J_->hook); trverb = trpc != J_->hook || opt(v, c, "tr", 0); prevk = (int)opt(v, c, "prev", ~0u); cnt0 = opt(v, c, "used", 0); pprev = opt(v, c, "pprev", 0); pnote = opt(v, c, "pnote", ~0u); capchk = opt(v, c, "capchk", 1); maxinst = opt(v, c, "minst", 400) * 1000000ull;
    { char *k = v[-6]; for (;;) { u32 lat = opt(v, c, "lat", 0), bw = opt(v, c, "bw", 0), al = opt(v, c, "alat", 0), only = opt(v, c, "seed", 0), nn_ = 0, inc = 0, sumf = 0, maxf = 0; u64 t0, t1, w0, w1; int r; kind = strtoul(k, &k, 0);
        LAT = lat; BW = bw ? bw / 10. : 1e9; atomlat = al; late = 0; failp = forp = poison = 0; vb = opt(v, c, "vb", 0); r = runone(0, 12345); if (r) { undo(); errsum("original"); goto next; } follow(&A); t0 = cyc; w0 = waitcyc; { u32 g = 0, h = 0, k2, od = dn, ob = db >> 10, m0 = mingame, mp = mingamepc; for (k2 = FILT >> 4; k2 < FEND >> 4; k2++) g += tg[k2] != 0; for (k2 = J_->flag >> 4; k2 < (J_->flag >> 4) + 1; k2++) h |= tg[k2]; (void)h;
          printf("%s %u fd %x used %x head %x: original %.3f ms (%.3f waiting), %u transfers, %u KB, took %x, %d commands, end %x, opened %d, event %x %x, stack %x at %x, quadwords of 27000..3b000 used by the game %u, places outside written %d\n", J_->n, kind, fd, u(cnt), hd, t0 / 3.2e6, w0 / 3.2e6, od, ob, ownsum[0], A.n, A.end, opened, evout[0], evout[1], m0, mp, g, nw); }
        if (opt(v, c, "rec", 0)) { static struct list Z; int i_, d_ = 0, f_ = -1; u32 e_ = A.end; if (!Z.c) mklist(&Z); undo(); memset(own, 1, sizeof own); follow(&Z); for (i_ = 0; i_ < A.n && i_ < Z.n; i_++) if (A.c[i_].h != Z.c[i_].h || memcmp(A.v + A.c[i_].vi, Z.v + Z.c[i_].vi, 4 * A.c[i_].n)) { if (f_ < 0) f_ = i_; d_++; }
            printf("  list of the running game: %d commands, mine %d, different %d, first %d (%x: %08x %08x, mine %08x %08x), end %x %x\n", Z.n, A.n, d_, f_, f_ < 0 ? 0 : Z.c[f_].a, f_ < 0 ? 0 : Z.c[f_].h, f_ < 0 ? 0 : Z.v[Z.c[f_].vi], f_ < 0 ? 0 : A.c[f_].h, f_ < 0 ? 0 : A.v[A.c[f_].vi], Z.end, e_); }
        if (opt(v, c, "dumpo", 0)) { FILE *g = fopen("orig.lst", "w"); int x, y; for (x = 0; x < A.n; x++) { fprintf(g, "%x %08x", A.c[x].a, A.c[x].h); for (y = 0; y < (int)A.c[x].n; y++) fprintf(g, " %08x", A.v[A.c[x].vi + y]); fprintf(g, "\n"); } fclose(g); }
        printf("  pieces %u, longest %u bytes, buffer %x..%x, draws %u; not whole commands %u, draws over two pieces %u\n", pieces, piecemax, A0_, A1_, drawsin, badpiece, splitdraw); if (wsv) { printf("  stores of %x:", wsv); for (i = 0; i < 64 && wsn[i]; i++) printf(" %x:%u", wspc[i], wsn[i]), wsn[i] = 0; printf("\n"); } pieces = piecemax = badpiece = splitdraw = drawsin = 0; errsum("original"); { static struct { u32 ea, n; u64 h; u32 w[8]; } K[4096]; int nk = 0, x, y; for (x = 0; x < nw && nk < 4096; x++) { for (y = 0; y < nk; y++) if (K[y].ea == W[x].ea && K[y].n == W[x].n) break; if (y == nk) { K[nk].ea = W[x].ea; K[nk].n = W[x].n; { int q_; for (q_ = 0; q_ < 8; q_++) K[nk].w[q_] = 4 * q_ < (int)W[x].n ? u(W[x].ea + 4 * q_) : 0; } K[nk].h = hash(mem(W[x].ea, W[x].n), W[x].n); nk++; } }
        undo(); if (opt(v, c, "old", 0)) goto next; if (opt(v, c, "glog", 0)) galog = fopen("get.log", kind == opt(v, c, "glog", 0) ? "w" : "a"); if (opt(v, c, "prof", 0)) { prof = calloc(0x10000, 8); } r = runone(1, 777); if (prof) { FILE *g = fopen("prof.txt", "w"); int x; for (x = 0; x < 0x10000; x++) if (prof[x]) fprintf(g, "%x %llu\n", 4 * x, (unsigned long long)prof[x]); fclose(g); free(prof); prof = 0; } if (galog) { fclose(galog); galog = 0; } follow(&B); t1 = cyc; w1 = waitcyc; compare(&A, &B, 1);
        for (x = 0; x < nk; x++) if (K[x].h != hash(mem(K[x].ea, K[x].n), K[x].n) && !(K[x].ea >= zs && K[x].ea < zs + 48)) { { int q_, y_; printf("    other content at %x + %x:", K[x].ea, K[x].n); for (q_ = 0; q_ < (int)K[x].n && q_ < 32; q_ += 4) printf(" %08x>%08x", K[x].w[q_ / 4], u(K[x].ea + q_)); for (y_ = 0; y_ < nw; y_++) if (W[y_].ea == K[x].ea) { printf(" written by %x", W[y_].pc); break; } printf("\n"); } } for (x = 0; x < nw; x++) { for (y = 0; y < nk; y++) if (K[y].ea == W[x].ea && K[y].n == W[x].n) break; if (y == nk) printf("    write only in the new run: %x + %x from %x\n", W[x].ea, W[x].n, W[x].pc); } }
        printf("  with filter %.3f ms (%.3f waiting), %u transfers, %u KB, took %x + %x; draws %u (unchanged %u, chip memory %u, new list %u (%u complete), empty %u), triangles %u -> %u, lists %u bytes, limit %d pieces, notes %u; stack: lowest %x at %x, of the game %x at %x; opened %d\n", t1 / 3.2e6, w1 / 3.2e6, (u32)dn, (u32)(db >> 10), ownsum[0], ownsum[1], S.draws, S.same, S.chip, S.lists, S.all, S.empty, S.tri, S.left, S.bytes, capn, notes, minsp, minsppc, mingame, mingamepc, opened);
        { u32 k2, g = 0, first = 0; for (k2 = FILT >> 4; k2 < FEND >> 4; k2++) if (tg[k2] & 3) { g++; if (!first) first = k2 << 4; } if (g) printf("  the game used %u quadwords of the filter's place, first %x\n", g, first); }
        errsum("with filter"); undo();
        if (opt(v, c, "cut", 0)) FEND = FEND; 
        vb = opt(v, c, "vb", 0) > 1; for (i = 1; i <= runs; i++) { u32 s = only ? only : i + 1000 * opt(v, c, "from", 0); u32 b0 = 0; int k3, c3; for (k3 = 0; k3 < NE; k3++) for (c3 = 0; c3 < 3; c3++) b0 += errs[k3][c3]; late = s % 3 ? 2 : 1; failp = s % 2 ? 40 : 0; forp = s % 5 ? 30 : 0; poison = 1; if (opt(v, c, "late", 9) != 9) late = opt(v, c, "late", 0); if (opt(v, c, "noforeign", 0)) failp = forp = 0;
            r = runone(opt(v, c, "orig", 0) ? 0 : 1, s); if (!r) { follow(&B); compare(&A, &B, 0); inc += S.miss; nn_ += S.notyet; if (S.notyet) sumf++; if (foreign > maxf) maxf = foreign; if (opened != 1) err(E_OTHER, 0, opened, s, "head of the list"); } { u32 b1 = 0; for (k3 = 0; k3 < NE; k3++) for (c3 = 0; c3 < 3; c3++) b1 += errs[k3][c3]; if (b1 != b0 && errpr > 0) printf("    (seed %u: %u errors)\n", s, b1 - b0); } undo(); if (only) break; }
        if (runs) { printf("  %u random runs: draws with another list %u, runs with full memory %u (draws left as they were %u), taken by others up to %x\n", runs, inc, sumf, nn_, maxf); errsum("random runs:"); }
        next: if (*k != ',') break; k++; } }
    return 0; }
