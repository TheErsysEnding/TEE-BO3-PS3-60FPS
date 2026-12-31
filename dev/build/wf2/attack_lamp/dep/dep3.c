/* dep.c: which words of the main memory change the finished list of a lamp?  (checker attack_lamp)
 *   dep mem.bin view list out.txt
 * Runs the depth job of the game (r_draw_depth of version 19, translated to C) for one list on the memory of a snapshot, notes every word it loads, then changes one word after the other,
 * runs the job again and compares the commands the chip would get.  Output: address, old value, new value, kind of change (0 = the same commands, 1 = other commands, 2 = the job ends in another way). */
#include "spusim.h"
#include <stdlib.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <setjmp.h>
int run(u32 pc); Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, rdy[129], lastcyc; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
static u32 mfc[8]; static u8 *m1, *m3; static jmp_buf jb; u64 lim = ~0ull;
static u8 *jr; static u32 jlen; static u32 *rd; static int nrd, note; static u8 *seen1, *seen3;      /* loaded words */
static u8 *ea(u32 a) { if (a >= 0x10000 && a < 0x10000 + 51118080u) return m1 + a - 0x10000; if (a >= 0x30000000u && a < 0x30000000u + 166723584u) return m3 + a - 0x30000000u; longjmp(jb, 3); }
void look(void) { longjmp(jb, 5); }
static u32 m32(u32 a) { u32 v; memcpy(&v, ea(a), 4); return __builtin_bswap32(v); }
static void s32(u32 a, u32 v) { v = __builtin_bswap32(v); memcpy(ea(a), &v, 4); }
static void put(u32 e, u32 l, u32 n) { u8 *p = ea(e); if ((l & 0x3ffff) + n > 0x40000) longjmp(jb, 7); ea(e + n - 1); if (jlen > 7000000) longjmp(jb, 6); memcpy(jr + jlen, &e, 4); memcpy(jr + jlen + 4, p, n); jlen += 4 + n; memcpy(jr + jlen, &n, 4); jlen += 4; memcpy(p, LS + (l & 0x3ffff), n); }
static void undo(void) { while (jlen) { u32 n, e; memcpy(&n, jr + jlen - 4, 4); jlen -= n + 8; memcpy(&e, jr + jlen, 4); memcpy(ea(e), jr + jlen + 4, n); } }
static void get(u32 l, u32 e, u32 n) { u32 a; if (!n) return; if ((l & 0x3ffff) + n > 0x40000) longjmp(jb, 7); memcpy(LS + (l & 0x3ffff), ea(e), n); ea(e + n - 1); if (note) for (a = e & ~3; a < e + n; a += 4) { u8 *s = a < 0x30000000 ? seen1 + a / 4 : seen3 + (a - 0x30000000) / 4; if (!*s) { *s = 1; rd[nrd++] = a; } } }
void wrch(int c, Q v) {
    if (c >= 16 && c <= 23) mfc[c - 16] = v.w[0];
    if (c != 21) return;
    u32 l = mfc[0], e = mfc[2], n = mfc[3], k = v.w[0] & 0xff; if (n > 0x4000) longjmp(jb, 4);
    if (k == 0xd0) memcpy(LS + (l & 0x3ff80), ea(e & ~127), 128);
    else if (k == 0xb4 || k == 0xb0) put(e & ~127, l & 0x3ff80, 128);
    else if (k & 0x80) longjmp(jb, 4);
    else if (k & 4) { u32 i, la = e; for (i = 0; i < n; i += 8, la += 8) { if ((la & 0x3ffff) > 0x3fff8) longjmp(jb, 7); u32 s = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff))) & 0x7fff, x = __builtin_bswap32(*(u32 *)(LS + (la & 0x3ffff) + 4)); if (k & 0x40) get(l, x, s); else if (s) put(x, l, s); l += (s + 15) & ~15; } }
    else if (k & 0x40) get(l, e, n); else if (n) put(e, l, n); }
