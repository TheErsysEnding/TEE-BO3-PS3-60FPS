/* model.c: cycles by the rules known so far: passes are filled greedily in program order by units; register reads run ahead in a queue.  Result * 8.
   Only a guide for the search (it is wrong by 1 to 3 cycles per 30 instructions); the chip decides. */
#include "cl.h"
#include <stdio.h>
#include <stdlib.h>
int M_coname = 0, M_num = 0, M_bank = 0, M_lead = 2, M_ports = 2;
typedef struct { int nu[2], lane[2][2], num[2]; int tn, stage, att, calc, flush, nops; u8 w0[24], w1[24], rd[24]; int nr, nw; u8 wr[24]; } ps;
static inline int split(int a, int b) { return (!(a & ~7) && b == 8) || (!(b & ~7) && a == 8) || (!(a & ~3) && !(b & ~12)) || (!(b & ~3) && !(a & ~12)); }
static inline int lane(int o, int m) { return o == DP3 ? 7 : o == DP4 ? 15 : o == DP2 ? 3 : m; }
static int model1(const tmpl *t, const prog *p)
{
    ps s; int i, k, j, E = 0, F = 0, ex = 0; memset(&s, 0, sizeof s); s.att = -1;
#define ENDPASS() do { if (s.nops) { int cnt = 0, b[3] = { 0, 0, 0 }, m_ = 0; for (k = 0; k < 24; k++) if (s.rd[k]) { cnt++; b[k % 3]++; } \
        m_ = 8 * cnt / M_ports; if (M_bank) for (k = 0; k < 3; k++) if (8 * b[k] > m_) m_ = 8 * b[k]; { int st = E + ex - 8 * M_lead; if (st > F && cnt) F = st; F += m_; } E = E + ex > F ? E + ex : F; ex = s.nw <= 2 ? 8 : 16; } memset(&s, 0, sizeof s); s.att = -1; } while (0)
    for (i = 0; i < p->n; i++) {
        const ins *x = &p->i[i]; int o = OP(x), at = -1, first, sec, tries, u, ln, ca; u8 rr[4], rc[4]; int nr = 0, wc = 0, wr = -1;
        if (o == FENCT) { ENDPASS(); continue; } if (ISF(o)) continue;
        for (k = 0; k < nsrc(o); k++) {
            u32 v = x->w[1 + k];
            if (TY(v) == 1 && ATT(x) != 14) at = ATT(x);
            if (TY(v) == 0) { int nd = need(t, x, k), c = 0, r = SH(v) ? RG(v) >> 1 : RG(v), e; for (j = 0; j < 4; j++) if (nd >> j & 1) c |= SH(v) ? 1 << ((RG(v) & 1) * 4 + SW(v, j)) : 3 << 2 * SW(v, j); for (e = 0; e < nr && rr[e] != r; e++) ; if (e == nr) { rr[nr] = (u8)r; rc[nr++] = (u8)c; } else rc[e] |= (u8)c; }
        }
        if (o != KIL && !NOD(x)) { wr = HF(x) ? DR(x) >> 1 : DR(x); for (j = 0; j < 4; j++) if (MK(x) >> j & 1) wc |= HF(x) ? 1 << ((DR(x) & 1) * 4 + j) : 3 << 2 * j; }
        ln = lane(o, MK(x)); if (o == KIL) ln = 0; ca = at >= 0 && !ISTEX(o) && o != MOV && o != NRM;
        first = ISTEX(o) || o == NRM || o == RCP || o == RSQ || o == DIV || o == DSQ || at >= 0; sec = o == EX2 || o == LG2 || o == SIN || o == COS || o == FRC || o == FLR;
        for (tries = 0; tries < 2; tries++) {
            int lo = s.stage, hi = 1, names = 0, e, bad = 0; u8 left[4];
            for (e = 0; e < nr; e++) { int c = rc[e]; left[e] = 0; if (s.w1[rr[e]] & c) bad = 1; if (s.w0[rr[e]] & c) { lo = 1; c &= ~s.w0[rr[e]]; } left[e] = (u8)c; if (c && !s.rd[rr[e]]) names++; }
            if (!bad) {
                if (first) hi = 0; else if (sec) lo = 1;
                for (u = lo; u <= hi; u++) {
                    if (u && s.calc && ln != 8) continue;
                    if (!u) {
                        if (s.tn) continue;
                        if (at >= 0 && s.att >= 0 && (at != s.att || s.calc || ca)) continue;
                        if (ISTEX(o) && s.nu[0] && !(s.nu[0] == 1 && !(s.lane[0][0] & 3) && s.att < 0 && !s.flush)) continue;
                        if (o == NRM && s.nu[0]) continue;
                    }
                    if (s.nu[u] && !ISTEX(o) && o != NRM) {
                        if (s.nu[u] > 1 || (M_num && s.num[u] && x->num > -2)) continue;
                        if (M_coname && s.nr + names > 2) continue;
                        if (!split(s.lane[u][0], ln)) continue;
                    }
                    break;
                }
                if (u <= hi) {
                    for (e = 0; e < nr; e++) if (left[e]) { int c = left[e]; if (!s.rd[rr[e]]) s.nr++; s.rd[rr[e]] |= (u8)c; }
                    s.nops++; s.stage = u > s.stage ? u : s.stage; if (at >= 0) s.att = at;
                    if (ISTEX(o) || o == NRM) s.tn++; else { if (s.nu[u] < 2) s.lane[u][s.nu[u]] = ln; s.nu[u]++; s.num[u] |= x->num > -2; }
                    if (ca) s.calc = 1; if (o == NRM || o == RCP || o == RSQ || o == DIV || o == DSQ) s.flush = 1;
                    if (wr >= 0 && wr < 24) { if (u) s.w1[wr] |= (u8)wc; else s.w0[wr] |= (u8)wc; if (!s.wr[wr]) { s.wr[wr] = 1; s.nw++; } }
                    break;
                }
            }
            ENDPASS();
        }
    }
    ENDPASS(); return E + ex;
}

