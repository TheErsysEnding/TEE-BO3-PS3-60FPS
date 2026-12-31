/* trimtest: runs the corner function of the job fx_draw_sprite_geo from 2ec8 (behind the half axes) to 3518 (before the registers are taken back), the old code and the new code, on made up sprites.
   Writes for every sprite: inputs, corners old, new without table, new with table -> trimtest.py compares */
#include "spusim.h"
#include <stdlib.h>
int run_old(u32), run_new(u32); Q R[128]; u8 LS[0x40000]; u64 cyc, ninst, taken, rdy[129], lastcyc; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
void wrch(int c, Q v) { (void)c; (void)v; printf("wrch?\n"); exit(1); } Q rdch(int c) { Q q = {{ 0 }}; (void)c; return q; } Q rchcnt(int c) { Q q = {{ 1 }}; (void)c; return q; }
static u32 be(u32 x) { return __builtin_bswap32(x); }
static u8 im0[0x9000], im1[0x9000], S0[0x40000]; static Q K0[128];
static void w32(u32 a, u32 v) { v = be(v); memcpy(S0 + a, &v, 4); }
static void wf(u32 a, float f) { u32 x; memcpy(&x, &f, 4); w32(a, x); }
static u32 fu(float f) { u32 x; memcpy(&x, &f, 4); return x; }
static float rf(void) { return rand() / (float)RAND_MAX; }
static float rs(void) { return 2 * rf() - 1; }
float est_e; float est(float x) { return x * (1 + est_e * rs()); }
static int one(int (*f)(u32), const u8 *im, int l, u8 *out, u64 *cy) {
    int i, r; memcpy(LS, S0, sizeof LS); memcpy(R, K0, sizeof R); memcpy(LS + 0x4000, im, l); memset(rdy, 0, sizeof rdy); u64 c = cyc; lastcyc = cyc; pcyc = cyc;
    r = f(0x4000 + 0x2ec8); if (r != -1 || (stopat != 0x4000 + 0x3518 && lastpc != 0x4000 + 0x3514)) { printf("ends %d at %x, last %x\n", r, stopat, lastpc); exit(1); }
    *cy += cyc - c; if (R[86].w[0] != 640) { printf("r86\n"); exit(1); }
    for (i = 101; i < 128; i++) if (memcmp(&R[i], &K0[i], 16)) { printf("register %d changed\n", i); exit(1); }
    if (R[1].w[0] != K0[1].w[0]) { printf("stack\n"); exit(1); } memcpy(out, LS, 0x40000); return 0; }
