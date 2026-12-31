/* nuge2.c: like nuge.c, but the figures program runs with or without the memory of lines (cache/run.cfg: ov 0|1, reload 0|1 = every job gets a fresh copy of the program, log 0|1).
   nuge.c: plugin for ppcrun: 59347c(p) = start one worker of the physics: runs the translated SPE program at once.  Every job writes one line into the log file */
#define PLUGIN
#include "ppcrun.c"
#include <unistd.h>
extern int phys_run(u32), coll_run(u32), ofl2_run(u32); extern u32 OV[]; extern u64 nhit[8], nstale[8], nfill; static int c_ov, c_rel = 1, c_log;
#define ofl_run ofl2_run
 extern u8 LS[]; extern unsigned long long cyc, ninst, dman, dmab; extern struct { u32 w[4]; } R[128]; extern int stopat, natom; extern u32 lastpc, atomea; extern void spu_clear(void); extern unsigned long long atc[], atn[]; extern u32 ate[]; extern unsigned long long prof[], hits[], missed, taken; static unsigned long long pc_[4][0x10000], ph_[4][0x10000], tot[4][4];
static cpu *G; static u8 *img[4]; static u32 len[4]; static FILE *lg; static int njob;
void ea_get(u32 ea, void *p, u32 n) { rdblk(G, ea, p, n); }
void ea_put(u32 ea, const void *p, u32 n) { wrblk(G, ea, p, n); }
void spu_fail(const char *s, u32 a, u32 b) { fprintf(stderr, "SPE program: %s %x %x, last instruction %x\n", s, a, b, lastpc); exit(4); }
static void w32(u32 a, u32 v) { LS[a] = v >> 24; LS[a + 1] = v >> 16; LS[a + 2] = v >> 8; LS[a + 3] = v; }
int set_seed;
#define DIR "@BO3_WSL@/build/wf1/attack_cache/sim/"
static void load(int k, const char *f) { FILE *q = fopen(f, "rb"); img[k] = malloc(0x20000); len[k] = fread(img[k], 1, 0x20000, q); fclose(q); }
int nuge_job(cpu *C) {
    G = C; if (!lg) { lg = fopen(DIR "nuge.log", "w"); load(0, DIR "spe_nuge_physics.bin"); load(1, DIR "spe_nuge_collision.bin"); }
    u32 p = C->r[3], type = rdmem(C, p, 4), k = type == 0xe48f18 ? 0 : 1, def = k ? 0xe138b0 : 0xe13880; int i;
    spu_clear(); memcpy(LS + 0x4000, img[k], len[k]);
    w32(0x3f80 + 12, k ? 0x212b678 : 0x212b650); w32(0x3f80 + 28, def); w32(0x3f80 + 36, 0x2552200); w32(0x3f80 + 40, 0xe13740); w32(0x3f80 + 44, 0xe137c0);
    for (i = 0; i < 3; i++) w32(0x3f80 + 48 + 4 * i, rdmem(C, p + 4 * i, 4));
    wrmem(C, def + 8, 4, rdmem(C, def + 8, 4) + 1);                       /* number of jobs so far, like 61e378 */
    R[0].w[0] = 0x3fffc; R[1].w[0] = 0x3ffd0; R[1].w[1] = 0x3ffd0 - 0x30000; for (i = 0; i < 4; i++) R[3].w[i] = 0x3f80;
    alarm(60); int r = k ? coll_run(0x4000) : phys_run(0x4000); alarm(0); if (r != 1 || stopat != 0x3fffc) { fprintf(stderr, "SPE program %d ended with %d at %x, last %x\n", k, r, stopat, lastpc); return -1; }
    for (i = 0; i < 0x10000; i++) pc_[k][i] += prof[i], ph_[k][i] += hits[i], prof[i] = hits[i] = 0;
    tot[k][0] += cyc; tot[k][1] += ninst; tot[k][2] += taken; tot[k][3] += missed; taken = missed = 0;
    if (cyc > 100000) { FILE *q = fopen(k ? DIR "prof_coll.txt" : DIR "prof_phys.txt", "w"); fprintf(q, "0 %llu %llu %llu %llu\n", tot[k][0], tot[k][1], tot[k][2], tot[k][3]); for (i = 0; i < 0x10000; i++) if (ph_[k][i]) fprintf(q, "%x %llu %llu\n", 4 * i, pc_[k][i], ph_[k][i]); fclose(q); }
    fprintf(lg, "%s job %d: %.1f us, %llu instructions, %llu transfers, %llu bytes, %d atomics\n", k ? "coll" : "phys", ++njob, cyc / 3200., ninst, dman, dmab, natom); u32 cnt = k ? 0xe48ec0 : 0xe48f10; unsigned long long l = 0, ln = 0; int j; for (j = 0; j < natom && j < 4096; j++) if ((ate[j] & ~127) == (cnt & ~127)) { fprintf(lg, " %.1f/%llu", (atc[j] - l) / 3200., atn[j] - ln); l = atc[j]; ln = atn[j]; } fprintf(lg, " end %.1f/%llu\n", (cyc - l) / 3200., dman - ln); fflush(lg); return 0; }