Q rdch(int c) { Q q = {{ 0 }}; if (c == 24 || c == 22) q.w[0] = mfc[6]; else if (c == 8) q.w[0] = ~0u; return q; }
Q rchcnt(int c) { Q q = {{ 1 }}; (void)c; return q; }
static void w32(u32 a, u32 v) { v = __builtin_bswap32(v); memcpy(LS + a, &v, 4); }
static u8 img[0x30000]; static int ilen; static u32 view, type, fbk, lst, head, pool; static u8 rnd0[0x40000]; static Q reg0[128];
static int job(void) { int i, r; memcpy(LS, rnd0, 0x40000); memcpy(LS + 0x4000, img, ilen); memset(LS + 0x4000 + ilen, 0, 0x3e000 - 0x4000 - ilen); memcpy(R, reg0, sizeof R);
    { u32 J = 0x3fd00; memset(LS + J, 0, 256); w32(J + 4, 0); w32(J + 28, 0xe0cdf0); w32(J + 36, 0x2552200); w32(J + 40, 0xe13740); w32(J + 44, 0xe137c0); w32(J + 48, fbk); w32(J + 52, fbk + 0xda2d0 + 1872 * m32(view + 388)); w32(J + 56, view); w32(J + 60, type << 24);
      memset(&R[1], 0, 16); R[1].w[0] = 0x3fc00; R[1].w[1] = 0x3fc00 - 0x28000; R[0].w[0] = 0x3fffc; for (i = 0; i < 4; i++) R[3].w[i] = J; w32(0x3e00, 0); }
    cyc = ninst = 0; stopat = 0; lastpipe = 1; lim = 30000000; if ((r = setjmp(jb))) return 100 + r; r = run(0x4000 + 0x12028); return r == 1 && stopat == 0x3fffc ? 0 : 1; }
/* the commands as the chip sees them: words behind each other without the jumps; hash and number */
struct sum { u64 h; u32 n, end; }; static u32 *dump; static int ndump, dumping;
static struct sum walk(void) { struct sum s = { 1, 0, 0 }; u32 a = lst, w, g = 60000, first = 1; int r; if ((r = setjmp(jb))) { s.end = 100 + r; return s; }
    while (g--) { if (a == lst && !first) { s.end = 2; return s; } first = 0; w = m32(a); if ((w & 0xe0000003) == 0x20000000) { u32 x = 0x30000000 + (w & 0x1ffffffc); if (x == a) { s.end = 3; return s; } if (x == head + 16) { s.end = 2; return s; } a = x; continue; }
        if (dumping && ndump < 1900000) dump[ndump++] = a, dump[ndump++] = w; s.h = (s.h ^ w) * 0x9e3779b97f4a7c15ull; s.h ^= s.h >> 29; s.n++; a += 4;
        if ((w & 3) == 2 || w == 0x20000) continue; { u32 n = w >> 18 & 0x7ff; while (n--) { w = m32(a); if (dumping) dump[ndump++] = a, dump[ndump++] = w; s.h = (s.h ^ w) * 0x9e3779b97f4a7c15ull; s.h ^= s.h >> 29; s.n++; a += 4; } } }
    s.end = 5; return s; }
