/* spu.c: runs one SPE job program of the game inside of ppcrun (plugin).  All transfers go through ppcrun's memory, so changed() / reset() / compare() see them.
   spu_job(r3 = address of the program, r4 = bytes, r5 = address of the job (128 bytes), r6 = address of the worker record, r7 = address of 64 bytes for the results (0 = none))
   returns the answer of the program in r3.  Results: cycles, instructions, cycles waited for transfers, number of gets, puts, atomics, bytes in, bytes out, stop code, stop address.
   spu_log(r3 = path number) switches the list of transfers on: file /tmp/spulog.bin, records of 32 bytes: kind (0 get 1 put 2 atomic read 3 atomic write 4 job start), size, address, instruction address, r0, clock, local address, saved r0 of the frame above */
#define PLUGIN
#include "ppcrun.c"
#include "spudec.h"
#pragma GCC diagnostic ignored "-Wmisleading-indentation"
typedef struct { u8 id, t, a, b, c, pipe, lat; i32 imm; } insn_;                      /* decoded instruction */
static u16 T4[16], T7[128], T8[256], T9[512], T10[1024], T11[2048]; static int ready;
typedef struct { u8 LS_[0x40000]; vr R_[128]; insn_ IN_[0x10000]; u32 loaded_, loadedn_; u64 cyc_, ninst_, waitdma_, rdy_[128]; int lastpipe_; u64 lastcyc_; u32 lastpc_, haddr_, htarget_; u64 htime_;
    u64 tagt_[32], mfcfree_; u32 ch16_, ch17_, ch18_, ch19_, ch20_, tagmask_, atomst_; u64 atomt_; u8 resline_[128]; u32 resea_, ngets_, nputs_, natom_; u64 bin__, bout_; u32 pc_; } ctx;      /* one SPE; several, because jobs wait for other jobs */