/* figures: job add d20100(def, data, cond): jobs of dff1a0 run at once in the translated SPE program (par = 0) or on several SPEs in turns, changing at random transfers, while the main thread goes on (par = n) */
#include <ucontext.h>
typedef struct { u32 w[4]; } Q;
#include "spusv.h"
static FILE *lf; static int nfig, c_par, c_seed, c_yd = 8, c_break; extern FILE *dmalog; static void dlj(u32 a, u32 b) { u32 r[8] = { 0xffff, a, b, 0, 0, 0, 0, 0 }; if (dmalog) fwrite(r, 4, 8, dmalog); }
void ea_peek(u32 ea, void *p, u32 n) { rdblk(G, ea, p, n); }
typedef struct { u32 def, mod, n, w[16]; int nr; } JOB; static JOB jb[256]; static int qh, qt, act[8], cur = -1, used[8]; static SV sv[8]; static ucontext_t uc[8], um; static JOB *cj[8]; static u64 nslice, nsw;
static u32 rs = 1; static u32 rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
static void prep(JOB *j, int again) { static u8 keep[0x40000 - 0x4000]; u32 i;
    if (again) memcpy(keep, LS + 0x4000, sizeof keep); spu_clear(); if (again) memcpy(LS + 0x4000, keep, sizeof keep), memcpy(LS + 0x4000, img[2], 4); else memset(LS + 0x26080, 0x5a, 0x3ffd0 - 0x26080), memcpy(LS + 0x4000, img[2], len[2]);
    w32(0x3f80 + 12, j->mod); w32(0x3f80 + 28, j->def); w32(0x3f80 + 36, 0x2552200); w32(0x3f80 + 40, 0xe13740); w32(0x3f80 + 44, 0xe137c0); for (i = 0; i < j->n; i += 4) w32(0x3f80 + 48 + i, j->w[i / 4]);
    for (i = 0; i < 0x280; i += 4) w32(0x3800 + i, rdmem(G, 0xe46480 + i, 4)); w32(0x3e00, 0x3800); w32(0x3e08, 0x4000 + ((len[2] + 15) & ~15)); w32(0x3e0c, 0x3e000);
    R[0].w[0] = 0x3fffc; R[1].w[0] = 0x3ffd0; R[1].w[1] = 0x3ffd0 - 0x30000; for (i = 0; i < 4; i++) R[3].w[i] = 0x3f80; }
static int unit; static int runjob(JOB *job) { u32 i; alarm(60); if (unit) { int r = ofl_run(0x4000); alarm(0); if (r != 1 || stopat != 0x3fffc) { fprintf(stderr, "unit: ended with %d at %x, last %x\n", r, stopat, lastpc); return -1; } return 0; } int r = ofl_run(0x4000);
    while (stopat == 0x1eca0) {                                          /* a job is added from the SPE: note it, do not put it into the queue (nobody takes it out here) */
        u32 rec = R[4].w[0] & 0x3ffff, w[32], j; for (j = 0; j < 32; j++) { memcpy(&w[j], LS + rec + 4 * j, 4); w[j] = __builtin_bswap32(w[j]); }
        fprintf(lf, "  + job of module %x def %x group %x cond %x %x queue %x args", w[3], w[7], w[4], w[5], w[6], R[3].w[0]); for (j = 12; j < 28; j++) fprintf(lf, " %x", w[j]); fprintf(lf, "\n");
        R[3].w[0] = 1; r = ofl_run(R[0].w[0] & 0x3fffc); }
    alarm(0); if (r != 1 || stopat != 0x3fffc) { fprintf(stderr, "SPE program ofl ended with %d at %x, last %x\n", r, stopat, lastpc); return -1; }
    if (!c_par) { for (i = 0; i < 0x10000; i++) pc_[2][i] += prof[i], ph_[2][i] += hits[i], prof[i] = hits[i] = 0;
        tot[2][0] += cyc; tot[2][1] += ninst; tot[2][2] += taken; tot[2][3] += missed; taken = missed = 0;
        FILE *q = fopen(DIR "prof_ofl.txt", "w"); fprintf(q, "0 %llu %llu %llu %llu\n", tot[2][0], tot[2][1], tot[2][2], tot[2][3]); for (i = 0; i < 0x10000; i++) if (ph_[2][i]) fprintf(q, "%x %llu %llu\n", 4 * i, pc_[2][i], ph_[2][i]); fclose(q); }
    fprintf(lf, "job %d half %x list %x count %d: %.1f us, %llu instructions, %llu transfers, %llu bytes, %d atomics at", job->nr, job->w[0], job->w[9], job->w[10], cyc / 3200., ninst, dman, dmab, natom);
    fprintf(lf, " | hits %llu fills %llu stale %llu %llu %llu %llu %llu %llu |", nhit[0] + nhit[1] + nhit[2] + nhit[3] + nhit[4] + nhit[5], nfill, nstale[0], nstale[1], nstale[2], nstale[3], nstale[4], nstale[5]); memset(nhit, 0, 64); memset(nstale, 0, 64); nfill = 0;
    { u32 a = 0x26080, b = 0x3ffd0; while (LS[a] == 0x5a && a < b) a++; fprintf(lf, " | local store untouched from 26080 to %x", a); } fprintf(lf, "\n"); fflush(lf); if (dmalog) fflush(dmalog); return 0; }