#include "keep_host.c"
static u32 the(u64 *sig) { u32 k; if (setjmp(jb)) return 99; k = finished(head, fbk, pool, m32(head + 12), sig, 1); return k; }
static u64 sg0; static u32 k0_;
int main(int c, char **v) {
    int f = open(v[1], O_RDONLY), i, k; long pg = 4096; if (f < 0 || c < 5) return 1; view = strtoul(v[2], 0, 16); type = atoi(v[3]);
    { long o = 72, b = o / pg * pg; m1 = mmap(0, 51118080 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, f, b); m1 += o - b; o = 52232288; b = o / pg * pg; m3 = mmap(0, 166723584 + o - b, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, f, b); m3 += o - b; }
    jr = malloc(8000000); rd = malloc(4000000); seen1 = calloc(1, 0x3300000 / 4); seen3 = calloc(1, 0xa000000 / 4); dump = malloc(8000000);
    { FILE *g = fopen(IMG, "rb"); ilen = fread(img, 1, sizeof img, g); fclose(g); } srand(1); for (i = 0; i < 0x40000; i++) rnd0[i] = rand(); for (i = 0; i < 128; i++) for (k = 0; k < 4; k++) reg0[i].w[k] = rand();
    if (getenv("POKE")) { char *q = getenv("POKE"); while (*q) { u32 ad = strtoul(q, &q, 16), va; if (*q == 61) q++; va = strtoul(q, &q, 16); if (*q == 44) q++; printf("%x: %08x -> %08x\n", ad, m32(ad), va); s32(ad, va); } }
    fbk = m32(m32(view + 1908) + 4200); pool = m32(fbk + 0xca508); { u32 b = fbk + 0xda2d0 + 1872 * m32(view + 388) + 128 + 48 * type; lst = m32(b + 8); head = m32(b); }
    u32 used0 = m32(fbk + 0xda268); { u32 b = fbk + 0xda2d0 + 1872 * m32(view + 388) + 128 + 48 * type, x = head + 128; u64 q0 = 0; u32 k0 = the(&q0); printf("sum of the finished list in the snapshot: %u %016llx\n", k0, (unsigned long long)q0); s32(b + 8, x); s32(b + 4, head + 0x3ff0); lst = x; }
    note = 1; int r = job(); note = 0; struct sum s0 = walk(); u32 nn = nrd; printf("counter of the command memory before %x, after the job %x, limit %x, head word 0 %08x, record after the job +4 %08x +8 %08x +c %08x\n", used0, m32(fbk + 0xda268), m32(0x1b7e508), m32(head), m32(fbk + 0xda2d0 + 1872 * m32(view + 388) + 128 + 48 * type + 4), m32(fbk + 0xda2d0 + 1872 * m32(view + 388) + 128 + 48 * type + 8), m32(fbk + 0xda2d0 + 1872 * m32(view + 388) + 128 + 48 * type + 12)); undo(); printf("list %u: end %d, start %x head %x pool %x data %x, %u words, end of the walk %u, %d words loaded, instructions %llu\n", type, r, lst, head, pool, fbk, s0.n, s0.end, nn, (unsigned long long)ninst);
    r = job(); { struct sum s1 = walk(); k0_ = the(&sg0); undo(); printf("sum of the list made here: %u %016llx\n", k0_, (unsigned long long)sg0); if (r || s1.h != s0.h) { printf("NOT REPEATABLE\n"); return 2; } }
    if (getenv("WALK")) { job(); dumping = 1; ndump = 0; walk(); dumping = 0; undo(); FILE *q = fopen(getenv("WALK"), "w"); for (i = 0; i < ndump; i += 2) fprintf(q, "%08x %08x\n", dump[i], dump[i + 1]); fclose(q); }
    if (getenv("ONCE")) return 0;
    FILE *q = fopen(v[4], "w"); static const u32 op[] = { 1, 0x80000000, 0x00800000, 0x00010000, 0x00000100, 0xffffffff, 0x0100, 0x40, 0x80, 0x01000000 }; u32 hist[3] = { 0, 0, 0 };
    if (getenv("ONLY")) { char *e = getenv("ONLY"); nrd = 0; while (*e) { rd[nrd++] = strtoul(e, &e, 16); if (*e == ',') e++; } nn = nrd; }
    if (getenv("ONLYF")) { FILE *z = fopen(getenv("ONLYF"), "r"); u32 x; nrd = 0; while (fscanf(z, "%x", &x) == 1) rd[nrd++] = x; fclose(z); nn = nrd; printf("%u words out of a file\n", nn); }
    u32 cn[4] = { 0, 0, 0, 0 };
    for (i = 0; i < (int)nn; i++) { u32 a = rd[i], o = m32(a), diff = 0, seen = 0, silent = 0, sv = 0, other = 0; for (k = 0; k < 10; k++) { u32 x = k == 5 ? ~o : o ^ op[k]; if (x == o) continue; s32(a, x); r = job(); if (r) other |= 1 << k; else { struct sum t = walk(); if (t.end != s0.end) other |= 1 << k; else if (t.h != s0.h || t.n != s0.n) { u64 g = 0; u32 z = the(&g); diff |= 1 << k; if (z == 3 || (z != 99 && z != 1 && g != sg0)) seen |= 1 << k; else { silent |= 1 << k; sv = x; } } } undo(); s32(a, o); }
        cn[!diff ? 0 : !silent ? 1 : seen ? 2 : 3]++; fprintf(q, "%08x %08x %08x diff %x seen %x silent %x other %x\n", a, o, sv, diff, seen, silent, other); }
    fclose(q); printf("words: no other commands %u, every change of the commands also changes the sum %u, some changes not %u, none seen in the sum %u\n", cn[0], cn[1], cn[2], cn[3]); return 0; }
