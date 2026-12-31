/* sim.c: runs flat.bin in the interpreter of attack_models_b (sim/spu.h) on the lists of a recorded picture, one after the other, like the jobs do at their end, and writes the command memory afterwards
 * sim frame.cmd out.bin pool(hex) used(hex) flat.bin [name=value ..]: lat, bw (bytes per cycle * 10), alat = times of the transfers; late = 1/2 transfers as late as allowed / random; seed; maxg, lim, mask = words of the header; fail = percent of atomic writes that fail */
#include "../../../attack_models_b/sim/spu.h"
static u8 *MEM; static u32 pool, used, fd, cntea, hd, flatend; static u32 putb, getb, nput, nget; static u8 *own; static int badp;
static int isfilt(u32 pc) { return pc >= FILT && pc < FEND; }
static u8 *mem(u32 ea, u32 n) { return ea >= 0x1000 && ea + n <= 0x40000000 ? MEM + ea : 0; }
static u32 u(u32 a) { return BE(*(u32 *)(MEM + a)); }
static void su(u32 a, u32 v) { *(u32 *)(MEM + a) = BE(v); }
static void oncall(u32 pc, u32 to) { (void)pc; (void)to; } static void ontrace(u32 pc) { (void)pc; }
/* own[k] = list whose piece this is (+1), 255 = a new one of this list */
static void onput(u32 ea, u32 n, u32 pc) { u32 i; putb += n; nput++; for (i = ea; i < ea + n; i += 16) if (ea < pool || ea + n > pool + 0x36c000 || own[(i - pool) >> 14] != own[0x400]) { if (badp++ < 5) printf("  WRONG PLACE %x + %x written at %x\n", ea, n, pc); break; } }
static void onget(u32 ea, u32 n, u32 pc, u32 tag) { (void)ea; (void)pc; (void)tag; getb += n; nget++; }
static int onatomic(int put, u32 ea, u32 pc) { (void)pc; if (put == 1) { u32 l = mfc[0] & 0x3ff80; if (ea == (cntea & ~127u)) { u32 v = BE(*(u32 *)(LS + l + (cntea & 127))), old = u(cntea); while (old < v) { own[old >> 14] = own[0x400]; old += 0x4000; } } memcpy(MEM + ea, LS + l, 128); } return 0; }
static u32 opt(char **v, int c, const char *n, u32 def) { int i; size_t l = strlen(n); for (i = 0; i < c; i++) if (!strncmp(v[i], n, l) && v[i][l] == '=') return strtoul(v[i] + l + 1, 0, 0); return def; }
static FILE *F; static void readin(u32 a, u32 n) { u32 q[2]; long pos = 64; fseek(F, 64, SEEK_SET); while (fread(q, 4, 2, F) == 2) { u32 b = BE(q[0]), l = BE(q[1]); if (b <= a && a + n <= b + l) { fseek(F, pos + 8 + (a - b), SEEK_SET); if (fread(MEM + a, 1, n, F) != n) exit(2); return; } pos += 8 + (long)l; fseek(F, pos, SEEK_SET); } exit(3); }
int main(int c, char **v) {
    u32 i, k, n, bl, seed, num, hit = 0; static u8 blob[0x8000]; FILE *g; static u64 P[0x10000]; if (opt(v, c, "prof", 0)) prof = (void *)P; u64 sumc = 0, sumw = 0, maxc = 0; init(); setvbuf(stdout, 0, _IOLBF, 0); pool = strtoul(v[3], 0, 16); used = strtoul(v[4], 0, 16); F = fopen(v[1], "rb"); g = fopen(v[5], "rb"); bl = fread(blob, 1, sizeof blob, g); fclose(g);
    MEM = mmap(0, 0x40000000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); readin(0x30000000, 0x5000000); readin(pool, 0x410000); own = calloc(1, 0x401); fd = u(pool + 8); num = u(pool + 12); cntea = fd + 0xda268; su(fd + 0xca508, pool); su(cntea, used);
    seed = opt(v, c, "seed", 1); LAT = opt(v, c, "lat", 1200); BW = opt(v, c, "bw", 50) / 10.; atomlat = opt(v, c, "alat", 600); late = opt(v, c, "late", 0); failp = opt(v, c, "fail", 0); poison = late != 0;
    if (opt(v, c, "maxg", ~0u) != ~0u) *(u32 *)(blob + 20) = BE(opt(v, c, "maxg", 0)); *(u32 *)(blob + 16) = BE(opt(v, c, "lim", 0x36c000)); *(u32 *)(blob + 8) = *(u32 *)(blob + 12) = BE(opt(v, c, "mask", ~0u));
    su(0x3000000 + 0, 0); if (opt(v, c, "count", 0)) { *(u32 *)(blob + 4) = BE(3); *(u32 *)(blob + 24) = BE(0x2000000); }
    /* whose piece is it: follow every list once */
    n = used >> 14; for (i = k = 0; i < n; i++) { u32 h = pool + 0x4000 * i, a, cnt_ = 0; if (u(h + 8) != fd || u(h + 12) != num || (u(h + 16) & 3) != 2) continue; k++; own[i] = k; a = h + 0x80; while (cnt_++ < 1000000) { u32 w = u(a); own[(a - pool) >> 14] = k; if ((w & 0xe0000003) == 0x20000000) { a = 0x30000000 + (w & 0x1ffffffc); if (a == h + 0x10) break; own[(a - pool) >> 14] = k; continue; } if ((w & 3) == 2) { a += 4; continue; } a += 4 + 4 * (w >> 18 & 0x7ff); } }
    for (i = k = 0; i < n; i++) {
        u32 h = pool + 0x4000 * i, j, r, c0; if (u(h + 8) != fd || u(h + 12) != num || (u(h + 16) & 3) != 2) continue; k++; hd = h; own[0x400] = k; if (opt(v, c, "only", 0) && opt(v, c, "only", 0) != k) continue; rs = seed * 2654435761u + k * 77 | 1; for (j = 0; j < 9; j++) rnd();
        su(h, 0x20000000 | (h - 0x30000000)); su(h + 4, 1); for (j = 0; j < 0x40000; j += 4) *(u32 *)(LS + j) = rnd(); for (j = 0; j < 128; j++) { R[j].w[0] = rnd(); R[j].w[1] = rnd(); R[j].w[2] = rnd(); R[j].w[3] = rnd(); }
        memcpy(LS + 0x27000, blob, bl); memset(LS + 0x3f80, 0, 128); *(u32 *)(LS + 0x3f80 + 48) = BE(fd); *(u32 *)(LS + 0x3f80 + 64) = BE(k - 1); for (j = 0; j < 4; j++) { R[1].w[j] = 0x3f000; R[0].w[j] = 0x3fffc; R[3].w[j] = h; R[4].w[j] = 1; }
        memset(dec, 0, sizeof dec); memset(getn, 0, sizeof getn); memset(putn, 0, sizeof putn); memset(wep, 0, sizeof wep); np = no_ = 0; syncep = 1; cyc = ninst = lastcyc = hintt = busfree = dn = db = waitcyc = 0; memset(rdy, 0, sizeof rdy); hintat = ~0u; putb = getb = nput = nget = 0; c0 = u(cntea);
        r = run(0x27020, 400000000ull); if (r) { printf("list %d STOPPED at %x (%d)\n", k - 1, stopat, r); return 1; } if (np || no_) { printf("list %d: transfers open\n", k - 1); hit++; }
        if (u(h) != (0x20000000 | (h + 0x80 - 0x30000000)) || u(h + 4)) { printf("list %d: head %x %x\n", k - 1, u(h), u(h + 4)); hit++; }
        for (j = 80; j < 128; j++) ; printf("list %2d head %x: %7.1f us (%5.1f waiting), %8llu instructions, read %4d KB in %4d, written %4d KB in %3d, new pieces %d\n", k - 1, h, cyc / 3200., waitcyc / 3200., (unsigned long long)ninst, getb >> 10, nget, putb >> 10, nput, (u(cntea) - c0) >> 14); { u32 q = opt(v, c, "S", 0); if (q) { u32 *z = (u32 *)(LS + q); printf("     blocks %d kept %x stop at %x grabs %d\n", BE(z[18]), BE(z[19]), BE(z[16]), BE(z[11])); } } sumc += cyc; sumw += waitcyc; if (cyc > maxc) maxc = cyc;
    }
    { int a, b; for (a = 0; a < NE; a++) for (b = 0; b < 3; b++) if (errs[a][b]) { printf("  %u x %s\n", errs[a][b], EN[a]); hit++; } }
    printf("sum %.3f ms (%.3f waiting), longest %.3f ms, command memory %x -> %x, %s\n", sumc / 3.2e6, sumw / 3.2e6, maxc / 3.2e6, used, u(cntea), hit || badp ? "ERRORS" : "no errors");
    if (prof) { g = fopen("prof.txt", "w"); for (i = 0; i < 0x10000; i++) if (P[i]) fprintf(g, "%x %llu\n", i * 4, (unsigned long long)P[i]); fclose(g); }
    g = fopen(v[2], "wb"); fwrite(MEM + pool, 1, u(cntea) > 0x36c000 ? u(cntea) : 0x36c000, g); fclose(g); return hit || badp;
}
