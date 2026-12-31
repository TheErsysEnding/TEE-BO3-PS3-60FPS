/* m4.c: several SPEs, the main processor and the graphics chip on a recorded memory (changes stay private).   m4 regions.txt script.bin out.bin
 * Transfers: mode 0 = at once; 1 = as late as possible (only when somebody waits for them); 2 = at random moments, in pieces of one line, in any order that tags, fences and barriers allow.
 * A place that is being loaded holds garbage until then; data that are sent are read at the moment of the transfer. An atomic write fails when anybody wrote the line in between.
 * A program is loaded only when the last job on that SPE had another one (like the job kernel), the rest of the local store keeps what is in it. */
#include "spu.h"
#include <setjmp.h>
static jmp_buf jb; static int soft, skip;      /* SOFT=1: after a mistake the rest of this scene (up to the next fresh memory) is left out, the test goes on */
struct spe S[NS]; int cur; static struct { u32 a, n; u8 *p; int h; u32 o; void *b; } M[300]; static int nm, lastm, mode, plog; static u32 rs = 1; static u64 rounds;
static struct { u8 *d; u32 n; u8 *bp; char name[32]; } IM[24];
struct lg { u32 spe, job, type, a, b, c, d; }; static struct lg *LG; static int nlg, clg, ures; static struct lg *LS_[8]; static int NLS[8]; static u32 LGST;
static u8 TG[8][0x40000]; static u32 OV[16]; static int nov; static u32 GAP[2]; static int ovl(u32 pc) { int i; for (i = 0; i < nov; i += 2) if (pc >= OV[i] && pc < OV[i + 1]) return 1; return 0; }
static struct { u32 pc, a, img, job; } HT[4096]; static int nht; static u32 be(u32 x) { return __builtin_bswap32(x); }
static u32 rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
static void die(const char *m, u32 a, u32 b) { struct spe *s = &S[cur]; int i; printf("WRONG: %s %x %x (processor %d, program %d, instruction %x, order %d)\n", m, a, b, cur, s->img, s->lastpc, s->cop); for (i = 0; getenv("REGS") && i < 128; i++) printf("r%d %08x %08x %08x %08x%s", i, s->r[i].w[0], s->r[i].w[1], s->r[i].w[2], s->r[i].w[3], i % 2 ? "\n" : "  "); if (soft) longjmp(jb, 1); fflush(stdout); exit(3); }
static u8 *mem(u32 ea, u32 n) { int i; if (ea >= M[lastm].a && ea + n <= M[lastm].a + M[lastm].n) return M[lastm].p + (ea - M[lastm].a); for (i = 0; i < nm; i++) if (ea >= M[i].a && ea + n <= M[i].a + M[i].n) { lastm = i; return M[i].p + (ea - M[i].a); } die("address is not there", ea, n); return 0; }
static u32 ru(u32 a) { u32 x; memcpy(&x, mem(a, 4), 4); return be(x); }
static u32 watch; static int trial;
static void broke(u32 ea, u32 n) { int i; if (watch && ea < watch + 128 && ea + n > watch) { struct spe *s = &S[cur]; printf("WATCH scene %d: %x + %x written by processor %d program %d job %d near %x\n", trial, ea, n, cur, s->img, s->jobs, s->lastpc); } for (i = 0; i < NS; i++) if (S[i].reson && S[i].res + 128 > ea && S[i].res < ea + n) S[i].reson = 0; }
/* ---- transfers ---- */
static void range(struct ent *e, int k, u32 *o, u32 *n) { u32 f = 128 - (e->ea & 127), a, z; if (k == 0) { a = 0; z = f; } else { a = f + 128 * (k - 1); z = a + 128; } if (z > e->n) z = e->n; *o = a; *n = z - a; }
static void hit(struct spe *s, u32 pc, u32 a, u32 n, int job) { u32 i; int k; if (!nov) return; for (i = 0; i < n; i++) if (TG[s->id][(a + i) & 0x3ffff]) { a = (a + i) & 0x3ffff; for (k = 0; k < nht; k++) if (HT[k].pc == pc && (HT[k].a & ~15u) == (a & ~15u)) return; if (nht < 4096) { HT[nht].pc = pc; HT[nht].a = a; HT[nht].img = s->img; HT[nht++].job = job; } return; } }
static void simple(struct spe *s, u32 cmd, u32 l, u32 ea, u32 n) {
    if (n > 0x4000 || (n > 15 ? ((l | ea | n) & 15) : n && (((l ^ ea) & 15) || (n & (n - 1)) || (ea & (n - 1))))) die("bad transfer", ea, n);
    if (l + n > 0x40000) die("transfer outside of the local store", l, n);
    if (!n) return;
    if (cmd & 0x40) memcpy(s->ls + l, mem(ea, n), n); else { memcpy(mem(ea, n), s->ls + l, n); broke(ea, n); } s->nb += n; }
/* TABLE=address: when a word arrives in the table of the lists, no list or command of the same processor may still be on its way (the drawing job could follow the word at once) */
static u32 latea, lateb;      /* LATE=from,to: writes into this memory often take extremely long */
static u32 tabl; static int nword, nearly; static void wordcheck(struct spe *s, struct ent *e) { int i; if (!tabl || (e->cmd & 0x40) || e->n != 4 || e->ea < tabl || e->ea >= tabl + 0x8000) return; nword++; for (i = 0; i < s->nq; i++) { struct ent *q = &s->q[i]; if (q != e && q->left && !(q->cmd & 0x40) && q->ea < tabl - 0x2000 && q->ea >= tabl - 0x371b00) { if (nearly++ < 3) printf("WRONG: word %x arrives while %x bytes to %x are still on their way (processor %d, scene %d)\n", e->ea, q->n, q->ea, s->id, trial); return; } } }
static int nitem; static void itemcheck(struct spe *s, struct ent *e) { int i, j; if (!tabl || e->ea < tabl - 0x1f00 || e->ea >= tabl) return; if (e->cmd & 0x40) { nitem++; for (j = 0; j < NS; j++) for (i = 0; i < S[j].nq; i++) if (!(S[j].q[i].cmd & 0x40) && S[j].q[i].ea == e->ea) printf("WRONG: note %x read by %d before %d has written it (scene %d)\n", e->ea, s->id, S[j].id, trial); } }
static void piece(struct spe *s, struct ent *e, int k) {
    wordcheck(s, e); itemcheck(s, e);
    u32 o, n; int c = cur; cur = s->id; if (e->done[k]) die("piece twice", k, 0); e->done[k] = 1; e->left--;
    if (e->cmd & 4) { u32 a = e->ea & 0x3ffff, z = a + e->n, to = e->l; for (; a < z; a += 8) { u32 q[2]; memcpy(q, s->ls + a, 8); u32 sz = be(q[0]) & 0x7fff, x = be(q[1]); to = (to & ~15u) | (x & 15); simple(s, e->cmd, to, x, sz); to = (to + sz + 15) & ~15u; } }
    else { range(e, k, &o, &n); if (e->cmd & 0x40) memcpy(s->ls + e->l + o, mem(e->ea + o, n), n); else { memcpy(mem(e->ea + o, n), s->ls + e->l + o, n); broke(e->ea + o, n); } s->nb += n; } cur = c; }
