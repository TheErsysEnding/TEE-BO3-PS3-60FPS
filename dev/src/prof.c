/* TEE BO3 profiler: read-only sampling of the game's own job counters, the RSX
 * read/write pointers and the timer records that the debug EBOOT fills. */
#include <sys/prx.h>
#include <sys/ppu_thread.h>
#include <sys/synchronization.h>
#include <sys/syscall.h>
#include <stdint.h>

#ifdef AUTO
SYS_MODULE_INFO(TEE_BO3_AUTO, 0, 1, 0);
#elif defined(ABTEST)
SYS_MODULE_INFO(TEE_BO3_TEST, 0, 1, 0);
#else
SYS_MODULE_INFO(TEE_BO3_PROF, 0, 1, 0);
#endif
SYS_MODULE_START(prof_start);

typedef uint8_t u8; typedef uint32_t u32; typedef uint64_t u64; typedef int64_t s64;
typedef volatile u32 vu32; typedef volatile u64 vu64;

#define TB 79800000ULL
#define MAXMOD 160
#define MAXSITE 900
#define MAXWK 16
#define PERIOD_S 5
#ifdef AUTO
#define MAGIC 0x54425033
#elif defined(ABTEST)
#define MAGIC 0x54425032
#else
#define MAGIC 0x54425031
#endif

typedef struct { u32 magic, nsites, recs, table, modlist, pool, workers, nworkers, threads, ctrlslot,
                 maxfps, vsync, i_swap, i_main, i_server, log1, log2, sw, cbw, ngpu, gtab; } cfg_t;
typedef struct { u32 owner, lr, sp, pad, pad2, cnt; u64 acc, max, t0; u64 pad3[2]; } rec_t;
typedef struct { u32 site, target, tag, name; } site_t;
typedef struct { u32 name, type, code, spu, size, flag; u32 queued, exec, next, pad; } mod_t;

typedef struct {
    u64 t0, n, nmod, ex, q, rsx_empty, rsx_n, spu_ex, ppu_ex, any_ex, starve, jobs_n;
    u32 exh[10], spuh[8], fh[8], frames;
    u64 fsum, fmin, fmax, self;
    u32 mex[MAXMOD], mq[MAXMOD];
    u32 mm[MAXMOD], mt, mj;                             /* jobs that the main thread runs itself while it waits */
} win_t;

static cfg_t C;
static win_t W[2];
static volatile u32 cur, want, idle_on, idle_cnt;
static vu64 idle_t[2];
static mod_t *mods[MAXMOD]; static u32 nmods;
static u64 last_acc[MAXSITE], d_acc[MAXSITE]; static u32 last_cnt[MAXSITE], d_cnt[MAXSITE]; static u64 d_max[MAXSITE];
static u64 last_wk[MAXWK];
static char out[98304]; static u32 op;
static volatile u32 stage;
static volatile u32 ph_on, ph_cut, idle_req; static char ph_name[32], win_name[32];   /* phases of a test run: one window each */

#define MAXGPU 56
#define GSLOTS 4
#ifdef AUTO
static volatile u32 gpu_on; static u32 g_base, g_rep, g_slot, g_miss, g_cnt[MAXGPU], g_pern; static u64 g_acc[MAXGPU], g_per, g_last;
#endif

static inline u64 tb(void) { u64 t; do { __asm__ volatile("mftb %0" : "=r"(t)); } while ((u32)t == 0); return t; }
static inline u32 rd(u32 a) { return *(vu32 *)(uintptr_t)a; }
static void usl(u32 us) { system_call_1(141, us); }

#ifdef ABTEST
/* the test EBOOT reads these words: [0] spin time in ticks before the 50 us sleep, [1] replacement for the 1000 us sleep
 * counters: [2] waits, [3] already finished, [4] finished while spinning, [5] slept, [6] 1000 us sleeps */
#define US(x) ((u32)((x) * 798ULL / 10))
static const struct { u32 spin, slp; const char *name; } MODE[4] = { { 0, 0, "Original" }, { US(30), 0, "Warten30" }, { US(100), 0, "Warten100" }, { US(100), 50, "Warten100+Pause50" } };
static const u8 SEQ[8] = { 0, 1, 2, 3, 3, 2, 1, 0 };
static u32 md, mstep, lastc[5], curc[5];
static void setmode(u32 m) { vu32 *p = (vu32 *)(uintptr_t)C.sw; u32 i; for (i = 0; i < 5; i++) { u32 v = p[2 + i]; curc[i] = v - lastc[i]; lastc[i] = v; } p[0] = MODE[m].spin; p[1] = MODE[m].slp; md = m; }
#endif

