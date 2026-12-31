/* fpotest file.blob [out.blob] : shortens every program of the blob and compares it with the original by calculating both with random inputs.
   blob: u32 count, then per program u32 id, ct, nq, weight, words (big endian as in the memory of the chip) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "fpo.h"
#define SWP(x) ((x) >> 16 | (x) << 16)
static u32 be(u32 x) { return __builtin_bswap32(x); }
static u32 seed = 1; static u32 rnd(void) { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return seed; }
static float rf(void) { return (rnd() >> 8) / 16777216.f; }
static u16 f2h(float f) { u32 x; memcpy(&x, &f, 4); u32 s = x >> 16 & 0x8000, e = x >> 23 & 255, m = x & 0x7fffff; if (e == 255) return s | 0x7c00 | (m ? 1 : 0); int E = (int)e - 112; if (E >= 31) return s | 0x7bff; if (E <= 0) { if (E < -10) return s; m |= 0x800000; u32 sh = 14 - E, r = m >> sh; if (m >> (sh - 1) & 1) r++; return s | r; } u32 r = E << 10 | m >> 13; if (m & 0x1000) r++; return s | r; }
static float h2f(u16 h) { u32 s = (h & 0x8000u) << 16, e = h >> 10 & 31, m = h & 1023; float f; if (e == 31) { u32 x = s | 0x7f800000 | m << 13; memcpy(&f, &x, 4); return f; } if (!e) { f = m / 16777216.f; return s ? -f : f; } u32 x = s | (e + 112) << 23 | m << 13; memcpy(&f, &x, 4); return f; }
typedef struct { u16 r[64][8]; float cc[4]; int kill; } St;
static float rd(St *s, int h, int r, int c) { if (h) return h2f(s->r[r >> 1][(r & 1) * 4 + c]); u32 x = (u32)s->r[r][2 * c] << 16 | s->r[r][2 * c + 1]; float f; memcpy(&f, &x, 4); return f; }
static void wr(St *s, int h, int r, int c, float v) { if (h) { s->r[r >> 1][(r & 1) * 4 + c] = f2h(v); return; } u32 x; memcpy(&x, &v, 4); s->r[r][2 * c] = x >> 16; s->r[r][2 * c + 1] = x; }
static int cct(int cond, float v) { return (cond & 1 && v < 0) || (cond & 2 && v == 0) || (cond & 4 && v > 0); }
static int badop;
static void sim(const u32 *p, int nq, float in[16][4], St *s) {
    int o = 0; s->kill = 0;
    while (o < nq) {
        u32 w[4], c0[4]; float k[4] = { 0 }, a[3][4], r[4]; int i, c, cst = 0; static const u8 N[64] = { [1] = 1, [2] = 2, [3] = 2, [4] = 3, [5] = 2, [6] = 2, [8] = 2, [9] = 2, [10] = 2, [11] = 2, [12] = 2, [13] = 2, [14] = 2, [15] = 2, [16] = 1, [17] = 1, [21] = 1, [22] = 1, [23] = 1, [24] = 1, [26] = 1, [27] = 1, [28] = 1, [29] = 1, [34] = 1, [35] = 1, [47] = 2, [49] = 2, [56] = 2, [57] = 1, [58] = 2, [59] = 2 };
        for (i = 0; i < 4; i++) w[i] = SWP(p[4 * o + i]);
        o++;
        int op = w[0] >> 24 & 63, dst = w[0] >> 1 & 63, half = w[0] >> 7 & 1, cc = w[0] >> 8 & 1, mask = w[0] >> 9 & 15, prec = w[0] >> 22 & 3, nod = w[0] >> 30 & 1, sat = w[0] >> 31, cond = w[1] >> 18 & 7, sc = w[2] >> 28 & 7, n = N[op], at = w[0] >> 13 & 15;
        for (i = 0; i < n; i++) cst |= (w[1 + i] & 3) == 2;
        if (cst) { for (i = 0; i < 4; i++) { c0[i] = SWP(p[4 * o + i]); memcpy(&k[i], &c0[i], 4); } o++; }
        for (i = 0; i < n; i++) for (c = 0; c < 4; c++) { u32 v = w[1 + i]; int q = v >> (9 + 2 * c) & 3, t = v & 3; float x = t == 2 ? k[q] : t == 1 ? in[at][q] : rd(s, v >> 8 & 1, v >> 2 & 63, q); if (i ? v >> 18 & 1 : v >> 29 & 1) x = fabsf(x); if (v >> 17 & 1) x = -x; a[i][c] = x; }
        int go = 1;
#define E(x) for (c = 0; c < 4; c++) r[c] = (x)
        switch (op) {
        case NOP: case FENCT: case FENCB: go = 0; break;
        case MOV: E(a[0][c]); break; case MUL: E(a[0][c] * a[1][c]); break; case ADD: E(a[0][c] + a[1][c]); break; case MAD: E(a[0][c] * a[1][c] + a[2][c]); break;
        case DP2: { float t = a[0][0] * a[1][0] + a[0][1] * a[1][1]; E(t); break; } case DP3: { float t = a[0][0] * a[1][0] + a[0][1] * a[1][1] + a[0][2] * a[1][2]; E(t); break; } case DP4: { float t = a[0][0] * a[1][0] + a[0][1] * a[1][1] + a[0][2] * a[1][2] + a[0][3] * a[1][3]; E(t); break; }
        case MIN_: E(a[0][c] < a[1][c] ? a[0][c] : a[1][c]); break; case MAX_: E(a[0][c] > a[1][c] ? a[0][c] : a[1][c]); break;
        case SLT: E(a[0][c] < a[1][c]); break; case SGE: E(a[0][c] >= a[1][c]); break; case SLE: E(a[0][c] <= a[1][c]); break; case SGT: E(a[0][c] > a[1][c]); break; case SNE: E(a[0][c] != a[1][c]); break; case SEQ: E(a[0][c] == a[1][c]); break;
        case FRC: E(a[0][c] - floorf(a[0][c])); break; case FLR: E(floorf(a[0][c])); break;
        case DDX: case DDY: E(a[0][c] * (op == DDX ? .013f : -.017f)); break;
        case TEX: case TXP: case TXL: case TXB: { float x = a[0][0], y = a[0][1], z = a[0][2]; int u = w[0] >> 17 & 15; if (op == TXP) { float q = fabsf(a[0][3]) < 1e-6f ? 1e-6f : a[0][3]; x /= q; y /= q; z /= q; } if (n > 1) z += .1f * a[1][0]; E(.5f + .5f * sinf((1.3f + c * .37f) * x + (2.1f - c * .23f) * y + .31f * z + u * 1.7f + c)); break; }
        case RCP: E(1.f / (a[0][0] == 0 ? 1e-30f : a[0][0])); break; case RSQ: E(1.f / sqrtf(fabsf(a[0][0]) < 1e-30f ? 1e-30f : fabsf(a[0][0]))); break;
        case EX2: E(exp2f(a[0][0])); break; case LG2: E(log2f(fabsf(a[0][0]) < 1e-30f ? 1e-30f : fabsf(a[0][0]))); break; case COS: E(cosf(a[0][0])); break; case SIN: E(sinf(a[0][0])); break;
        case NRM: { float t = a[0][0] * a[0][0] + a[0][1] * a[0][1] + a[0][2] * a[0][2]; t = t < 1e-30f ? 0 : 1.f / sqrtf(t); E(a[0][c] * t); break; }
        case DIV: { float d = a[1][0] == 0 ? 1e-30f : a[1][0]; E(a[0][c] / d); break; } case DIVSQ: { float d = fabsf(a[1][0]) < 1e-30f ? 1e-30f : fabsf(a[1][0]); d = sqrtf(d); E(a[0][c] / d); break; }
        case KIL: { for (c = 0; c < 4; c++) if (cct(cond, s->cc[w[1] >> (21 + 2 * c) & 3])) s->kill = 1; go = 0; break; }
        default: badop++; go = 0; }
        if (go) { float oc[4]; memcpy(oc, s->cc, 16); static const float F[8] = { 1, 2, 4, 8, 1, .5f, .25f, .125f };
            for (c = 0; c < 4; c++) if (mask >> c & 1 && (cond == 7 || cct(cond, oc[w[1] >> (21 + 2 * c) & 3]))) { float v = r[c] * F[sc]; if (v != v) v = 0; if (v > 3e38f) v = 3e38f; if (v < -3e38f) v = -3e38f; if (prec == 1) v = h2f(f2h(v)); if (prec == 2) { v = v < -2 ? -2 : v > 2 ? 2 : v; v = floorf(v * 1024.f + .5f) / 1024.f; } if (sat) v = v < 0 ? 0 : v > 1 ? 1 : v; if (!nod) wr(s, half, dst, c, v); if (cc) s->cc[c] = v; } }
        if (w[0] & 1) break;
    }
}
static void fresh(St *s) { int i, j; for (i = 0; i < 64; i++) for (j = 0; j < 8; j++) s->r[i][j] = f2h(rf() * 4 - 2); for (i = 0; i < 4; i++) s->cc[i] = rf() - .5f; }
static int count(const u32 *p, int nq, int *tex, int *cst) { int o = 0, n = 0; *tex = *cst = 0; while (o < nq) { u32 d = SWP(p[4 * o]), a = SWP(p[4 * o + 1]), b = SWP(p[4 * o + 2]), c = SWP(p[4 * o + 3]); int op = d >> 24 & 63; static const u8 N[64] = { [1] = 1, [2] = 2, [3] = 2, [4] = 3, [5] = 2, [6] = 2, [8] = 2, [9] = 2, [10] = 2, [11] = 2, [12] = 2, [13] = 2, [14] = 2, [15] = 2, [16] = 1, [17] = 1, [21] = 1, [22] = 1, [23] = 1, [24] = 1, [26] = 1, [27] = 1, [28] = 1, [29] = 1, [34] = 1, [35] = 1, [47] = 2, [49] = 2, [56] = 2, [57] = 1, [58] = 2, [59] = 2 }; o++; if (N[op] && ((a & 3) == 2 || (N[op] > 1 && (b & 3) == 2) || (N[op] > 2 && (c & 3) == 2))) o++, ++*cst; if (op != 61 && op != 62 && op) n++; if (op == 23 || op == 24 || op == 47 || op == 49) ++*tex; if (d & 1) break; } return n; }
static int differs(const u32 *p, int np, const u32 *q, int nq, u32 ct, int tries) { int j, a, b; for (j = 0; j < tries; j++) { float in[16][4]; St s0, s1; static const float R[6] = { 1, 1, 2, 8, 300, .05f }; for (a = 0; a < 16; a++) { float r = R[rnd() % 6]; int sg = rnd() & 1; for (b = 0; b < 4; b++) in[a][b] = (sg ? rf() * 2 - 1 : rf()) * r; }
        fresh(&s0); s1 = s0; sim(p, np, in, &s0); sim(q, nq, in, &s1); if (s0.kill != s1.kill) return 1; if (s0.kill) continue; for (b = 0; b < 4; b++) { float x = rd(&s0, !(ct & 0x40), 0, b), y = rd(&s1, !(ct & 0x40), 0, b); if (fabsf(x - y) > .004f) return 1; } if (ct & 0xe && fabsf(rd(&s0, 0, 1, 2) - rd(&s1, 0, 1, 2)) > .004f) return 1; } return 0; }
static int left, found;
/* two files with the same programs (before and after): results with random inputs */
static int compare(const char *x, const char *y) {
    FILE *f = fopen(x, "rb"), *g = fopen(y, "rb"); u32 n, m, i, j, h[4], k[4]; static u32 p[8192], q[8192]; int bad = 0, same = 0; double A = 0, B = 0, W = 0, LA = 0, LB = 0; struct { double a, b, w; int n; float d; } S[64]; memset(S, 0, sizeof S);
    fread(&n, 4, 1, f); fread(&m, 4, 1, g); if (n != m) { printf("Zahl\n"); return 1; } n = be(n);
    for (i = 0; i < n; i++) { fread(h, 4, 4, f); fread(k, 4, 4, g); for (j = 0; j < 4; j++) h[j] = be(h[j]), k[j] = be(k[j]); if (h[0] != k[0]) { printf("Reihenfolge\n"); return 1; } fread(p, 16, h[2], f); fread(q, 16, k[2], g); for (j = 0; j < 4 * h[2]; j++) p[j] = be(p[j]); for (j = 0; j < 4 * k[2]; j++) q[j] = be(q[j]);
        int t0, t1, c0, c1, n0 = count(p, h[2], &t0, &c0), n1 = count(q, k[2], &t1, &c1), b, a, kd = 0, t; float worst = 0; badop = 0; int maxr = 0; { u32 o = 0; (void)maxr; while (o < k[2]) { u32 d = SWP(q[4 * o]); o++; if (d & 1) break; } }
        if (h[2] == k[2] && !memcmp(p, q, 16 * h[2])) same++;
        else for (t = 0; t < 300; t++) { float in[16][4]; St s0, s1; static const float R[6] = { 1, 1, 2, 8, 300, .05f }; for (a = 0; a < 16; a++) { float r = R[rnd() % 6]; int sg = rnd() & 1; for (b = 0; b < 4; b++) in[a][b] = (sg ? rf() * 2 - 1 : rf()) * r; }
            fresh(&s0); s1 = s0; sim(p, h[2], in, &s0); sim(q, k[2], in, &s1); if (s0.kill != s1.kill) kd++; if (s0.kill) continue;
            for (b = 0; b < 5; b++) { if (b == 4 && !(h[1] & 0xe)) continue; float x = b == 4 ? rd(&s0, 0, 1, 2) : rd(&s0, !(h[1] & 0x40), 0, b), y = b == 4 ? rd(&s1, 0, 1, 2) : rd(&s1, !(h[1] & 0x40), 0, b), d = fabsf(x - y) / (fabsf(x) > 1 ? fabsf(x) : 1); if (d > worst || d != d) worst = d != d ? 9 : d; } }
        if (worst > .02f || kd || badop) { bad++; printf("%3u %08x Befehle %3d -> %3d  Laenge %u -> %u  groesste Abweichung %.5f%s%s\n", i, h[0], n0, n1, h[2], k[2], worst, kd ? "  VERWERFEN anders" : "", badop ? "  Befehl fehlt" : ""); }
        A += (double)n0 * h[3]; B += (double)n1 * h[3]; W += h[3]; LA += (double)h[2] * h[3]; LB += (double)k[2] * h[3]; t = h[0] >> 24 & 63; S[t].a += n0; S[t].b += n1; S[t].n++; if (worst > S[t].d) S[t].d = worst; }
    for (i = 0; i < 64; i++) if (S[i].n) printf("  Schritt %2u: %3d Programme, Befehle %.1f -> %.1f, groesste Abweichung %.5f\n", i, S[i].n, S[i].a / S[i].n, S[i].b / S[i].n, S[i].d);
    printf("%u Programme, %d gleich geblieben, %d falsch; Befehle je Aufruf %.1f -> %.1f, Laenge %.1f -> %.1f\n", n, same, bad, A / W, B / W, LA / W, LB / W); return bad != 0; }
