"""make.py: my copy of the interpreter = src/ppc/ppcrun.c + exact stepping + several threads against each other (command 'Z').
Threads stop exactly in front of an access to the watched memory (table, object ..), all other instructions work on private or constant memory and cannot be seen by other threads.
weak = 1: every store waits in a buffer of its thread and becomes visible in any order that the barriers allow; a load may return any value the place had since the last barrier of the thread
(coherent per place). lwarx/stwcx. see the newest value. So a barrier that is missing gives wrong answers here, although the interpreter itself does everything in order."""
s=open('@BO3@/src/ppc/ppcrun.c',encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
rep("    u32 clean, low;                                                     /* option cleanstack: lowest stack pointer since the last return */\n",
    "    u32 clean, low;                                                     /* option cleanstack: lowest stack pointer since the last return */\n    u64 bud, wcnt, wn; u32 wt, sc;                                      /* attack_r2_server: instructions that may still run (mode 0), watched accesses that may still be made, made; number of the thread; 1 stwcx., 2 lwarx */\n")
rep("#else\n#define PRE\n#endif\n#if CORE\n","#elif CORE == 0\n#define PRE if (unlikely(!C->bud)) { C->ip = ip; C->stop = ST_LIMIT; return 0; } C->bud--;\n#else\n#define PRE\n#endif\n#if CORE\n")
rep("C->strict = 1; C->nj = 1;","C->strict = 1; C->bud = C->wcnt = ~0ull; C->nj = 1;")
rep("enum { PF_R = 1, PF_W = 2, PF_MAP = 4, PF_CODE = 8, PF_DIRTY = 16, PF_TRACK = 32 };","enum { PF_R = 1, PF_W = 2, PF_MAP = 4, PF_CODE = 8, PF_DIRTY = 16, PF_TRACK = 32, PF_WATCH = 64 };")
rep("if (!(pf[p] & (PF_CODE | PF_TRACK))) pf[p] &= ~PF_W;","if (!(pf[p] & (PF_CODE | PF_TRACK | PF_WATCH))) pf[p] &= ~PF_W;")
rep("static NOINL u64 ldslow(cpu *C, u64 ea, int n)\n","""static struct { u32 a, n, at; } wr[8]; static u32 nwr, weak, wdec;               /* watched memory, at = number of the first byte in the history */
static int watched(u32 ea, int n) { for (u32 i = 0; i < nwr; i++) if (ea + n > wr[i].a && ea < wr[i].a + wr[i].n) return 1; return 0; }
static u64 wload(cpu *C, u32 ea, int n); static void wstore(cpu *C, u32 ea, int n, u64 v); static void wbar(cpu *C, int iso); static void killres(cpu *C, u32 ea);
#define WATCHSTOP if (!C->wcnt) { C->stop = ST_LIMIT; siglongjmp(C->jb, 1); } C->wcnt--; C->wn++;
static NOINL u64 ldslow(cpu *C, u64 ea, int n)
""")
rep("    if (pf[p] & PF_TRACK) trackrd(ea, n);\n    for (int i = 0; i < n; i++) v = v << 8 | mem[ea + i];\n","    if (pf[p] & PF_TRACK) trackrd(ea, n);\n    if (pf[p] & PF_WATCH && watched(ea, n)) { WATCHSTOP if (weak) return wload(C, ea, n); }\n    for (int i = 0; i < n; i++) v = v << 8 | mem[ea + i];\n")
rep("    touch(C, p, ea, n); if (q != p) touch(C, q, ea, n);\n    if (ea & (n - 1)) C->unal++;\n","    if (pf[p] & PF_WATCH && watched(ea, n)) { WATCHSTOP if (weak) { wstore(C, ea, n, v); return; } killres(C, ea); }\n    touch(C, p, ea, n); if (q != p) touch(C, q, ea, n);\n    if (ea & (n - 1)) C->unal++;\n")
rep("    if (!(pf[ea >> 12] & PF_MAP)) fault(C, ea, n, \"read\");\n    if (pf[ea >> 12] & PF_TRACK) trackrd(ea, n);\n","    if (!(pf[ea >> 12] & PF_MAP)) fault(C, ea, n, \"read\");\n    if (pf[ea >> 12] & PF_WATCH && watched(ea, n)) quitrun(C, ST_ILLEGAL, \"vector access to watched memory\");\n    if (pf[ea >> 12] & PF_TRACK) trackrd(ea, n);\n")
rep("    touch(C, ea >> 12, ea, n); if (pf[ea >> 12] & PF_TRACK) trackwr(ea, n);\n","    if (pf[ea >> 12] & PF_WATCH && watched(ea, n)) quitrun(C, ST_ILLEGAL, \"vector access to watched memory\");\n    touch(C, ea >> 12, ea, n); if (pf[ea >> 12] & PF_TRACK) trackwr(ea, n);\n")
rep(" X(vctsxs) X(vest) X(vmisc)\n#define X(n) O_##n,"," X(vctsxs) X(vest) X(vmisc) X(barrier)\n#define X(n) O_##n,")
rep("    u32 r0 = ra ? ra : 32;\n    switch (op) {\n    case 2: RET(tdi","    u32 r0 = ra ? ra : 32;\n    if (wdec && ((w & 0xfc0007fe) == 0x7c0004ac || w == 0x4c00012c)) RET(barrier, 0, 0, 0, 0, w == 0x4c00012c);\n    switch (op) {\n    case 2: RET(tdi")
rep("L_nop: NEXT;\n","L_nop: NEXT;\nL_barrier: C->ip = ip; wbar(C, ip->imm); NEXT;\n")
rep("L_lwarx: { u64 ea = R(a) + R(b), v; CKRES(4) RD32(v, ea);","L_lwarx: { u64 ea = R(a) + R(b), v; CKRES(4) C->sc = 2; RD32(v, ea); C->sc = 0;")
rep("if (ok) WR(ea, v); C->res = 0;","if (ok) { C->sc = 1; WR(ea, v); C->sc = 0; } C->res = 0;")
race=r'''
/* ---- attack_r2_server: several threads against each other ---- */
#define HB 16384u
#define HE 24u
typedef struct { u8 regs[1072]; u32 out, len, nalt; u8 alt[6][32]; } rrec_;              /* registers at the start, where the answer stands, allowed answers (none = not looked at) */
static cpu RT[4]; static u64 rrng; static u32 g_nt;
static u32 rnd(void) { rrng ^= rrng << 13; rrng ^= rrng >> 7; rrng ^= rrng << 17; return (u32)(rrng >> 11); }
static void killres(cpu *C, u32 ea) { for (u32 o = 0; o < g_nt; o++) if (&RT[o] != C && RT[o].res == (u64)(ea & ~127u) + 1) RT[o].res = 0; }
/* weakly ordered memory */
static struct { u32 t[HE]; u8 old[HE]; u8 n; u32 floor, rl[4]; } hist[HB]; static u32 hdirty[HB], nhd; static u8 hmark[HB];
typedef struct { u32 ea, n, ep; u64 v; } pst; static pst sbuf[4][256]; static u32 nsb[4], epoch[4], wB[4], wmax[4], wnow, wprob;
static u32 hidx(u32 ea) { for (u32 i = 0; i < nwr; i++) if (ea - wr[i].a < wr[i].n) return wr[i].at + ea - wr[i].a; return HB - 1; }
static u32 tr_; static char *trb; static u32 trn;
#define TRC(...) do { if (tr_ && trn < 60000) trn += snprintf(trb + trn, 200, __VA_ARGS__); } while (0)
static void hreset(void) { for (u32 i = 0; i < nhd; i++) { u32 x = hdirty[i]; hist[x].n = 0; hist[x].floor = 0; memset(hist[x].rl, 0, sizeof hist[x].rl); hmark[x] = 0; } nhd = 0; memset(nsb, 0, sizeof nsb); memset(epoch, 0, sizeof epoch); memset(wB, 0, sizeof wB); memset(wmax, 0, sizeof wmax); wnow = 0; }
static void hmarkit(u32 x) { if (!hmark[x]) { hmark[x] = 1; hdirty[nhd++] = x; } }
static void perform(int t, u32 ea, int n, u64 v)                           /* a store becomes visible for all threads at once */
{
    wnow++; TRC("   T%d performs %08x.%d = %llx  now %u\n", t, ea, n, (unsigned long long)v, wnow); for (u32 q = ea >> 12; q <= (ea + n - 1) >> 12; q++) touch(&RT[t], q, ea, n);
    for (int i = n - 1; i >= 0; i--, v >>= 8) { u32 x = hidx(ea + i); hmarkit(x); if (hist[x].n == HE) { hist[x].floor = hist[x].t[0]; memmove(hist[x].t, hist[x].t + 1, 4 * (HE - 1)); memmove(hist[x].old, hist[x].old + 1, HE - 1); hist[x].n--; }
        hist[x].t[hist[x].n] = wnow; hist[x].old[hist[x].n++] = mem[ea + i]; mem[ea + i] = v; hist[x].rl[t] = wnow; }
    killres(&RT[t], ea);
}
static int candrain(int t, u32 k) { pst *p = sbuf[t]; for (u32 i = 0; i < k; i++) if (p[i].ep < p[k].ep || (p[i].ea < p[k].ea + p[k].n && p[k].ea < p[i].ea + p[i].n)) return 0; return 1; }
static void drain(int t, u32 k) { pst p = sbuf[t][k]; memmove(sbuf[t] + k, sbuf[t] + k + 1, (nsb[t] - k - 1) * sizeof p); nsb[t]--; perform(t, p.ea, p.n, p.v); }
static void somedrain(void) { for (u32 t = 0; t < g_nt; t++) while (nsb[t] && rnd() % 256 < wprob) { u32 k = rnd() % nsb[t]; while (!candrain(t, k)) k = k ? k - 1 : nsb[t] - 1; drain(t, k); } }
static void alldrain(void) { for (u32 t = 0; t < g_nt; t++) while (nsb[t]) { u32 k = rnd() % nsb[t]; while (!candrain(t, k)) k = k ? k - 1 : nsb[t] - 1; drain(t, k); } }
static void forcedrain(int t, u32 ea, int n) { for (;;) { u32 i = 0; for (; i < nsb[t]; i++) if (sbuf[t][i].ea < ea + n && ea < sbuf[t][i].ea + sbuf[t][i].n) break; if (i == nsb[t]) return; drain(t, 0); } }
static u64 wload(cpu *C, u32 ea, int n)
{
    int t = C->wt; u64 v = 0; somedrain(); if (C->sc == 2) forcedrain(t, ea, n);
    u32 lo = wB[t], tau = wnow; for (int i = 0; i < n; i++) { u32 x = hidx(ea + i); if (hist[x].floor > lo) lo = hist[x].floor; if (hist[x].rl[t] > lo) lo = hist[x].rl[t]; }
    if (C->sc != 2 && lo < wnow && rnd() & 1) { u32 d = wnow - lo; tau = rnd() & 1 ? lo : lo + rnd() % (d + 1); }
    for (int i = 0; i < n; i++) { u32 x = hidx(ea + i); u8 b = mem[ea + i]; for (int k = hist[x].n - 1; k >= 0 && hist[x].t[k] > tau; k--) b = hist[x].old[k];
        for (int k = (int)nsb[t] - 1; k >= 0; k--) if (ea + i - sbuf[t][k].ea < sbuf[t][k].n) { b = sbuf[t][k].v >> 8 * (sbuf[t][k].n - 1 - (ea + i - sbuf[t][k].ea)); break; }
        hmarkit(x); hist[x].rl[t] = tau; v = v << 8 | b; }
    if (tau > wmax[t]) wmax[t] = tau;
    TRC("T%d %06x load  %08x.%d = %llx  at %u of %u (floor %u)%s\n", t, PC(C->ip), ea, n, (unsigned long long)v, tau, wnow, lo, C->sc == 2 ? " lwarx" : "");
    return v;
}
static void wstore(cpu *C, u32 ea, int n, u64 v)
{
    int t = C->wt; TRC("T%d %06x store %08x.%d = %llx epoch %u%s\n", t, PC(C->ip), ea, n, (unsigned long long)v, epoch[t], C->sc == 1 ? " stwcx" : ""); somedrain(); if (C->sc == 1) { forcedrain(t, ea, n); perform(t, ea, n, v); wmax[t] = wnow; return; }
    if (nsb[t] == 256) drain(t, 0);
    sbuf[t][nsb[t]++] = (pst){ ea, n, epoch[t], v };
}
static void wbar(cpu *C, int iso) { int t = C->wt; if (!weak) return; TRC("T%d %06x %s\n", t, PC(C->ip), iso ? "isync" : "lwsync"); if (!iso) epoch[t]++; if (wmax[t] > wB[t]) wB[t] = wmax[t]; }
static u32 g_kill, g_trace;
static int slice(int t, u64 k)                                             /* thread t makes k accesses to the watched memory, then it stops in front of the next one. g_kill: change of the thread by the system, reservations are lost */
{
    RT[t].wcnt = k; RT[t].bud = ~0ull; RT[t].limit = ~0ull; RT[t].sc = 0; run(&RT[t], 0);
    if (g_kill) for (u32 o = 0; o < g_nt; o++) if (o != (u32)t) RT[o].res = 0;
    return RT[t].stop;
}
static int okans(const rrec_ *r) { if (!r->nalt) return 1; for (u32 a = 0; a < r->nalt; a++) if (!memcmp(mem + r->out, r->alt[a], r->len)) return 1; return 0; }
static void racestart(const rrec_ *r, u32 nt) { undo(); if (weak) hreset(); for (u32 t = 0; t < nt; t++) { RT[t] = cpu0; setregs(&RT[t], r[t].regs); RT[t].res = 0; RT[t].n = 0; RT[t].low = 0; RT[t].rehook = 0; RT[t].stop = ST_LIMIT; RT[t].wt = t; RT[t].wn = 0; } }
static u64 goodstate[65536]; static u32 g_lock, g_va, g_vn;
/* everything finished: answers of the threads, lock free, then the questions afterwards. 0 = good, otherwise what is wrong */
static u32 racecheck(const rrec_ *r, u32 nt, const rrec_ *v, u32 nv, char *why)
{
    u32 w = weak; if (weak) alldrain();
    for (u32 t = 0; t < nt; t++) { if (RT[t].stop != ST_RET) { sprintf(why, "thread %u did not return: stop %d %.200s", t, RT[t].stop, RT[t].msg); return 1; }
        if (!okans(&r[t])) { int n = sprintf(why, "wrong answer of thread %u: ", t); for (u32 i = 0; i < r[t].len; i++) n += sprintf(why + n, "%02x", mem[r[t].out + i]); return 2; } }
    if (g_lock && memcmp(mem + g_lock, "\0\0\0\0", 4)) { sprintf(why, "the lock is still taken"); return 3; }
    for (u32 i = 0; i < g_vn; i++) if (mem[g_va + 128 * i + 3] & 1) { sprintf(why, "place %u: the version is odd at the end", i); return 3; }
    u64 h = 0x1234567; for (u32 i = 0; i < nwr; i++) for (u32 k = 0; k + 8 <= wr[i].n; k += 8) { u64 x; memcpy(&x, mem + wr[i].a + k, 8); h = (h ^ x) * 0x9e3779b97f4a7c15ull; h ^= h >> 29; } if (!h) h = 1;
    if (goodstate[h & 65535] == h) return 0;
    weak = 0; u32 bad_ = 0;
    for (u32 i = 0; i < nv && !bad_; i++) { RT[3] = cpu0; setregs(&RT[3], v[i].regs); RT[3].wt = 3; RT[3].res = 0; RT[3].wcnt = RT[3].bud = ~0ull; RT[3].limit = ~0ull; run(&RT[3], 0);
        if (RT[3].stop != ST_RET) { sprintf(why, "question %u afterwards did not return: stop %d %.200s", i, RT[3].stop, RT[3].msg); bad_ = 4; }
        else if (!okans(&v[i])) { int n = sprintf(why, "wrong answer afterwards, question %u: ", i); for (u32 k = 0; k < v[i].len; k++) n += sprintf(why + n, "%02x", mem[v[i].out + k]); bad_ = 5; } }
    weak = w; if (!bad_) goodstate[h & 65535] = h;
    return bad_;
}
/* u32 nt, nv, nsched, seed, mode, lock, weak, nranges, 8 x (address, length), address of the first version, number of versions (128 bytes apart); then nt + nv records.
   mode 0: all schedules with three changes: thread 0 stops in front of its i-th watched access (all i), thread 1 runs up to its j-th access (all j, and to the end), a third thread runs completely, then 0 to the end, 1 to the end;
   mode 1: nsched random schedules.   answer: u64 schedules, u64 wrong, u64 instructions, u32 watched accesses of the threads alone, text of the first wrong one */
static void race(cpu *C, u8 *p, u32 n)
{
    u32 *h = (u32 *)p, nt = h[0], nv = h[1], ns = h[2], mode = h[4] & 255; const rrec_ *r = (rrec_ *)(p + 104), *v = r + nt; u64 done_ = 0, wrong = 0, ins = 0, kinds[6] = { 0 }; char why[1200] = "", first[1600] = ""; u32 len[4] = { 0 }, tl[4] = { 0 };
    if (n < 104 + (nt + nv) * sizeof *r || nt > 3 || !nt || h[7] > 8) { bad("race: wrong length of the request"); return; }
    rrng = h[3] * 0x9e3779b97f4a7c15ull + 0x1234567; for (int i = 0; i < 8; i++) rnd(); g_lock = h[5]; g_va = h[24]; g_vn = h[25]; g_kill = 0; g_trace = h[4] >> 8; trn = 0; if (!trb) trb = malloc(65536); g_nt = nt; memset(goodstate, 0, sizeof goodstate);
    nwr = h[7]; for (u32 i = 0, at = 0; i < nwr; i++) { wr[i].a = h[8 + 2 * i]; wr[i].n = h[9 + 2 * i]; wr[i].at = at; at += wr[i].n; for (u32 q = wr[i].a >> 12; q <= (wr[i].a + wr[i].n - 1) >> 12; q++) pf[q] |= PF_R | PF_W | PF_WATCH; }
    undo(); weak = wdec = h[6]; if (weak) madvise(code, sizeof(insn) << 30, MADV_DONTNEED);
    racestart(r, nt); for (u32 t = 0; t < nt; t++) { racestart(r, nt); slice(t, ~0ull); len[t] = RT[t].wn; tl[t] = RT[t].n; if (RT[t].stop != ST_RET) { char m[600]; snprintf(m, sizeof m, "thread %u alone does not return: %d %.300s", t, RT[t].stop, RT[t].msg); undo(); bad("%s", m); goto end; } }
#define FAIL(...) do { u32 w_ = racecheck(r, nt, v, nv, why); done_++; for (u32 t_ = 0; t_ < nt; t_++) ins += RT[t_].n; if (w_) { wrong++; kinds[w_]++; if (!first[0]) { int q_ = snprintf(first, 400, __VA_ARGS__); snprintf(first + q_, sizeof first - q_, ": %s", why); } } } while (0)
    if (mode == 0) {
        for (u32 i = 0; i <= len[0]; i++) for (u32 j = 0; ; j++) {
            g_kill = (i + j) & 1; racestart(r, nt); wprob = 256 >> (rnd() & 7);
            if (i) slice(0, i); if (nt > 1) { if (j) slice(1, j); } int last = nt < 2 || RT[1].stop == ST_RET;
            if (nt > 2) slice(2, ~0ull); if (RT[0].stop == ST_LIMIT) slice(0, ~0ull); if (nt > 1 && RT[1].stop == ST_LIMIT) slice(1, ~0ull);
            FAIL("thread 0 stopped in front of access %u, thread 1 of access %u, kill %u", i, j, g_kill); if (last) break; }
    } else for (u32 s = 0; s < ns; s++) {
        static const u32 L[8] = { 1, 1, 2, 3, 6, 12, 30, 80 }; u32 l = L[rnd() & 7], sw = 0; char log[300]; int ln = 0; log[0] = 0; g_kill = (rnd() & 3) == 0; tr_ = g_trace == s + 1; racestart(r, nt); wprob = 256 >> (rnd() & 7);
        for (;;) { u32 live = 0, w[4]; for (u32 t = 0; t < nt; t++) if (RT[t].stop == ST_LIMIT) w[live++] = t; if (!live) break; u32 t = w[rnd() % live], k = 1 + rnd() % (rnd() & 7 ? l : 8 * l); slice(t, k); if (ln < 240) ln += sprintf(log + ln, "%u:%u ", t, k); if (++sw > 200000) break; }
        FAIL("schedule %u (%u switches: %s)", s, sw, log); if (tr_) { tr_ = 0; } }
    undo(); put64(done_); put64(wrong); put64(ins); put(len, 16); put(tl, 16); put(kinds, 48); put(first, strlen(first)); if (trn) put(trb, trn);
end:
    if (wdec) { weak = wdec = 0; hreset(); madvise(code, sizeof(insn) << 30, MADV_DONTNEED); }
    for (u32 i = 0; i < nwr; i++) for (u32 q = wr[i].a >> 12; q <= (wr[i].a + wr[i].n - 1) >> 12; q++) pf[q] &= ~(PF_R | PF_WATCH);
    nwr = 0;
}
static void onsegv('''
rep("static void onsegv(",race)
rep("    default: bad(\"unknown command %d\", c); }\nout: done();","    case 'Z': race(C, p, n); break;\n    default: bad(\"unknown command %d\", c); }\nout: done();")
rep("static void command(cpu *C, u8 c, u8 *p, u32 n)\n{","static void race(cpu *C, u8 *p, u32 n);\nstatic void command(cpu *C, u8 c, u8 *p, u32 n)\n{")
rep("C->limit = C->n + l; u64 n0 = C->n;","C->limit = C->n + l; C->bud = C->mode ? ~0ull : l; C->wcnt = ~0ull; u64 n0 = C->n;")
open('ppcrun.c','w',encoding='utf8',newline='\n').write(s)
t=open('@BO3@/src/ppc/ppcrun.py',encoding='utf8').read()
a="OUT = ROOT + 'build/wf1/replay/';"; assert t.count(a)==1; t=t.replace(a,"OUT = ROOT + 'build/wf1/attack_r2_server/';")
a="    def wasread(s):"; assert t.count(a)==1
t=t.replace(a,'''    def race(s, threads, verify=(), mode=0, sched=0, seed=1, lock=0, weak=0, watch=(), trace=0, versions=(0, 0)):
        """several threads against each other. threads, verify = [(registers of start(), address of the answer, length, [allowed answers])], watch = [(address, length)] memory the threads share. -> dict"""
        def rec(x): R, o, l, alt = x; assert len(alt) <= 6 and all(len(q) == l <= 32 for q in alt); return R.pack() + struct.pack('<3I', o, l, len(alt)) + b''.join(q + bytes(32 - l) for q in alt) + bytes(32 * (6 - len(alt)))
        w = [y for x in watch for y in x]; assert sum(x[1] for x in watch) < 16384 and all(x[1] % 8 == 0 for x in watch)
        d = s.ask('Z', struct.pack('<26I', len(threads), len(verify), sched, seed & M32, mode | trace << 8, lock, weak, len(watch), *w, *[0] * (16 - len(w)), *versions) + b''.join(rec(x) for x in list(threads) + list(verify)))
        n, bad, ins = struct.unpack_from('<3Q', d); L = struct.unpack_from('<8I', d, 24); K = struct.unpack_from('<6Q', d, 56); q = len(threads)
        return dict(n=n, bad=bad, ins=ins, len=L[:q], instr=L[4:4 + q], kinds=dict(stop=K[1], thread=K[2], lock=K[3], later=K[4] + K[5]), first=d[104:].decode('latin1'))
    def wasread(s):''')
open('ppcrun.py','w',encoding='utf8',newline='\n').write(t)
