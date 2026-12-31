/* opens the inner functions of the corrected converter for the test programs */
#ifndef GW
#define GW(a) (0u)
#endif
#ifdef SHIP                                              /* the version with the exact order of the position: no switch, nothing that changes only the position */
#include "ship/vpregen.c"
#else
#include "new/vpregen.c"
#endif
int t_hash(const u32 *B, u32 nw, u64 *h) { struct st s; u32 t, n = count(B, nw, &t), r; if (!n) return -1; clear(&s, B, t, nw); if (follow(&s, n) != 2) return -2; for (r = 0; r < 17; r++) h[r] = unused(s.O[r]) ? 0 : formula(s.O[r], r); return s.br; }
u32 t_emit(u32 *N, const u32 *T, u32 kind, u32 f, u32 *len) { u32 tex, t; return emit(N, NMAX, T, kind, f, 0xffff, 0x0020ffff, len, &tex, &t); }
/* a program with these formulas of the table (entries e[]), made and proved like at load time */
u32 t_make(u32 *N, const u32 *T, u32 kind, const int *e, int ne, u32 *len) { struct st s; u32 tex, f = 0; u64 want[17]; int i; for (i = 0; i < 17; i++) want[i] = NONE; for (i = 0; i < ne; i++) { const u32 *q = T + 12 + 5 * e[i]; f |= q[2] & 0xffffff; want[q[2] >> 24 & 15] = (u64)q[3] << 32 | q[4]; } return make(&s, N, NMAX, T, kind, f, want, 0xffff, 0x0020ffff, len, &tex); }
#ifdef SHIP
u32 t_old(u32 *N, u32 m, u32 on) { (void)N; (void)m; (void)on; return 1; }
u32 vp_old(u32 *B, u32 nw, u32 on) { (void)B; (void)nw; (void)on; return 0; }
u32 vp_figpos(u32 *B, u32 nw, const u32 *T) { (void)B; (void)nw; (void)T; return 0; }
u32 t_plain(const u32 *B, u32 nw, const u32 *T) { (void)B; (void)nw; (void)T; return 1; }
#else
u32 t_old(u32 *N, u32 m, u32 on) { return vp_old(N, m, on); }
u32 t_plain(const u32 *B, u32 nw, const u32 *T) { return plain(B, nw, T) == 1; }
#endif
/* the three bone lines (registers of the last three instructions in front of "bones") as one number */
static u64 t_rows(const u32 *B, u32 nw, u32 bones, u32 way) { struct st s; u32 t, n = count(B, nw, &t), i, k; u64 h = 0; if (!n) return 0; clear(&s, B, t, nw); s.way = way; for (i = 0; i < 100 && s.pc != bones; i++) if (step(&s, n) != 1) return 0; for (k = 0; k < 12; k++) h = mix(h, s.R[INS(B, (bones == 46 ? 11 : bones - 3) + k / 4)[0] >> 15 & 31][k & 3]); return h; }
void t_lines(const u32 *B, u32 nw, u64 *h) { h[0] = t_rows(B, nw, 46, 0); h[1] = t_rows(B, nw, 46, 1); }
u64 t_newlines(const u32 *T) { static u32 N[4000]; u32 len, tex, t, m = emit(N, NMAX, T, 2, 1, 0xffff, 0x20ffff, &len, &tex, &t); return m ? t_rows(N, m, T[T[4]], 0) : 0; }