/* ---------- text output, no libc ---------- */
static void pc(char c) { if (op < sizeof(out) - 1) out[op++] = c; }
static void ps(const char *s) { while (*s) pc(*s++); }
static void psn(const char *s, u32 w) { u32 n = 0; while (*s && n < 40) { pc(*s++); n++; } while (n++ < w) pc(' '); }
static void pu(u64 v, u32 w) { char b[24]; u32 n = 0; do { b[n++] = '0' + v % 10; v /= 10; } while (v); while (w > n) { pc(' '); w--; } while (n) pc(b[--n]); }
static void pf(u64 v100, u32 w) { pu(v100 / 100, w > 3 ? w - 3 : 0); pc('.'); pc('0' + v100 / 10 % 10); pc('0' + v100 % 10); }
static void px(u32 v) { int i; for (i = 28; i >= 0; i -= 4) pc("0123456789abcdef"[v >> i & 15]); }
static u64 dv(u64 a, u64 b) { return b ? a / b : 0; }
#define MS100(t) dv((u64)(t) * 100000ULL, TB)

/* ---------- files ---------- */
static u32 logpath;
static int wr_file(const char *path, const char *buf, u32 len, int trunc)
{
    int fd = -1; u64 done = 0;
    { system_call_6(801, (u32)(uintptr_t)path, trunc ? 01101 : 02101, (u32)(uintptr_t)&fd, 0666, 0, 0); if (p1) return (int)p1; }
    { system_call_4(803, fd, (u32)(uintptr_t)buf, len, (u32)(uintptr_t)&done); }
    { system_call_1(804, fd); }
    return done == len ? 0 : -1;
}
/* the log of the last two starts is kept as <name>_1.txt and <name>_2.txt (a new start used to overwrite the values of the game before) */
static void keep_old(const char *p)
{
    static char a[2][128]; u32 n = 0, i, j, k; while (p[n]) n++;
    if (n < 5 || n > 110) return;
    for (k = 0; k < 2; k++) { for (i = 0; i < n - 4; i++) a[k][i] = p[i]; a[k][i++] = '_'; a[k][i++] = '1' + k; for (j = n - 4; j <= n; j++) a[k][i++] = p[j]; }
    { system_call_1(814, (u32)(uintptr_t)a[1]); }
    { system_call_2(812, (u32)(uintptr_t)a[0], (u32)(uintptr_t)a[1]); }
    { system_call_2(812, (u32)(uintptr_t)p, (u32)(uintptr_t)a[0]); }
}
static void tty(const char *buf, u32 len) { u32 wrote = 0; system_call_4(403, 0, (u32)(uintptr_t)buf, len, (u32)(uintptr_t)&wrote); }

/* ---------- sampling ---------- */
static void clr(win_t *w) { u32 i; u64 *p = (u64 *)w; for (i = 0; i < sizeof(*w) / 8; i++) p[i] = 0; w->fmin = ~0ULL; w->t0 = tb(); }

static vu32 *rsx_ctrl(void)
{
    typedef void *(*fn_t)(void);
    u32 opd = C.ctrlslot ? rd(C.ctrlslot) : 0;
    if (!opd) return 0;
    return (vu32 *)((fn_t)(uintptr_t)opd)();
}

