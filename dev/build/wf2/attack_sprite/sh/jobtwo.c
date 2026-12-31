/* fxjob mem.bin out.bin: runs the job fx_draw of the game (translated to C by sim/cond/spusim2.py) on the main memory of a snapshot with the parameters of its last start; copy of sim/cond/jobsim.c with another start block; the lists of the job fx_elemsetup are in the snapshot; built by mkfx.py */
#include "spusim.h"
#include <stdlib.h>
#include <sys/mman.h>
#include <fcntl.h>
int run(u32 pc); Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, rdy[129], lastcyc; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
static u32 mfc[8], tagst; static FILE *out; static int dmas; static u64 bytes_put; static u8 *m1, *m3;
static u8 *ea(u32 a) { if (a >= 0x10000 && a < 0x10000 + 51118080u) return m1 + a - 0x10000; if (a >= 0x30000000u && a < 0x30000000u + 166723584u) return m3 + a - 0x30000000u; if (a >= 0xc0000000u && a < 0xd0000000u) { static u8 *v; if (!v) v = mmap(0, 0x10010000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); return v + a - 0xc0000000u; } /* memory of the chip: empty */ { u32 p = R[1].w[0], k; printf("Adresse %x bei %#x, $0 %#x; Aufrufe:", a, lastpc - 0x4000, R[0].w[0] - 0x4000); for (k = 0; k < 12 && p && p < 0x40000; k++) { u32 q = __builtin_bswap32(*(u32 *)(LS + p)), r = q < 0x3fff0 ? __builtin_bswap32(*(u32 *)(LS + q + 16)) : 0; printf(" %#x", r - 0x4000); p = q; } printf("\n"); } exit(1); }
static void put(u32 e, u32 l, u32 n) { u32 h[2] = { __builtin_bswap32(e), __builtin_bswap32(n) }; memcpy(ea(e), LS + (l & 0x3ffff), n); fwrite(h, 4, 2, out); fwrite(LS + (l & 0x3ffff), 1, n, out); bytes_put += n; }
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
int main(int c, char **v) {
    int f = open(v[1], O_RDONLY), i, j; long pg = 4096; if (f < 0) return 1; u32 type = strtoul(v[3], 0, 0);
    { long o = 72, b = o / pg * pg; m1 = mmap(0, 51118080 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE, f, b); if (m1 == MAP_FAILED) { perror("mmap"); return 1; } m1 += o - b; o = 52232288; b = o / pg * pg; m3 = mmap(0, 166723584 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE, f, b); if (m3 == MAP_FAILED) { perror("mmap"); return 1; } m3 += o - b; }
    if (getenv("POKE")) { char *q = getenv("POKE"); while (*q) { u32 ad = strtoul(q, &q, 16), va; if (*q == '=') q++; va = strtoul(q, &q, 16); if (*q == ',') q++; printf("%x: %08x -> %08x\n", ad, m32(ad), va); va = __builtin_bswap32(va); memcpy(ea(ad), &va, 4); } }
    if (getenv("MEMF")) { FILE *g = fopen(getenv("MEMF"), "rb"); u32 h[2], n = 0; if (!g) { perror("MEMF"); return 1; } while (fread(h, 4, 2, g) == 2) { u32 a = __builtin_bswap32(h[0]), l = __builtin_bswap32(h[1]); if (fread(ea(a), 1, l, g) != l) return 1; n += l; } fclose(g); printf("%u bytes put into the memory\n", n); }
    out = fopen(v[2], "wb"); srand(1); for (i = 0; i < 0x40000; i++) LS[i] = getenv("ZERO") ? 0 : rand();
    { static u8 img[0x30000]; FILE *g = fopen(IMG, "rb"); i = fread(img, 1, sizeof img, g); fclose(g); memcpy(LS + 0x4000, img, i); memset(LS + 0x4000 + i, 0, 0x3e000 - 0x4000 - i); }
    for (j = 0; j < 128; j++) for (i = 0; i < 4; i++) R[j].w[i] = rand();
    { u32 J = 0x3fd00, PAR = getenv("PAR") ? strtoul(getenv("PAR"), 0, 16) : 0x38f39280; memset(LS + J, 0, 256); w32(J + 4, PAR); w32(J + 28, DESC); w32(J + 36, 0x2552200); w32(J + 40, 0xe13740); w32(J + 44, 0xe137c0); if (getenv("INL")) { char *q = getenv("INL"); int o = 48; while (*q) { w32(J + o, strtoul(q, &q, 16)); o += 4; if (*q == '.') q++; } } 
      /* the job allocates its pieces of the command list from the pools of the game; the position in the view block starts at the first piece again */
      memset(&R[1], 0, 16); R[1].w[0] = 0x3fc00; R[1].w[1] = 0x3fc00 - 0x28000; R[0].w[0] = 0x3fffc; for (i = 0; i < 4; i++) R[3].w[i] = J; w32(0x3e00, 0); }
    if (getenv("TRACE")) trace = atoi(getenv("TRACE"));
    lim = hard = getenv("LIM") ? strtoull(getenv("LIM"), 0, 0) : 20000000;
    if (getenv("INL2")) { int r0 = run(0x4000 + ENTRY); if (!(r0 == 1 && stopat == 0x3fffc)) { printf("first job: end %d at %#x\n", r0, stopat); return 1; } fclose(out); out = fopen(v[2], "wb"); int keep = atoi(getenv("KEEP")); static u8 im2[0x30000]; FILE *g = fopen(IMG, "rb"); int n = fread(im2, 1, sizeof im2, g), ch = 0; fclose(g);
      for (i = 0; i < n; i++) ch += LS[0x4000 + i] != im2[i]; printf("bytes of the program changed by the first job: %d", ch); if (ch) for (i = j = 0; i < n && j < 12; i += 4) if (memcmp(LS + 0x4000 + i, im2 + i, 4)) printf(" %x", i), j++; printf("\n"); if (!keep) memcpy(LS + 0x4000, im2, n); if (atoi(getenv("BSS"))) memset(LS + 0x4000 + n, 0, 0x3e000 - 0x4000 - n); else if (getenv("POISON")) for (i = 0x4000 + n; i < 0x3e000; i++) LS[i] = rand();
      setenv("INL", getenv("INL2"), 1); memset(rdy, 0, sizeof rdy); stopat = 0; dmas = 0; bytes_put = 0;
    for (j = 0; j < 128; j++) for (i = 0; i < 4; i++) R[j].w[i] = rand();
      { u32 J = 0x3fd00, PAR = getenv("PAR") ? strtoul(getenv("PAR"), 0, 16) : 0x38f39280; memset(LS + J, 0, 256); w32(J + 4, PAR); w32(J + 28, DESC); w32(J + 36, 0x2552200); w32(J + 40, 0xe13740); w32(J + 44, 0xe137c0); if (getenv("INL")) { char *q = getenv("INL"); int o = 48; while (*q) { w32(J + o, strtoul(q, &q, 16)); o += 4; if (*q == '.') q++; } } 
        /* the job allocates its pieces of the command list from the pools of the game; the position in the view block starts at the first piece again */
        memset(&R[1], 0, 16); R[1].w[0] = 0x3fc00; R[1].w[1] = 0x3fc00 - 0x28000; R[0].w[0] = 0x3fffc; for (i = 0; i < 4; i++) R[3].w[i] = J; w32(0x3e00, 0); }
      }
    if (getenv("SHOW")) { char *q = getenv("SHOW"); lim = 0; while (*q && sn < 16) { int k = 0; sad[sn] = strtoul(q, &q, 16); while (*q == ':' || *q == '.') sreg[sn][k++] = strtoul(q + 1, &q, 10); sreg[sn++][k] = -1; if (*q == ',') q++; } } int r = run(0x4000 + ENTRY); fclose(out);
    printf("Typ %u: Ende %d bei %#x (zuletzt %#x), Befehle %llu, Takte %llu = %.0f us, DMA %d, geschrieben %llu\n", type, r, stopat, lastpc, ninst, cyc, cyc / 3192., dmas, bytes_put);
    if (sn) printf("deepest stack pointer %#x at %#x (start 0x3fc00)\n", minsp, minat);
    if (getenv("LSDUMP")) { FILE *q = fopen(getenv("LSDUMP"), "wb"); fwrite(LS, 1, 0x40000, q); fclose(q); }
    if (getenv("PROF")) { FILE *q = fopen(getenv("PROF"), "w"); for (i = 0; i < 0x10000; i++) if (hits[i]) fprintf(q, "%x %llu %llu\n", 4 * i - 0x4000, prof[i], hits[i]); fclose(q); }
    return !(r == 1 && stopat == 0x3fffc); }