/* second model (bank4.py): an instruction with three different registers stands alone in its pass; every source place keeps its last register; two reads per cycle, whole cycles per pass, reads run ahead by 2 */
static int model2(const tmpl *t, const prog *p, int *clash)
{
    ps s; int i, k, j, E = 0, F = 0, ex = 0, fen = 0, th = 0, nq = 0, port[3] = { -1, -1, -1 }, bk = 0; struct { u8 n, u, clr, r[3], k[3], c[3]; } q[8]; memset(&s, 0, sizeof s); s.att = -1;
#define END2() do { if (s.nops) { int R = 0, u_, a_, b_, seen_ = 0, rl[8], nr_ = 0; if (fen) port[0] = port[1] = port[2] = -1; \
        for (u_ = 0; u_ < 2; u_++) for (a_ = 0; a_ < nq; a_++) if (q[a_].u == u_) { for (b_ = 0; b_ < q[a_].n; b_++) { int r_ = q[a_].r[b_], c_ = q[a_].c[b_]; if (u_) c_ &= ~s.w0[r_]; if (!c_ || seen_ >> r_ & 1) continue; seen_ |= 1 << r_; if (port[q[a_].k[b_]] == r_) continue; port[q[a_].k[b_]] = r_; R++; if (nr_ < 8) rl[nr_++] = r_; } if (q[a_].clr) port[0] = port[1] = port[2] = -1; } \
        for (a_ = 0; a_ < nr_; a_++) for (b_ = 0; b_ < a_; b_++) bk += rl[a_] % 3 == rl[b_] % 3; \
        { int st = E + ex - 2; if (st > F) F = st; F += (R + 1) / 2; } for (a_ = 0; a_ < 3; a_++) if (port[a_] >= 0 && (s.w0[port[a_]] | s.w1[port[a_]])) port[a_] = -1; E = E + ex > F ? E + ex : F; ex = s.nw <= 2 ? 1 : 2; fen = 0; if (getenv("PASS")) fprintf(stderr, "P %d %d %d %d %d\n", i, R, F, E, ex); } memset(&s, 0, sizeof s); s.att = -1; nq = 0; th = 0; } while (0)
    for (i = 0; i < p->n; i++) {
        const ins *x = &p->i[i]; int o = OP(x), at = -1, first, sec, tries, u, ln, ca, three; u8 rr[4], rc[4]; int nr = 0, wc = 0, wr = -1; u8 sk[3], sr[3], sc[3]; int ns = 0;
        if (o == FENCT) { END2(); fen = 1; continue; } if (ISF(o)) continue;
        for (k = 0; k < nsrc(o); k++) {
            u32 v = x->w[1 + k];
            if (TY(v) == 1 && ATT(x) != 14) at = ATT(x);
            if (TY(v) == 0) { int nd = need(t, x, k), c = 0, r = SH(v) ? RG(v) >> 1 : RG(v), e; for (j = 0; j < 4; j++) if (nd >> j & 1) c |= SH(v) ? 1 << ((RG(v) & 1) * 4 + SW(v, j)) : 3 << 2 * SW(v, j); for (e = 0; e < nr && rr[e] != r; e++) ; if (e == nr) { rr[nr] = (u8)r; rc[nr++] = (u8)c; } else rc[e] |= (u8)c; sk[ns] = (u8)k; sr[ns] = (u8)r; sc[ns++] = (u8)c; }
        }
        three = nr >= 3;
        if (o != KIL && !NOD(x)) { wr = HF(x) ? DR(x) >> 1 : DR(x); for (j = 0; j < 4; j++) if (MK(x) >> j & 1) wc |= HF(x) ? 1 << ((DR(x) & 1) * 4 + j) : 3 << 2 * j; }
        ln = lane(o, MK(x)); if (o == KIL) ln = 0; ca = at >= 0 && !ISTEX(o) && o != MOV && o != NRM;
        first = ISTEX(o) || o == NRM || o == RCP || o == RSQ || o == DIV || o == DSQ || at >= 0; sec = o == EX2 || o == LG2 || o == SIN || o == COS || o == FRC || o == FLR;
        for (tries = 0; tries < 2; tries++) {
            int lo = s.stage, hi = 1, names = 0, e, bad = 0; u8 left[4];
            for (e = 0; e < nr; e++) { int c = rc[e]; left[e] = 0; if (s.w1[rr[e]] & c) bad = 1; if (s.w0[rr[e]] & c) { lo = 1; c &= ~s.w0[rr[e]]; } left[e] = (u8)c; if (c && !s.rd[rr[e]]) names++; }
            if (s.nops && (three || th)) bad = 1; if (nq >= 8) bad = 1;
            if (!bad) {
                if (first) hi = 0; else if (sec) lo = 1;
                for (u = lo; u <= hi; u++) {
                    if (u && s.calc && ln != 8) continue;
                    if (!u) {
                        if (s.tn) continue;
                        if (at >= 0 && s.att >= 0 && (at != s.att || s.calc || ca)) continue;
                        if (ISTEX(o) && s.nu[0] && !(s.nu[0] == 1 && !(s.lane[0][0] & 3) && s.att < 0 && !s.flush)) continue;
                        if (o == NRM && s.nu[0]) continue;
                    }
                    if (s.nu[u] && !ISTEX(o) && o != NRM) { if (s.nu[u] > 1 || (s.num[u] && x->num > -2)) continue; if (s.nr + names > 2) continue; if (!split(s.lane[u][0], ln)) continue; }
                    break;
                }
                if (u <= hi) {
                    for (e = 0; e < nr; e++) if (left[e]) { if (!s.rd[rr[e]]) s.nr++; s.rd[rr[e]] |= left[e]; }
                    s.nops++; s.stage = u > s.stage ? u : s.stage; if (at >= 0) s.att = at; th |= three;
                    if (ISTEX(o) || o == NRM) s.tn++; else { if (s.nu[u] < 2) s.lane[u][s.nu[u]] = ln; s.nu[u]++; s.num[u] |= x->num > -2; }
                    if (ca) s.calc = 1; if (o == NRM || o == RCP || o == RSQ || o == DIV || o == DSQ) s.flush = 1;
                    q[nq].n = (u8)ns; q[nq].u = (u8)u; q[nq].clr = o == NRM || o == DIV || o == DSQ; for (e = 0; e < ns; e++) { q[nq].r[e] = sr[e]; q[nq].k[e] = sk[e]; q[nq].c[e] = sc[e]; } nq++;
                    if (wr >= 0 && wr < 24) { if (u) s.w1[wr] |= (u8)wc; else s.w0[wr] |= (u8)wc; if (!s.wr[wr]) { s.wr[wr] = 1; s.nw++; } }
                    break;
                }
            }
            END2();
        }
    }
    END2(); *clash = bk; return 8 * (E + ex);
}
int M_mix = 2;                                              /* 0: first model, 1: second, 2: one third and two thirds and a little for registers of the same bank */
int model(const tmpl *t, const prog *p) { int b, m1, m2; if (!M_mix) return model1(t, p); m2 = model2(t, p, &b); if (M_mix == 1) return m2; m1 = model1(t, p); return (m1 + 2 * m2) / 3 + b; }