static void sampler(uint64_t arg)
{
    u32 k = 0, i, rnd = 12345, lastf = 0; u64 lastft = 0; vu32 *ctrl = 0;
    rec_t *R = (rec_t *)(uintptr_t)C.recs; rec_t *fr = C.i_swap < C.nsites ? &R[C.i_swap] : 0;
    (void)arg;
    clr(&W[0]);
    for (;;) {
        win_t *w; u64 a = tb(); u32 pool;
        if (want) { u32 nx = cur ^ 1; clr(&W[nx]); cur = nx; __asm__ volatile("lwsync"); want = 0; }
        w = &W[cur]; w->n++;
        pool = rd(C.pool);
        if (pool && stage) {
            u32 ex = rd(pool + 0x5c), q = rd(pool + 0x58);
            if (ex < 64) { w->jobs_n++; w->ex += ex; w->q += q; w->exh[ex > 9 ? 9 : ex]++; }
            if (!(k & 3)) {
                u32 se = 0, pe = 0, ae = 0, sq = 0;
                for (i = 0; i < nmods; i++) {
                    u32 e = *(vu32 *)&mods[i]->exec, m = *(vu32 *)&mods[i]->queued, t = mods[i]->type;
                    if (e > 64) e = 0;
                    if (m > 100000) m = 0;
                    w->mex[i] += e; w->mq[i] += m;
                    if (t == 0) { se += e; sq += m; } else if (t == 1) pe += e; else ae += e;
                }
                w->nmod++; w->spu_ex += se; w->ppu_ex += pe; w->any_ex += ae; w->spuh[se > 7 ? 7 : se]++;
                if (sq && se < 6) w->starve++;
            }
        }
        if (stage && !ctrl && !(k & 1023) && pool) { ctrl = rsx_ctrl(); if ((u32)(uintptr_t)ctrl < 0x10000) ctrl = 0; }
        if (ctrl) { w->rsx_n++; if (ctrl[0] == ctrl[1]) w->rsx_empty++; }
        if (fr) {
            u32 c = *(vu32 *)&fr->cnt;
            if (c != lastf) {
                u64 t = *(vu64 *)&fr->t0;
                if (lastft && t > lastft && c == lastf + 1) {
                    u64 d = t - lastft; u32 v = (u32)((d * 60 + TB / 2) / TB);
                    w->frames++; w->fsum += d; if (d < w->fmin) w->fmin = d; if (d > w->fmax) w->fmax = d;
                    w->fh[v > 7 ? 7 : v]++;
                } else if (lastft) w->frames += c - lastf;
                lastf = c; lastft = t;
            }
        }
#ifdef AUTO
        if (stage && C.i_main < C.nsites && !(k & 1)) {
            u32 o = *(vu32 *)&R[C.i_main].owner;
            if (o) {
                u32 b = rd(o - 28672); w->mt++;
                if (b >= 0xd0000000u && b < 0xe0000000u) { u32 m = rd(b + 12); for (i = 0; i < nmods; i++) if ((u32)(uintptr_t)mods[i] == m) { w->mm[i]++; w->mj++; break; } }
            }
        }
#endif
        w->self += tb() - a;
        k++; rnd = rnd * 1103515245 + 12345;
        usl(350 + (rnd >> 16 & 255));
    }
}

/* lowest priority: only runs when no game thread wants this hardware thread */
static void idler(uint64_t arg)
{
    u64 last = 0, t, sum = 0; u32 was = 0;
    for (;;) {
        if (!idle_on) { was = 0; __asm__ volatile("or 2,2,2"); usl(20000); continue; }
        if (!was) { was = 1; last = tb(); sum = idle_t[arg]; }
        __asm__ volatile("or 1,1,1; or 28,28,28; or 28,28,28; or 28,28,28; or 28,28,28");
        t = tb(); if (t - last < 240) { sum += t - last; idle_t[arg] = sum; } last = t;
    }
}

#ifdef AUTO
#include "auto.c"
#endif

/* ---------- report ---------- */
static const char *tagn[4] = { "Main", "Render", "Server", "Warten" };
static const char *modn(u32 i) { u32 n = mods[i]->name; return n ? (const char *)(uintptr_t)n : "?"; }

static void head(void)
{
    u32 i; site_t *S = (site_t *)(uintptr_t)C.table;
    ps("TEE BO3 Mess-Plugin 0.4\nMesspunkte "); pu(C.nsites, 0); ps(", Job-Module "); pu(nmods, 0);
    ps(", Worker "); pu(rd(C.nworkers), 0); ps("\nThread-Prioritaeten (kleiner = wichtiger):");
    for (i = 0; i < 16; i++) {
        u64 id = *(vu64 *)(uintptr_t)(C.threads + 8 * i); int pr = -1;
        if (!id) continue;
        { system_call_2(48, id, (u32)(uintptr_t)&pr); if (p1) continue; }
        pc(' '); pu(i, 0); pc('='); pu(pr, 0);
    }
#ifdef AUTO
    ps("\nStartskript: "); for (i = 0; startmsg[i]; i++) pc(startmsg[i] == '\n' ? '|' : startmsg[i]);
#endif
    ps("\n#MODULE Nr Typ(0=SPE 1=PPE 2=beide) Name\n");
    for (i = 0; i < nmods; i++) { ps("#M "); pu(i, 3); pu(mods[i]->type, 2); pc(' '); ps(modn(i)); pc('\n'); }
    if (C.nsites) { ps("#PUNKTE Nr Aufrufstelle Ziel Thread Name\n"); }
    for (i = 0; i < C.nsites; i++) { ps("#P "); pu(i, 3); pc(' '); px(S[i].site); pc(' '); px(S[i].target); pc(' '); ps(tagn[S[i].tag & 3]); pc(' '); ps((const char *)(uintptr_t)S[i].name); pc('\n'); }
}
static u32 dvar_int(u32 a, int isbool)
{
    u32 d = a ? rd(a) : 0;
    if (!d) return 0;
    return isbool ? *(volatile u8 *)(uintptr_t)(d + 8) : rd(d + 8);
}
static void pct(u64 a, u64 b) { pf(dv(a * 10000, b), 6); pc('%'); }

