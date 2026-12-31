/* nuge.c: plugin for ppcrun: 59347c(p) = start one worker of the physics: runs the translated SPE program at once.  Every job writes one line into the log file */
#define PLUGIN
#include "ppcrun.c"
#include <unistd.h>
extern int phys_run(u32), coll_run(u32), ofl_run(u32); extern u8 LS[]; extern unsigned long long cyc, ninst, dman, dmab; extern struct { u32 w[4]; } R[128]; extern int stopat, natom; extern u32 lastpc, atomea; extern void spu_clear(void); extern unsigned long long atc[], atn[]; extern u32 ate[]; extern unsigned long long prof[], hits[], missed, taken; static unsigned long long pc_[4][0x10000], ph_[4][0x10000], tot[4][4];
static cpu *G; static u8 *img[4]; static u32 len[4]; static FILE *lg; static int njob;
void ea_get(u32 ea, void *p, u32 n) { rdblk(G, ea, p, n); }
void ea_put(u32 ea, const void *p, u32 n) { wrblk(G, ea, p, n); }
void spu_fail(const char *s, u32 a, u32 b) { fprintf(stderr, "SPE program: %s %x %x, last instruction %x\n", s, a, b, lastpc); exit(4); }
static void w32(u32 a, u32 v) { LS[a] = v >> 24; LS[a + 1] = v >> 16; LS[a + 2] = v >> 8; LS[a + 3] = v; }
#define DIR "@BO3_WSL@/build/wf1/r2_waitscene/"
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
/* figures: job add d20100(def, data, cond): jobs of dff1a0 run at once in the translated SPE program, everything else is only noted */
static FILE *lf; static int nfig;
static u32 lslo = 0x40000, lshi, lsn; extern FILE *dmalog; static void dlj(u32 a, u32 b) { u32 r[8] = { 0xffff, a, b, 0, 0, 0, 0, 0 }; if (dmalog) fwrite(r, 4, 8, dmalog); }
int fig_job(cpu *C) {
    G = C; u32 def = C->r[3], data = C->r[4], i, n; if (!lf) { lf = fopen(DIR "fig.log", "w"); load(2, DIR "spe_entity_offload_spu.bin"); dmalog = fopen(DIR "dma.bin", "wb"); }
    if (def != 0xdff1a0) return 2;
    dlj(nfig + 1, rdmem(C, data, 4)); spu_clear(); memset(LS + 0x26080, 0x5a, 0x3ffd0 - 0x26080); memcpy(LS + 0x4000, img[2], len[2]); u32 mod = rdmem(C, def, 4); n = rdmem(C, def + 4, 4);
    w32(0x3f80 + 12, mod); w32(0x3f80 + 28, def); w32(0x3f80 + 36, 0x2552200); w32(0x3f80 + 40, 0xe13740); w32(0x3f80 + 44, 0xe137c0);
    for (i = 0; i < n; i += 4) w32(0x3f80 + 48 + i, rdmem(C, data + i, 4));
    for (i = 0; i < 0x280; i += 4) w32(0x3800 + i, rdmem(C, 0xe46480 + i, 4)); w32(0x3e00, 0x3800); w32(0x3e08, 0x4000 + ((len[2] + 15) & ~15)); w32(0x3e0c, 0x3e000);
    R[0].w[0] = 0x3fffc; R[1].w[0] = 0x3ffd0; R[1].w[1] = 0x3ffd0 - 0x30000; for (i = 0; i < 4; i++) R[3].w[i] = 0x3f80;
    alarm(60); int r = ofl_run(0x4000);
    while (stopat == 0x1eca0) {                                          /* a job is added from the SPE: note it, do not put it into the queue (nobody takes it out here) */
        u32 rec = R[4].w[0] & 0x3ffff, w[32], j; for (j = 0; j < 32; j++) { memcpy(&w[j], LS + rec + 4 * j, 4); w[j] = __builtin_bswap32(w[j]); }
        fprintf(lf, "  + job of module %x def %x group %x cond %x %x queue %x args", w[3], w[7], w[4], w[5], w[6], R[3].w[0]); for (j = 12; j < 28; j++) fprintf(lf, " %x", w[j]); fprintf(lf, "\n");
        R[3].w[0] = 1; r = ofl_run(R[0].w[0] & 0x3fffc); }
    alarm(0); if (r != 1 || stopat != 0x3fffc) { fprintf(stderr, "SPE program ofl ended with %d at %x, last %x\n", r, stopat, lastpc); return -1; }
    for (i = 0; i < 0x10000; i++) pc_[2][i] += prof[i], ph_[2][i] += hits[i], prof[i] = hits[i] = 0;
    tot[2][0] += cyc; tot[2][1] += ninst; tot[2][2] += taken; tot[2][3] += missed; taken = missed = 0;
    FILE *q = fopen(DIR "prof_ofl.txt", "w"); fprintf(q, "0 %llu %llu %llu %llu\n", tot[2][0], tot[2][1], tot[2][2], tot[2][3]); for (i = 0; i < 0x10000; i++) if (ph_[2][i]) fprintf(q, "%x %llu %llu\n", 4 * i, pc_[2][i], ph_[2][i]); fclose(q);
    fprintf(lf, "job %d half %x list %x count %d: %.1f us, %llu instructions, %llu transfers, %llu bytes, %d atomics at", ++nfig, rdmem(C, data, 4), rdmem(C, data + 0x24, 4), rdmem(C, data + 0x28, 4), cyc / 3200., ninst, dman, dmab, natom);
    for (i = 0; i < natom && i < 40; i++) fprintf(lf, " %x", ate[i]); { /* lsuse */ u32 a = 0x26080, b = 0x3ffd0; while (LS[a] == 0x5a && a < b) a++; u32 lo = a; fprintf(lf, " | local store untouched from 26080 to %x", lo); } fprintf(lf, "\n"); fflush(lf); if (dmalog) fflush(dmalog); return 2; }