static int eligible(struct spe *s, int i) { int j; for (j = 0; j < i; j++) if (s->q[j].tag == s->q[i].tag && ((s->q[i].cmd & 3) || (s->q[j].cmd & 1))) return 0; return 1; }
static void drop(struct spe *s, int i) { for (s->nq--; i < s->nq; i++) s->q[i] = s->q[i + 1]; }
static void one(struct spe *s, int i, int all) { struct ent *e = &s->q[i]; int k; do { k = rnd() % e->nc; while (e->done[k]) k = (k + 1) % e->nc; piece(s, e, k); } while (all && e->left); if (!e->left) drop(s, i); }
static void finish(struct spe *s, int i) { int j; for (j = 0; j < i;) if (s->q[j].tag == s->q[i].tag && ((s->q[i].cmd & 3) || (s->q[j].cmd & 1))) { int n = s->nq; finish(s, j); i -= n - s->nq; j = 0; } else j++; one(s, i, 1); }
static int tags(struct spe *s) { u32 m = 0; int i; for (i = 0; i < s->nq; i++) m |= 1u << s->q[i].tag; return m; }
static int progress(struct spe *s) { int i, n = 0, L[17]; for (i = 0; i < s->nq; i++) if (eligible(s, i) && s->q[i].hold <= (u32)rounds) L[n++] = i; if (!n) return 0; one(s, L[rnd() % n], rnd() % 4 == 0); return 1; }
static int command(struct spe *s, u32 cmd) {                    /* 0 = queue full, wait */
    u32 l = s->m[0] & 0x3ffff, ea = s->m[2], n = s->m[3] & 0x7fff; struct ent *e; int i;
    if (n == 8 && ea < 0x3a000000 && ea >= 0x30000000 && s->r[0].w[0] == 0x4000 + 0xc18c) s->st8 = ea;
    if (plog && plog - 1 == s->id) printf("%d dma %02x ls %05x ea %08x n %x tag %d (%x) scene %d job %d program %d from %x\n", s->id, cmd, l, ea, n, s->m[4], s->lastpc, trial, s->jobs, s->img, s->r[0].w[0] - 0x4000);
    switch (cmd) {
    case 0xd0: memcpy(s->ls + (l & ~127), mem(ea & ~127, 128), 128); s->res = ea & ~127; s->reson = 1; s->atom = 4; return 1;
    case 0xb4: if (s->reson && s->res == (ea & ~127)) { s->reson = 0; memcpy(mem(ea & ~127, 128), s->ls + (l & ~127), 128); broke(ea & ~127, 128); s->atom = 0; } else s->atom = 1; s->reson = 0; return 1;
    case 0xb0: case 0xb8: memcpy(mem(ea & ~127, 128), s->ls + (l & ~127), 128); broke(ea & ~127, 128); s->atom = 2; return 1;
    case 0xcc: case 0xc8: case 0xc0: while (s->nq) finish(s, 0); return 1; }
    if ((cmd & 0xf8) != 0x40 && (cmd & 0xf8) != 0x20) die("unknown transfer command", cmd, ea);
    if (s->nq >= 16) return 0;
    if (!(cmd & 4)) { if (n > 0x4000 || (n > 15 ? ((l | ea | n) & 15) : n && (((l ^ ea) & 15) || (n & (n - 1)) || (ea & (n - 1))))) die("bad transfer", ea, n); if (l + n > 0x40000) die("transfer outside of the local store", l, n); }
    if ((cmd & 0xfc) == 0x20) { int z; for (z = ures; z < nlg; z++) if (LG[z].spe == s->id && LG[z].type == 3 && LG[z].d < 0x40000 && LG[z].d >= l && LG[z].d <= l + n) LG[z].d = ea + LG[z].d - l; while (ures < nlg && (LG[ures].type != 3 || LG[ures].d >= 0x40000)) ures++; }
    if (nov) { int o = ovl(s->lastpc); if (cmd & 4) { if (cmd & 0x40) { u32 z, to = l, a0 = ea & 0x3ffff; for (z = 0; z < n; z += 8) { u32 q[2]; memcpy(q, s->ls + a0 + z, 8); u32 sz = be(q[0]) & 0x7fff, x = be(q[1]); to = (to & ~15u) | (x & 15); memset(TG[s->id] + to, o, sz); to = (to + sz + 15) & ~15u; } } }
        else if (cmd & 0x40) memset(TG[s->id] + l, o, n); else if (!o && n) hit(s, s->lastpc, l, n, s->jobs); }
    s->nd++; if (!n) return 1; e = &s->q[s->nq++]; e->cmd = cmd; e->l = l; e->ea = ea; e->n = n; e->tag = s->m[4] & 31; memset(e->done, 0, sizeof e->done); e->nc = cmd & 4 ? 1 : 1 + ((n > 128 - (ea & 127) ? n - (128 - (ea & 127)) : 0) + 127) / 128; e->left = e->nc; e->hold = mode == 4 && rnd() % 16 == 0 ? (u32)rounds + 1 + rnd() % (rnd() % 3 ? 400 : 6000) : 0; if (lateb && ea >= latea && ea < lateb && !(cmd & 0x40) && rnd() % 2) e->hold = (u32)rounds + rnd() % 30000;      /* mode 4: single transfers take extremely long */
    if (!mode) { while (s->nq) finish(s, 0); return 1; }
    if ((cmd & 0x40) && !(cmd & 4)) memset(s->ls + l, 0xa5, n);
    (void)i; return 1; }