static void report(win_t *w, u64 dt, u64 boot, u32 idle, u64 idl, u32 mode)
{
    u32 i, j; site_t *S = (site_t *)(uintptr_t)C.table; rec_t *R = (rec_t *)(uintptr_t)C.recs;
    u64 fr = w->frames ? w->frames : 1; static u8 used[MAXMOD]; static u8 us[MAXSITE];
    ps("\n=== t="); pu(dt ? (w->t0 - boot) / TB : 0, 0); ps("s  FPS "); pf(dv((u64)w->frames * 100 * TB, dt), 0);
    ps("  Bild ms: Mittel "); pf(MS100(dv(w->fsum, fr)), 0); ps(" min "); pf(w->fmin == ~0ULL ? 0 : MS100(w->fmin), 0); ps(" max "); pf(MS100(w->fmax), 0);
    if (win_name[0]) { ps("  PHASE "); ps(win_name); }
#ifdef ABTEST
    ps("\nMODUS "); pu(mode, 0); pc(' '); ps(MODE[mode].name); ps(" | je Bild: Warteschleifen "); pf(dv((u64)curc[0] * 100, fr), 0); ps(" schon fertig "); pf(dv((u64)curc[1] * 100, fr), 0);
    ps(" im Drehen fertig "); pf(dv((u64)curc[2] * 100, fr), 0); ps(" geschlafen "); pf(dv((u64)curc[3] * 100, fr), 0); ps(" 1ms-Pausen "); pf(dv((u64)curc[4] * 100, fr), 0);
#else
    (void)mode;
#endif
    ps("\nBilddauer in 60stel: "); for (i = 0; i < 8; i++) if (w->fh[i]) { pu(i, 0); ps(i == 7 ? "+:" : ":"); pu(w->fh[i], 0); pc(' '); }
    ps("\nfps-Grenze "); pu(dvar_int(C.maxfps, 0), 0); ps(" aktiv "); pu(dvar_int(C.vsync, 1), 0);
    ps("\nSPE belegt "); pf(dv(w->spu_ex * 100, w->nmod), 0); ps(" von 6 ="); pct(w->spu_ex, w->nmod * 6);
    ps("  Verteilung "); for (i = 0; i < 8; i++) { pu(i, 0); ps(i == 7 ? "+:" : ":"); pu(dv((u64)w->spuh[i] * 100, w->nmod), 0); ps("% "); }
    ps("\nSPE frei, obwohl SPE-Arbeit wartet "); pct(w->starve, w->nmod);
    ps("  PPE-Jobs im Mittel "); pf(dv(w->ppu_ex * 100, w->nmod), 0); ps("  beide "); pf(dv(w->any_ex * 100, w->nmod), 0);
    ps("  Jobs wartend "); pf(dv(w->q * 100, w->jobs_n), 0);
    ps("\nRSX-Befehlspuffer leer "); if (w->rsx_n) pct(w->rsx_empty, w->rsx_n); else ps("-");
    ps("  PPE-Leerlauf "); if (idle) { pct(idl, dt * 2); ps(" (Messung bremst etwas)"); } else ps("in diesem Abschnitt nicht gemessen");
    ps("\nMessaufwand "); pct(w->self, dt);
    ps("\nWorker-Rechenzeit:");
    { u32 b = rd(C.workers), n = rd(C.nworkers); if (n > MAXWK) n = MAXWK;
      if (b) for (i = 0; i < n; i++) { u32 a = b + 0xa0 * i; u64 v = *(vu64 *)(uintptr_t)(a + 0x90); ps(" T"); px(rd(a + 0x24)); pc('='); pct(v - last_wk[i], dt); last_wk[i] = v; } }
    ps("\n-- Jobs: ms pro Bild | wartend im Mittel | Typ Name\n");
    for (i = 0; i < nmods; i++) used[i] = 0;
    for (j = 0; j < 45; j++) {
        u32 b = MAXMOD; for (i = 0; i < nmods; i++) if (!used[i] && w->mex[i] && (b == MAXMOD || w->mex[i] > w->mex[b])) b = i;
        if (b == MAXMOD) break; used[b] = 1;
        ps("J "); pf(MS100(dv(dv((u64)w->mex[b] * dt, w->nmod), fr)), 7); pf(dv((u64)w->mq[b] * 100, w->nmod), 9);
        pc(' '); ps(mods[b]->type == 0 ? "SPE " : mods[b]->type == 1 ? "PPE " : "S+P "); ps(modn(b)); pc('\n');
    }
    if (w->mt) {
        ps("-- Jobs auf dem Hauptthread: ms pro Bild | zusammen "); pf(MS100(dv(dv((u64)w->mj * dt, w->mt), fr)), 0); pc('\n');
        for (i = 0; i < nmods; i++) used[i] = 0;
        for (j = 0; j < 14; j++) {
            u32 b = MAXMOD; for (i = 0; i < nmods; i++) if (!used[i] && w->mm[i] && (b == MAXMOD || w->mm[i] > w->mm[b])) b = i;
            if (b == MAXMOD) break; used[b] = 1; ps("H "); pf(MS100(dv(dv((u64)w->mm[b] * dt, w->mt), fr)), 7); pc(' '); ps(modn(b)); pc('\n');
        }
    }
#ifdef AUTO
    if (gpu_on) {                                          /* time stamps of the graphics chip around the drawing steps */
        ps("-- RSX-Zeit: ms pro Bild | Anzahl pro Bild | Stelle Name | Bildabstand "); pf(g_pern ? dv(g_per / 10000, g_pern) : 0, 0); ps(" ms, Bilder "); pu(g_pern, 0); ps(", ohne Platz "); pu(g_miss, 0); pc('\n');
        for (i = 0; i < C.ngpu; i++) { ps("G "); pf(g_pern ? dv(g_acc[i] / 10000, g_pern) : 0, 7); pf(g_pern ? dv((u64)g_cnt[i] * 100, g_pern) : 0, 7); pc(' '); px(rd(C.gtab + 8 * i)); pc(' '); ps((const char *)(uintptr_t)rd(C.gtab + 8 * i + 4)); pc('\n'); g_acc[i] = 0; g_cnt[i] = 0; }
        g_per = 0; g_pern = 0; g_miss = 0;
    }
#endif
    if (!C.nsites) return;
    for (i = 0; i < C.nsites; i++) {
        u64 a = *(vu64 *)&R[i].acc; u32 c = *(vu32 *)&R[i].cnt;
        d_acc[i] = a - last_acc[i]; d_cnt[i] = c - last_cnt[i]; last_acc[i] = a; last_cnt[i] = c; d_max[i] = *(vu64 *)&R[i].max; *(vu64 *)&R[i].max = 0; us[i] = 0;
    }
    ps("-- PPE-Zeit: ms pro Bild | Aufrufe pro Bild | laengster ms | Thread Stelle Ziel Name\n");
    for (j = 0; j < 200; j++) {
        u32 b = MAXSITE; for (i = 0; i < C.nsites; i++) if (!us[i] && d_cnt[i] && (b == MAXSITE || d_acc[i] > d_acc[b])) b = i;
        if (b == MAXSITE || MS100(d_acc[b] / fr) < 2) break;
        us[b] = 1; ps("P "); pf(MS100(d_acc[b] / fr), 7); pf(dv((u64)d_cnt[b] * 100, fr), 9); pf(MS100(d_max[b]), 9);
        pc(' '); psn(tagn[S[b].tag & 3], 7); px(S[b].site); pc(' '); px(S[b].target); pc(' '); ps((const char *)(uintptr_t)S[b].name); pc('\n');
    }
}

