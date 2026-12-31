/* jobsim regions.txt script.bin out.bin : runs translated SPE code (skin.c / lit.c) on a recorded memory. Changes of the memory stay private.
 * regions.txt: lines "file start(hex) length(hex) offset(hex)" or "- start length 0" (empty memory)
 * script records (big endian words): 'M' ea n data | 'L' ls n data | 'R' reg w0 w1 w2 w3 | 'X' pc limit(million cycles) | 'D' ea n | 'd' ls n | 'r' reg | 'W' (forget the log) | 'P' print the log of transfers */
#include "spusim.h"
#include <stdlib.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <unistd.h>
#include <signal.h>
u8 tmap[0x4000]; static int late; static struct { u32 l, n, tag; u8 d[0x4000]; } LT[64]; static int nlt;
int run(u32 pc); Q R[128]; u8 LS[0x40000] __attribute__((aligned(16))); u64 cyc, ninst, taken, missed, rdy[129], lastcyc, hintt; u32 hintat, hintto; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
static struct { u32 a, n; u8 *p; } M[200]; static int nm, plog; static u32 mfc[8]; static u64 dn, db, climit = ~0ull;
static u32 be(u32 x) { return __builtin_bswap32(x); }
static u8 *mem(u32 ea, u32 n) { int i; for (i = 0; i < nm; i++) if (ea >= M[i].a && ea + n <= M[i].a + M[i].n) return M[i].p + (ea - M[i].a); printf("address %x + %x is not there (last instruction %x)\n", ea, n, lastpc); { FILE *q = fopen("fail.ls", "wb"); fwrite(LS, 1, 0x40000, q); fclose(q); } exit(1); }
static FILE *putf;                                               /* PUTS=file: every transfer to main memory: address, length, data (0, number of the run in front of every run) */
static void one(u32 c, u32 l, u32 ea, u32 n) {
    if (putf && !(c & 0x40) && n) { u32 h[2] = { be(ea), be(n) }; fwrite(h, 4, 2, putf); fwrite(LS + l, 1, n, putf); }
    if (n > 0x4000 || (n > 15 ? ((l | ea | n) & 15) : n && ((l ^ ea) & 15 || (n & (n - 1)) || (ea & (n - 1))))) { printf("bad transfer %x %x %x %x at %x\n", c, l, ea, n, lastpc); exit(1); }
    dn++; db += n; if (plog) printf("  dma %02x ls %05x ea %08x n %x  (%x)\n", c, l, ea, n, lastpc);
    if (n) { u32 q; for (q = l >> 4; q <= (l + n - 1) >> 4; q++) tmap[q] |= c & 0x40 ? 8 : 4;
        if (c & 0x40) { u8 *s = mem(ea, n); if (late && nlt < 64) { LT[nlt].l = l; LT[nlt].n = n; LT[nlt].tag = mfc[4]; memcpy(LT[nlt++].d, s, n); for (q = 0; q < n; q++) LS[l + q] = rand(); } else memcpy(LS + l, s, n); } else memcpy(mem(ea, n), LS + l, n); } }
static void arrive(u32 mask) { int i, j = 0; for (i = 0; i < nlt; i++) if (mask >> (LT[i].tag & 31) & 1) memcpy(LS + LT[i].l, LT[i].d, LT[i].n); else { if (i != j) LT[j] = LT[i]; j++; } nlt = j; }
static void toolong(int sig) { int i; printf("more cycles than allowed, last instruction %x\n", lastpc); for (i = 0; i < 128; i++) printf("r%d %08x %08x%s", i, R[i].w[0], R[i].w[1], i % 4 == 3 ? "\n" : "   "); { FILE *q = fopen("limit.txt", "w"); for (i = 0; i < 0x10000; i++) if (hits[i]) fprintf(q, "%x %llu\n", 4 * i, hits[i]); fclose(q); } exit(1); }
void wrch(int c, Q v) {
    if (cyc > climit) toolong(0);
    if (c >= 16 && c <= 23) mfc[c - 16] = v.w[0];
    if (c == 21) { u32 l = mfc[0] & 0x3ffff, ea = mfc[2], n = mfc[3], cmd = v.w[0] & 0xff;
        if (cmd == 0xd0) { if (plog) printf("  getllar %x\n", ea); memcpy(LS + (l & ~127), mem(ea & ~127, 128), 128); } else if (cmd == 0xb4 || cmd == 0xb0 || cmd == 0xb8) { if (plog) printf("  putllc %x\n", ea); memcpy(mem(ea & ~127, 128), LS + (l & ~127), 128); }
        else if ((cmd & 0xf8) == 0x40 || (cmd & 0xf8) == 0x20) {
            if (cmd & 4) { u32 a = ea & 0x3ffff, e = a + n; u32 to = l; for (; a < e; a += 8) { u32 s, x; memcpy(&s, LS + a, 4); memcpy(&x, LS + a + 4, 4); s = be(s) & 0x7fff; x = be(x); to = (to & ~15u) | (x & 15); one(cmd & 0xf8, to, x, s); to = (to + s + 15) & ~15u; } }
            else one(cmd & 0xf8, l, ea, n); }
        else if (cmd == 0xcc || cmd == 0xc8 || cmd == 0xc0) ; else { printf("dma command %x at %x\n", cmd, lastpc); exit(1); } }
    else if (c >= 28) printf("channel %d <- %x at %x\n", c, v.w[0], lastpc); }