/* ---- the processor ---- */
#define EA(x) ((x) & 0x3fff0)
#define FAIL_(m) do { s->pc = pc; die(m, w, pc); } while (0)
static void mark(struct spe *s, u32 pc, u32 a, Q v, u8 *ls) { u8 o[16], n[16]; int i, w = ovl(pc); Q q = lds(ls, a); tob(o, q); tob(n, v); for (i = 0; i < 16; i++) if (o[i] != n[i] || !w) { if (w) TG[s->id][a + i] = 1; else if (o[i] != n[i]) TG[s->id][a + i] = 0; } }
/* runs until something happened that others can see (transfer command, answer read), until the job ends (1) or for so many instructions; 2 = has to wait */
static int go(struct spe *s, int budget) {
    u32 pc = s->pc; Q *R = s->r; u8 *ls = s->ls, *bp = s->img >= 0 ? IM[s->img].bp : 0; int i;
    for (; budget > 0; budget--) {
        u32 w, rt, ra, rb, n; s32 i10, i16, i7; Q A, B, C, T; if (pc == 0x3fffc || pc == s->end) { s->pc = pc; return 1; }
         if (pc & 3 || pc >= 0x40000) FAIL_("no code"); memcpy(&w, ls + pc, 4); w = be(w); rt = w & 127; ra = w >> 7 & 127; rb = w >> 14 & 127; A = R[ra]; B = R[rb]; i10 = (s32)(w << 8) >> 22; i16 = (s32)(w << 9) >> 16; i7 = (s32)(w << 11) >> 25; s->lastpc = pc; s->ni++;
        if (bp && bp[pc >> 2]) { extern void point(struct spe *, u32, int); point(s, pc, bp[pc >> 2]); }
#define SETW(e) do { FW T.w[i] = (e); R[rt] = T; } while (0)
#define SETH(e) do { u32 h_[8]; FH h_[i] = (e) & 65535; FW T.w[i] = h_[2 * i] << 16 | h_[2 * i + 1]; R[rt] = T; } while (0)
#define SETB(e) do { u8 b_[16]; FB b_[i] = (e); R[rt] = fromb(b_); } while (0)
#define SHR(x, n) ((n) > 31 ? 0 : (x) >> (n))
#define F3(e) do { double x, y, z; FW { x = td(A.w[i]); y = td(B.w[i]); z = td(C.w[i]); T.w[i] = fd_(e); } (void)x; (void)y; (void)z; R[rt] = T; } while (0)
#define F2(e) do { double x, y; FW { x = td(A.w[i]); y = td(B.w[i]); T.w[i] = fd_(e); } R[rt] = T; } while (0)
        switch (H[w >> 21]) {
        case I_NOP: case I_HB: case I_HBR: break;
        case I_ILA: { u32 v = w >> 7 & 0x3ffff; SETW(v); break; }
        case I_IL: SETW((u32)i16); break; case I_ILH: { u32 v = (u32)i16 & 65535; SETW(v << 16 | v); break; } case I_ILHU: SETW((u32)i16 << 16); break; case I_IOHL: C = R[rt]; SETW(C.w[i] | ((u32)i16 & 65535)); break;
        case I_FSMBI: { u32 v = (u32)i16; SETB(v >> (15 - i) & 1 ? 255 : 0); break; }
        case I_LQA: if (nov && !ovl(pc)) hit(s, pc, EA((u32)i16 << 2), 16, s->jobs); R[rt] = lds(ls, EA((u32)i16 << 2)); break; case I_LQR: if (nov && !ovl(pc)) hit(s, pc, EA(pc + ((u32)i16 << 2)), 16, s->jobs); R[rt] = lds(ls, EA(pc + ((u32)i16 << 2))); break; case I_LQD: if (nov && !ovl(pc)) hit(s, pc, EA(A.w[0] + 16 * i10), 16, s->jobs); R[rt] = lds(ls, EA(A.w[0] + 16 * i10)); break; case I_LQX: if (nov && !ovl(pc)) hit(s, pc, EA(A.w[0] + B.w[0]), 16, s->jobs); R[rt] = lds(ls, EA(A.w[0] + B.w[0])); break;
        case I_STQA: if (nov) mark(s, pc, EA((u32)i16 << 2), R[rt], ls); sts(ls, EA((u32)i16 << 2), R[rt]); break; case I_STQR: if (nov) mark(s, pc, EA(pc + ((u32)i16 << 2)), R[rt], ls); sts(ls, EA(pc + ((u32)i16 << 2)), R[rt]); break; case I_STQD: if (nov) mark(s, pc, EA(A.w[0] + 16 * i10), R[rt], ls); sts(ls, EA(A.w[0] + 16 * i10), R[rt]); break; case I_STQX: if (nov) mark(s, pc, EA(A.w[0] + B.w[0]), R[rt], ls); sts(ls, EA(A.w[0] + B.w[0]), R[rt]); break;
        case I_BR: pc = (pc + ((u32)i16 << 2)) & 0x3fffc; continue; case I_BRA: pc = ((u32)i16 << 2) & 0x3fffc; continue;
        case I_BRSL: memset(&T, 0, 16); T.w[0] = pc + 4; R[rt] = T; pc = (pc + ((u32)i16 << 2)) & 0x3fffc; continue; case I_BRASL: memset(&T, 0, 16); T.w[0] = pc + 4; R[rt] = T; pc = ((u32)i16 << 2) & 0x3fffc; continue;
#define JC(c) if (c) { pc = (pc + ((u32)i16 << 2)) & 0x3fffc; continue; } break
        case I_BRNZ: JC(R[rt].w[0]); case I_BRZ: JC(!R[rt].w[0]); case I_BRHNZ: JC(R[rt].w[0] & 65535); case I_BRHZ: JC(!(R[rt].w[0] & 65535));
#define JR(c) if (c) { pc = A.w[0] & 0x3fffc; continue; } break
        case I_BIZ: JR(!R[rt].w[0]); case I_BINZ: JR(R[rt].w[0]); case I_BIHZ: JR(!(R[rt].w[0] & 65535)); case I_BIHNZ: JR(R[rt].w[0] & 65535); case I_BI: JR(1);
        case I_BISL: memset(&T, 0, 16); T.w[0] = pc + 4; R[rt] = T; pc = A.w[0] & 0x3fffc; continue;
        case I_ORI: SETW(A.w[i] | (u32)i10); break; case I_ANDI: SETW(A.w[i] & (u32)i10); break; case I_XORI: SETW(A.w[i] ^ (u32)i10); break; case I_AI: SETW(A.w[i] + (u32)i10); break; case I_SFI: SETW((u32)i10 - A.w[i]); break;
        case I_ORHI: SETH(gh(A, i) | (u32)i10); break; case I_ANDHI: SETH(gh(A, i) & (u32)i10); break; case I_XORHI: SETH(gh(A, i) ^ (u32)i10); break; case I_AHI: SETH(gh(A, i) + (u32)i10); break; case I_SFHI: SETH((u32)i10 - gh(A, i)); break;
        case I_ORBI: SETB(gb(A, i) | (u32)i10); break; case I_ANDBI: SETB(gb(A, i) & (u32)i10); break; case I_XORBI: SETB(gb(A, i) ^ (u32)i10); break;
        case I_CGTI: SETW((s32)A.w[i] > i10 ? ~0u : 0); break; case I_CGTHI: SETH((s16)gh(A, i) > i10 ? 65535 : 0); break; case I_CGTBI: SETB((s8)gb(A, i) > (s8)i10 ? 255 : 0); break;
        case I_CLGTI: SETW(A.w[i] > (u32)i10 ? ~0u : 0); break; case I_CLGTHI: SETH(gh(A, i) > ((u32)i10 & 65535) ? 65535 : 0); break; case I_CLGTBI: SETB(gb(A, i) > ((u32)i10 & 255) ? 255 : 0); break;
        case I_CEQI: SETW(A.w[i] == (u32)i10 ? ~0u : 0); break; case I_CEQHI: SETH(gh(A, i) == ((u32)i10 & 65535) ? 65535 : 0); break; case I_CEQBI: SETB(gb(A, i) == ((u32)i10 & 255) ? 255 : 0); break;
        case I_HGTI: if ((s32)A.w[0] > i10) FAIL_("halt"); break; case I_HLGTI: if (A.w[0] > (u32)i10) FAIL_("halt"); break; case I_HEQI: if (A.w[0] == (u32)i10) FAIL_("halt"); break; case I_HGT: if ((s32)A.w[0] > (s32)B.w[0]) FAIL_("halt"); break; case I_HLGT: if (A.w[0] > B.w[0]) FAIL_("halt"); break; case I_HEQ: if (A.w[0] == B.w[0]) FAIL_("halt"); break;
        case I_MPYI: SETW((u32)((s32)(s16)A.w[i] * i10)); break; case I_MPYUI: SETW((A.w[i] & 65535) * ((u32)i10 & 65535)); break; case I_MPY: SETW((u32)((s32)(s16)A.w[i] * (s16)B.w[i])); break; case I_MPYU: SETW((A.w[i] & 65535) * (B.w[i] & 65535)); break; case I_MPYH: SETW((A.w[i] >> 16) * (B.w[i] & 65535) << 16); break;
        case I_MPYHH: SETW((u32)((s32)(s16)(A.w[i] >> 16) * (s16)(B.w[i] >> 16))); break; case I_MPYHHU: SETW((A.w[i] >> 16) * (B.w[i] >> 16)); break; case I_MPYHHA: C = R[rt]; SETW((u32)((s32)(s16)(A.w[i] >> 16) * (s16)(B.w[i] >> 16)) + C.w[i]); break; case I_MPYHHAU: C = R[rt]; SETW((A.w[i] >> 16) * (B.w[i] >> 16) + C.w[i]); break; case I_MPYS: SETW((u32)(((s32)(s16)A.w[i] * (s16)B.w[i]) >> 16)); break;
        case I_CFLTS: { double p = ldexp(1, 173 - (int)(w >> 14 & 255)); FW { double v = td(A.w[i]) * p; T.w[i] = v >= 2147483648.0 ? 0x7fffffff : v <= -2147483648.0 ? 0x80000000u : (u32)(s32)v; } R[rt] = T; break; }
        case I_CFLTU: { double p = ldexp(1, 173 - (int)(w >> 14 & 255)); FW { double v = td(A.w[i]) * p; T.w[i] = v >= 4294967296.0 ? ~0u : v <= 0 ? 0 : (u32)v; } R[rt] = T; break; }
        case I_CSFLT: { double p = ldexp(1, (int)(w >> 14 & 255) - 155); FW T.w[i] = fd_((double)(s32)A.w[i] * p); R[rt] = T; break; }
        case I_CUFLT: { double p = ldexp(1, (int)(w >> 14 & 255) - 155); FW T.w[i] = fd_((double)A.w[i] * p); R[rt] = T; break; }
        case I_SELB: C = R[rt]; rt = w >> 21 & 127; SETW((C.w[i] & B.w[i]) | (~C.w[i] & A.w[i])); break;
        case I_SHUFB: { u8 v[32], c[16], o[16]; tob(v, A); tob(v + 16, B); tob(c, R[rt]); FB o[i] = (c[i] & 0xc0) == 0x80 ? 0 : (c[i] & 0xe0) == 0xc0 ? 255 : (c[i] & 0xe0) == 0xe0 ? 128 : v[c[i] & 31]; R[w >> 21 & 127] = fromb(o); break; }
        case I_MPYA: C = R[rt]; rt = w >> 21 & 127; SETW((u32)((s32)(s16)A.w[i] * (s16)B.w[i]) + C.w[i]); break;
        case I_FMA: C = R[rt]; rt = w >> 21 & 127; F3(x * y + z); break; case I_FNMS: C = R[rt]; rt = w >> 21 & 127; F3(z - x * y); break; case I_FMS: C = R[rt]; rt = w >> 21 & 127; F3(x * y - z); break;
        case I_FA: F2(x + y); break; case I_FS: F2(x - y); break; case I_FM: F2(x * y); break;
        case I_FCGT: SETW(fkey(A.w[i]) > fkey(B.w[i]) ? ~0u : 0); break; case I_FCEQ: SETW(fkey(A.w[i]) == fkey(B.w[i]) ? ~0u : 0); break; case I_FCMGT: SETW(fabk(A.w[i]) > fabk(B.w[i]) ? ~0u : 0); break; case I_FCMEQ: SETW(fabk(A.w[i]) == fabk(B.w[i]) ? ~0u : 0); break;
        case I_FREST: FW { double v = td(A.w[i]); T.w[i] = v ? fd_(1 / v) & ~0x7ffu : (A.w[i] & 0x80000000) | 0x7fffffff; } R[rt] = T; break; case I_FRSQEST: FW { double v = fabs(td(A.w[i])); T.w[i] = v ? fd_(1 / sqrt(v)) & ~0x7ffu : 0x7fffffff; } R[rt] = T; break; case I_FI: R[rt] = B; break;
        case I_A: SETW(A.w[i] + B.w[i]); break; case I_SF: SETW(B.w[i] - A.w[i]); break; case I_AH: SETH(gh(A, i) + gh(B, i)); break; case I_SFH: SETH(gh(B, i) - gh(A, i)); break; case I_CG: SETW((u32)(((u64)A.w[i] + B.w[i]) >> 32)); break; case I_BG: SETW(B.w[i] >= A.w[i]); break;
        case I_ADDX: C = R[rt]; SETW(A.w[i] + B.w[i] + (C.w[i] & 1)); break; case I_SFX: C = R[rt]; SETW(B.w[i] + ~A.w[i] + (C.w[i] & 1)); break; case I_CGX: C = R[rt]; SETW((u32)(((u64)A.w[i] + B.w[i] + (C.w[i] & 1)) >> 32)); break; case I_BGX: C = R[rt]; SETW(C.w[i] & 1 ? B.w[i] >= A.w[i] : B.w[i] > A.w[i]); break;
        case I_AND: SETW(A.w[i] & B.w[i]); break; case I_OR: SETW(A.w[i] | B.w[i]); break; case I_XOR: SETW(A.w[i] ^ B.w[i]); break; case I_NAND: SETW(~(A.w[i] & B.w[i])); break; case I_NOR: SETW(~(A.w[i] | B.w[i])); break; case I_ANDC: SETW(A.w[i] & ~B.w[i]); break; case I_ORC: SETW(A.w[i] | ~B.w[i]); break; case I_EQV: SETW(~(A.w[i] ^ B.w[i])); break;
        case I_ABSDB: SETB(gb(A, i) > gb(B, i) ? gb(A, i) - gb(B, i) : gb(B, i) - gb(A, i)); break; case I_AVGB: SETB((gb(A, i) + gb(B, i) + 1) >> 1); break; case I_SUMB: FW { u32 p = 0, q = 0, j; for (j = 0; j < 4; j++) p += gb(A, 4 * i + j), q += gb(B, 4 * i + j); T.w[i] = q << 16 | p; } R[rt] = T; break; case I_CNTB: SETB(__builtin_popcount(gb(A, i))); break; case I_CLZ: SETW(A.w[i] ? (u32)__builtin_clz(A.w[i]) : 32); break;
#define SW(i) (B.w[i])
        case I_SHL: SETW((B.w[i] & 63) > 31 ? 0 : A.w[i] << (B.w[i] & 63)); break; case I_SHLI: n = (u32)i7 & 63; SETW(n > 31 ? 0 : A.w[i] << n); break; case I_ROT: SETW(B.w[i] & 31 ? A.w[i] << (B.w[i] & 31) | A.w[i] >> (32 - (B.w[i] & 31)) : A.w[i]); break; case I_ROTI: n = (u32)i7 & 31; SETW(n ? A.w[i] << n | A.w[i] >> (32 - n) : A.w[i]); break;
        case I_ROTM: SETW(SHR(A.w[i], -B.w[i] & 63)); break; case I_ROTMI: n = (u32)-i7 & 63; SETW(SHR(A.w[i], n)); break; case I_ROTMA: SETW((u32)((s32)A.w[i] >> ((-B.w[i] & 63) > 31 ? 31 : (-B.w[i] & 63)))); break; case I_ROTMAI: n = (u32)-i7 & 63; if (n > 31) n = 31; SETW((u32)((s32)A.w[i] >> n)); break;
        case I_SHLH: SETH((gh(B, i) & 31) > 15 ? 0 : gh(A, i) << (gh(B, i) & 31)); break; case I_SHLHI: n = (u32)i7 & 31; SETH(n > 15 ? 0 : gh(A, i) << n); break; case I_ROTH: SETH(gh(A, i) << (gh(B, i) & 15) | gh(A, i) >> (16 - (gh(B, i) & 15))); break; case I_ROTHI: n = (u32)i7 & 15; SETH(gh(A, i) << n | gh(A, i) >> (16 - n)); break;
        case I_ROTHM: SETH((-gh(B, i) & 31) > 15 ? 0 : gh(A, i) >> (-gh(B, i) & 31)); break; case I_ROTHMI: n = (u32)-i7 & 31; SETH(n > 15 ? 0 : gh(A, i) >> n); break; case I_ROTMAH: SETH((u32)((s16)gh(A, i) >> ((-gh(B, i) & 31) > 15 ? 15 : (-gh(B, i) & 31)))); break; case I_ROTMAHI: n = (u32)-i7 & 31; if (n > 15) n = 15; SETH((u32)((s16)gh(A, i) >> n)); break;
        case I_GB: n = 0; FW n |= (A.w[i] & 1) << (3 - i); memset(&T, 0, 16); T.w[0] = n; R[rt] = T; break; case I_GBH: n = 0; FH n |= (gh(A, i) & 1) << (7 - i); memset(&T, 0, 16); T.w[0] = n; R[rt] = T; break; case I_GBB: n = 0; FB n |= (gb(A, i) & 1) << (15 - i); memset(&T, 0, 16); T.w[0] = n; R[rt] = T; break;
        case I_FSM: n = A.w[0]; SETW(n >> (3 - i) & 1 ? ~0u : 0); break; case I_FSMH: n = A.w[0]; SETH(n >> (7 - i) & 1 ? 65535 : 0); break; case I_FSMB: n = A.w[0]; SETB(n >> (15 - i) & 1 ? 255 : 0); break;
        case I_ROTQBY: R[rt] = bytes_left(A, B.w[0] & 15, 1); break; case I_ROTQBYI: R[rt] = bytes_left(A, (u32)i7 & 15, 1); break; case I_ROTQBYBI: R[rt] = bytes_left(A, B.w[0] >> 3 & 15, 1); break;
        case I_SHLQBY: R[rt] = bytes_left(A, B.w[0] & 31, 0); break; case I_SHLQBYI: R[rt] = bytes_left(A, (u32)i7 & 31, 0); break; case I_SHLQBYBI: R[rt] = bytes_left(A, B.w[0] >> 3 & 31, 0); break;
        case I_ROTQMBY: R[rt] = bytes_right(A, -B.w[0] & 31); break; case I_ROTQMBYI: R[rt] = bytes_right(A, (u32)-i7 & 31); break; case I_ROTQMBYBI: R[rt] = bytes_right(A, -(B.w[0] >> 3) & 31); break;
        case I_ROTQBI: R[rt] = bits_left(A, B.w[0] & 7, 1); break; case I_ROTQBII: R[rt] = bits_left(A, (u32)i7 & 7, 1); break; case I_SHLQBI: R[rt] = bits_left(A, B.w[0] & 7, 0); break; case I_SHLQBII: R[rt] = bits_left(A, (u32)i7 & 7, 0); break; case I_ROTQMBI: R[rt] = bits_right(A, -B.w[0] & 7); break; case I_ROTQMBII: R[rt] = bits_right(A, (u32)-i7 & 7); break;
        case I_CBX: R[rt] = insm(A.w[0] + B.w[0], 1); break; case I_CHX: R[rt] = insm(A.w[0] + B.w[0], 2); break; case I_CWX: R[rt] = insm(A.w[0] + B.w[0], 4); break; case I_CDX: R[rt] = insm(A.w[0] + B.w[0], 8); break; case I_CBD: R[rt] = insm(A.w[0] + i7, 1); break; case I_CHD: R[rt] = insm(A.w[0] + i7, 2); break; case I_CWD: R[rt] = insm(A.w[0] + i7, 4); break; case I_CDD: R[rt] = insm(A.w[0] + i7, 8); break;
        case I_ORX: n = A.w[0] | A.w[1] | A.w[2] | A.w[3]; memset(&T, 0, 16); T.w[0] = n; R[rt] = T; break;
        case I_CGT: SETW((s32)A.w[i] > (s32)B.w[i] ? ~0u : 0); break; case I_CGTH: SETH((s16)gh(A, i) > (s16)gh(B, i) ? 65535 : 0); break; case I_CGTB: SETB((s8)gb(A, i) > (s8)gb(B, i) ? 255 : 0); break; case I_CLGT: SETW(A.w[i] > B.w[i] ? ~0u : 0); break; case I_CLGTH: SETH(gh(A, i) > gh(B, i) ? 65535 : 0); break; case I_CLGTB: SETB(gb(A, i) > gb(B, i) ? 255 : 0); break;
        case I_CEQ: SETW(A.w[i] == B.w[i] ? ~0u : 0); break; case I_CEQH: SETH(gh(A, i) == gh(B, i) ? 65535 : 0); break; case I_CEQB: SETB(gb(A, i) == gb(B, i) ? 255 : 0); break;
        case I_XSBH: SETH((u32)(s32)(s8)gh(A, i)); break; case I_XSHW: SETW((u32)(s32)(s16)A.w[i]); break; case I_XSWD: T = A; T.w[0] = (s32)A.w[1] < 0 ? ~0u : 0; T.w[2] = (s32)A.w[3] < 0 ? ~0u : 0; R[rt] = T; break;
        case I_DFA: case I_DFS: case I_DFM: case I_DFMA: case I_DFMS: case I_DFNMS: case I_DFNMA: { int o = H[w >> 21]; volatile double v; C = R[rt]; T = C; fesetround(FE_TONEAREST); for (i = 0; i < 2; i++) { double x = dd(A, i), y = dd(B, i), z = dd(C, i); v = o == I_DFA ? x + y : o == I_DFS ? x - y : o == I_DFM ? x * y : o == I_DFMA ? fma(x, y, z) : o == I_DFMS ? fma(x, y, -z) : o == I_DFNMS ? -fma(x, y, -z) : -fma(x, y, z); sd(&T, i, v); } fesetround(FE_TOWARDZERO); R[rt] = T; break; }
        case I_FESD: for (i = 0; i < 2; i++) { float f; u32 x = A.w[2 * i]; memcpy(&f, &x, 4); sd(&T, i, f); } R[rt] = T; break; case I_FRDS: fesetround(FE_TONEAREST); for (i = 0; i < 2; i++) { volatile float f = dd(A, i); float g = f; memcpy(&T.w[2 * i], &g, 4); T.w[2 * i + 1] = 0; } fesetround(FE_TOWARDZERO); R[rt] = T; break;
        case I_FSCRRD: memset(&R[rt], 0, 16); break; case I_FSCRWR: break;
        case I_WRCH: { u32 v = R[rt].w[0];
            if (ra == 21) { int k = command(s, v & 255); if (!k) { s->pc = pc; return 2; } s->pc = pc + 4; return 0; }
            if (ra >= 16 && ra <= 20) s->m[ra - 16] = v; else if (ra == 22) s->wmask = v; else if (ra == 23) { s->wtype = v & 3; s->wpend = 1; } else if (ra == 7 || ra <= 2 || ra == 28 || ra == 30) ; else printf("channel %d <- %x at %x\n", ra, v, pc); break; }
        case I_RDCH: memset(&T, 0, 16);
            if (ra == 24) { u32 open = tags(s) & s->wmask; if (s->wtype == 2 && open || s->wtype == 1 && open == s->wmask && s->wmask) { s->pc = pc; return 2; } T.w[0] = s->wmask & ~open; R[rt] = T; s->pc = pc + 4; return 0; }
            if (ra == 27) T.w[0] = s->atom; else if (ra == 8) T.w[0] = ~(u32)(s->ni / 40); else if (ra == 0 || ra == 11 || ra == 13 || ra == 15 || ra == 29) ; else FAIL_("read of an unknown channel"); R[rt] = T; if (ra == 27) { s->pc = pc + 4; return 0; } break;
        case I_RCHCNT: memset(&T, 0, 16); T.w[0] = ra == 29 ? 0 : ra == 21 ? 16 - s->nq : ra == 24 ? !(s->wtype == 2 && (tags(s) & s->wmask)) : 1; R[rt] = T; s->pc = pc + 4; return 0;
        default: FAIL_("instruction that I do not know"); }
        pc += 4; }
    s->pc = pc; return 0; }
