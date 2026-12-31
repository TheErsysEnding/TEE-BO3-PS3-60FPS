/* jobloop mem.bin out.bin list.bin: like jobsim.c, but many runs in one process: list = big endian words: 1 address length data... (put into the memory, stays), 2 + 8 words (a run with these inline parameters; what the job writes into the main memory is taken back afterwards).  Output: only writes into the chip memory; every run begins with ffffffff 0.
   fxjob mem.bin out.bin: runs the job fx_draw of the game (translated to C by sim/cond/spusim2.py) on the main memory of a snapshot with the parameters of its last start; copy of sim/cond/jobsim.c with another start block; the lists of the job fx_elemsetup are in the snapshot; built by mkfx.py */
#include "spusim.h"
#include <stdlib.h>
#include <sys/mman.h>
#include <fcntl.h>
int run(u32 pc); Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, rdy[129], lastcyc; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
static u32 mfc[8], tagst; static FILE *out; static int dmas; static u64 bytes_put; static u8 *m1, *m3;
static u8 *ea(u32 a) { if (a >= 0x10000 && a < 0x10000 + 51118080u) return m1 + a - 0x10000; if (a >= 0x30000000u && a < 0x30000000u + 166723584u) return m3 + a - 0x30000000u; if (a >= 0xc0000000u && a < 0xd0000000u) { static u8 *v; if (!v) v = mmap(0, 0x10010000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); return v + a - 0xc0000000u; } /* memory of the chip: empty */ { u32 p = R[1].w[0], k; printf("Adresse %x bei %#x, $0 %#x; Aufrufe:", a, lastpc - 0x4000, R[0].w[0] - 0x4000); for (k = 0; k < 12 && p && p < 0x40000; k++) { u32 q = __builtin_bswap32(*(u32 *)(LS + p)), r = q < 0x3fff0 ? __builtin_bswap32(*(u32 *)(LS + q + 16)) : 0; printf(" %#x", r - 0x4000); p = q; } printf("\n"); } exit(1); }
static struct { u32 e, n; u8 d[128]; } *UN; static int nun, mun;
static void put(u32 e, u32 l, u32 n) { u32 h[2] = { __builtin_bswap32(e), __builtin_bswap32(n) }, k; if (e < 0xc0000000u) for (k = 0; k < n; k += 128) { if (nun == mun) UN = realloc(UN, (mun = mun ? 2 * mun : 1024) * sizeof *UN); UN[nun].e = e + k; UN[nun].n = n - k < 128 ? n - k : 128; memcpy(UN[nun].d, ea(e + k), UN[nun].n); nun++; }
    memcpy(ea(e), LS + (l & 0x3ffff), n); if (e >= 0xc0000000u) { fwrite(h, 4, 2, out); fwrite(LS + (l & 0x3ffff), 1, n, out); } bytes_put += n; }
u64 lim = ~0ull, hard = ~0ull; static u32 sad[16]; static int sreg[16][12], sn; static u32 seen, minsp = 0x40000, minat;
/* SHOW=address:reg.reg.reg,address:... prints these registers every time the instruction there has been done (address inside the image) */
void look(void) { int i, k, j; for (i = 0; i < sn; i++) if (lastpc == sad[i] + 0x4000 && seen != (u32)ninst) { printf("@%x", sad[i]); for (k = 0; sreg[i][k] >= 0; k++) { printf(" $%d", sreg[i][k]); for (j = 0; j < 4; j++) printf("%c%x", j ? '.' : ' ', R[sreg[i][k]].w[j]); } printf("\n"); }
    if (getenv("PARM") && lastpc == strtoul(getenv("PARM"), 0, 16) + 0x4000 && seen != (u32)ninst) { u32 p = R[4].w[0]; printf("#call $3 %x $5 %x:", R[3].w[0], R[5].w[0]); for (k = 0; k < 24; k++) printf(" %x", __builtin_bswap32(*(u32 *)(LS + p + 4 * k))); printf("\n"); }
    seen = ninst; if (R[1].w[0] < minsp && R[1].w[0] > 0x10000) minsp = R[1].w[0], minat = lastpc - 0x4000;
    if (ninst > hard) { printf("Grenze: zuletzt %#x, $0 %x $1 %x, r80.. ", lastpc - 0x4000, R[0].w[0] - 0x4000, R[1].w[0]); for (i = 80; i < 92; i++) printf("%x ", R[i].w[0]); printf("\n"); for (i = 0; i < 0x10000; i++) if (hits[i] > hard / 60) printf("%x:%llu ", 4 * i - 0x4000, hits[i]); printf("\n"); fflush(stdout); exit(2); } }