int main(int c, char **v) {
    int n = atoi(v[1]), i, j, l0, l1, diff = 0; srand(c > 2 ? atoi(v[2]) : 1); FILE *f = fopen("old.bin", "rb"); l0 = fread(im0, 1, sizeof im0, f); fclose(f); f = fopen("new.bin", "rb"); l1 = fread(im1, 1, sizeof im1, f); fclose(f); f = fopen("trimtest.out", "wb");
    static u8 A[0x40000], B[0x40000], C[0x40000]; u64 ca = 0, cb = 0, cc = 0; est_e = 1 / 4096.f;
    for (i = 0; i < n; i++) {
        for (j = 0; j < 0x40000; j++) S0[j] = rand() >> 7; for (j = 0; j < 128; j++) for (l0 = 0; l0 < 4; l0++) K0[j].w[l0] = (u32)rand() << 9 ^ rand(); l0 = l1;
        u32 fr = 0x3c000, ctx = 0x20000 + 4 * (rand() & 63), el = 0x22000 + 16 * (rand() & 63), def = 0x24000 + 4 * (rand() & 255), cam = 0x26000 + 16 * (rand() & 15), vtx = 0x28000 + 8 * (rand() & 63); int piv = i % 5 == 4;
        float P[3], C0[3], U[3], V[3], d = 5 + 800 * rf() * rf(), su = 0.5f + 60 * rf() * rf(), sv = i % 3 ? su : 0.5f + 60 * rf() * rf();
        for (j = 0; j < 3; j++) { C0[j] = 6000 * rs(); P[j] = C0[j] + d * rs(); }
        /* two half axes at right angles */
        float D[3], e[3] = { rs(), rs(), rs() }, t, G[3] = { rs(), rs(), rs() }; t = 1 / sqrtf(G[0] * G[0] + G[1] * G[1] + G[2] * G[2] + 1e-12f); for (j = 0; j < 3; j++) { G[j] *= t; D[j] = G[j]; }   /* G = direction of the camera */
        if (i % 4 == 1) for (j = 0; j < 3; j++) D[j] = rs(); else if (i % 4 == 3) { t = i & 4 ? 0.004f : 0.4f; for (j = 0; j < 3; j++) D[j] += t * rs(); }   /* 2 of 4 stand parallel to the picture, 1 nearly or a little turned, 1 anyhow */
        if (i % 4 & 1) for (j = 0; j < 3; j++) P[j] = C0[j] + G[j] * d + 0.4f * d * rs();   /* those in front of the camera */
        if (i % 50 == 7) su = 0; if (i % 50 == 9) sv = 0;
        U[0] = D[1] * e[2] - D[2] * e[1]; U[1] = D[2] * e[0] - D[0] * e[2]; U[2] = D[0] * e[1] - D[1] * e[0]; V[0] = D[1] * U[2] - D[2] * U[1]; V[1] = D[2] * U[0] - D[0] * U[2]; V[2] = D[0] * U[1] - D[1] * U[0];
        t = su / sqrtf(U[0] * U[0] + U[1] * U[1] + U[2] * U[2] + 1e-12f); for (j = 0; j < 3; j++) U[j] *= t; t = sv / sqrtf(V[0] * V[0] + V[1] * V[1] + V[2] * V[2] + 1e-12f); for (j = 0; j < 3; j++) V[j] *= t;
        int lc = rand() & 3, lr = rand() & 3, cells = 1 << lc + lr, a = rand() % cells, b = rand() & 1 ? a : (a + 1) % cells, sh = lc + lr > 3 ? lc + lr - 3 : 0; float w = 1.f / (1 << lc), h = 1.f / (1 << lr); if (i & 2) { w = nextafterf(w, 0); h = nextafterf(h, 0); }
        float u0 = (a & (1 << lc) - 1) * w, v0 = (a >> lc) * h, u2 = (b & (1 << lc) - 1) * w, v2 = (b >> lc) * h;
        w32(ctx + 48, def); w32(ctx + 56, cam); for (j = 0; j < 3; j++) wf(cam + 4 * j, C0[j]), wf(cam + 112 + 4 * j, G[j]); float tx = rand() & 1 ? 0.84905f : 0.05f + 1.8f * rf() * rf(), ty = i % 7 ? tx * 0.5625f * (rand() % 5 == 0 ? 2 : rand() % 5 == 0 ? 0.5f : 1) : rand() & 1 ? 0 : 1.5f * rf(); wf(cam + 352, tx); wf(cam + 356, ty); w32(def, piv ? 0x200000 : 0); wf(def + 484, 0.3f * rs()); wf(def + 488, 0.3f * rs());
        for (j = 0; j < 3; j++) { wf(el + 76 + 4 * j, P[j]); wf(fr + 288 + 4 * j, U[j]); wf(fr + 240 + 4 * j, V[j]); }
        w32(fr + 64, a << 24 | b << 16 | (rand() & 255) << 8 | lc << 4 | lr);
        float F = 3.f * (1 + (rand() & 3)) * 128 / (2 * 400.f); int lb = lc + lr < 3 && rand() & 1 ? 3 - lc - lr : 0; u32 head = (fu(F) & ~255u) | ((1 << lb) - 1) << 5 | (lb ? lb : -sh & 31); u8 tab[32]; for (j = 0; j < 32; j++) tab[j] = rand() % 3 ? rand() % 64 : 0;
        u32 col = (u32)rand() << 12 ^ rand(); if (rand() & 1) col = col & ~255u | (rand() & 255) >> (rand() & 7); w32(fr + 80, col);
        K0[1].w[0] = fr; K0[84].w[0] = ctx; K0[83].w[0] = el; K0[86].w[0] = vtx; K0[88].w[0] = el + 76; K0[90].w[0] = fr + 288; K0[98].w[0] = fr + 240; K0[99].w[0] = fr + 224; K0[96].w[0] = fr + 208; K0[80].w[0] = fr + 256; K0[81].w[0] = fr + 272;
        K0[85].w[0] = fu(w); K0[87].w[0] = fu(u0); K0[89].w[0] = fu(v0); K0[95].w[0] = fu(v0 + h); K0[91].w[0] = fu(u2); K0[93].w[0] = fu(v2); K0[97].w[0] = fu(v2 + h); K0[94].w[0] = rand() & 255; K0[92].w[0] = rand() & 255; K0[100].w[0] = rand() & 1 ? 0 : rand() & 255;
        for (j = 0; j < 36; j++) S0[def + 228 + j] = 0; one(run_old, im0, l1, A, &ca); one(run_new, im1, l1, B, &cb);
        for (j = 0; j < 0x40000; j++) if (A[j] != B[j] && !(j >= 0x4000 && j < 0x4000 + 0x8c00) && !(j >= (int)fr + 208 && j < (int)fr + 220 /* P + U: only used by the replaced code */)) { if (diff++ < 10) printf("sprite %d: %05x is %02x instead of %02x\n", i, j, B[j], A[j]); }
        w32(def + 228, head); for (j = 0; j < 32; j++) S0[def + 232 + j] = tab[j]; one(run_new, im1, l1, C, &cc);
        /* everything outside the four corners and the frame stays */
        for (j = 0; j < 0x40000; j++) if (C[j] != S0[j] && !(j >= 0x4000 && j < 0x4000 + 0x8c00) && !(j >= (int)vtx && j < (int)vtx + 160) && !(j >= (int)fr && j < (int)fr + 304)) { if (diff++ < 10) printf("sprite %d with table: %05x written\n", i, j); }
        u32 hdr[10] = { piv, a, b, lc, lr, head, col & 255, K0[100].w[0], fu(tx), fu(ty) }; fwrite(hdr, 4, 10, f); fwrite(C0, 4, 3, f); fwrite(G, 4, 3, f); fwrite(tab, 1, 32, f); fwrite(A + vtx, 1, 160, f); fwrite(C + vtx, 1, 160, f); }
    fclose(f); printf("%d sprites, %d bytes different between old code and new code without table; cycles per sprite in this part: old %.0f, new without table %.0f, with table %.0f\n", n, diff, (double)ca / n, (double)cb / n, (double)cc / n); return 0; }