void point(struct spe *s, u32 pc, int k) { struct lg *g; u32 sp = s->r[1].w[0]; if (k == 1 && getenv("STATE")) { u32 q, a = s->r[3].w[3]; printf("STATE %x:", a); for (q = a + 1144; q < a + 1176; q += 4) printf(" %08x", lds(s->ls, q).w[q >> 2 & 3]); printf(" bits %x offset %x\n", s->st8, lds(s->ls, sp + 928).w[1] & 0xffff); } if (nlg == clg) LG = realloc(LG, sizeof *LG * (clg = clg ? 2 * clg : 4096)); g = &LG[nlg++]; g->spe = s->id; g->job = s->jobs; g->type = k; g->a = lds(s->ls, 0x3f810).w[0] & 0xff; g->b = lds(s->ls, sp + 928).w[1]; g->c = s->r[0].w[0]; g->d = k == 3 ? ({ u32 x_ = s->r[4].w[0], ctx = lds(s->ls, x_).w[x_ >> 2 & 3] + 8; lds(s->ls, ctx).w[ctx >> 2 & 3]; }) : 0; }
/* ---- orders of the script and the course of events ---- */
static struct op *P; static int np, cp, ppl; static u32 flag, pwait;
static void addop(int act, struct op o) { if (act < NS) { struct spe *s = &S[act]; if (s->nop == s->cap) s->ops = realloc(s->ops, sizeof o * (s->cap = s->cap ? 2 * s->cap : 64)); s->ops[s->nop++] = o; } else { if (np == cp) P = realloc(P, sizeof o * (cp = cp ? 2 * cp : 64)); P[np++] = o; } }
static void bad_open(struct spe *s) { int i; for (i = 0; i < s->nq; i++) printf("still open at the end of an order: processor %d command %x local store %x memory %x bytes %x tag %d\n", s->id, s->q[i].cmd, s->q[i].l, s->q[i].ea, s->q[i].n, s->q[i].tag); }
static int openend;
/* one step of a processor: 0 = nothing to do any more, 1 = did something, 2 = waits */
static int step(struct spe *s) {
    cur = s->id;
    if (s->running) { int k = go(s, 20000); if (s->ni - s->t0 > s->limit) die("too long", 0, 0); if (k == 1) { s->running = 0; s->cop++; if (s->nq) { openend += s->nq; if (plog) bad_open(s); while (s->nq) finish(s, 0); } } return k == 2 ? 2 : 1; }
    if (s->cop >= s->nop) return 0;
    { struct op *o = &s->ops[s->cop]; int i;
      switch (o->k) {
      case 'I': if (s->img != (int)o->a || o->b) { memcpy(s->ls + 0x4000, IM[o->a].d, IM[o->a].n); memset(TG[s->id] + 0x4000, 0, IM[o->a].n); s->img = o->a; } break;
      case 'L': memcpy(s->ls + o->a, o->d, o->n); memset(TG[s->id] + o->a, 0, o->n); break; case 'R': FW { u32 x; memcpy(&x, o->d + 4 * i, 4); s->r[o->a].w[i] = be(x); } break;
      case 'X': if (getenv("PEEK")) { char *z = getenv("PEEK"); printf("PEEK scene %d processor %d job %d program %d start %x", trial, s->id, s->jobs, s->img, o->a); while (z && *z) { u32 k_ = strtoul(z, &z, 16); if (*z) z++; printf(" %x: %08x", k_, be(*(u32 *)(s->ls + k_))); } printf("\n"); } s->pc = o->a; s->end = 0x3fffc; if (o->n == 4) { memcpy(&s->end, o->d, 4); s->end = be(s->end); } s->running = 1; s->t0 = s->ni; s->limit = (o->b ? o->b : 200) * 1000000ull; return 1;
      case 'J': s->jobs++; break; case 'w': if (flag < o->a) return 2; break; case 'Z': if (s->stall < (int)o->a) { s->stall++; return 1; } s->stall = 0; break;
      case 'Q': { u32 x[4] = { be(o->a), 0, 0, 0 }; (void)x; break; }
      default: die("order", o->k, 0); } s->cop++; return 1; } }