void wrch(int c, Q v) { if (getenv("DMA") && c == 21) printf("%#x: MFC %x ls %x ea %x n %x\n", lastpc - 0x4000, v.w[0], mfc[0], mfc[2], mfc[3]);
    if (c >= 16 && c <= 23) mfc[c - 16] = v.w[0];
    if (c != 21) return;
    u32 l = mfc[0], e = mfc[2], n = mfc[3], k = v.w[0] & 0xff; dmas++;
    if (k == 0x40 || k == 0x41 || k == 0x42) { cyc += 0; memcpy(LS + (l & 0x3ffff), ea(e), n); }
    else if (k == 0x20 || k == 0x21 || k == 0x22) put(e, l, n);
    else if (k == 0xd0) memcpy(LS + (l & 0x3ff80), ea(e & ~127), 128);
    else if (k == 0xb4 || k == 0xb0) put(e & ~127, l & 0x3ff80, 128);
    else if ((k & 0xf8) == 0x40 || (k & 0xf8) == 0x20) { u32 i, la = e; for (i = 0; i < n; i += 8, la += 8) { u32 s = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff))) & 0x7fff, x = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff) + 4)); if (k & 0x40) memcpy(LS + (l & 0x3ffff), ea(x), s); else put(x, l, s); l += (s + 15) & ~15; } }
    else { printf("MFC %x bei %#x\n", k, lastpc); exit(1); } }
Q rdch(int c) { Q q = {{ 0 }}; if (c == 24) q.w[0] = mfc[6]; else if (c == 27) q.w[0] = 0; else if (c == 8) q.w[0] = ~(u32)(cyc / 40); else if (c == 22) q.w[0] = mfc[6]; return q; }
Q rchcnt(int c) { Q q = {{ 1 }}; (void)c; return q; }
static void w32(u32 a, u32 v) { v = __builtin_bswap32(v); memcpy(LS + a, &v, 4); }
static u32 m32(u32 a) { u32 v; memcpy(&v, ea(a), 4); return __builtin_bswap32(v); }
static u32 rd(FILE *g) { u32 x; if (fread(&x, 4, 1, g) != 1) return 0; return __builtin_bswap32(x); }
int main(int c, char **v) {
    int f = open(v[1], O_RDONLY), i, j, runs = 0; long pg = 4096; u32 t; u64 sum = 0; if (f < 0) return 1;
    { long o = 72, b = o / pg * pg; m1 = mmap(0, 51118080 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE, f, b); if (m1 == MAP_FAILED) { perror("mmap"); return 1; } m1 += o - b; o = 52232288; b = o / pg * pg; m3 = mmap(0, 166723584 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE, f, b); if (m3 == MAP_FAILED) { perror("mmap"); return 1; } m3 += o - b; }
    static u8 img[0x30000]; int il; { FILE *g = fopen(IMG, "rb"); il = fread(img, 1, sizeof img, g); fclose(g); } out = fopen(v[2], "wb"); FILE *g = fopen(v[3], "rb"); if (!g || !out) return 1;
    lim = hard = ~0ull;
    while ((t = rd(g))) {
        if (t == 1) { u32 a = rd(g), l = rd(g); if (fread(ea(a), 1, l, g) != l) return 1; continue; }
        if (t != 2) { printf("list?\n"); return 1; }
        { u32 h[2] = { ~0u, 0 }, J = 0x3fd00; fwrite(h, 4, 2, out); srand(1); for (i = 0; i < 0x40000; i++) LS[i] = rand(); memcpy(LS + 0x4000, img, il); memset(LS + 0x4000 + il, 0, 0x3e000 - 0x4000 - il); for (j = 0; j < 128; j++) for (i = 0; i < 4; i++) R[j].w[i] = rand();
          memset(LS + J, 0, 256); w32(J + 28, DESC); w32(J + 36, 0x2552200); w32(J + 40, 0xe13740); w32(J + 44, 0xe137c0); for (i = 0; i < 8; i++) w32(J + 48 + 4 * i, rd(g)); memset(&R[1], 0, 16); R[1].w[0] = 0x3fc00; R[1].w[1] = 0x3fc00 - 0x28000; R[0].w[0] = 0x3fffc; for (i = 0; i < 4; i++) R[3].w[i] = J; w32(0x3e00, 0);
          u64 c0 = cyc; memset(rdy, 0, sizeof rdy); lastcyc = cyc; pcyc = cyc; stopat = 0; int r = run(0x4000 + ENTRY); if (!(r == 1 && stopat == 0x3fffc)) { printf("run %d ends %d at %#x (last %#x)\n", runs, r, stopat, lastpc); return 1; } sum += cyc - c0; runs++;
          while (nun) { nun--; memcpy(ea(UN[nun].e), UN[nun].d, UN[nun].n); } } }
    fclose(out); printf("%d runs, %.1f us each\n", runs, sum / 3192. / (runs ? runs : 1)); return 0; }
