/* sim2.c: runs the job r_draw_depth (translated to C) several times in a row on the main memory of a snapshot, like picture after picture: sim2 mem.bin out lists rounds
 * lists = 23,24,...   Everything the job writes is put back after each run, except the work memory and the two parts of the command pools that belong to the part "cut".
 * environment: BLOB=file@address, OFF=1 (switch off), KEEP=rounds whose results are written to <out><list>_<round>.bin, FAIL=1 (atomic writes fail now and then), LATE=1 (transfers with the tag of cut.c happen only when they are waited for; 2: all transfers, also those of the game),
 * POISON=1 (registers that a function may change are filled with random numbers behind the added code), LSDUMP=file, LIM, PROF=file */
#include "spusim.h"
#include <stdlib.h>
#include <sys/mman.h>
#include <fcntl.h>
#include "cut.h"
int run(u32 pc); Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, rdy[129], lastcyc; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
static int s32_; static u32 mfc[8], atom, minsp = ~0u; static FILE *out; static int nwait, dmas, fail, late, poison_, npoi; static u64 bytes_put; static u8 *m1, *m3, *jr; static u32 jlen;
u64 lim = ~0ull;
static u32 seed = 1; static u32 rnd(void) { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return seed; }
static u8 *ea(u32 a) { if (a >= 0x10000 && a < 0x10000 + 51118080u) return m1 + a - 0x10000; if (a >= 0x30000000u && a < 0x30000000u + 166723584u) return m3 + a - 0x30000000u; printf("Adresse %x bei %#x, $0 %x, chain", a, lastpc, R[0].w[0]); { u32 s = R[1].w[0], i, v; for (i = 0; i < 6 && s > 0x38000 && s < 0x40000; i++) { memcpy(&v, LS + s, 4); s = __builtin_bswap32(v); if (s >= 0x40000) break; memcpy(&v, LS + s + 16, 4); printf(" %x", __builtin_bswap32(v)); } } printf("\n"); for (s32_ = 80; s32_ < 128; s32_++) printf("$%d %x %x %x %x%s", s32_, R[s32_].w[0], R[s32_].w[1], R[s32_].w[2], R[s32_].w[3], s32_ % 4 == 3 ? "\n" : "  "); { FILE *q = fopen("bad.ls", "wb"); fwrite(LS, 1, 0x40000, q); fclose(q); } exit(1); }
static u32 poolA, poolB; static int own(u32 e, u32 n) { return (e >= HEAD_EA && e + n <= HEAD_EA + 128) || (e >= poolA && e + n <= poolA + START) || (e >= poolB && e + n <= poolB + START); }
static u32 m32(u32 a);
#include "early.h"
static void put(u32 e, u32 l, u32 n) { early_put(e, n); u32 h[2] = { __builtin_bswap32(e), __builtin_bswap32(n) }; u8 *p = ea(e); if (!own(e, n)) { memcpy(jr + jlen, &e, 4); memcpy(jr + jlen + 4, &n, 4); memcpy(jr + jlen + 8, p, n); jlen += 8 + n; memcpy(jr + jlen, &n, 4); jlen += 4; if (jlen > 30000000) { printf("journal\n"); exit(1); } }
    memcpy(p, LS + (l & 0x3ffff), n); if (out) { fwrite(h, 4, 2, out); fwrite(LS + (l & 0x3ffff), 1, n, out); } bytes_put += n; }