static void mutate(const u32 *q, int nq, u32 ct) { static u32 m[8192]; int o = 0; static const u8 one[64] = { [61] = 1, [62] = 1 }; int t, k; (void)t; (void)k; while (o < nq) { u32 d = SWP(q[4 * o]), a = SWP(q[4 * o + 1]), b = SWP(q[4 * o + 2]), c = SWP(q[4 * o + 3]); int op = d >> 24 & 63, cst = 0; if (op && !one[op]) { static const u8 N[64] = { [1] = 1, [2] = 2, [3] = 2, [4] = 3, [5] = 2, [6] = 2, [8] = 2, [9] = 2, [10] = 2, [11] = 2, [12] = 2, [13] = 2, [14] = 2, [15] = 2, [16] = 1, [17] = 1, [21] = 1, [22] = 1, [23] = 1, [24] = 1, [26] = 1, [27] = 1, [28] = 1, [29] = 1, [34] = 1, [35] = 1, [47] = 2, [49] = 2, [56] = 2, [57] = 1, [58] = 2, [59] = 2 }; cst = N[op] && ((a & 3) == 2 || (N[op] > 1 && (b & 3) == 2) || (N[op] > 2 && (c & 3) == 2));
            memcpy(m, q, 16 * nq); u32 dd = (d & ~(15u << 9)); m[4 * o] = SWP(dd); left++; found += differs(q, nq, m, nq, ct, 200); }
        o += 1 + cst; if (d & 1) break; } }