int fig_curjob(void) { return cur >= 0 && cj[cur] ? cj[cur]->nr : 0; }
unsigned fig_rnd(void) { return rnd(); }
static void yielder(int at) { if (cur < 0 || !(at || rnd() % c_yd == 0)) return; int c = cur; spu_save(&sv[c]); nsw++; swapcontext(&uc[c], &um); }
static void body(void) { int c = cur; if (runjob(cj[c])) exit(4); spu_save(&sv[c]); act[c] = 0; for (;;) swapcontext(&uc[c], &um); }
static int slice(void) { int a[8], n = 0, c; for (c = 0; c < c_par; c++) if (act[c] || qh < qt) a[n++] = c; if (!n) return 0; c = a[rnd() % n]; nslice++;
    if (!act[c]) { static char *stk[8]; if (!stk[c]) stk[c] = malloc(1 << 20); if (used[c]) spu_load(&sv[c]); cj[c] = &jb[qh++]; prep(cj[c], used[c] && !c_rel); used[c] = 1; act[c] = 1; getcontext(&uc[c]); uc[c].uc_stack.ss_sp = stk[c]; uc[c].uc_stack.ss_size = 1 << 20; uc[c].uc_link = 0; makecontext(&uc[c], body, 0); }
    else spu_load(&sv[c]);
    cur = c; swapcontext(&um, &uc[c]); cur = -1; return 1; }
int fig_tick(cpu *C) { if (c_par) { G = C; int k = rnd() % 64; while (k-- && slice()); } return 2; }
int fig_wait(cpu *C) { if (c_par && (qh < qt || nslice)) { G = C; int any = 0; while (slice()) any = 1; if (any) { fprintf(lf, "wait at %x: all done, %llu changes of the SPE, %llu lost reservations\n", (u32)C->lr, nsw, nlost); fflush(lf); } } return 0; }
int fig_job(cpu *C) {
    G = C; u32 def = C->r[3], data = C->r[4], i; if (!lf) { lf = fopen(DIR "fig.log", "w"); load(2, DIR "spe_entity_offload_spu.bin"); dmalog = fopen(DIR "dma.bin", "wb"); }
    if (def != 0xdff1a0) return fig_tick(C);
    if (!nfig) { FILE *q = fopen(DIR "cur/run.cfg", "r"); fscanf(q, "ov %d reload %d log %d par %d seed %d yd %d break %d", &c_ov, &c_rel, &c_log, &c_par, &c_seed, &c_yd, &c_break); fclose(q); memset(OV, 0, 0x40000); if (c_ov) { q = fopen(DIR "cur/ov.bin", "rb"); fread(OV, 4, 0x10000, q); fclose(q); } if (!c_log) { fclose(dmalog); dmalog = 0; } OV[0x7bb6] = 0x3fff8; { extern FILE *setlog; if (getenv("SETLOG") || access(DIR "cur/setlog", F_OK) == 0) { setlog = fopen(DIR "set.log", "w"); OV[0x194a8 >> 2] = 0x3fff0; { extern int c_set; FILE *z = fopen(DIR "cur/setlog", "r"); fscanf(z, "%d", &c_set); fclose(z); } set_seed = c_seed; } } rs = 77777 + 1234567 * c_seed; if (c_par) spu_yield = yielder, rsv_on = 1;
        if (c_break) OV[0x20bcc >> 2] = 0; }                            /* break = 1: the lock does not empty the lines (must be found) */
    JOB *j = &jb[qt++]; j->def = def; j->mod = rdmem(C, def, 4); j->n = rdmem(C, def + 4, 4); for (i = 0; i < j->n / 4 && i < 16; i++) j->w[i] = rdmem(C, data + 4 * i, 4); j->nr = ++nfig;
    if (c_par) return fig_tick(C);
    qh++; dlj(nfig, j->w[0]); prep(j, nfig > 1 && !c_rel); return runjob(j) ? -1 : 2; }