static int pstep(void) { struct op *o; int i, k; if (ppl >= np) return 0; o = &P[ppl]; switch (o->k) { case 'M': cur = 0; memcpy(mem(o->a, o->n), o->d, o->n); broke(o->a, o->n); break; case 'F': flag++; break; case 'Z': if (pwait < o->a) { pwait++; return 1; } pwait = 0; break; case 'W': for (i = k = 0; i < NS; i++) if (o->a >> i & 1) k += S[i].jobs; if (k < (int)o->b) return 2; break; default: die("order", o->k, 1); } ppl++; return 1; }
/* everybody runs until all orders are done. order 0: one after the other, 1: at random, every processor has its own speed */
static void runall(int order) {
    int i, k, n, idle = 0; for (i = 0; i < NS; i++) S[i].weight = order ? 1 + rnd() % 8 * (rnd() % 8) : 1; int pw = 1 + rnd() % 8;
    u32 slow = 4; for (;;) { int alive = 0, did = 0; rounds++; if (mode == 3 && rnd() % 3000 == 0) slow = 4 + rnd() % 30 * (rnd() % 30);      /* mode 3: like 2, but memory is slow for a while: whoever waits for a transfer waits very long, the others go on */
        if (!order) { for (i = 0; i <= NS; i++) { while ((k = i < NS ? step(&S[i]) : pstep()) != 0) { did = 1; if (k == 2) { if (i < NS && S[i].running) { finish(&S[i], 0); continue; } break; } } if (k) alive = 1; } if (!alive) return; if (++idle > 1000) die("nobody goes on", 0, 0); continue; }
        for (i = n = 0; i < NS; i++) n += S[i].weight; n += pw; k = rnd() % n; for (i = 0; i < NS; i++) { k -= S[i].weight; if (k < 0) break; }
        k = i < NS ? step(&S[i]) : pstep(); did = k == 1;
        if (k == 2 && i < NS && S[i].running && (mode == 1 || rnd() % (mode == 3 ? slow : 4) == 0)) { struct spe *s = &S[i]; int j, L[17], m = 0; if (H[({ u32 w; memcpy(&w, s->ls + s->pc, 4); be(w); }) >> 21] == I_WRCH) { j = rnd() % s->nq; if (s->q[j].hold <= (u32)rounds) finish(s, j); } else { for (j = 0; j < s->nq; j++) if (s->wmask >> s->q[j].tag & 1 && s->q[j].hold <= (u32)rounds) L[m++] = j; if (m) finish(s, L[mode == 1 ? m - 1 : rnd() % m]); } did = 1; }
        if (mode >= 2) { static int pr; if (!pr || rnd() % 5000 == 0) pr = 1 + rnd() % 40; if (rnd() % pr == 0) { i = rnd() % NS; if (S[i].nq) did |= progress(&S[i]); } }
        if (!k || !did) { for (i = 0; i < NS; i++) alive |= S[i].running || S[i].cop < S[i].nop; alive |= ppl < np; if (!alive) return; if (++idle > 30000000) die("nobody goes on", 1, 0); } else idle = 0; } }