int main(int c, char **v) {
    if (c == 4 && !strcmp(v[1], "cmp")) return compare(v[2], v[3]);
    FILE *f = fopen(v[1], "rb"), *g = c > 2 ? fopen(v[2], "wb") : 0; u32 h[4], n, i, j; static u32 p[4096], q[8192]; double A = 0, B = 0, W = 0; int bad = 0, skip = 0, garbage = 0; int verb = c > 3;
    if (fread(&n, 4, 1, f) != 1) return 1; n = be(n); if (g) { u32 x = be(n); fwrite(&x, 4, 1, g); }
    for (i = 0; i < n; i++) {
        if (fread(h, 4, 4, f) != 4) break;
        for (j = 0; j < 4; j++) h[j] = be(h[j]);
        if (fread(p, 16, h[2], f) != h[2]) break;
        for (j = 0; j < 4 * h[2]; j++) p[j] = be(p[j]);
        extern void fpo_dirty(int); fpo_dirty(i & 1 ? 0xa5 : 0xff);
        int regs = 0, nq = fpo(p, h[2], h[1], q, 2048, &regs), t0, t1, c0, c1, n0 = count(p, h[2], &t0, &c0), n1; float worst = 0; int gb = 0, kd = 0;
        if (!nq) { skip++; memcpy(q, p, 16 * h[2]); nq = h[2]; regs = h[1] >> 24; n1 = n0; t1 = t0; c1 = c0; if (verb) printf("%3u %08x unveraendert %d\n", i, h[0], n0); }
        else { n1 = count(q, nq, &t1, &c1); badop = 0;
            for (j = 0; j < 400; j++) { float in[16][4]; int a, b; St s0, s1, s2; static const float R[6] = { 1, 1, 2, 8, 300, .05f }; for (a = 0; a < 16; a++) { float r = R[rnd() % 6]; int sg = rnd() & 1; for (b = 0; b < 4; b++) in[a][b] = (sg ? rf() * 2 - 1 : rf()) * r; }
                fresh(&s0); s1 = s0; fresh(&s2); sim(p, h[2], in, &s0); sim(p, h[2], in, &s2); sim(q, nq, in, &s1);
                if (s0.kill != s1.kill) kd++;
                if (s0.kill) continue;
                for (b = 0; b < 5; b++) { if (b == 4 && !(h[1] & 0xe)) continue; float x = b == 4 ? rd(&s0, 0, 1, 2) : rd(&s0, !(h[1] & 0x40), 0, b), y = b == 4 ? rd(&s1, 0, 1, 2) : rd(&s1, !(h[1] & 0x40), 0, b), z = b == 4 ? rd(&s2, 0, 1, 2) : rd(&s2, !(h[1] & 0x40), 0, b); if (x != z) { gb++; continue; } float d = fabsf(x - y) / (fabsf(x) > 1 ? fabsf(x) : 1); if (d > worst || d != d) worst = d != d ? 9 : d; } }
            if (gb) garbage++;
            if (getenv("MUT")) mutate(q, nq, h[1]);
            if (worst > .004f || kd || badop) { bad++; }
            if (verb || worst > .004f || kd || badop) printf("%3u %08x Befehle %3d -> %3d  Texturen %d -> %d  Konstanten %2d -> %2d  Laenge %3u -> %3d  Register %u -> %d  groesste Abweichung %.5f%s%s%s\n", i, h[0], n0, n1, t0, t1, c0, c1, h[2], nq, h[1] >> 24, regs, worst, kd ? "  VERWERFEN anders" : "", gb ? "  liest Zufall" : "", badop ? "  Befehl fehlt" : ""); }
        A += (double)n0 * h[3]; B += (double)n1 * h[3]; W += h[3];
        if (g) { u32 x[4] = { be(h[0]), be(regs << 24 | (h[1] & 0xffffff)), be(nq), be(h[3]) }; fwrite(x, 4, 4, g); for (j = 0; j < 4u * nq; j++) q[j] = be(q[j]); fwrite(q, 16, nq, g); }
    }
    if (left) printf("Empfindlichkeit: %d Befehle einzeln weggelassen, davon bemerkt %d\n", left, found);
    printf("%u Programme, %d unveraendert, %d mit Abweichung, %d lesen Zufall; Befehle je Aufruf %.1f -> %.1f\n", n, skip, bad, garbage, A / W, B / W); return bad != 0;
}
