/* simtest blob: runs the finished SPE code (stub + fpo.bin) over all programs of the blob, exactly as the game's job calls it, and compares with the PC version */
#include "spusim.h"
#include <stdlib.h>
int run(u32 pc); Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, rdy[129], lastcyc; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc; static u8 *mem; static u32 mfc[8]; static u32 ctr[4]; static int dmas;
static u32 be(u32 x) { return __builtin_bswap32(x); }
void wrch(int c, Q v) { if (c >= 16 && c <= 23) mfc[c - 16] = v.w[0]; if (c == 21) { u32 l = mfc[0] & 0x3ffff, ea = mfc[2], n = mfc[3], cmd = v.w[0]; dmas++; u8 *m = mem + (ea - 0x2c96400); if (ea < 0x2c96400 || ea >= 0x2ca6000) { printf("Adresse %x\n", ea); exit(1); } if (cmd == 0x40) memcpy(LS + l, m, n); else if (cmd == 0x20) memcpy(m, LS + l, n); else if (cmd == 0xd0) memcpy(LS + l, m, 128); else if (cmd == 0xb4) memcpy(m, LS + l, 128); else { printf("DMA %x?\n", cmd); exit(1); } } }
Q rdch(int c) { Q q = {{ 0 }}; if (c == 24) q.w[0] = mfc[6]; else if (c == 27) q.w[0] = 0; else if (c == 8) q.w[0] = ~(u32)(cyc / 40); return q; }
Q rchcnt(int c) { Q q = {{ 1 }}; (void)c; return q; }
static void w32(u32 a, u32 v) { v = be(v); memcpy(LS + a, &v, 4); }
static u32 r32(u32 a) { u32 v; memcpy(&v, LS + a, 4); return be(v); }
static void file(const char *n, u8 *d, int max, int *len) { FILE *f = fopen(n, "rb"); if (!f) { printf("%s fehlt\n", n); exit(1); } *len = fread(d, 1, max, f); fclose(f); }
static const char *path(const char *n) { static char b[200]; sprintf(b, "%s/%s", getenv("D") ? getenv("D") : "spe2", n); return b; }
int main(int c, char **v) {
    int l, i, j, bad = 0; trace = getenv("TRACE") ? atoi(getenv("TRACE")) : 0; u32 h[4], n; static u32 p[4096], q[8192]; FILE *f = fopen(v[1], "rb"); double cs = 0, cm = 0, cn = 0, ni = 0; int cnt = 0, skipped = 0, step36 = 0; double c36 = 0; FILE *g = c > 2 ? fopen(v[2], "wb") : 0; if (g) { u32 x; FILE *q = fopen(v[1], "rb"); fread(&x, 4, 1, q); fclose(q); fwrite(&x, 4, 1, g); }
    mem = calloc(1, 0x10000); srand(1); for (i = 0; i < 0x40000; i++) LS[i] = rand(); { static u8 img[0x8000]; file(path("r_shaderpatch.bin"), img, sizeof img, &l); memcpy(LS + 0x4000, img, l); } file(path("stub.bin"), LS + 0x9900, 128, &l); file(path("fpo.bin"), mem, 0x10000, &l); { u32 x = be(0x2c9ee00), y = be(3), z = be(0x2c9f000); memcpy(mem + 12, &x, 4); memcpy(mem + 4, &y, 4); memcpy(mem + 16, &z, 4); memset(mem + 0x8a00, 0, 0x1000); }
    memset(LS + 0x374f0, 0, 16); fread(&n, 4, 1, f); n = be(n);
    for (i = 0; i < (int)n; i++) { if (fread(h, 4, 4, f) != 4) break; for (j = 0; j < 4; j++) h[j] = be(h[j]); if (fread(p, 16, h[2], f) != h[2]) break;
        static u8 save[0x40000]; memcpy(LS + 0x1ed80, p, 16 * h[2]); w32(0xc730, 16 * h[2]); w32(0xc734, 0x11111111); LS[0xc771] = (h[1] & 0xc0) | (h[1] & 0xe ? 1 : 0); w32(0xc750, h[1] >> 24); w32(0xc718, getenv("KEY") ? 0xd000000 + (h[2] << 7) : 0xd000000 + (i << 7)); if (getenv("KEY") && i % 40 == 0) memset(LS + 0x374f0, 0, 16);
        for (j = 0; j < 128; j++) for (l = 0; l < 4; l++) R[j].w[l] = rand(); memset(&R[1], 0, 16); R[1].w[0] = 0x3e000; R[1].w[1] = 0x6000; R[0].w[0] = 0x3fffc; Q keep[128]; memcpy(keep, R, sizeof R); memcpy(save, LS, sizeof LS);
        u64 c0 = cyc, n0 = ninst; int r = run(0x9900); if (!(r == 1 && stopat == 0x3fffc) && r != 0) { printf("%d: Halt %d bei %#x (zuletzt %#x)\n", i, r, stopat, lastpc); return 1; }
        for (j = 80; j < 128; j++) if (memcmp(&keep[j], &R[j], 16)) { printf("%d: Register %d veraendert\n", i, j); bad++; } if (R[1].w[0] != 0x3e000) { printf("Stapel\n"); bad++; }
        for (j = 0; j < 0x40000; j++) if (LS[j] != save[j] && !(j >= 0x1ed80 && j < 0x2ed80) && !(j >= 0xc730 && j < 0xc734) && !(j >= 0xc750 && j < 0xc754) && !(j >= 0x374f0 && j < 0x37500) && !(j >= 0xc718 && j < 0xc71c) && !(j >= 0x3d000 && j < 0x3e020)) { printf("%d: Speicher %#x veraendert\n", i, j); bad++; break; }
        u32 sz = r32(0xc730) >> 4, nr = r32(0xc750); if (g) { u32 x[4] = { be(h[0]), be(nr << 24 | (h[1] & 0xffffff)), be(sz), be(h[3]) }; fwrite(x, 4, 4, g); fwrite(LS + 0x1ed80, 16, sz, g); }
        if (sz > h[2] || !sz) { printf("%d: Laenge %u, vorher %u\n", i, sz, h[2]); bad++; }
        if (sz == h[2] && !memcmp(LS + 0x1ed80, save + 0x1ed80, 16 * h[2])) { skipped++; if (h[2] >= 40 && !getenv("KEY")) printf("%d: %08x unveraendert, Laenge %u  (%x %x %x %x)\n", i, h[0], h[2], r32(0x2ed70), r32(0x2ed74), r32(0x2ed78), r32(0x2ed7c)); continue; }
        double k = cyc - c0; cs += k; cnt++; if (k > cm) cm = k; cn += h[2]; ni += ninst - n0; if (h[0] >> 24 == 36) step36++, c36 += k; }
    if (getenv("PROF")) { FILE *q = fopen(getenv("PROF"), "w"); for (i = 0; i < 0x10000; i++) if (hits[i]) fprintf(q, "%x %llu %llu\n", 4 * i, prof[i], hits[i]); fclose(q); }
    for (i = 0; i < 4; i++) { u32 x; memcpy(&x, mem + 0x8a00 + 4 * i, 4); ctr[i] = be(x); }
    printf("%u Programme, %d gekuerzt, %d uebersprungen, %d Fehler; Takte im Mittel %.0f = %.1f us, hoechstens %.0f; Schritt 36: %.0f; Befehle je Programm %.0f, DMA %d, Zaehler %u %u %u %u\n", n, cnt, skipped, bad, cs / cnt, cs / cnt / 3192, cm, step36 ? c36 / step36 : 0, ni / cnt, dmas, ctr[0], ctr[1], ctr[2], ctr[3]); return bad != 0; }