static void flush_out(int trunc)
{
    if (!op) return;
    if (!logpath) { logpath = C.log1; keep_old((const char *)(uintptr_t)logpath); if (wr_file((const char *)(uintptr_t)logpath, out, op, 1)) { logpath = C.log2; wr_file((const char *)(uintptr_t)logpath, out, op, 1); } }
    else wr_file((const char *)(uintptr_t)logpath, out, op, trunc);
    op = 0;
}

static void reporter(uint64_t arg)
{
#ifdef AUTO
    u64 boot = boot_t, idl0 = 0
#else
    u64 boot = tb(), idl0 = 0
#endif
       , t1; u32 n = 0, i, m, nidle = 0, tries = 0; (void)arg;
    ps("TEE-PROF gestartet\n"); tty(out, op); flush_out(1);
    /* the job system exists once the pool pointer is set and workers are counted */
    while (!(rd(C.pool) && rd(C.nworkers) && rd(C.workers))) { usl(100000); if (++tries == 600) { ps("Job-System nach 60 s nicht gefunden\n"); tty(out, op); flush_out(0); } }
    usl(2000000);
    for (m = rd(C.modlist); m && nmods < MAXMOD; m = ((mod_t *)(uintptr_t)m)->next) mods[nmods++] = (mod_t *)(uintptr_t)m;
    head(); flush_out(0);
    stage = 1; want = 1; while (want) usl(1000);
#ifdef ABTEST
    setmode(0);
#endif
    { rec_t *R = (rec_t *)(uintptr_t)C.recs; u32 b = rd(C.workers), k = rd(C.nworkers);   /* start values of the first window */
      for (i = 0; i < C.nsites; i++) { last_acc[i] = *(vu64 *)&R[i].acc; last_cnt[i] = *(vu32 *)&R[i].cnt; *(vu64 *)&R[i].max = 0; }
      for (i = 0; i < k && i < MAXWK; i++) last_wk[i] = *(vu64 *)(uintptr_t)(b + 0xa0 * i + 0x90); }
    for (;;) {
#ifdef ABTEST
        u32 meas = 0, mode = md; win_t *w;
#else
#ifdef AUTO
        u32 meas = idle_req, mode = 0; win_t *w;
#else
        u32 meas = (n & 3) == 3, mode = 0; win_t *w;
#endif
#endif
        if (meas) { idl0 = idle_t[0] + idle_t[1]; idle_on = 1; }
        for (i = 0; (ph_on || i < PERIOD_S * 100) && !ph_cut; i++) usl(10000);      /* inside a phase: until the next mark */
        idle_on = 0; w = &W[cur]; want = 1; while (want) usl(1000);
#ifdef ABTEST
        setmode(SEQ[++mstep & 7]);
#endif
        t1 = W[cur].t0; nidle = meas;
        { u32 c = ph_cut, on = ph_on; static char nx[32]; for (i = 0; i < 32; i++) nx[i] = c && ph_name[0] ? ph_name[i] : 0;
          if (c) { ph_on = nx[0] != 0; __asm__ volatile("lwsync"); ph_cut = 0; } (void)on;
          report(w, t1 - w->t0, boot, nidle, idle_t[0] + idle_t[1] - idl0, mode);
          for (i = 0; i < 32; i++) win_name[i] = nx[i]; }
        for (i = 1; i < op && !(out[i] == '\n' && i > 40); i++) ;
        tty(out, i + 1 < op ? i + 1 : op);
        flush_out(0); n++;
    }
}

