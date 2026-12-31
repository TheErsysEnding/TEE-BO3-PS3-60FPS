/* simrun.c: runs captured groups of SPE jobs on several simulated SPEs.
   simrun img=a.bin[,b.bin] caps=x.bin,y.bin.. n=6 mode=time|rand seed=1 lat=700 atl=600 late=0|1|2 out=file prof=file log=file keep=1 start=us
   caps are played one behind the other; each file 'P' pages are loaded first, then its 'J' jobs are given to the SPEs in turn; the local store stays as it is between the jobs (keep=1, like the job kernel does).
   mode rand: the SPEs take turns by a random number after every transfer / atomic operation, so two programs with the same transfers meet in the same order */
#include "spucore.c"
#include <sys/mman.h>
#include <unistd.h>
static u8 *M; static u8 *known, *kbase[1 << 20]; static FILE *lg; static long unknown_;
static u8 lsw[0x4000]; static void ea_get(spe *s, u32 ea, void *p, u32 n) { if ((u8 *)p >= s->LS && (u8 *)p < s->LS + 0x40000) for (u32 x = (u8 *)p - s->LS, y = x + n; x < y; x += 16) lsw[x >> 4] |= 2; if (!known[ea >> 12]) { if (unknown_++ < 3) fprintf(stderr, "SPE %d reads unknown memory %x+%x at %x\n", s->id, ea, n, s->lastpc); } memcpy(p, M + ea, n); }
static u64 watch; static void ea_put(spe *s, u32 ea, const void *p, u32 n) { if (!known[ea >> 12]) { fprintf(stderr, "SPE %d writes unknown memory %x+%x at %x\n", s->id, ea, n, s->lastpc); s->why = 30; snprintf(s->msg, sizeof s->msg, "write to unknown memory"); return; } memcpy(M + ea, p, n); }
static void ea_log(spe *s, int kind, u32 cmd, u32 ls, u32 ea, u32 n) { if (lg) { u32 lr = (u32)s->R[0].w[3]; u32 q[8] = { kind | s->id << 8, cmd, ls & 0x3ffff, ea, n, s->lastpc, lr, (u32)s->cyc }; fwrite(q, 32, 1, lg); } }
static u32 r4(FILE *f) { u32 x; if (fread(&x, 4, 1, f) != 1) return 0; return __builtin_bswap32(x); }
static void w32(spe *s, u32 a, u32 v) { s->LS[a] = v >> 24; s->LS[a + 1] = v >> 16; s->LS[a + 2] = v >> 8; s->LS[a + 3] = v; s->D[a >> 2].op = 0; }
typedef struct { u32 k, mod, def, a[3]; } job;
static u32 *HI; static u64 *PR; static u32 *TK; static u8 lsw[0x4000];   /* local store that is written: 1 = store, 2 = transfer */
static int canon = 0;
#define B32(a) __builtin_bswap32(*(u32 *)(M + (u32)(a)))
int main(int ac, char **av)
{
    char *img[2] = { 0, 0 }, *caps = 0, *out = 0, *prof = 0, *log = 0, *path = 0, *poi = 0, *mem = 0; int n = 6, mode = 0, keep = 1, quiet = 0; u32 seed = 1; double startus = 0; static u8 im[2][0x3c000]; u32 il[2] = { 0, 0 }; u64 maxi = 100000000; int trace = 0;
    for (int i = 1; i < ac; i++) { char *v = strchr(av[i], '='); if (!v) continue; *v++ = 0; char *k = av[i];
        if (!strcmp(k, "img")) { img[0] = strtok(v, ","); img[1] = strtok(0, ","); } else if (!strcmp(k, "caps")) caps = v; else if (!strcmp(k, "out")) out = v; else if (!strcmp(k, "prof")) prof = v; else if (!strcmp(k, "log")) log = v; else if (!strcmp(k, "path")) path = v; else if (!strcmp(k, "canon")) canon = atoi(v); else if (!strcmp(k, "poison")) poi = v; else if (!strcmp(k, "items")) itemlog = atoi(v); else if (!strcmp(k, "mem")) mem = v; else if (!strcmp(k, "dump")) { dumppc = strtoul(v, &v, 16); dumpf = fopen(v + 1, "wb"); } else if (!strcmp(k, "glue")) { glo = strtoul(v, &v, 16); ghi = strtoul(v + 1, 0, 16); } else if (!strcmp(k, "n")) n = atoi(v); else if (!strcmp(k, "mode")) mode = v[0] == 'r'; else if (!strcmp(k, "seed")) seed = atoi(v);
        else if (!strcmp(k, "lat")) LAT = atof(v); else if (!strcmp(k, "atl")) ATL = atof(v); else if (!strcmp(k, "late")) LATE = atoi(v); else if (!strcmp(k, "keep")) keep = atoi(v); else if (!strcmp(k, "q")) quiet = atoi(v); else if (!strcmp(k, "start")) startus = atof(v); else if (!strcmp(k, "bw")) BW = atof(v); }
    for (int k = 0; k < 2; k++) if (img[k]) { FILE *f = fopen(img[k], "rb"); if (!f) { printf("no %s\n", img[k]); return 2; } il[k] = fread(im[k], 1, sizeof im[k], f); fclose(f); }
    M = mmap(0, 1ull << 32, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); known = calloc(1 << 20, 1); spe *S = aligned_alloc(128, n * sizeof(spe)); memset(S, 0, n * sizeof(spe)); HI = calloc(0x10000, 4); PR = calloc(0x10000, 8); TK = calloc(0x10000, 4); if (log) lg = fopen(log, "wb"); if (poi) { FILE *f = fopen(poi, "rb"); pois = malloc(1 << 20); u32 z = fread(pois, 1, 1 << 20, f); fclose(f); pois_end = 0x4000 + z / 4; } if (path) { pathmax = 40000000; pathbuf = malloc(2 * pathmax); }
    for (int i = 0; i < n; i++) { S[i].id = i; spe_reset(&S[i]); if (prof) S[i].hits = HI, S[i].prof = PR, S[i].tk = TK; }
    int cur[16]; for (int i = 0; i < 16; i++) cur[i] = -1; int cn = 0; double total = 0; rnd = seed; FILE *of = out ? fopen(out, "wb") : 0;
    for (char *c = strtok(caps, ","); c; c = strtok(0, ","), cn++) {
        rnd = seed + 1000 * cn; FILE *f = fopen(c, "rb"); if (!f) { printf("no %s\n", c); return 2; } job J[64]; int nj = 0, ch;
        for (u32 p = 0; p < 1 << 20; p++) if (known[p]) { free(kbase[p]); kbase[p] = 0; } memset(known, 0, 1 << 20);
        while ((ch = fgetc(f)) != EOF) { if (ch == 'P') { u32 ea = r4(f); u8 *b = malloc(4096); if (fread(b, 1, 4096, f) != 4096) return 3; known[ea >> 12] = 1; kbase[ea >> 12] = b; memcpy(M + ea, b, 4096); } else if (ch == 'J') { job *j = J + nj++; j->k = r4(f); j->mod = r4(f); j->def = r4(f); for (int i = 0; i < 3; i++) j->a[i] = r4(f); } else { printf("bad capture\n"); return 3; } } fclose(f);
        if (mem) { char z[400]; snprintf(z, sizeof z, "%s", mem); for (char *q = z; q && *q; ) { char *nx = strchr(q, '+'); if (nx) *nx++ = 0; u32 at = strtoul(q, 0, 16); char *fn = strchr(q, ':') + 1; FILE *g = fopen(fn, "rb"); if (!g) { printf("no %s\n", fn); return 2; } u32 e = at + fread(M + at, 1, 1 << 20, g); fclose(g); for (u32 p = at >> 12; p <= (e - 1) >> 12; p++) { if (!known[p]) known[p] = 1; else free(kbase[p]); kbase[p] = malloc(4096); memcpy(kbase[p], M + (p << 12), 4096); } q = nx; } }
        for (int i = 0; i < nj; i++) { u32 a = J[i].def + 8; u32 x; memcpy(&x, M + a, 4); x = __builtin_bswap32(__builtin_bswap32(x) + 1); memcpy(M + a, &x, 4); }
        int next = 0, busy = 0; int st[16]; u64 sumc = 0, sumi = 0, wd = 0, wa = 0, ng = 0, np = 0, na = 0, nw = 0, mis = 0, tak = 0, bh = 0; double end = 0; double t0[16]; for (int i = 0; i < n; i++) st[i] = 0, t0[i] = startus * 3200 * i;
        for (;;) {
            for (int i = 0; i < n; i++) if (!st[i] && next < nj) { job *j = J + next++; spe *s = S + i; double base = t0[i];                                   /* a new job on this SPE */
                u8 *save = 0; int same = keep && cur[i] == (int)j->k; if (!same) { spe_reset(s); memcpy(s->LS + 0x4000, im[j->k], il[j->k]); cur[i] = j->k; }
                else { memset(s->R, 0, sizeof s->R); memset(s->rdy, 0, sizeof s->rdy); s->hvalid = 0; s->resv = 0; s->mfcfree = 0; s->cyc = s->ninst = s->lastcyc = s->waitdma = s->waitatom = s->nget = s->nput = s->natom = s->nwait = s->taken = s->missed = s->bhint = 0; s->att = 0; for (int z = 0; z < 128; z++) s->R[z].d[0] = 0x7f7f7f7f7f7f7f7full + z, s->R[z].d[1] = 0x7f7f7f7f00000000ull + z; }
                w32(s, 0x3f80 + 12, j->mod); w32(s, 0x3f80 + 28, j->def); w32(s, 0x3f80 + 36, 0x2552200); w32(s, 0x3f80 + 40, 0xe13740); w32(s, 0x3f80 + 44, 0xe137c0); for (int q = 0; q < 3; q++) w32(s, 0x3f80 + 48 + 4 * q, j->a[q]);
                for (int q = 0; q < 4; q++) s->R[1].w[q] = 0x3ffd0, s->R[3].w[q] = 0x3f80; s->R[1].w[2] = 0x3ffd0 - 0x30000; memset(s->R + 0, 0, 16); s->R[0].w[3] = 0x3fffc; s->pc = 0x4000; s->cyc = s->lastcyc = (u64)base; st[i] = 1; busy++; }
            if (!busy) break; int b = -1;
            if (mode) { u32 r; do { rnd = rnd * 1103515245 + 12345; r = (rnd >> 16) % n; } while (!st[r]); b = r; } else { for (int i = 0; i < n; i++) if (st[i] && (b < 0 || S[i].cyc < S[b].cyc)) b = i; }
            spe *s = S + b; int r = spe_run(s, 0x3fffc, 1, maxi); if (r < 0) { printf("SPE %d capture %d (%s): %s, last instruction %x, r0 %x r1 %x\n", b, cn, c, s->msg, s->lastpc, s->R[0].w[3], s->R[1].w[3]); if (path) { FILE *f = fopen(path, "wb"); fwrite(pathbuf, 2, pathn, f); fclose(f); } return 1; }
            if (r == 1) { st[b] = 0; busy--; double e = s->cyc; if (e > end) end = e; sumc += s->cyc - (u64)t0[b]; t0[b] = e + 3200 * 2; sumi += s->ninst; wd += s->waitdma; wa += s->waitatom; ng += s->nget; np += s->nput; na += s->natom; nw += s->nwait; mis += s->missed; tak += s->taken; bh += s->bhint; }
        }
        u32 clo = 0, chi = 0, crec = 0, cbytes = 0; u64 csum = 0;
        if (canon && known[0x38f7b]) {
            clo = __builtin_bswap32(*(u32 *)(kbase[0x38f7b] + 0x438)); chi = B32(0x38f7b438);
            for (u32 r = B32(0xe48ec4); r && crec < 5000; crec++) { u32 k = B32(r + 32), z = 64 + 48 * k; if (k > 64) { crec = 99999; break; } u64 g = 1469598103934665603ull;
                for (u32 q = 0; q < z; q += 4) { u32 v = B32(r + q); if (q >= 36 && q < 48) v -= r; if (q == 48) v = 0; g = (g ^ v) * 1099511628211ull; g ^= g >> 29; } csum += g * 0x9e3779b97f4a7c15ull ^ g >> 7; cbytes += z; r = B32(r + 48); } }
        u64 h = 1469598103934665603ull; long ch_ = 0; for (u32 p = 0; p < 1 << 20; p++) if (known[p]) for (int o = 0; o < 4096; o += 16) { u8 *x = M + ((u64)p << 12) + o; if (memcmp(x, kbase[p] + o, 16)) { ch_++; u32 a = (p << 12) + o; if (canon && (a >= clo && a < chi || a == 0xe48ec0)) continue; for (int q = 0; q < 16; q++) h = (h ^ x[q]) * 1099511628211ull; h = (h ^ a) * 1099511628211ull; if (of) { fwrite(&cn, 4, 1, of); fwrite(&a, 4, 1, of); fwrite(x, 16, 1, of); } } }
        total += end; if (!quiet) printf("%d %s: end %.1f us, SPE time %.1f us (transfers %.1f, atomics %.1f, hints %.1f), %llu instructions, CPI %.2f, missed %llu of %llu taken branches, %llu gets %llu puts %llu atomics %llu waits, %ld x 16 bytes changed, hash %016llx\n", cn, strrchr(c, '/') ? strrchr(c, '/') + 1 : c, end / 3200, sumc / 3200., wd / 3200., wa / 3200., bh / 3200., sumi, (double)(sumc - wd - wa) / sumi, mis, tak, ng, np, na, nw, ch_, h);
        else if (canon) printf("%016llx/%016llx/%u/%x-%x/%x %.1f %.1f %.1f\n", h, csum, crec, clo, chi, cbytes, end / 3200, sumc / 3200., (sumc - wd - wa) / 3200.); else printf("%016llx %.1f %.1f %.1f\n", h, end / 3200, sumc / 3200., (sumc - wd - wa) / 3200.);
    }
    if (!quiet) { printf("local store written:"); u32 a = 0, b; for (; a < 0x40000; a = b) { u8 k = 0; for (b = a; b < 0x40000 && (lsw[b >> 4] || (b + 0x200 < 0x40000 && ({ int z = 0; for (int q = 0; q < 0x20; q++) z |= lsw[(b >> 4) + q]; z; }))); b += 16) k |= lsw[b >> 4]; if (b > a) printf(" %x..%x(%d)", a, b, k); else b = a + 16; } printf("\n"); }
    if (prof) { FILE *f = fopen(prof, "w"); for (u32 i = 0; i < 0x10000; i++) if (HI[i]) fprintf(f, "%x %u %llu %u\n", 4 * i, HI[i], PR[i], TK[i]); fclose(f); } if (lg) fclose(lg); if (of) fclose(of); if (path) { FILE *f = fopen(path, "wb"); fwrite(pathbuf, 2, pathn, f); fclose(f); }
    if (unknown_) printf("%ld reads of unknown memory\n", unknown_);
    return 0;
}