/* unit test of 1a198: r3 pictures, r4 seed, r5 most searches of one job, r6 number of different sets, r7 pause between two searches (changes of the SPE), r8 number of SPEs, r9 jobs of a picture */
static u8 tm[8][120]; static int u_ns, u_k, u_gap, nres; static struct { u32 i, u; } res[4096]; static int last_[8];
unsigned unit_n(void) { return 1 + rnd() % u_ns; }
unsigned unit_gap(void) { return u_gap ? rnd() % u_gap : 0; }
static void mkset(int u, u8 *p) { memcpy(p, tm[u % 2], 120); u32 v = __builtin_bswap32(((u32[]){0, 0x3f800000, 0x3f000000, 0x3e800000, 0x3f400000, 0x40000000, 0x40400000, 0x40800000})[u / 2 % 8]); memcpy(p + 4, &v, 4); }
int unit_next(int first, u32 r, u8 *set) { if (first == 2) { last_[cur] = rnd() % u_k; mkset(last_[cur], set); return 0; } if (!first) { res[nres].i = r; res[nres++].u = last_[cur]; } return 0; }
int fig_unit(cpu *C) { G = C; u32 P = C->r[3], p, i, b = rdmem(C, 0x2552200 + 0x168, 4) + 0xcb220; u32 wrong = 0, tot_ = 0, recs = 0, dup = 0, pw = 0; int nj = C->r[9];
    rs = 77777 + 1234567 * (u32)C->r[4]; u_ns = C->r[5]; u_k = C->r[6]; u_gap = C->r[7]; c_par = C->r[8]; unit = 1; load(2, DIR "spe_entity_offload_spu.bin"); dmalog = 0; lf = fopen("/dev/null", "w");
    { FILE *q = fopen(DIR "cur/run.cfg", "r"); fscanf(q, "ov %d reload %d log %d par %d seed %d yd %d break %d", &c_ov, &c_rel, &c_log, &i, &c_seed, &c_yd, &c_break); fclose(q); }
    memset(OV, 0, 0x40000); if (c_ov) { FILE *q = fopen(DIR "cur/ov.bin", "rb"); fread(OV, 4, 0x10000, q); fclose(q); } OV[0x4048 >> 2] = 0x3ffe0; spu_yield = yielder; rsv_on = 1;
    for (i = 0; i < 2; i++) rdblk(C, b + 120 * (i ? 2 : 1), tm[i], 120);
    for (p = 0; p < P; p++) { wrmem(C, b - 4, 4, 1); nres = qh = 0; for (qt = 0; qt < nj; qt++) { JOB *j = &jb[qt]; memset(j, 0, sizeof *j); j->def = 0xdff1a0; j->mod = rdmem(C, 0xdff1a0, 4); j->nr = qt + 1; }
        while (slice()); int w = 0; for (i = 0; i < nres; i++) { u8 x[120], y[120]; rdblk(C, b + 120 * res[i].i, x, 120); mkset(res[i].u, y); tot_++; if (memcmp(x, y, 120)) w++; }
        { u32 n = rdmem(C, b - 4, 4), k; u8 x[120], y[120]; recs += n - 1; for (i = 1; i < n; i++) for (k = 1; k < i; k++) { rdblk(C, b + 120 * i, x, 120); rdblk(C, b + 120 * k, y, 120); if (!memcmp(x, y, 120)) { dup++; break; } } }
        wrong += w; pw += w > 0; }
    { unsigned long long st = 0; for (i = 0; i < 8; i++) st += nstale[i]; fprintf(stderr, "unit: %u pictures, %u searches, %u WRONG in %u pictures, %u records (%u twice), old words seen %llu\n", P, tot_, wrong, pw, recs, dup, st); } fflush(stderr); return 0; }