Q rdch(int c) { Q q = {{ 0 }}; if (c == 24) { q.w[0] = mfc[6]; arrive(mfc[6]); } else if (c == 27) q.w[0] = 0; else if (c == 8) q.w[0] = ~(u32)(cyc / 40); return q; }
Q rchcnt(int c) { Q q = {{ c != 29 }}; return q; }             /* 29: the answer of the system is not there yet */
static u32 rw(FILE *f) { u32 x; if (fread(&x, 4, 1, f) != 1) return 0; return be(x); }
int main(int c, char **v) {
    char nn[300]; u32 a, n, o; FILE *f = fopen(v[1], "r"), *g; int i, j; if (!f) return 2;
    while (fscanf(f, "%299s %x %x %x", nn, &a, &n, &o) == 4) { M[nm].a = a; M[nm].n = n; if (nn[0] == '-') M[nm].p = mmap(0, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); else { int h = open(nn, O_RDONLY); u8 *p = mmap(0, n + (o & 4095), PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, h, o & ~4095u); if (h < 0 || p == MAP_FAILED) { printf("%s?\n", nn); return 2; } close(h); M[nm].p = p + (o & 4095); } nm++; }
    fclose(f); f = fopen(v[2], "rb"); g = fopen(v[3], "wb"); if (!f || !g) return 2; plog = getenv("LOG") ? 1 : 0; late = getenv("LATE") ? 1 : 0; signal(SIGALRM, toolong); alarm(getenv("SECS") ? atoi(getenv("SECS")) : 60); srand(1); for (i = 0; i < 0x40000; i++) LS[i] = rand(); for (i = 0; i < 128; i++) for (j = 0; j < 4; j++) R[i].w[j] = rand();
    for (;;) { int k = fgetc(f); if (k < 0) break; k = rw(f);                    /* one byte 0 then the letter as a word */
        if (k == 'M') { a = rw(f); n = rw(f); if (fread(mem(a, n), 1, n, f) != n) break; }
        else if (k == 'L') { a = rw(f); n = rw(f); if (fread(LS + a, 1, n, f) != n) break; }
        else if (k == 'R') { a = rw(f); for (j = 0; j < 4; j++) R[a].w[j] = rw(f); }
        else if (k == 'X') { static u32 nrun; if (getenv("PUTS") && !putf) putf = fopen(getenv("PUTS"), "wb"); if (putf) { u32 h[2] = { 0, be(nrun++) }; fwrite(h, 4, 2, putf); } u32 pc = rw(f); n = rw(f); climit = n ? cyc + n * 1000000ull : ~0ull; u64 c0 = cyc, i0 = ninst, t0 = taken, m0 = missed, d0 = dn, b0 = db; trace = getenv("TRACE") ? atoi(getenv("TRACE")) : 0; int r = run(pc); u32 q[8] = { be(r), be(stopat), be((u32)(cyc - c0)), be((u32)(ninst - i0)), be((u32)(taken - t0)), be((u32)(missed - m0)), be((u32)(dn - d0)), be((u32)(db - b0)) }; fwrite(q, 4, 8, g); if (r != 1 || stopat != 0x3fffc) { printf("stopped: %d at %x, last %x\n", r, stopat, lastpc); for (i = 0; i < 128; i++) printf("r%d %08x %08x %08x %08x%s", i, R[i].w[0], R[i].w[1], R[i].w[2], R[i].w[3], i & 1 ? "\n" : "   "); fflush(g); return 1; } }
        else if (k == 'Z') { for (i = 0; i < nm; i++) { size_t p = (size_t)M[i].p & ~4095ul; madvise((void *)p, M[i].n + ((size_t)M[i].p - p), MADV_DONTNEED); } }     /* all memory as in the snapshot again */
        else if (k == 'D') { a = rw(f); n = rw(f); fwrite(mem(a, n), 1, n, g); }
        else if (k == 'd') { a = rw(f); n = rw(f); fwrite(LS + a, 1, n, g); }
        else if (k == 'r') { a = rw(f); u32 q[4]; for (j = 0; j < 4; j++) q[j] = be(R[a].w[j]); fwrite(q, 4, 4, g); }
        else { printf("script %x?\n", k); return 2; } }
    fclose(g); if (nlt) printf("%d transfers never waited for\n", nlt); if (getenv("TOUCH")) { FILE *q = fopen(getenv("TOUCH"), "wb"); fwrite(tmap, 1, sizeof tmap, q); fclose(q); } if (getenv("PROF")) { FILE *q = fopen(getenv("PROF"), "w"); for (i = 0; i < 0x10000; i++) if (hits[i]) fprintf(q, "%x %llu %llu\n", 4 * i, prof[i], hits[i]); fclose(q); }
    return 0; }