static void undo(void) { while (jlen) { u32 n, e; memcpy(&n, jr + jlen - 4, 4); jlen -= n + 12; memcpy(&e, jr + jlen, 4); memcpy(ea(e), jr + jlen + 8, n); } }
void look(void) { printf("Grenze bei %#x, $0 %x $1 %x\n", lastpc - 0x4000, R[0].w[0] - 0x4000, R[1].w[0]); fflush(stdout); exit(2); }
struct op { u32 k, l, e, n, t; } wait_[4096]; static int nw;
static void doit(u32 k, u32 l, u32 e, u32 n) { if ((k & 0xf0) == 0x40) memcpy(LS + (l & 0x3ffff), ea(e), n); else put(e, l, n); }
/* list transfer in the late form: its elements wait one by one */
static void list(u32 k, u32 l, u32 e, u32 n) { u32 i, la = e, t = mfc[4] & 31; for (i = 0; i < n; i += 8, la += 8) { u32 s = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff))) & 0x7fff, x = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff) + 4)); if (nw >= 4096) { printf("too many waiting transfers\n"); exit(1); } wait_[nw++] = (struct op){ k & 0xf3, l, x, s, t }; l += (s + 15) & ~15; } }
void wrch(int c, Q v) {
    if (R[1].w[0] < minsp) minsp = R[1].w[0];
    if (c >= 16 && c <= 23) mfc[c - 16] = v.w[0];
    if (c != 21) return;
    u32 l = mfc[0], e = mfc[2], n = mfc[3], t = mfc[4], k = v.w[0] & 0xff, i; dmas++;
    if ((k & 0x90) == 0 && !(k & 4)) { if (n > 0x4000 || ((l ^ e) & 15) || (n >= 16 && ((l | n) & 15)) || (n < 16 && n != 1 && n != 2 && n != 4 && n != 8)) { printf("bad transfer ls %x ea %x n %x cmd %x at %#x\n", l, e, n, k, lastpc); exit(1); } }
    if (((t == 24 && late) || late == 2) && k < 0x60) { if (nw >= 4096) { printf("too many waiting transfers\n"); exit(1); } if (k & 4) { list(k, l, e, n); return; } if (k & 0x40) for (i = 0; i < n; i++) LS[(l + i) & 0x3ffff] = rnd(); wait_[nw++] = (struct op){ k, l, e, n, t & 31 }; return; }
    if (k == 0x40 || k == 0x41 || k == 0x42) memcpy(LS + (l & 0x3ffff), ea(e), n);
    else if (k == 0x20 || k == 0x21 || k == 0x22) put(e, l, n);
    else if (k == 0xd0) { memcpy(LS + (l & 0x3ff80), ea(e & ~127), 128); atom = 4; }
    else if (k == 0xb4) { if (fail && !(rnd() & 3)) atom = 1; else { put(e & ~127, l & 0x3ff80, 128); atom = 0; } }
    else if (k == 0xb0) put(e & ~127, l & 0x3ff80, 128);
    else if ((k & 0xf8) == 0x40 || (k & 0xf8) == 0x20) { u32 la = e; for (i = 0; i < n; i += 8, la += 8) { u32 s = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff))) & 0x7fff, x = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff) + 4)); if (k & 0x40) memcpy(LS + (l & 0x3ffff), ea(x), s); else put(x, l, s); l += (s + 15) & ~15; } }
    else { printf("MFC %x bei %#x\n", k, lastpc); exit(1); } }