static ctx *X, *CX[8]; static u32 regtest;
#define LS (X->LS_)
#define R (X->R_)
#define IN (X->IN_)
#define loaded (X->loaded_)
#define loadedn (X->loadedn_)
#define cyc (X->cyc_)
#define ninst (X->ninst_)
#define waitdma (X->waitdma_)
#define rdy (X->rdy_)
#define lastpipe (X->lastpipe_)
#define lastcyc (X->lastcyc_)
#define lastpc (X->lastpc_)
#define haddr (X->haddr_)
#define htarget (X->htarget_)
#define htime (X->htime_)
#define tagt (X->tagt_)
#define mfcfree (X->mfcfree_)
#define ch16 (X->ch16_)
#define ch17 (X->ch17_)
#define ch18 (X->ch18_)
#define ch19 (X->ch19_)
#define ch20 (X->ch20_)
#define tagmask (X->tagmask_)
#define atomst (X->atomst_)
#define atomt (X->atomt_)
#define resline (X->resline_)
#define resea (X->resea_)
#define ngets (X->ngets_)
#define nputs (X->nputs_)
#define natom (X->natom_)
#define bin_ (X->bin__)
#define bout (X->bout_)
static FILE *lg; static double LAT = 700, ATL = 600, BW = 8;                          /* cycles: transfer latency, atomic latency, bytes per cycle */
static u32 *prof_; static u64 *profc; static u32 profon = 1;
#define REV _mm_set_epi8(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
static inline vr ld(u32 a) { vr v; v.m = _mm_shuffle_epi8(_mm_load_si128((void *)(LS + (a & 0x3fff0))), REV); return v; }
static u32 watch_;
static inline void st(u32 a, vr v) { if (watch_ && (a & 0x3fff0) == watch_) { FILE *f = fopen("@BO3_WSL@/build/wf1/spe_ents/sim/out/watch.txt", "a"); fprintf(f, "%x: %08x %08x %08x %08x\n", lastpc, v.w[3], v.w[2], v.w[1], v.w[0]); fclose(f); } _mm_store_si128((void *)(LS + (a & 0x3fff0)), _mm_shuffle_epi8(v.m, REV)); }
static int warm;                                /* 1 = like the game: the program is not loaded again when the next job has the same one */
static void logit(u32 k, u32 n, u32 ea, u32 pc) { if (lg) { u32 sp = R[1].w[3] & 0x3fff0, q[8] = { k, n, ea, pc, R[0].w[3], (u32)cyc, ch16 & 0x3ffff, 0 }; sp = LS[sp] << 24 | LS[sp + 1] << 16 | LS[sp + 2] << 8 | LS[sp + 3]; if (sp > 0x30000 && sp < 0x3fff0) q[7] = LS[sp + 16] << 24 | LS[sp + 17] << 16 | LS[sp + 18] << 8 | LS[sp + 19]; fwrite(q, 32, 1, lg); } }
static void setup(void)
{
    for (u32 i = 0; i < sizeof idec / sizeof *idec; i++) { u16 *t = idec[i].len == 4 ? T4 : idec[i].len == 7 ? T7 : idec[i].len == 8 ? T8 : idec[i].len == 9 ? T9 : idec[i].len == 10 ? T10 : T11; t[idec[i].op] = idec[i].id; }
    ready = 1; prof_ = calloc(0x10000, 4); profc = calloc(0x10000, 8);
}
static int sx(u32 v, int n) { return (i32)(v << (32 - n)) >> (32 - n); }
static void decode(u32 pc)
{
    u32 w = (u32)LS[pc] << 24 | LS[pc + 1] << 16 | LS[pc + 2] << 8 | LS[pc + 3]; insn_ *s = IN + (pc >> 2); int id; memset(s, 0, sizeof *s);
    s->t = w & 127; s->a = w >> 7 & 127; s->b = w >> 14 & 127; s->pipe = 0; s->lat = 2;
    if ((id = T4[w >> 28])) { s->c = w & 127; s->t = w >> 21 & 127; s->lat = id == I_mpya ? 7 : id == I_selb ? 2 : id == I_shufb ? 4 : 6; s->pipe = id == I_shufb; }
    else if ((id = T7[w >> 25])) { s->imm = w >> 7 & 0x3ffff; if (id == I_hbrr || id == I_hbra) { u32 ro = (w & 127) | (w >> 23 & 3) << 7; s->imm = id == I_hbrr ? (pc + 4 * sx(w >> 7 & 0xffff, 16)) & 0x3fffc : 4 * (w >> 7 & 0xffff) & 0x3fffc; s->c = 0; s->b = 0; s->t = 0; s->a = 0; *(u16 *)&s->t = (u16)((pc >> 2) + sx(ro, 9)); s->pipe = 1; s->lat = 1; } }
    else if ((id = T8[w >> 24])) { s->imm = sx(w >> 14 & 1023, 10); s->pipe = id == I_lqd || id == I_stqd; s->lat = s->pipe ? 6 : id == I_mpyi || id == I_mpyui ? 7 : 2; }
    else if ((id = T9[w >> 23])) { s->imm = w >> 7 & 0xffff; s->lat = 2;
        if (id == I_il) s->imm = sx(s->imm, 16);
        else if (id == I_lqa || id == I_stqa) { s->imm = 4 * s->imm & 0x3fff0; s->pipe = 1; s->lat = 6; }
        else if (id == I_lqr || id == I_stqr) { s->imm = (pc + 4 * sx(s->imm, 16)) & 0x3fff0; s->pipe = 1; s->lat = 6; }
        else if (id == I_br || id == I_brsl || id == I_brz || id == I_brnz || id == I_brhz || id == I_brhnz) { s->imm = (pc + 4 * sx(s->imm, 16)) & 0x3fffc; s->pipe = 1; s->lat = 4; }
        else if (id == I_fsmbi) { s->pipe = 1; s->lat = 4; } }
    else if ((id = T10[w >> 22])) { s->imm = (id == I_cflts || id == I_cfltu ? 173 : 155) - (w >> 14 & 255); s->lat = 7; }
    else if ((id = T11[w >> 21])) { s->imm = sx(w >> 14 & 127, 7);
        switch (id) {
        case I_shli: case I_roti: case I_rotmi: case I_rotmai: case I_shl: case I_rot: case I_rotm: case I_rotma: case I_shlhi: case I_rothmi: case I_rotmahi: s->lat = 4; break;
        case I_fa: case I_fs: case I_fm: s->lat = 6; break;
        case I_mpyh: case I_mpyhh: case I_mpyhhu: case I_mpys: case I_mpyu: case I_fi: case I_fesd: s->lat = 7; break;
        case I_dfs: s->lat = 13; break;
        case I_lqx: case I_stqx: case I_rdch: case I_wrch: case I_rchcnt: s->pipe = 1; s->lat = 6; break;
        case I_hbr: case I_hbrp: { u32 ro = (w & 127) | (w >> 14 & 3) << 7; s->pipe = 1; s->lat = 1; if (w >> 20 & 1) { s->id = I_lnop; return; } s->b = w >> 7 & 127; *(u16 *)&s->t = (u16)((pc >> 2) + sx(ro, 9)); s->imm = 0; break; }      /* t and a together hold the address of the branch */
        case I_cbd: case I_cbx: case I_chd: case I_chx: case I_cwd: case I_cwx: case I_cdd: case I_cdx: case I_frest: case I_frsqest: case I_fsm: case I_gb: case I_gbh: case I_gbb: case I_orx: case I_bi: case I_bisl: case I_biz: case I_binz: case I_bihnz:
        case I_rotqbi: case I_rotqbii: case I_rotqby: case I_rotqbyi: case I_rotqmbi: case I_rotqmbii: case I_rotqmby: case I_rotqmbybi: case I_rotqmbyi: case I_shlqbi: case I_shlqbii: case I_shlqby: case I_shlqbybi: case I_shlqbyi: s->pipe = 1; s->lat = 4; break;
        case I_lnop: case I_dsync: s->pipe = 1; s->lat = 1; break; } }
    s->id = id;
}
static int nsrc(const insn_ *s, int *q)                                                 /* registers an instruction reads */
{
    switch (s->id) {
    case I_nop: case I_lnop: case I_sync: case I_dsync: case I_hbrr: case I_hbra: case I_hbrp: case I_br: case I_brsl: case I_il: case I_ila: case I_ilh: case I_ilhu: case I_fsmbi: case I_lqa: case I_lqr: case I_rdch: case I_rchcnt: case I_stop: return 0;
    case I_hbr: q[0] = s->b; return 1;
    case I_brz: case I_brnz: case I_brhz: case I_brhnz: case I_stqa: case I_stqr: case I_wrch: case I_iohl: q[0] = s->t; return 1;
    case I_biz: case I_binz: case I_bihnz: case I_stqd: q[0] = s->t; q[1] = s->a; return 2;
    case I_stqx: case I_addx: case I_sfx: q[0] = s->a; q[1] = s->b; q[2] = s->t; return 3;
    case I_mpya: case I_selb: case I_shufb: case I_fma: case I_fnms: case I_fms: q[0] = s->a; q[1] = s->b; q[2] = s->c; return 3;
    case I_a: case I_ah: case I_and: case I_andc: case I_bg: case I_cbx: case I_cdx: case I_ceq: case I_ceqb: case I_ceqh: case I_cg: case I_cgt: case I_cgtb: case I_cgth: case I_chx: case I_clgt: case I_clgth: case I_cwx: case I_dfs: case I_fa: case I_fceq: case I_fcgt: case I_fcmgt: case I_fi: case I_fm: case I_fs:
    case I_lqx: case I_mpyh: case I_mpyhh: case I_mpyhhu: case I_mpys: case I_mpyu: case I_nor: case I_nand: case I_eqv: case I_or: case I_orc: case I_rot: case I_rotm: case I_rotma: case I_rotqbi: case I_rotqby: case I_rotqmbi: case I_rotqmby: case I_rotqmbybi: case I_sf: case I_sfh: case I_shl: case I_shlqbi: case I_shlqby: case I_shlqbybi: case I_xor: q[0] = s->a; q[1] = s->b; return 2;
    default: q[0] = s->a; return 1; }
}
static int hasdst(int id) { switch (id) { case I_nop: case I_lnop: case I_sync: case I_dsync: case I_hbr: case I_hbrr: case I_hbra: case I_hbrp: case I_br: case I_brz: case I_brnz: case I_brhz: case I_brhnz: case I_bi: case I_biz: case I_binz: case I_bihnz: case I_stqa: case I_stqr: case I_stqd: case I_stqx: case I_wrch: case I_stop: case I_heqi: return 0; } return 1; }
static void dma1(cpu *C, u32 cmd, u32 ls, u32 ea, u32 n, u32 pc)
{
    static u8 b[0x4000]; if (n > 0x4000) n = 0x4000; if (!n) return;
    if (cmd >= 0x40) { rdblk(C, ea, b, n); for (u32 i = 0; i < n; i++) LS[(ls + i) & 0x3ffff] = b[i]; ngets++; bin_ += n; logit(0, n, ea, pc); for (u32 x = (ls & 0x3ffff) >> 2; x <= ((ls + n - 1) & 0x3ffff) >> 2; x++) IN[x].id = 0; }
    else { for (u32 i = 0; i < n; i++) b[i] = LS[(ls + i) & 0x3ffff]; wrblk(C, ea, b, n); nputs++; bout += n; logit(1, n, ea, pc); }
}
static u32 lcmd, lpc;
/* late mode: a transfer happens only when the program waits for its tag (in random order), the target of a get holds rubbish until then: finds data that is used or changed too early */
static struct { u32 cmd, ls, ea, n, tag, pc; } pend[512]; static int npend, late; static u32 rnd = 12345;
static void do1(cpu *C, u32 cmd, u32 ls_, u32 ea_, u32 n_, u32 pc)
{
    if (cmd & 4) { u32 ls = ls_, l = ea_ & 0x3fff8, e = l + (n_ & 0x7fff); for (; l < e; l += 8) { u32 n = (LS[l + 2] << 8 | LS[l + 3]) & 0x7fff, ea = (u32)LS[l + 4] << 24 | LS[l + 5] << 16 | LS[l + 6] << 8 | LS[l + 7]; ls = (ls & ~15u) | (ea & 15); dma1(C, cmd & 0x40, ls, ea, n, pc); ls += (n + 15) & ~15u; } }
    else dma1(C, cmd, ls_, ea_, n_ & 0x7fff, pc);
}
static void finish(cpu *C, u32 mask, int inorder)
{
    for (;;) {
        int k = 0, i, w[512]; for (i = 0; i < npend; i++) if (mask >> pend[i].tag & 1) w[k++] = i;
        if (!k) return; rnd = rnd * 1664525u + 1013904223u; i = w[inorder ? 0 : (rnd >> 8) % k]; do1(C, pend[i].cmd, pend[i].ls, pend[i].ea, pend[i].n, pend[i].pc); memmove(pend + i, pend + i + 1, (npend - i - 1) * sizeof *pend); npend--;
    }
}
static int mfc(cpu *C, u32 cmd, u32 pc)
{
    lcmd = cmd; lpc = pc;
    if (late && ((cmd & 0xf0) == 0x40 || (cmd & 0xf0) == 0x20)) {
        if (cmd & 3) finish(C, 1u << (ch20 & 31), 1);                                     /* fence, barrier */
        if (npend >= 512) { snprintf(C->msg, sizeof C->msg, "spu: too many transfers at %x", pc); return -1; }
        pend[npend].cmd = cmd & 0xff; pend[npend].ls = ch16; pend[npend].ea = ch18; pend[npend].n = ch19; pend[npend].tag = ch20 & 31; pend[npend].pc = pc; npend++;
        if ((cmd & 0xf4) == 0x40) memset(LS + (ch16 & 0x3ffff), 0xdb, ch19 & 0x7fff);
        tagt[ch20 & 31] = cyc + LAT; return 0;
    }
    double t = cyc > mfcfree ? cyc : mfcfree; cmd &= 0xff;
    if (cmd == 0xd0) { rdblk(C, ch18 & ~127u, resline, 128); for (int i = 0; i < 128; i++) LS[(ch16 & 0x3ff80) + i] = resline[i]; resea = ch18 & ~127u; atomst = 4; atomt = cyc + ATL; natom++; logit(2, 128, ch18, pc); }
    else if (cmd == 0xb4) { u8 b[128]; rdblk(C, ch18 & ~127u, b, 128); atomst = 1; if (resea == (ch18 & ~127u) && !memcmp(b, resline, 128)) { memcpy(b, LS + (ch16 & 0x3ff80), 128); wrblk(C, resea, b, 128); atomst = 0; logit(3, 128, ch18, pc); } resea = 0; atomt = cyc + ATL * .7; natom++; }
    else if (cmd == 0xb0 || cmd == 0xb8) { u8 b[128]; memcpy(b, LS + (ch16 & 0x3ff80), 128); wrblk(C, ch18 & ~127u, b, 128); atomst = 2; atomt = cyc + ATL * .7; natom++; logit(3, 128, ch18, pc); if (cmd == 0xb8) tagt[ch20 & 31] = atomt; }
    else if ((cmd & 0xf4) == 0x40 || (cmd & 0xf4) == 0x20) { dma1(C, cmd, ch16, ch18, ch19 & 0x7fff, pc); mfcfree = t + (ch19 & 0x7fff) / BW; tagt[ch20 & 31] = t + LAT + (ch19 & 0x7fff) / BW; }
    else if ((cmd & 0xf4) == 0x44 || (cmd & 0xf4) == 0x24) { u32 ls = ch16, l = ch18 & 0x3fff8, e = l + (ch19 & 0x7fff); for (; l < e; l += 8) { u32 n = (LS[l + 2] << 8 | LS[l + 3]) & 0x7fff, ea = (u32)LS[l + 4] << 24 | LS[l + 5] << 16 | LS[l + 6] << 8 | LS[l + 7]; ls = (ls & ~15u) | (ea & 15); dma1(C, cmd & 0x40, ls, ea, n, pc); ls += (n + 15) & ~15u; t += n / BW + 20; } mfcfree = t; tagt[ch20 & 31] = t + LAT; }
    else if (cmd == 0xc0 || cmd == 0xc8 || cmd == 0xcc) ;
    else { snprintf(C->msg, sizeof C->msg, "spu: unknown transfer command %x at %x", cmd, pc); return -1; }
    return 0;
}
static inline u128 qshl(u128 q, u32 n) { return n > 127 ? 0 : q << n; }
static inline u128 qshr(u128 q, u32 n) { return n > 127 ? 0 : q >> n; }
static inline u128 qrol(u128 q, u32 n) { n &= 127; return n ? q << n | q >> (128 - n) : q; }
static inline vr ins(u32 a, int n) { vr v; int o = a & 15 & ~(n - 1); for (int i = 0; i < 16; i++) v.b[15 - i] = 16 + i; for (int i = 0; i < n; i++) v.b[15 - o - i] = (n == 1 ? 3 : n == 2 ? 2 : 0) + i; return v; }
static inline __m128i shuf(__m128i a, __m128i b, __m128i c)
{
    __m128i x = _mm_and_si128(_mm_xor_si128(c, _mm_set1_epi8(15)), _mm_set1_epi8(15)), r = _mm_blendv_epi8(_mm_shuffle_epi8(a, x), _mm_shuffle_epi8(b, x), _mm_slli_epi16(c, 3));      /* bit 4 -> bit 7 of each byte */
    __m128i s = _mm_blendv_epi8(_mm_setzero_si128(), _mm_blendv_epi8(_mm_set1_epi8(-1), _mm_set1_epi8(-128), _mm_slli_epi16(c, 2)), _mm_slli_epi16(c, 1));
    return _mm_blendv_epi8(r, s, c);
}
#define FW for (int i = 0; i < 4; i++)
#define FH for (int i = 0; i < 8; i++)
#define FB for (int i = 0; i < 16; i++)
#define P(x) ((x).w[3])
#define RZ 0xffc0                                                                     /* towards zero, small numbers = 0, no traps */
int spu_job(cpu *C)
{
    if (!ready) setup();
    u32 prog = C->r[3], pn = C->r[4], job = C->r[5], wk = C->r[6], out = C->r[7], no = C->r[10] & 7, pc; vr Z; Z.m = _mm_setzero_si128(); if (!CX[no]) { CX[no] = aligned_alloc(64, (sizeof(ctx) + 63) & ~63ul); memset(CX[no], 0, sizeof(ctx)); } X = CX[no];
    if (!prog) { pc = X->pc_; resea = 0; goto go; }
    static u8 buf[0x40000]; memset(LS, 0, 0x4000); if (!warm) memset(LS + 0x3a000, 0, 0x6000);
    rdblk(C, prog, buf, pn); if (loaded != prog || loadedn != pn || memcmp(LS + 0x4000, buf, 0x400)) { memcpy(LS + 0x4000, buf, pn); memset(IN, 0, sizeof IN); loaded = prog; loadedn = pn; } else if (!warm) { memcpy(LS + 0x4000, buf, pn); }
    if (wk) { u8 b[640]; rdblk(C, wk, b, 160); memcpy(LS + 0x3e00, b, 160); u32 g = (u32)b[0] << 24 | b[1] << 16 | b[2] << 8 | b[3]; rdblk(C, g, b, 640); memcpy(LS + 0x3800, b, 640); static const u8 h[20] = { 0, 0, 0x38, 0, 0, 0, 0, 0, 0, 0, 0x40, 0, 0, 3, 0xe0, 0, 0, 0, 0, 0 }; memcpy(LS + 0x3e00, h, 4); memcpy(LS + 0x3e08, h + 8, 12); }
    rdblk(C, job, LS + 0x3f80, 128); { u32 q[8] = { 0, C->r[8], 0, 31, 0, 0, 0, C->r[9] }; for (int i = 0; i < 32; i++) LS[0x1c0 + i] = q[i >> 2] >> (24 - 8 * (i & 3)); }      /* what the SPURS kernel keeps there: its record, number of the SPE, tag, number of the workload */
    FW ; memset(R, 0, sizeof R); FW R[1].w[i] = 0x3fc00; { vr v = Z; st(0x3fc00, v); st(0x3fc10, v); } P(R[0]) = 0x3fff0; pc = 0x4000; if (regtest) for (int q = 2; q < 128; q++) FW R[q].w[i] = 0x7fc0de00u + q * 0x01010001u + i;      /* rubbish in every register, like after another job */
    cyc = ninst = waitdma = 0; memset(rdy, 0, sizeof rdy); lastpipe = 1; lastcyc = 0; haddr = ~0u; memset(tagt, 0, sizeof tagt); mfcfree = 0; ngets = nputs = natom = 0; bin_ = bout = 0; resea = 0; ch17 = 0; logit(4, pn, prog, job);
go:;
    u32 old = _mm_getcsr(); _mm_setcsr(RZ); int why = 0;
    for (;;) {
        if (pc == 0x3fff0) break;
        insn_ *s = IN + (pc >> 2); if (!s->id) { decode(pc); if (!s->id) { why = 1; snprintf(C->msg, sizeof C->msg, "spu: unknown instruction %02x%02x%02x%02x at %x", LS[pc], LS[pc + 1], LS[pc + 2], LS[pc + 3], pc); break; } }
        /* time of the start of this instruction */
        { int q[3], n = nsrc(s, q); u64 t = cyc; for (int k = 0; k < n; k++) if (rdy[q[k]] > t) t = rdy[q[k]];
          if (!(lastpipe == 0 && s->pipe == 1 && (pc & 7) == 4 && t <= lastcyc)) { if (t <= lastcyc && ninst) t = lastcyc + 1; } else t = lastcyc;
          profc[pc >> 2] += t - lastcyc; prof_[pc >> 2] += profon; cyc = t; lastcyc = t; lastpipe = s->pipe; if (hasdst(s->id)) rdy[s->t] = t + s->lat; ninst++; lastpc = pc; }
        if (ninst > 400000000) { why = 2; snprintf(C->msg, sizeof C->msg, "spu: too long, at %x", pc); break; }
        u32 nx = pc + 4; vr *T = R + s->t; const vr A = R[s->a], B = R[s->b]; vr v; int I = s->imm; u32 n; int taken = 0;
        switch (s->id) {
        case I_nop: case I_lnop: case I_sync: case I_dsync: case I_hbrp: break;
        case I_hbr: haddr = *(u16 *)&s->t << 2; htarget = P(B) & 0x3fffc; htime = cyc; break;
        case I_hbrr: case I_hbra: haddr = *(u16 *)&s->t << 2; htarget = I; htime = cyc; break;
        case I_a: T->m = _mm_add_epi32(A.m, B.m); break;
        case I_ai: T->m = _mm_add_epi32(A.m, _mm_set1_epi32(I)); break;
        case I_ah: T->m = _mm_add_epi16(A.m, B.m); break;
        case I_ahi: T->m = _mm_add_epi16(A.m, _mm_set1_epi16(I)); break;
        case I_sf: T->m = _mm_sub_epi32(B.m, A.m); break;
        case I_sfi: T->m = _mm_sub_epi32(_mm_set1_epi32(I), A.m); break;
        case I_sfh: T->m = _mm_sub_epi16(B.m, A.m); break;
        case I_sfhi: T->m = _mm_sub_epi16(_mm_set1_epi16(I), A.m); break;
        case I_addx: FW T->w[i] = A.w[i] + B.w[i] + (T->w[i] & 1); break;
        case I_sfx: FW T->w[i] = B.w[i] - A.w[i] - 1 + (T->w[i] & 1); break;
        case I_cg: FW T->w[i] = (u32)(((u64)A.w[i] + B.w[i]) >> 32); break;
        case I_bg: FW T->w[i] = B.w[i] >= A.w[i]; break;
        case I_and: T->m = _mm_and_si128(A.m, B.m); break;
        case I_andc: T->m = _mm_andnot_si128(B.m, A.m); break;
        case I_andi: T->m = _mm_and_si128(A.m, _mm_set1_epi32(I)); break;
        case I_andhi: T->m = _mm_and_si128(A.m, _mm_set1_epi16(I)); break;
        case I_andbi: T->m = _mm_and_si128(A.m, _mm_set1_epi8(I)); break;
        case I_or: T->m = _mm_or_si128(A.m, B.m); break;
        case I_orc: T->m = _mm_or_si128(A.m, _mm_xor_si128(B.m, _mm_set1_epi32(-1))); break;
        case I_ori: T->m = _mm_or_si128(A.m, _mm_set1_epi32(I)); break;
        case I_orhi: T->m = _mm_or_si128(A.m, _mm_set1_epi16(I)); break;
        case I_orbi: T->m = _mm_or_si128(A.m, _mm_set1_epi8(I)); break;
        case I_nand: T->m = _mm_xor_si128(_mm_and_si128(A.m, B.m), _mm_set1_epi32(-1)); break;
        case I_eqv: T->m = _mm_xor_si128(_mm_xor_si128(A.m, B.m), _mm_set1_epi32(-1)); break;
        case I_gbh: n = 0; FH n |= (A.b[2 * i] & 1) << i; *T = Z; P(*T) = n; break;
        case I_gbb: n = 0; FB n |= (A.b[i] & 1) << i; *T = Z; P(*T) = n; break;
        case I_nor: T->m = _mm_xor_si128(_mm_or_si128(A.m, B.m), _mm_set1_epi32(-1)); break;
        case I_xor: T->m = _mm_xor_si128(A.m, B.m); break;
        case I_xori: T->m = _mm_xor_si128(A.m, _mm_set1_epi32(I)); break;
        case I_xorbi: T->m = _mm_xor_si128(A.m, _mm_set1_epi8(I)); break;
        case I_orx: v = Z; P(v) = A.w[0] | A.w[1] | A.w[2] | A.w[3]; *T = v; break;
        case I_selb: T->m = _mm_or_si128(_mm_and_si128(R[s->c].m, B.m), _mm_andnot_si128(R[s->c].m, A.m)); break;
        case I_shufb: T->m = shuf(A.m, B.m, R[s->c].m); break;
        case I_il: case I_ila: T->m = _mm_set1_epi32(I); break;
        case I_ilh: T->m = _mm_set1_epi16(I); break;
        case I_ilhu: T->m = _mm_set1_epi32((u32)I << 16); break;
        case I_iohl: T->m = _mm_or_si128(T->m, _mm_set1_epi32(I)); break;
        case I_fsmbi: FB T->b[i] = -(I >> i & 1); break;
        case I_fsm: n = P(A); FW T->w[i] = -(n >> i & 1); break;
        case I_gb: n = (A.w[0] & 1) | (A.w[1] & 1) << 1 | (A.w[2] & 1) << 2 | (A.w[3] & 1) << 3; *T = Z; P(*T) = n; break;
        case I_clz: FW T->w[i] = A.w[i] ? __builtin_clz(A.w[i]) : 32; break;
        case I_xsbh: FH v.sh[i] = (i8)A.h[i]; *T = v; break;
        case I_xshw: FW v.sw[i] = (i16)A.w[i]; *T = v; break;
        case I_xswd: v.d[0] = (i64)(i32)A.d[0]; v.d[1] = (i64)(i32)A.d[1]; *T = v; break;
        case I_ceq: T->m = _mm_cmpeq_epi32(A.m, B.m); break;
        case I_ceqi: T->m = _mm_cmpeq_epi32(A.m, _mm_set1_epi32(I)); break;
        case I_ceqh: T->m = _mm_cmpeq_epi16(A.m, B.m); break;
        case I_ceqhi: T->m = _mm_cmpeq_epi16(A.m, _mm_set1_epi16(I)); break;
        case I_ceqb: T->m = _mm_cmpeq_epi8(A.m, B.m); break;
        case I_ceqbi: T->m = _mm_cmpeq_epi8(A.m, _mm_set1_epi8(I)); break;
        case I_cgt: T->m = _mm_cmpgt_epi32(A.m, B.m); break;
        case I_cgti: T->m = _mm_cmpgt_epi32(A.m, _mm_set1_epi32(I)); break;
        case I_cgth: T->m = _mm_cmpgt_epi16(A.m, B.m); break;
        case I_cgthi: T->m = _mm_cmpgt_epi16(A.m, _mm_set1_epi16(I)); break;
        case I_cgtb: T->m = _mm_cmpgt_epi8(A.m, B.m); break;
        case I_cgtbi: T->m = _mm_cmpgt_epi8(A.m, _mm_set1_epi8(I)); break;
        case I_clgt: FW T->w[i] = -(A.w[i] > B.w[i]); break;
        case I_clgti: FW v.w[i] = -(A.w[i] > (u32)I); *T = v; break;
        case I_clgth: FH v.h[i] = -(A.h[i] > B.h[i]); *T = v; break;
        case I_clgthi: FH v.h[i] = -(A.h[i] > (u16)I); *T = v; break;
        case I_clgtbi: FB v.b[i] = -(A.b[i] > (u8)I); *T = v; break;
        case I_shl: FW { n = B.w[i] & 63; v.w[i] = n > 31 ? 0 : A.w[i] << n; } *T = v; break;
        case I_shli: n = I & 63; FW v.w[i] = n > 31 ? 0 : A.w[i] << n; *T = v; break;
        case I_shlhi: n = I & 31; FH v.h[i] = n > 15 ? 0 : A.h[i] << n; *T = v; break;
        case I_rot: FW { n = B.w[i] & 31; v.w[i] = n ? A.w[i] << n | A.w[i] >> (32 - n) : A.w[i]; } *T = v; break;
        case I_roti: n = I & 31; FW v.w[i] = n ? A.w[i] << n | A.w[i] >> (32 - n) : A.w[i]; *T = v; break;
        case I_rotm: FW { n = -B.w[i] & 63; v.w[i] = n > 31 ? 0 : A.w[i] >> n; } *T = v; break;
        case I_rotmi: n = -I & 63; FW v.w[i] = n > 31 ? 0 : A.w[i] >> n; *T = v; break;
        case I_rotma: FW { n = -B.w[i] & 63; v.sw[i] = A.sw[i] >> (n > 31 ? 31 : n); } *T = v; break;
        case I_rotmai: n = -I & 63; FW v.sw[i] = A.sw[i] >> (n > 31 ? 31 : n); *T = v; break;
        case I_rothmi: n = -I & 31; FH v.h[i] = n > 15 ? 0 : A.h[i] >> n; *T = v; break;
        case I_rotmahi: n = -I & 31; FH v.sh[i] = A.sh[i] >> (n > 15 ? 15 : n); *T = v; break;
        case I_shlqbyi: T->q = qshl(A.q, 8 * (I & 31)); break;
        case I_shlqby: T->q = qshl(A.q, 8 * (P(B) & 31)); break;
        case I_shlqbybi: T->q = qshl(A.q, 8 * (P(B) >> 3 & 31)); break;
        case I_shlqbii: T->q = A.q << (I & 7); break;
        case I_shlqbi: T->q = A.q << (P(B) & 7); break;
        case I_rotqbyi: T->q = qrol(A.q, 8 * (I & 15)); break;
        case I_rotqby: T->q = qrol(A.q, 8 * (P(B) & 15)); break;
        case I_rotqbii: T->q = qrol(A.q, I & 7); break;
        case I_rotqbi: T->q = qrol(A.q, P(B) & 7); break;
        case I_rotqmbyi: T->q = qshr(A.q, 8 * (-I & 31)); break;
        case I_rotqmby: T->q = qshr(A.q, 8 * (-P(B) & 31)); break;
        case I_rotqmbybi: T->q = qshr(A.q, 8 * (-(P(B) >> 3) & 31)); break;
        case I_rotqmbii: T->q = A.q >> (-I & 7); break;
        case I_rotqmbi: T->q = A.q >> (-P(B) & 7); break;
        case I_mpyi: FW v.sw[i] = (i32)(i16)A.w[i] * I; *T = v; break;
        case I_mpyui: FW v.w[i] = (A.w[i] & 0xffff) * (u32)(I & 0xffff); *T = v; break;
        case I_mpyu: FW v.w[i] = (A.w[i] & 0xffff) * (B.w[i] & 0xffff); *T = v; break;
        case I_mpyh: FW v.w[i] = (A.w[i] >> 16) * (B.w[i] & 0xffff) << 16; *T = v; break;
        case I_mpyhh: FW v.sw[i] = (A.sw[i] >> 16) * (B.sw[i] >> 16); *T = v; break;
        case I_mpyhhu: FW v.w[i] = (A.w[i] >> 16) * (B.w[i] >> 16); *T = v; break;
        case I_mpys: FW v.sw[i] = ((i32)(i16)A.w[i] * (i16)B.w[i]) >> 16; *T = v; break;
        case I_mpya: { const vr c = R[s->c]; FW v.sw[i] = (i32)(i16)A.w[i] * (i16)B.w[i] + c.sw[i]; *T = v; break; }
        case I_fa: T->f = _mm_add_ps(A.f, B.f); break;
        case I_fs: T->f = _mm_sub_ps(A.f, B.f); break;
        case I_fm: T->f = _mm_mul_ps(A.f, B.f); break;
        case I_fma: T->f = _mm_fmadd_ps(A.f, B.f, R[s->c].f); break;
        case I_fnms: T->f = _mm_fnmadd_ps(A.f, B.f, R[s->c].f); break;
        case I_fms: T->f = _mm_fmsub_ps(A.f, B.f, R[s->c].f); break;
        case I_fcgt: T->f = _mm_cmpgt_ps(A.f, B.f); break;
        case I_fceq: T->f = _mm_cmpeq_ps(A.f, B.f); break;
        case I_fcmgt: { const __m128 m = _mm_castsi128_ps(_mm_set1_epi32(0x7fffffff)); T->f = _mm_cmpgt_ps(_mm_and_ps(A.f, m), _mm_and_ps(B.f, m)); break; }
        case I_frest: FW v.s[i] = A.s[i] ? 1.f / A.s[i] : 0; *T = v; break;                              /* already the finished value, fi hands it on */
        case I_frsqest: FW { float q = fabsf(A.s[i]); v.s[i] = q ? 1.f / sqrtf(q) : 0; } *T = v; break;
        case I_fi: *T = B; break;
        case I_fesd: { __m128d q = _mm_set_pd(A.s[3], A.s[1]); _mm_storeu_pd((double *)&v, q); *T = v; break; }
        case I_dfs: { _mm_setcsr(0x1f80); __m128d q = _mm_sub_pd(_mm_castsi128_pd(A.m), _mm_castsi128_pd(B.m)); _mm_setcsr(RZ); T->m = _mm_castpd_si128(q); break; }
        case I_csflt: FW v.s[i] = (float)A.sw[i]; { float k = ldexpf(1, -I); FW v.s[i] *= k; } *T = v; break;
        case I_cuflt: FW v.s[i] = (float)A.w[i]; { float k = ldexpf(1, -I); FW v.s[i] *= k; } *T = v; break;
        case I_cflts: { float k = ldexpf(1, I); FW { double q = (double)A.s[i] * k; v.sw[i] = q >= 2147483647. ? 0x7fffffff : q <= -2147483648. ? (i32)0x80000000 : (i32)q; } *T = v; break; }
        case I_cfltu: { float k = ldexpf(1, I); FW { double q = (double)A.s[i] * k; v.w[i] = q >= 4294967295. ? ~0u : q <= 0 ? 0 : (u32)q; } *T = v; break; }
        case I_cbd: *T = ins(P(A) + I, 1); break; case I_chd: *T = ins(P(A) + I, 2); break; case I_cwd: *T = ins(P(A) + I, 4); break; case I_cdd: *T = ins(P(A) + I, 8); break;
        case I_cbx: *T = ins(P(A) + P(B), 1); break; case I_chx: *T = ins(P(A) + P(B), 2); break; case I_cwx: *T = ins(P(A) + P(B), 4); break; case I_cdx: *T = ins(P(A) + P(B), 8); break;
        case I_lqd: *T = ld(P(A) + 16 * I); break;
        case I_lqx: *T = ld(P(A) + P(B)); break;
        case I_lqa: case I_lqr: *T = ld(I); break;
        case I_stqd: st(P(A) + 16 * I, *T); break;
        case I_stqx: st(P(A) + P(B), *T); break;
        case I_stqa: case I_stqr: st(I, *T); break;
        case I_br: nx = I; taken = 1; break;
        case I_brsl: v = Z; P(v) = pc + 4; *T = v; nx = I; taken = 1; break;
        case I_brz: if (!P(*T)) { nx = I; taken = 1; } break;
        case I_brnz: if (P(*T)) { nx = I; taken = 1; } break;
        case I_brhz: if (!(P(*T) & 0xffff)) { nx = I; taken = 1; } break;
        case I_brhnz: if (P(*T) & 0xffff) { nx = I; taken = 1; } break;
        case I_bi: nx = P(A) & 0x3fffc; taken = 1; break;
        case I_bisl: nx = P(A) & 0x3fffc; v = Z; P(v) = pc + 4; *T = v; taken = 1; break;
        case I_biz: if (!P(*T)) { nx = P(A) & 0x3fffc; taken = 1; } break;
        case I_binz: if (P(*T)) { nx = P(A) & 0x3fffc; taken = 1; } break;
        case I_bihnz: if (P(*T) & 0xffff) { nx = P(A) & 0x3fffc; taken = 1; } break;
        case I_heqi: if (P(A) == (u32)I) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (heqi) at %x", pc); } break;
        case I_stop: why = 4; snprintf(C->msg, sizeof C->msg, "spu: stop at %x", pc); break;
        case I_wrch: n = P(*T);
            switch (s->a) { case 16: ch16 = n; break; case 17: ch17 = n; if (n) { why = 5; snprintf(C->msg, sizeof C->msg, "spu: upper address %x at %x", n, pc); } break; case 18: ch18 = n; break; case 19: ch19 = n; break; case 20: ch20 = n; break;
            case 21: if (mfc(C, n, pc) < 0) why = 6; break; case 22: tagmask = n; break; case 23: case 0: case 1: case 2: case 28: break; default: why = 7; snprintf(C->msg, sizeof C->msg, "spu: wrch %d at %x", s->a, pc); } break;
        case I_rdch: v = Z;
            switch (s->a) { case 8: P(v) = ~(u32)(cyc / 40); break; case 11: break; case 24: { u64 t = 0; if (npend) finish(C, tagmask, 0); for (int i = 0; i < 32; i++) if (tagmask >> i & 1 && tagt[i] > t) t = tagt[i]; if (t > cyc) { waitdma += t - cyc; cyc = t; lastcyc = t; } P(v) = tagmask; break; }
            case 27: if (atomt > cyc) { waitdma += atomt - cyc; cyc = lastcyc = atomt; } P(v) = atomst; break; case 0: P(v) = 0x400; cyc += 2000; X->pc_ = nx; why = 100; break;
            default: why = 8; snprintf(C->msg, sizeof C->msg, "spu: rdch %d at %x", s->a, pc); } *T = v; break;
        case I_rchcnt: *T = Z; P(*T) = s->a == 0 ? 0 : 1; break;
        default: why = 9; snprintf(C->msg, sizeof C->msg, "spu: %s is not built, at %x", iname[s->id], pc); }
        if (why) break;
        /* branches: right hint = free (15 cycles after the hint), taken without a hint or hinted wrongly = 18 cycles */
        if (haddr == pc) { if (taken && nx == htarget) { if (cyc < htime + 15) cyc = htime + 15; lastpipe = 1; } else { cyc += 18; lastpipe = 1; } haddr = ~0u; } else if (taken) { cyc += 18; lastpipe = 1; }
        if (cyc >> 40) { why = 55; snprintf(C->msg, sizeof C->msg, "spu: clock %llx at %x %s lat %d ch %d; atomt %llx mfcfree %llx tag %llx", (unsigned long long)cyc, pc, iname[s->id], s->lat, s->a, (unsigned long long)atomt, (unsigned long long)mfcfree, (unsigned long long)tagt[ch20 & 31]); break; }
        pc = nx;
    }
    _mm_setcsr(old);
    if (!why && regtest) for (int q = 80; q < 128 && !why; q++) FW if (R[q].w[i] != 0x7fc0de00u + q * 0x01010001u + i) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: register %d is not what it was at the start", q); break; }
    if (!why && regtest && R[1].w[3] != 0x3fc00) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: stack pointer %x at the end", R[1].w[3]); }
    if (!why && npend) { snprintf(C->msg, sizeof C->msg, "spu: %d transfers still run at the end of the job, the first from %x", npend, pend[0].pc); npend = 0; return -1; }
    if (out) { u64 x[10] = { cyc, ninst, waitdma, ngets, nputs, natom, bin_, bout, why, lastpc }; for (int i = 0; i < 10; i++) wrmem(C, out + 8 * i, 8, x[i]); }
    if (why == 100) { C->r[3] = 0x59494c44; return 0; }                              /* the program sleeps until the line it watches changes: others first, then again with r3 = 0 */
    if (why) return -1;
    C->r[3] = P(R[3]); return 0;
}
int spu_opt(cpu *C)                                                                   /* r3: 1 = list on, 2 = list off, 3 = latencies r4 r5, bytes per cycle r6, 4 = profile to /tmp/spuprof.txt and clear it */
{
    if (!ready) setup();
    if (C->r[3] == 1) { if (lg) fclose(lg); lg = fopen("@BO3_WSL@/build/wf1/spe_ents/sim/out/spulog.bin", "wb"); } else if (C->r[3] == 2) { if (lg) fclose(lg); lg = 0; } else if (C->r[3] == 3) { LAT = C->r[4]; ATL = C->r[5]; BW = C->r[6]; }
    else if (C->r[3] == 5) { char *b = C->msg; int n = snprintf(b, sizeof C->msg, "last command %x at %x: ls %x ea %x size %x tag %x r0 %x r1 %x r2 %x last %x; r80.. ", lcmd, lpc, ch16, ch18, ch19, ch20, R[0].w[3], R[1].w[3], R[2].w[3], lastpc); for (int i = 80; i < 90; i++) n += snprintf(b + n, sizeof C->msg - n, "%x ", R[i].w[3]); return -1; }
    else if (C->r[3] == 11) { profon = C->r[4]; return 0; }
    else if (C->r[3] == 10) { late = C->r[4]; if (C->r[5]) rnd = C->r[5]; npend = 0; return 0; }
    else if (C->r[3] == 6) { warm = C->r[4]; return 0; }
    else if (C->r[3] == 7) { X = CX[0]; memset(LS + C->r[4], 0xa5, C->r[5] - C->r[4]); return 0; }                  /* room test: fill, later look for the first / last touched byte */
    else if (C->r[3] == 12) { for (int k = 0; k < 2; k++) if ((X = CX[k])) memset(LS + C->r[4], C->r[6], C->r[5] - C->r[4]); return 0; }      /* the same filling for both programs: what the job before left on the stack */
    else if (C->r[3] == 14) { watch_ = C->r[4]; return 0; }                                     /* every store to this quadword is written to out/watch.txt */
    else if (C->r[3] == 13) { regtest = C->r[4]; return 0; }                                    /* registers full of rubbish at the start, 80 to 127 and the stack pointer must be the same at the end */
    else if (C->r[3] == 8) { u32 a = C->r[4], e = C->r[5]; X = CX[0]; while (a < e && LS[a] == 0xa5) a++; C->r[3] = a; return 0; }
    else if (C->r[3] == 9) { u32 a = C->r[4], e = C->r[5]; X = CX[0]; while (e > a && LS[e - 1] == 0xa5) e--; C->r[3] = e; return 0; }
    else if (C->r[3] == 4) { FILE *f = fopen("@BO3_WSL@/build/wf1/spe_ents/sim/out/spuprof.txt", "w"); for (u32 i = 0; i < 0x10000; i++) if (prof_[i]) fprintf(f, "%x %u %llu\n", 4 * i, prof_[i], (unsigned long long)profc[i]); fclose(f); memset(prof_, 0, 0x40000); memset(profc, 0, 0x80000); }
    return 0;
}
