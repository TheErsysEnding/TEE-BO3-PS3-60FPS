/* jobsim2 regions.txt script.bin out.bin : like order/sim/jobsim.c, but the script is read at once and 'F' n = the next n bytes run in a copy of this process (all changes of memory and registers are forgotten afterwards) */
#include "spusim.h"
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <fcntl.h>
#include <unistd.h>
#include <signal.h>
int run(u32 pc); Q R[128]; u8 LS[0x40000] __attribute__((aligned(16))); u64 cyc, ninst, taken, missed, rdy[129], lastcyc, hintt; u32 hintat, hintto; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
const u32 frest_t[32] = { 0x7FFBE0, 0x7F87A6, 0x70EF72, 0x708B40, 0x638B12, 0x633AEA, 0x5792C4, 0x574AA0, 0x4CCA7E, 0x4C9262, 0x430A44, 0x42D62A, 0x3A2E12, 0x39FDFA, 0x3215E4, 0x31F1D2, 0x2AA9BE, 0x2A85AC, 0x23D59A, 0x23BD8E, 0x1D8576, 0x1D8576, 0x17AD5A, 0x17AD5A, 0x124543, 0x124543, 0x0D392D, 0x0D392D, 0x08851A, 0x08851A, 0x041D07, 0x041D07 };
double tz_add(double a, double b) {      /* a + b rounded to zero (error free sum, then one step back when it was rounded away from zero) */
    double s = a + b, bb = s - a, e = (a - (s - bb)) + (b - bb); u64 u; if (e != 0 && ((e < 0) == (s > 0))) { memcpy(&u, &s, 8); u--; memcpy(&s, &u, 8); } return s; }
static struct { u32 a, n; u8 *p; } M[200]; static int nm, plog; static u32 mfc[8]; static u64 dn, db, climit = ~0ull;
static u32 be(u32 x) { return __builtin_bswap32(x); }
static u8 *mem(u32 ea, u32 n) { int i; for (i = 0; i < nm; i++) if (ea >= M[i].a && ea + n <= M[i].a + M[i].n) return M[i].p + (ea - M[i].a); printf("address %x + %x is not there (last instruction %x)\n", ea, n, lastpc); exit(1); }
static void one(u32 c, u32 l, u32 ea, u32 n) {
    if (n > 0x4000 || (n > 15 ? ((l | ea | n) & 15) : n && ((l ^ ea) & 15 || (n & (n - 1)) || (ea & (n - 1))))) { printf("bad transfer %x %x %x %x at %x\n", c, l, ea, n, lastpc); exit(1); }
    dn++; db += n; if (plog) printf("  dma %02x ls %05x ea %08x n %x  (%x)\n", c, l, ea, n, lastpc);
    if (n) { if (c & 0x40) memcpy(LS + l, mem(ea, n), n); else memcpy(mem(ea, n), LS + l, n); } }
static void toolong(int sig) { printf("more cycles than allowed, last instruction %x\n", lastpc); exit(1); }
void wrch(int c, Q v) {
    if (cyc > climit) toolong(0);
    if (c >= 16 && c <= 23) mfc[c - 16] = v.w[0];
    if (c == 21) { u32 l = mfc[0] & 0x3ffff, ea = mfc[2], n = mfc[3], cmd = v.w[0] & 0xff;
        if (cmd == 0xd0) memcpy(LS + (l & ~127), mem(ea & ~127, 128), 128); else if (cmd == 0xb4 || cmd == 0xb0 || cmd == 0xb8) memcpy(mem(ea & ~127, 128), LS + (l & ~127), 128);
        else if ((cmd & 0xf8) == 0x40 || (cmd & 0xf8) == 0x20) {
            if (cmd & 4) { u32 a = ea & 0x3ffff, e = a + n; u32 to = l; for (; a < e; a += 8) { u32 s, x; memcpy(&s, LS + a, 4); memcpy(&x, LS + a + 4, 4); s = be(s) & 0x7fff; x = be(x); to = (to & ~15u) | (x & 15); one(cmd & 0xf8, to, x, s); to = (to + s + 15) & ~15u; } }
            else one(cmd & 0xf8, l, ea, n); }
        else if (cmd == 0xcc || cmd == 0xc8 || cmd == 0xc0) ; else { printf("dma command %x at %x\n", cmd, lastpc); exit(1); } } }
