/* lsim.c: runs late.bin (own job program) in the interpreter of attack_models_b (sim/spu.h) on a recorded picture and writes the command memory afterwards
 * lsim frame.cmd out.bin pool(hex) used(hex) late.bin [name=value ..]: lat, bw (bytes per cycle * 10), alat; late = 1/2 transfers as late as allowed / at random moments; seed; fail = percent of atomic writes that fail;
 * jobs = how many jobs share the lists (one behind the other, with every second list); steal = percent: another program takes command memory at the same time; lim, mask, sw = words of the command; prof=1; times = run the program so often without loading it again */
#include "../../../attack_models_b/sim/spu.h"
#define SH 0x2000000
#define PC0 0x4000
static u8 *MEM; static u32 pool, used, fd, cntea; static u32 putb, getb, nput, nget; static u8 own[0x401]; static int badp; static u32 steal, stolen, skip, headn; static u32 heads[32]; static int kinds;
static int isfilt(u32 pc) { (void)pc; return 1; }
static u8 *mem(u32 ea, u32 n) { return ea >= 0x1000 && ea + n <= 0x40000000 ? MEM + ea : 0; }
static u32 u(u32 a) { return BE(*(u32 *)(MEM + a)); }
static void su(u32 a, u32 v) { *(u32 *)(MEM + a) = BE(v); }
static void oncall(u32 pc, u32 to) { (void)pc; (void)to; } static void ontrace(u32 pc) { (void)pc; }
static void onput(u32 ea, u32 n, u32 pc) {
    u32 i; putb += n; nput++; if (n == 4) { for (i = 0; i < kinds; i++) if (heads[i] == ea) { headn++; return; } }
    for (i = ea; i < ea + n; i += 16) if (ea < pool || ea + n > pool + 0x400000 || own[(i - pool) >> 14] != 1) { if (badp++ < 5) printf("  WRONG PLACE %x + %x written at %x\n", ea, n, pc); break; }
}
static void onget(u32 ea, u32 n, u32 pc, u32 tag) { (void)ea; (void)pc; (void)tag; getb += n; nget++; }
static int onatomic(int put, u32 ea, u32 pc) {
    u32 l = mfc[0] & 0x3ff80, o = cntea & 127; (void)pc;
    if (!put) { if (ea == (cntea & ~127u) && rnd() % 100 < steal) { su(cntea, u(cntea) + 0x4000); stolen++; } if (ea == SH && skip) su(SH, u(SH) + 1); return 0; }
    if (put == 1) { if (ea == (cntea & ~127u)) { u32 v = BE(*(u32 *)(LS + l + o)), old = u(cntea); for (; old < v; old += 0x4000) own[old >> 14] = 1; } else if (ea != SH) { badp++; printf("  WRONG atomic %x\n", ea); } memcpy(MEM + ea, LS + l, 128); } return 0;
}
static u32 opt(char **v, int c, const char *n, u32 def) { int i; size_t l = strlen(n); for (i = 0; i < c; i++) if (!strncmp(v[i], n, l) && v[i][l] == '=') return strtoul(v[i] + l + 1, 0, 0); return def; }
static FILE *F; static void readin(u32 a, u32 n) { u32 q[2]; long pos = 64; fseek(F, 64, SEEK_SET); while (fread(q, 4, 2, F) == 2) { u32 b = BE(q[0]), l = BE(q[1]); if (b <= a && a + n <= b + l) { fseek(F, pos + 8 + (a - b), SEEK_SET); if (fread(MEM + a, 1, n, F) != n) exit(2); return; } pos += 8 + (long)l; fseek(F, pos, SEEK_SET); } exit(3); }
static const u8 KIND[18] = { 23, 24, 25, 26, 27, 28, 30, 13, 29, 0, 1, 2, 7, 8, 9, 17, 14, 19 };             /* in the order in which the game makes them */
int main(int c, char **v) {
    u32 i, j, r, bl, num, seed, jobs, J, n, hit = 0, T, times; static u8 blob[0x10000]; FILE *g; static u64 P[0x10000]; if (opt(v, c, "prof", 0)) prof = (void *)P; init(); setvbuf(stdout, 0, _IOLBF, 0);
    pool = strtoul(v[3], 0, 16); used = strtoul(v[4], 0, 16); F = fopen(v[1], "rb"); g = fopen(v[5], "rb"); bl = fread(blob, 1, sizeof blob, g); fclose(g);
    MEM = mmap(0, 0x40000000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); 
    FILT = PC0; FEND = 0x3e000;
    seed = opt(v, c, "seed", 1); LAT = opt(v, c, "lat", 1200); BW = opt(v, c, "bw", 50) / 10.; atomlat = opt(v, c, "alat", 600); late = opt(v, c, "late", 0); failp = opt(v, c, "fail", 0); steal = opt(v, c, "steal", 0); jobs = opt(v, c, "jobs", 1); times = opt(v, c, "times", 1);
    { u32 q[2]; if (opt(v, c, "snap", 0)) { while (fread(q, 4, 2, F) == 2) if (fread(MEM + BE(q[0]), 1, BE(q[1]), F) != BE(q[1])) exit(2); fd = opt(v, c, "fd", 0); num = u(fd + 0xca60c); cntea = fd + 0xda268;
        for (i = 0; i < 18; i++) if (u(fd + 0xda2d0 + 4 * KIND[i]) == 1) heads[kinds++] = u(fd + 0xda2d0 + 0x94 + 0x30 * KIND[i]); goto ready; } }
    readin(0x30000000, 0x5000000); readin(pool, 0x410000); fd = u(pool + 8); num = u(pool + 12); cntea = fd + 0xda268;
    su(fd + 0xca508, pool); su(cntea, used); su(fd + 0xca60c, num);
    for (i = n = 0; i < used >> 14 && n < 18; i++) { u32 h = pool + 0x4000 * i; if (u(h + 8) != fd || u(h + 12) != num || (u(h + 16) & 3) != 2 || i > 40) continue; su(h, 0x20000000 | (h + 0x80 - 0x30000000)); su(h + 4, 0); su(fd + 0xda2d0 + 4 * KIND[n], 1); su(fd + 0xda2d0 + 0x94 + 0x30 * KIND[n], h); heads[n++] = h; } kinds = n;
ready:
    rs = seed * 2654435761u | 1; for (i = 0; i < 9; i++) rnd();
    for (J = 0; J < jobs; J++) for (T = 0; T < times; T++) {
        if (T) for (i = 0; i < kinds; i++) su(heads[i], 0x20000000 | (heads[i] + 0x80 - 0x30000000));
        su(SH, J); skip = jobs > 1; if (!T) { for (j = 0; j < 0x40000; j += 4) *(u32 *)(LS + j) = rnd(); memcpy(LS + PC0, blob, bl); }
        for (j = 0; j < 128; j++) { R[j].w[0] = rnd(); R[j].w[1] = rnd(); R[j].w[2] = rnd(); R[j].w[3] = rnd(); }
        memset(LS + 0x3f80, 0xee, 128); { u32 *q = (u32 *)(LS + 0x3fb0); q[0] = BE(fd); q[1] = BE(opt(v, c, "mask", ~0u)); q[2] = BE(opt(v, c, "lim", 0x35c000)); q[3] = BE(opt(v, c, "sw", 0)); q[4] = BE(SH); }
        for (j = 0; j < 4; j++) { R[1].w[j] = 0x3f000; R[0].w[j] = 0x3fffc; } *(u32 *)(LS + 0x3f000) = 0;
        memset(dec, 0, sizeof dec); memset(getn, 0, sizeof getn); memset(putn, 0, sizeof putn); memset(wep, 0, sizeof wep); np = no_ = 0; syncep = 1; cyc = ninst = lastcyc = hintt = busfree = dn = db = waitcyc = 0; memset(rdy, 0, sizeof rdy); hintat = ~0u; putb = getb = nput = nget = 0;
        r = run(PC0, 400000000ull); if (r) { printf("STOPPED at %x (%d)\n", stopat, r); return 1; } if (np || no_) { printf("transfers open\n"); hit++; }
        printf("job %d: %.3f ms (%.3f waiting), %llu instructions, read %d KB in %d, written %d KB in %d, command memory %x (others took %d), %d heads changed\n", J, cyc / 3.2e6, waitcyc / 3.2e6, (unsigned long long)ninst, getb >> 10, nget, putb >> 10, nput, u(cntea), stolen, headn);
    }
    printf("counters:"); for (i = 0; i < 32; i++) printf(" %x", u(SH + 4 * i)); printf("\n"); for (i = 0; i < kinds; i++) printf("%d:%s ", KIND[i], u(heads[i]) == (0x20000000 | (heads[i] + 0x80 - 0x30000000)) ? "old" : "new"); printf("\n");
    { int a, b; for (a = 0; a < NE; a++) for (b = 0; b < 3; b++) if (errs[a][b]) { printf("  %u x %s\n", errs[a][b], EN[a]); hit++; } }
    printf("%s, lowest stack %x\n", hit || badp ? "ERRORS" : "no errors", minsp);
    if (prof) { g = fopen("prof.txt", "w"); for (i = 0; i < 0x10000; i++) if (P[i]) fprintf(g, "%x %llu\n", i * 4, (unsigned long long)P[i]); fclose(g); }
    g = fopen(v[2], "wb"); fwrite(MEM + pool, 1, u(cntea) > 0x36c000 ? u(cntea) : 0x36c000, g); fclose(g); return hit || badp;
}