Q rdch(int c) { Q q = {{ 0 }}; int i; if (c == 24) { q.w[0] = mfc[6]; { int o = 0; for (i = 0; i < nw; i++) if (mfc[6] >> wait_[i].t & 1) doit(wait_[i].k, wait_[i].l, wait_[i].e, wait_[i].n); else wait_[o++] = wait_[i]; nw = o; } } else if (c == 27) q.w[0] = atom; else if (c == 8) q.w[0] = ~(u32)(cyc / 40); else if (c == 22) q.w[0] = mfc[6]; return q; }
Q rchcnt(int c) { Q q = {{ 1 }}; (void)c; return q; }
/* POISON: when our code (from 27000 on) goes back into the game's code, everything a function may change gets random numbers; kept: the arguments where the game's function is called */
void poison(u32 from, u32 to) { int i, j, keep = to == 0x179f0 ? 4 : to == 0x8428 ? 10 : to == 0x7af8 || to == 0x13b98 ? 5 : 1; (void)from; if (!poison_) return; npoi++; for (i = 2; i < 80; i++) if (!(i >= 3 && i <= keep)) for (j = 0; j < 4; j++) R[i].w[j] = rnd(); }
void enter(u32 from, u32 to) { if (getenv("TRACE")) printf("enter %x from page entry %x, $0 %x $3 %x $4 %x $5 %x $74 %x $78 %x $90 %x sp %x\n", to, from, R[0].w[0], R[3].w[0], R[4].w[0], R[5].w[0], R[74].w[0], R[78].w[0], R[90].w[0], R[1].w[0]); }
static void w32(u32 a, u32 v) { v = __builtin_bswap32(v); memcpy(LS + a, &v, 4); }
static u32 m32(u32 a) { u32 v; memcpy(&v, ea(a), 4); return __builtin_bswap32(v); }
static void s32(u32 a, u32 v) { v = __builtin_bswap32(v); memcpy(ea(a), &v, 4); }
static u8 img[0x20000]; static int ilen; static u8 *LS0;
static int job(u32 type) {
    int i, j; static int ran; static u8 *old; if (!(ran && getenv("NOLOAD"))) { for (i = 0; i < 0x40000; i += 4) { u32 v = rnd(); memcpy(LS + i, &v, 4); }
    memcpy(LS + 0x4000, img, ilen); }
    else { if (!old) old = malloc(0x40000); if (getenv("NOTES")) { for (i = 0x4000; i < 0x4000 + ilen && i < 0x26800; i += 4) { u32 a, b; memcpy(&a, LS + i, 4); memcpy(&b, img + i - 0x4000, 4); if (a != b) printf("note %x: loaded %08x now %08x\n", i, __builtin_bswap32(b), __builtin_bswap32(a)); } } }
    ran = 1; memset(LS + 0x26800, 0, 0x500);
    for (j = 0; j < 128; j++) for (i = 0; i < 4; i++) R[j].w[i] = rnd();
    { u32 fb = m32(0xe0be58), view = 0x1b7e510, J = 0x3fd00; memset(LS + J, 0, 256); w32(J + 4, 0); w32(J + 28, 0xe0cdf0); w32(J + 36, 0x2552200); w32(J + 40, 0xe13740); w32(J + 44, 0xe137c0); w32(J + 48, fb); w32(J + 52, fb + 0xda2d0 + 1872 * m32(view + 388)); w32(J + 56, view); w32(J + 60, type << 24); w32(0x3fbc, type << 24);      /* the real place of the job's parameters is 3f80; other parts read the list number there */
      memset(&R[1], 0, 16); R[1].w[0] = 0x3fc00; R[1].w[1] = 0x3fc00 - 0x28000; R[0].w[0] = 0x3fffc; for (i = 0; i < 4; i++) R[3].w[i] = J; w32(0x3e00, 0); }
    if (getenv("FULL")) { u32 fb = m32(0xe0be58), e = m32(0x1b7e508); s32(fb + 0xda268, e - 0x4000 * atoi(getenv("FULL"))); }
    nw = 0; int r = run(0x4000 + 0x12028); if (nw) { nwait++; for (i = 0; i < nw; i++) doit(wait_[i].k, wait_[i].l, wait_[i].e, wait_[i].n); nw = 0; } return !(r == 1 && stopat == 0x3fffc); }
