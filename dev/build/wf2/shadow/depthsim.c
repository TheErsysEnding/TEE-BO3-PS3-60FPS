/* depthsim mem.bin out.bin type: runs the game's SPE job r_draw_depth (translated to C by src/spe/spusim.py) on the
   main memory of the snapshot r20, exactly as the game starts it, and writes every transfer to main memory into out.bin. Built by mkrun.py, which also makes versions with changed words */
#include "spusim.h"
#include <stdlib.h>
#include <sys/mman.h>
#include <fcntl.h>
int run(u32 pc); Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, rdy[129], lastcyc; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
static u32 mfc[8], tagst; static FILE *out; static int dmas; static u64 bytes_put; static u8 *m1, *m3;
static u8 *ea(u32 a) { if (a >= 0x10000 && a < 0x10000 + 51118080u) return m1 + a - 0x10000; if (a >= 0x30000000u && a < 0x30000000u + 166723584u) return m3 + a - 0x30000000u; printf("Adresse %x\n", a); exit(1); }
static void put(u32 e, u32 l, u32 n) { u32 h[2] = { __builtin_bswap32(e), __builtin_bswap32(n) }; memcpy(ea(e), LS + (l & 0x3ffff), n); fwrite(h, 4, 2, out); fwrite(LS + (l & 0x3ffff), 1, n, out); bytes_put += n; }
u64 lim = ~0ull, rlim = ~0ull; static u32 hookat; static FILE *hookf;
/* HOOK=image address of the instruction BEHIND the wanted place (no jump between): file HOOKOUT gets all registers and the structures of the static model loop 2e08: [$81] 64 bytes, its two pointers 128 bytes each, stack 336 bytes, state context 2560 bytes; 1316 words in all */
static void hookdump(void) { u32 s = R[81].w[0], b = ld(s + 48).w[1], a = ld(b + 48).w[0]; int i; for (i = 0; i < 512; i++) { u32 v = __builtin_bswap32(R[i >> 2].w[i & 3]); fwrite(&v, 4, 1, hookf); } fwrite(LS + (s & 0x3ffff), 1, 64, hookf); fwrite(LS + (a & 0x3ffff), 1, 128, hookf); fwrite(LS + (b & 0x3ffff), 1, 128, hookf); fwrite(LS + (R[1].w[0] & 0x3ffff), 1, 336, hookf); { u32 c = ld(R[1].w[0] + 304).w[3]; fwrite(LS + (c & 0x3ffff), 1, 2560, hookf); } }
void look(void) { if (hookat && lastpc == hookat) { static int n; if (n++ < 40000) hookdump(); } if (ninst > rlim) { int i; printf("Grenze: zuletzt %#x, $0 %x $1 %x, r80.. ", lastpc - 0x4000, R[0].w[0] - 0x4000, R[1].w[0]); for (i = 80; i < 92; i++) printf("%x ", R[i].w[0]); printf("\n"); for (i = 0; i < 0x10000; i++) if (hits[i] > rlim / 60) printf("%x:%llu ", 4 * i - 0x4000, hits[i]); printf("\n"); fflush(stdout); exit(2); } }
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
    out = fopen(v[2], "wb"); srand(1); for (i = 0; i < 0x40000; i++) LS[i] = getenv("ZERO") ? 0 : rand();
    { static u8 img[0x20000]; FILE *g = fopen(IMG, "rb"); i = fread(img, 1, sizeof img, g); fclose(g); memcpy(LS + 0x4000, img, i); memset(LS + 0x4000 + i, 0, 0x3e000 - 0x4000 - i); }
    for (j = 0; j < 128; j++) for (i = 0; i < 4; i++) R[j].w[i] = rand();
    { u32 fb = m32(0xe0be58), view = 0x1b7e510, J = 0x3fd00; memset(LS + J, 0, 256); w32(J + 4, 0); w32(J + 28, 0xe0cdf0); w32(J + 36, 0x2552200); w32(J + 40, 0xe13740); w32(J + 44, 0xe137c0); w32(J + 48, fb); w32(J + 52, fb + 0xda2d0 + 1872 * m32(view + 388)); w32(J + 56, view); w32(J + 60, type << 24);
      /* the job allocates its pieces of the command list from the pools of the game; the position in the view block starts at the first piece again */
      memset(&R[1], 0, 16); R[1].w[0] = 0x3fc00; R[1].w[1] = 0x3fc00 - 0x28000; R[0].w[0] = 0x3fffc; for (i = 0; i < 4; i++) R[3].w[i] = J; w32(0x3e00, 0); }
    if (getenv("TRACE")) trace = atoi(getenv("TRACE"));
    rlim = lim = getenv("LIM") ? strtoull(getenv("LIM"), 0, 0) : 20000000; if (getenv("HOOK")) { hookat = strtoul(getenv("HOOK"), 0, 16) + 0x4000 - 4; hookf = fopen(getenv("HOOKOUT"), "wb"); lim = 0; } int r = run(0x4000 + 0x12028); fclose(out);
    printf("Typ %u: Ende %d bei %#x (zuletzt %#x), Befehle %llu, Takte %llu = %.0f us, DMA %d, geschrieben %llu\n", type, r, stopat, lastpc, ninst, cyc, cyc / 3192., dmas, bytes_put);
    if (getenv("LSDUMP")) { FILE *q = fopen(getenv("LSDUMP"), "wb"); fwrite(LS, 1, 0x40000, q); fclose(q); }
    if (hookf) fclose(hookf);
    if (getenv("PROF")) { FILE *q = fopen(getenv("PROF"), "w"); for (i = 0; i < 0x10000; i++) if (hits[i]) fprintf(q, "%x %llu %llu\n", 4 * i - 0x4000, prof[i], hits[i]); fclose(q); }
    return !(r == 1 && stopat == 0x3fffc); }