#include "chip.h"
/* all memory again as it was recorded */
static void fresh(void) { int i; for (i = 0; i < nm; i++) { u32 n = M[i].n, o = M[i].h < 0 ? 0 : M[i].o; if (M[i].b) munmap(M[i].b, n + (o & 4095)); M[i].b = M[i].h < 0 ? mmap(0, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0) : mmap(0, n + (o & 4095), PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_NORESERVE, M[i].h, o & ~4095u); if (M[i].b == MAP_FAILED) { printf("no memory\n"); exit(2); } M[i].p = (u8 *)M[i].b + (o & 4095); } }
/* which draw of B belongs to which draw of A: from the notes of the two drawing jobs (1 = loop over the surfaces of figures, 3 = index commands of a figure, 4 = index commands at all) */
static int docompare(int a, int b, FILE *g) {
    int na = RN[a].n, i, k = 0, bad = 0, ri = 0, rj = 0; u32 *m = malloc(4 * (na + 3)); m[0] = be(a); m[1] = be(b); m[2] = be(na); w4(g, na);
    for (i = 0; i < na; i++) { struct draw *x = &RN[a].d[i], *y = k < RN[b].n ? &RN[b].d[k] : 0; int j = -1; if (y && x->fig == y->fig && x->key == y->key) j = k++; m[3 + i] = j < 0 ? ~0u : be(j | (x->fig < 0 ? 0x40000000 : 0)); if (j < 0 && x->fig < 0) { if (bad < 3) printf("WRONG: rigid draw %d is missing (figures %d %x / %d %x)\n", i, x->fig, x->key, y ? y->fig : -9, y ? y->key : 0); bad++; } w4(g, x->fig); w4(g, x->key); w4(g, j); w4(g, i); }
    if (k != RN[b].n) { printf("WRONG: %d draws of B, only %d belong to A\n", RN[b].n, k); bad = 1; } if (RN[a].lost || RN[b].lost) { printf("WRONG: draws of figures that the chip did not meet: %d / %d\n", RN[a].lost, RN[b].lost); bad = 1; } bad |= compare((u8 *)m, 0); free(m); return bad; }