int main(int c, char **v) {
    int f = open(v[1], O_RDONLY), i, r, rounds = c > 4 ? atoi(v[4]) : 1; long pg = 4096; if (f < 0 || c < 4) return 1; setvbuf(stdout, 0, _IOLBF, 0);
    { long o = 72, b = o / pg * pg; m1 = mmap(0, 51118080 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE, f, b); if (m1 == MAP_FAILED) { perror("mmap"); return 1; } m1 += o - b; o = 52232288; b = o / pg * pg; m3 = mmap(0, 166723584 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE, f, b); if (m3 == MAP_FAILED) { perror("mmap"); return 1; } m3 += o - b; }
    jr = malloc(32000000); fail = getenv("FAIL") != 0; late = getenv("LATE") ? atoi(getenv("LATE")) : 0; poison_ = getenv("POISON") != 0; lim = getenv("LIM") ? strtoull(getenv("LIM"), 0, 0) : 60000000; if (getenv("SEED")) seed = atoi(getenv("SEED"));
    { FILE *g = fopen(IMG, "rb"); ilen = fread(img, 1, sizeof img, g); fclose(g); }
    poolA = m32(0x1997400 + 0xca508); poolB = m32(0x1a8ac80 + 0xca508); memset(ea(HEAD_EA), 0, 128); s32(HEAD_EA, getenv("OFF") ? 0 : 1); s32(HEAD_EA + 4, getenv("NOSTUB") ? 0 : START); s32(HEAD_EA + 28, 100000);
    if (getenv("BLOB")) { char b[300]; strcpy(b, getenv("BLOB")); char *a = strchr(b, '@'); *a = 0; FILE *g = fopen(b, "rb"); if (!g) { perror(b); return 1; } i = fread(ea(strtoul(a + 1, 0, 16)), 1, 0x8000, g); fclose(g); }
    /* in the snapshot the first pieces of the lists lie at the beginning of the pool (the game does not know our part there): move them 200000 up, as the changed start of the pool would do */
    { u32 b = m32(0xe0be58) + 0xda2d0 + 1872 * m32(0x1b7e510 + 388) + 128, t, k; for (t = 0; t < 32; t++) for (k = 0; k < 6; k++) { u32 x = m32(b + 48 * t + 4 * k); if ((x >= poolA && x < poolA + START) || (x >= poolB && x < poolB + START)) s32(b + 48 * t + 4 * k, x + 0x200000); } }
    float sft = getenv("SHIFT") ? atof(getenv("SHIFT")) : 0; int sf0 = getenv("SHIFT0") ? atoi(getenv("SHIFT0")) : 40;
    if (getenv("CHECK")) { chk = 1; whn = calloc(NB, 4); usd = calloc(NB, 4); }
    for (r = 0; r < rounds; r++) { char *q = v[3]; round_ = r; if (getenv("PROF0") && r == atoi(getenv("PROF0"))) { memset(prof, 0, sizeof prof); memset(hits, 0, sizeof hits); } s32(HEAD_EA + 100, r + 1); s32(HEAD_EA + 28, 100000 + 37 * r + (rnd() & 7));      /* number of the picture and time, as the main processor counts them */
        if (getenv("SWITCH")) { char *k = getenv("SWITCH"); int on = 1; while (*k) { if ((int)strtoul(k, &k, 10) <= r) on ^= 1; if (*k == ',') k++; } s32(HEAD_EA, on); }      /* SWITCH=rounds in which the switch changes (starts with on) */
        if (getenv("WIPE") && r == atoi(getenv("WIPE"))) memset(ea(poolB), 0x55, 64);      /* somebody else writes over the mark of the second pool */
        if (getenv("DRIFT") && r >= sf0) { static const u32 mt[4] = { 0x1a881e0, 0x1b7ba60, 0x1a883c0, 0x1b7bc40 }, ml[8] = { 0x1a885c0, 0x1b7be40, 0x1a88790, 0x1b7c010, 0x1a885c0 + 2 * 0x1d0, 0x1b7be40 + 2 * 0x1d0, 0x1a885c0 + 3 * 0x1d0, 0x1b7be40 + 3 * 0x1d0 }; for (i = 0; i < 4; i++) { float x; u32 a = m32(mt[i]); memcpy(&x, &a, 4); x *= 1.0001f; memcpy(&a, &x, 4); s32(mt[i], a); } for (i = 0; i < 8; i++) { float x; u32 a = m32(ml[i]); memcpy(&x, &a, 4); x *= 1.0001f; memcpy(&a, &x, 4); s32(ml[i], a); } }     /* DRIFT: the sun and all lamps turn a little in every picture */
        if (sft && r >= sf0) { static const u32 mt[4] = { 0x1a881e0, 0x1b7ba60, 0x1a883c0, 0x1b7bc40 }; for (i = 0; i < 4; i++) { float x, y; u32 a = m32(mt[i] + 48), b = m32(mt[i] + 52); memcpy(&x, &a, 4); memcpy(&y, &b, 4); float k = i < 2 ? 4 : 1; x += 3 * k * sft / 512; y -= 2 * k * sft / 512; memcpy(&a, &x, 4); memcpy(&b, &y, 4); s32(mt[i] + 48, a); s32(mt[i] + 52, b); } }     /* the window of the sun maps moves by whole texels (snapshot r20) */ s32(HEAD_EA + 28, m32(HEAD_EA + 28) + 20 + (r & 1)); if (getenv("PAUSE") && r == atoi(getenv("PAUSE"))) s32(HEAD_EA + 28, m32(HEAD_EA + 28) + 5000); while (*q) { u32 t = strtoul(q, &q, 10); if (*q == ',') q++;
        char nm[400]; int keep = r == rounds - 1; if (getenv("KEEP")) { char *k = getenv("KEEP"); keep = 0; while (*k) { if ((int)strtoul(k, &k, 10) == r) keep = 1; if (*k == ',') k++; } }
        if (keep) { sprintf(nm, "%s%u_%d.bin", v[2], t, r); out = fopen(nm, "wb"); if (!out) { perror(nm); return 1; } }
        u64 c0 = cyc, n0 = ninst; int d0 = dmas, e; ninst = 0; e = job(t);
        if (keep || e || getenv("ALL")) { u32 h = HEAD_EA; printf("round %d list %u: %s at %#x, %llu instructions, %.0f us, %d transfers | head: state %u jobs %u ring %x lists %u tri %u -> %u; far: jobs %u hits %u saved %u; near: jobs %u hits %u saved %u; lamps: jobs %u hits %u saved %u\n", r, t, e ? "WRONG END" : "end", stopat, ninst, (cyc - c0) / 3192., dmas - d0, m32(h + 8), m32(h + 12), m32(h + 16), m32(h + 32), m32(h + 36), m32(h + 40), m32(h + 48), m32(h + 52), m32(h + 56), m32(h + 64), m32(h + 68), m32(h + 72), m32(h + 80), m32(h + 84), m32(h + 88)); }
        if (out) { u32 p[2] = { poolA, poolB }; for (i = 0; i < 2; i++) { u32 hh[2] = { __builtin_bswap32(p[i]), __builtin_bswap32(START) }; fwrite(hh, 4, 2, out); fwrite(ea(p[i]), 1, START, out); } fclose(out); out = 0; }
        early_job(); undo(); if (e) return 1; (void)n0; } }
    if (getenv("LSDUMP")) { FILE *q = fopen(getenv("LSDUMP"), "wb"); fwrite(LS, 1, 0x40000, q); fclose(q); }
    printf("smallest stack pointer %x, jobs of the game with a transfer nobody waits for: %d\n", minsp, nwait); if (chk) printf("CHECK: %u common draws with %u corners; ", cworld, ccorn);
    if (chk) printf("CHECK: %u draws with a shortened list, commands before their list: %u, blocks written over in the same or the next picture: %u (allowed, used two pictures ago: %u), smallest distance list -> command: %u transfers\n", cdraw, cbad, cover, ctwo, clate);
    if (poison_) printf("%d ways back poisoned\n", npoi);
    if (getenv("PROF")) { FILE *q = fopen(getenv("PROF"), "w"); for (i = 0; i < 0x10000; i++) if (hits[i]) fprintf(q, "%x %llu %llu\n", 4 * i - 0x4000, prof[i], hits[i]); fclose(q); }
    return 0; }