Q rdch(int c) { Q q = {{ 0 }}; if (c == 24) q.w[0] = mfc[6]; else if (c == 27) q.w[0] = 0; else if (c == 8) q.w[0] = ~(u32)(cyc / 40); return q; }
Q rchcnt(int c) { Q q = {{ c != 29 }}; return q; }
static u8 *S; static u32 sp, sn; static u32 rw(void) { u32 x; if (sp + 4 > sn) return 0; memcpy(&x, S + sp, 4); sp += 4; return be(x); }
int main(int c, char **v) {
    char nn[300]; u32 a, n, o; FILE *f = fopen(v[1], "r"), *g; int i, j; struct stat sb; if (!f) return 2;
    while (fscanf(f, "%299s %x %x %x", nn, &a, &n, &o) == 4) { M[nm].a = a; M[nm].n = n; if (nn[0] == '-') M[nm].p = mmap(0, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); else { int h = open(nn, O_RDONLY); u8 *p = mmap(0, n + (o & 4095), PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, h, o & ~4095u); if (h < 0 || p == MAP_FAILED) { printf("%s?\n", nn); return 2; } close(h); M[nm].p = p + (o & 4095); } nm++; }
    fclose(f); i = open(v[2], O_RDONLY); if (i < 0 || fstat(i, &sb)) return 2; sn = sb.st_size; S = mmap(0, sn, PROT_READ, MAP_PRIVATE, i, 0); g = fopen(v[3], "wb"); if (!g) return 2; plog = getenv("LOG") ? 1 : 0; signal(SIGALRM, toolong); alarm(getenv("SECS") ? atoi(getenv("SECS")) : 60);
    srand(1); for (i = 0; i < 0x40000; i++) LS[i] = rand(); for (i = 0; i < 128; i++) for (j = 0; j < 4; j++) R[i].w[j] = rand();
    { u32 end = sn; int child = 0;
    for (;;) { int k; if (sp >= end) { if (child) { fflush(g); fflush(stdout); _exit(0); } break; } sp++; k = rw();
        if (k == 'F') { n = rw(); fflush(g); fflush(stdout); pid_t p = fork(); if (p < 0) { printf("fork\n"); return 1; } if (!p) { child = 1; end = sp + n; alarm(60); continue; } { int st; waitpid(p, &st, 0); if (st) { printf("part of the script failed: %x\n", st); fflush(g); return 1; } fseek(g, 0, SEEK_END); } sp += n; }
        else if (k == 'M') { a = rw(); n = rw(); memcpy(mem(a, n), S + sp, n); sp += n; }
        else if (k == 'L') { a = rw(); n = rw(); memcpy(LS + a, S + sp, n); sp += n; }
        else if (k == 'R') { a = rw(); for (j = 0; j < 4; j++) R[a].w[j] = rw(); }
        else if (k == 'X') { u32 pc = rw(); n = rw(); climit = n ? cyc + n * 1000000ull : ~0ull; u64 c0 = cyc, i0 = ninst, t0 = taken, m0 = missed, d0 = dn, b0 = db; int r = run(pc); u32 q[8] = { be(r), be(stopat), be((u32)(cyc - c0)), be((u32)(ninst - i0)), be((u32)(taken - t0)), be((u32)(missed - m0)), be((u32)(dn - d0)), be((u32)(db - b0)) }; fwrite(q, 4, 8, g); if (r != 1 || stopat != 0x3fffc) { printf("stopped: %d at %x, last %x\n", r, stopat, lastpc); fflush(g); fflush(stdout); if (child) _exit(1); return 1; } }
        else if (k == 'D') { a = rw(); n = rw(); fwrite(mem(a, n), 1, n, g); }
        else if (k == 'd') { a = rw(); n = rw(); fwrite(LS + a, 1, n, g); }
        else if (k == 'r') { a = rw(); u32 q[4]; for (j = 0; j < 4; j++) q[j] = be(R[a].w[j]); fwrite(q, 4, 4, g); }
        else { printf("script %x?\n", k); return 2; } } }
    fclose(g); return 0; }