static u32 rw(FILE *f) { u32 x; if (fread(&x, 4, 1, f) != 1) return 0; return be(x); }
int main(int c, char **v) {
    char nn[300]; u32 a, n, o; FILE *f = fopen(v[1], "r"), *g; int i, act = 15, live = 0; if (!f) return 2; hinit(); fesetround(FE_TOWARDZERO);
    while (fscanf(f, "%299s %x %x %x", nn, &a, &n, &o) == 4) { M[nm].a = a; M[nm].n = n; M[nm].o = o; M[nm].h = nn[0] == '-' ? -1 : open(nn, O_RDONLY); if (nn[0] != '-' && M[nm].h < 0) { printf("%s?\n", nn); return 2; } nm++; } fresh();
    fclose(f); f = fopen(v[2], "rb"); g = fopen(v[3], "wb"); if (!f || !g) return 2; plog = getenv("LOG") ? atoi(getenv("LOG")) + 1 : 0; alarm(getenv("SECS") ? atoi(getenv("SECS")) : 120);
    for (i = 0; i < NS; i++) { u32 j; S[i].ls = aligned_alloc(128, 0x40000); S[i].id = i; S[i].img = -1; for (j = 0; j < 0x40000; j += 4) { u32 x = rnd(); memcpy(S[i].ls + j, &x, 4); } for (j = 0; j < 512; j++) S[i].r[j >> 2].w[j & 3] = rnd(); }
    soft = getenv("SOFT") != 0; if (getenv("OVER")) { char *z = getenv("OVER"); while (*z && nov < 16) { OV[nov++] = strtoul(z, &z, 16); if (*z) z++; } } if (getenv("LATE")) sscanf(getenv("LATE"), "%x,%x", &latea, &lateb); if (getenv("TABLE")) tabl = strtoul(getenv("TABLE"), 0, 16); if (getenv("WATCH")) watch = strtoul(getenv("WATCH"), 0, 16); if (setjmp(jb)) { int z; for (z = 0; z < NS; z++) { S[z].nq = 0; S[z].nop = S[z].cop = 0; S[z].reson = 0; S[z].img = -1; S[z].running = 0; S[z].t0 = S[z].ni; } np = ppl = 0; live = 0; act = 15; free(LG); LG = 0; nlg = clg = ures = 0; LGST = 0; skip = 1; }
    for (;;) { struct op q; int k = fgetc(f); if (k < 0) break; memset(&q, 0, sizeof q); q.k = k; q.a = rw(f); q.b = rw(f); q.n = rw(f); if (q.n) { q.d = malloc(q.n + 1); if (fread(q.d, 1, q.n, f) != q.n) return 2; }
        if (skip) { if (k == 'U') skip = 0; else { u32 z, zn = k == 'D' ? q.b / 4 : k == 'i' ? 64 : k == 'E' ? 5 : k == 'K' || k == 'g' ? 1 : 0; for (z = 0; z < zn; z++) w4(g, 0); if (k == 'K') printf("WRONG: 0 draws the same (left out, the scene ended before)\n"); if (k == 'e') chipfree(q.a); free(q.d); continue; } }
        switch (k) {
        case 'G': rs = q.a * 2654435761u | 1; mode = q.b; break; case 'P': IM[q.a].d = q.d; IM[q.a].n = q.n; IM[q.a].bp = calloc(0x10000, 1); break; case 'B': IM[q.a].bp[(q.b & 0x3ffff) >> 2] = q.b >> 24; break;
        case 'A': act = q.a; live = 1; break; case '!': act = 15; live = 0; break;
        case 'T': runall(q.a); for (i = 0; i < NS; i++) { S[i].nop = S[i].cop = 0; } np = ppl = 0; live = 0; act = 15; flag = pwait = 0; break;
        case 'M': if (!live) { memcpy(mem(q.a, q.n), q.d, q.n); free(q.d); break; } addop(act, q); break;
        case 'S': { u32 j; for (j = 0; j + 4 <= q.b; j += 4) memcpy(mem(q.a + j, 4), q.d, 4); break; }                    /* fill */
        case 'D': fwrite(mem(q.a, q.b), 1, q.b, g); break; case 'd': fwrite(S[q.a >> 20].ls + (q.a & 0x3ffff), 1, q.b, g); break;
        case 'i': { u32 z[8]; for (i = 0; i < NS; i++) { z[0] = be((u32)S[i].ni); z[1] = be((u32)S[i].nd); z[2] = be((u32)S[i].nb); z[3] = be(S[i].jobs); z[4] = be(openend); z[5] = be((u32)rounds); z[6] = z[7] = 0; fwrite(z, 4, 8, g); } break; }
        case 'g': { u32 h = be(nlg), j; fwrite(&h, 4, 1, g); for (i = 0; i < nlg; i++) for (j = 0; j < 7; j++) { u32 x = be(((u32 *)&LG[i])[j]); fwrite(&x, 4, 1, g); } if (q.a) nlg = ures = 0; break; }
        case 'C': chip(q.a, ((u32 *)q.d), q.n / 4); break; case 'K': if (docompare(q.a, q.b, g) && !soft) { fflush(stdout); fclose(g); return 4; } break; case 'U': fresh(); trial++; break; case 'r': if (rest(q.a, q.b, (u32 *)q.d) && !soft) { fflush(stdout); fclose(g); return 4; } break; case 'l': free(LS_[q.a]); LS_[q.a] = LG; NLS[q.a] = nlg; LG = 0; nlg = clg = ures = 0; break; case 'f': LGST = q.b; break; case 'x': IGN[nign++] = q.a; break; case 'c': memset(cntign, 0, sizeof cntign); break; case 'E': chipout(q.a, g); break; case 'e': chipfree(q.a); break;
        default: addop(act, q); } }
    { int h; for (h = 0; h < nht; h++) printf("READS OURS: program %d job %d pc %x reads %x\n", HT[h].img, HT[h].job, HT[h].pc, HT[h].a); }
    fclose(g); if (tabl) printf("  words that arrived in the table: %d, too early: %d, notes read %d\n", nword, nearly, nitem); return 0; }