int prof_start(size_t args, void *argp);
int prof_start(size_t args, void *argp)
{
    sys_ppu_thread_t t; const cfg_t *c = (const cfg_t *)argp; u32 i;
#ifdef AUTO
    if (args != 4 || !c || (c->magic != MAGIC && c->magic != MAGIC + 1)) return SYS_PRX_NO_RESIDENT;
#else
    if (args != 4 || !c || c->magic != MAGIC) return SYS_PRX_NO_RESIDENT;
#endif
    for (i = 0; i < sizeof(C) / 4; i++) ((u32 *)&C)[i] = ((const u32 *)c)[i];
    if (C.magic == MAGIC) C.ngpu = 0;                       /* only builds with drawing steps carry the last two words */
    if (C.nsites > MAXSITE || C.ngpu > MAXGPU) return SYS_PRX_NO_RESIDENT;
#ifdef AUTO
    auto_start();
#endif
    sys_ppu_thread_create(&t, reporter, 0, 2000, 0x4000, 0, "tee_prof_log");
    sys_ppu_thread_create(&t, sampler, 0, 60, 0x4000, 0, "tee_prof_sample");
    sys_ppu_thread_create(&t, idler, 0, 3071, 0x1000, 0, "tee_prof_idle0");
    sys_ppu_thread_create(&t, idler, 1, 3071, 0x1000, 0, "tee_prof_idle1");
    return SYS_PRX_RESIDENT;
}
