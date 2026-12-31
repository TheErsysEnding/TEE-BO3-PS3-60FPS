/* spu.c: runs one SPE job program of the game inside of ppcrun (plugin).  All transfers go through ppcrun's memory, so changed() / reset() / compare() see them.
   spu_job(r3 = address of the program, r4 = bytes, r5 = address of the job (128 bytes), r6 = address of the worker record, r7 = address of 64 bytes for the results (0 = none))
   returns the answer of the program in r3.  Results: cycles, instructions, cycles waited for transfers, number of gets, puts, atomics, bytes in, bytes out, stop code, stop address.
   spu_log(r3 = path number) switches the list of transfers on: file /tmp/spulog.bin, records of 16 bytes: kind (0 get 1 put 2 atomic read 3 atomic write 4 job start), size, address, instruction address */
#define PLUGIN
#include "ppcrun.c"
#include "spudec.h"
#pragma GCC diagnostic ignored "-Wmisleading-indentation"
typedef struct { u8 id, t, a, b, c, pipe, lat; i32 imm; } insn_;                      /* decoded instruction */
static u16 T4[16], T7[128], T8[256], T9[512], T10[1024], T11[2048]; static int ready;
typedef struct { u8 LS_[0x40000]; vr R_[128]; insn_ IN_[0x10000]; u32 loaded_, loadedn_; u64 cyc_, ninst_, waitdma_, rdy_[128]; int lastpipe_; u64 lastcyc_; u32 lastpc_, haddr_, htarget_; u64 htime_;
    u64 tagt_[32], mfcfree_; u32 ch16_, ch17_, ch18_, ch19_, ch20_, tagmask_, atomst_; u64 atomt_; u8 resline_[128]; u32 resea_, ngets_, nputs_, natom_; u64 bin__, bout_; u32 pc_, no_, prog_; u64 end_; } ctx;      /* one SPE; several, because jobs wait for other jobs */
static ctx *X, *CX[8];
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
static FILE *lg, *dmpf; static u32 dmppc = ~0u; static double LAT = 700, ATL = 600, BW = 8;                          /* cycles: transfer latency, atomic latency, bytes per cycle */
static int profon = 1; static u32 *prof_; static u64 *profc, *profw;
static u32 mode_, modeall, mprog[8]; static double slice_; static u32 trpc[8]; static int ntr; static FILE *trf; static u32 rnd_ = 12345;     /* mode_: 1 the program is not loaded again when the same one ran before on this SPE, 2 late transfers, 4 garbage in the free local store and in the registers, 8 profile and time without 'late' */
static inline u32 rnd(void) { rnd_ ^= rnd_ << 13; rnd_ ^= rnd_ >> 17; rnd_ ^= rnd_ << 5; return rnd_; }
static u32 gar_ = 1, seed0 = 1, njob_; static inline u32 grnd(void) { gar_ ^= gar_ << 13; gar_ ^= gar_ >> 17; gar_ ^= gar_ << 5; return gar_; }      /* garbage: depends only on the seed and the number of the job, so that two versions of a program see the same */
typedef struct { u32 cmd, ls, ea, n, tag, pc, lr; u8 *data; } pend_;                  /* transfer that is still under way */
static pend_ pq[8][64]; static int npq[8];
static struct { u32 tag, dat, n, ways, pc[8], kind[8]; int np; u64 seen, hit, bad; } cc[8]; static FILE *ccf;           /* check of a memory of lines: at pc[i] the program asks for the word at r3 (kind 1 2 4 8 bytes, 0 = r4 bytes) */
#define REV _mm_set_epi8(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
static u8 lsmap[0x4000]; static u32 lowsp = ~0u, wlo = ~0u, whi; static u8 *wpc;
static inline vr ld(u32 a) { vr v; if ((a & 0x3fff0) >= wlo && (a & 0x3fff0) < whi) wpc[lastpc >> 2] |= 1; lsmap[(a & 0x3fff0) >> 4] |= 1; v.m = _mm_shuffle_epi8(_mm_load_si128((void *)(LS + (a & 0x3fff0))), REV); return v; }
static inline void st(u32 a, vr v) { if ((a & 0x3fff0) >= wlo && (a & 0x3fff0) < whi) wpc[lastpc >> 2] |= 2; lsmap[(a & 0x3fff0) >> 4] |= 2; _mm_store_si128((void *)(LS + (a & 0x3fff0)), _mm_shuffle_epi8(v.m, REV)); }
static void logit(u32 k, u32 n, u32 ea, u32 pc) { if (lg) { u32 q[4] = { k | (R[0].w[3] >> 2 & 0xffff) << 8 | 0u, n, ea, pc | (ch20 & 31) << 24 }; fwrite(q, 16, 1, lg); } }
static void setup(void)
{
    for (u32 i = 0; i < sizeof idec / sizeof *idec; i++) { u16 *t = idec[i].len == 4 ? T4 : idec[i].len == 7 ? T7 : idec[i].len == 8 ? T8 : idec[i].len == 9 ? T9 : idec[i].len == 10 ? T10 : T11; t[idec[i].op] = idec[i].id; }
    ready = 1; prof_ = calloc(0x10000, 4); profc = calloc(0x10000, 8); profw = calloc(0x10000, 8);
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
        else if (id == I_br || id == I_bra || id == I_brsl || id == I_brasl || id == I_brz || id == I_brnz || id == I_brhz || id == I_brhnz) { s->imm = id == I_brasl || id == I_bra ? 4 * s->imm & 0x3fffc : (pc + 4 * sx(s->imm, 16)) & 0x3fffc; s->pipe = 1; s->lat = 4; }
        else if (id == I_fsmbi) { s->pipe = 1; s->lat = 4; } }
    else if ((id = T10[w >> 22])) { s->imm = (id == I_cflts || id == I_cfltu ? 173 : 155) - (w >> 14 & 255); s->lat = 7; }
    else if ((id = T11[w >> 21])) { s->imm = sx(w >> 14 & 127, 7);
        switch (id) {
        case I_shli: case I_roti: case I_rotmi: case I_rotmai: case I_shl: case I_rot: case I_rotm: case I_rotma: case I_shlhi: case I_rothi: case I_rothmi: case I_rotmahi: s->lat = 4; break;
        case I_fa: case I_fs: case I_fm: s->lat = 6; break;
        case I_mpy: case I_mpyh: case I_mpyhha: case I_mpyhh: case I_mpyhhu: case I_mpys: case I_mpyu: case I_fi: case I_fesd: s->lat = 7; break;
        case I_absdb: case I_avgb: case I_sumb: case I_cntb: s->lat = 4; break;
        case I_dfs: s->lat = 13; break;
        case I_lqx: case I_stqx: case I_rdch: case I_wrch: case I_rchcnt: s->pipe = 1; s->lat = 6; break;
        case I_hbr: case I_hbrp: { u32 ro = (w & 127) | (w >> 14 & 3) << 7; s->pipe = 1; s->lat = 1; if (w >> 20 & 1) { s->id = I_lnop; return; } s->b = w >> 7 & 127; *(u16 *)&s->t = (u16)((pc >> 2) + sx(ro, 9)); s->imm = 0; break; }      /* t and a together hold the address of the branch */
        case I_cbd: case I_cbx: case I_chd: case I_chx: case I_cwd: case I_cwx: case I_cdd: case I_cdx: case I_frest: case I_frsqest: case I_fsm: case I_fsmb: case I_fsmh: case I_gbh: case I_gb: case I_gbb: case I_orx: case I_bihz: case I_bi: case I_bisl: case I_biz: case I_binz: case I_bihnz:
        case I_rotqbi: case I_rotqbii: case I_rotqby: case I_rotqbybi: case I_rotqbyi: case I_rotqmbi: case I_rotqmbii: case I_rotqmby: case I_rotqmbybi: case I_rotqmbyi: case I_shlqbi: case I_shlqbii: case I_shlqby: case I_shlqbybi: case I_shlqbyi: s->pipe = 1; s->lat = 4; break;
        case I_lnop: case I_dsync: case I_syncd: case I_synccd: s->pipe = 1; s->lat = 1; break; } }
    s->id = id;
}
static int nsrc(const insn_ *s, int *q)                                                 /* registers an instruction reads */
{
    switch (s->id) {
    case I_nop: case I_lnop: case I_sync: case I_dsync: case I_syncd: case I_synce: case I_synccd: case I_synccde: case I_hbrr: case I_hbra: case I_hbrp: case I_br: case I_bra: case I_brsl: case I_brasl: case I_il: case I_ila: case I_ilh: case I_ilhu: case I_fsmbi: case I_lqa: case I_lqr: case I_rdch: case I_rchcnt: case I_stop: return 0;
    case I_hbr: q[0] = s->b; return 1;
    case I_brz: case I_brnz: case I_brhz: case I_brhnz: case I_stqa: case I_stqr: case I_wrch: case I_iohl: q[0] = s->t; return 1;
    case I_biz: case I_binz: case I_bihz: case I_bihnz: case I_stqd: q[0] = s->t; q[1] = s->a; return 2;
    case I_stqx: case I_mpyhha: case I_addx: case I_sfx: q[0] = s->a; q[1] = s->b; q[2] = s->t; return 3;
    case I_mpya: case I_selb: case I_shufb: case I_fma: case I_fnms: case I_fms: q[0] = s->a; q[1] = s->b; q[2] = s->c; return 3;
    case I_mpy: case I_absdb: case I_avgb: case I_sumb: case I_a: case I_ah: case I_and: case I_andc: case I_bg: case I_cbx: case I_cdx: case I_ceq: case I_ceqb: case I_ceqh: case I_cg: case I_cgt: case I_cgtb: case I_cgth: case I_chx: case I_clgt: case I_clgth: case I_cwx: case I_dfs: case I_fa: case I_fceq: case I_fcgt: case I_fcmgt: case I_fi: case I_fm: case I_fs:
    case I_lqx: case I_mpyh: case I_mpyhh: case I_mpyhhu: case I_mpys: case I_mpyu: case I_nor: case I_nand: case I_eqv: case I_clgtb: case I_heq: case I_hgt: case I_hlgt: case I_rotqbybi: case I_fcmeq: case I_or: case I_orc: case I_rot: case I_rotm: case I_rotma: case I_rotqbi: case I_rotqby: case I_rotqmbi: case I_rotqmby: case I_rotqmbybi: case I_sf: case I_sfh: case I_shl: case I_shlqbi: case I_shlqby: case I_shlqbybi: case I_xor: q[0] = s->a; q[1] = s->b; return 2;
    default: q[0] = s->a; return 1; }
}
static int hasdst(int id) { switch (id) { case I_nop: case I_lnop: case I_sync: case I_dsync: case I_syncd: case I_synce: case I_synccd: case I_synccde: case I_hlgti: case I_stopd: case I_bihz: case I_hbr: case I_hbrr: case I_hbra: case I_hbrp: case I_br: case I_bra: case I_heq: case I_hgt: case I_hgti: case I_hlgt: case I_brz: case I_brnz: case I_brhz: case I_brhnz: case I_bi: case I_biz: case I_binz: case I_bihnz: case I_stqa: case I_stqr: case I_stqd: case I_stqx: case I_wrch: case I_stop: case I_heqi: return 0; } return 1; }
static void dma1(cpu *C, u32 cmd, u32 ls, u32 ea, u32 n, u32 pc)
{
    static u8 b[0x4000]; if (n > 0x4000) n = 0x4000; if (!n) return;
    if (cmd >= 0x40) { rdblk(C, ea, b, n); for (u32 i = 0; i < n; i++) LS[(ls + i) & 0x3ffff] = b[i]; if (ls < whi && ls + n > wlo) wpc[R[0].w[3] >> 2 & 0xffff] |= 4; for (u32 i = ls & ~15u; i < ls + n; i += 16) lsmap[(i & 0x3ffff) >> 4] |= 8; ngets++; bin_ += n; logit(0, n, ea, pc); for (u32 x = (ls & 0x3ffff) >> 2; x <= ((ls + n - 1) & 0x3ffff) >> 2; x++) IN[x].id = 0; }
    else { for (u32 i = 0; i < n; i++) b[i] = LS[(ls + i) & 0x3ffff]; for (u32 i = ls & ~15u; i < ls + n; i += 16) lsmap[(i & 0x3ffff) >> 4] |= 4; wrblk(C, ea, b, n); nputs++; bout += n; logit(1, n, ea, pc); }
}
#define unlikely_(x) __builtin_expect(!!(x), 0)
static void dump(cpu *C, u32 job) { u32 n = (u32)LS[0xc730] << 24 | LS[0xc731] << 16 | LS[0xc732] << 8 | LS[0xc733]; (void)C; if (n > 0x4000) n = 0x4000; u32 h[2] = { job, n }; fwrite(h, 8, 1, dmpf); fwrite(LS + 0xc700, 256, 1, dmpf); fwrite(LS + 0x1ed80, n, 1, dmpf); }
static u32 lcmd, lpc, brl_[16][2], nbr_;                                              /* the last 16 jumps */
static void late1(cpu *C, int no, int i) { pend_ q = pq[no][i]; memmove(pq[no] + i, pq[no] + i + 1, sizeof(pend_) * (npq[no] - i - 1)); npq[no]--; vr k = R[0]; u32 t = ch20; R[0].w[3] = q.lr; ch20 = q.tag; dma1(C, q.cmd, q.ls, q.ea, q.n, q.pc); R[0] = k; ch20 = t; }
static void lateall(cpu *C, int no, u32 mask) { for (;;) { int L[64], n = 0; for (int i = 0; i < npq[no]; i++) if (mask >> pq[no][i].tag & 1) L[n++] = i; if (!n) return; late1(C, no, L[rnd() % n]); } }   /* any order: nothing else is promised */
static void latetag(cpu *C, int no, u32 tag) { for (;;) { int k = -1; for (int i = 0; i < npq[no]; i++) if (pq[no][i].tag == tag) { k = i; break; } if (k < 0) return; late1(C, no, k); } }
static void dma2(cpu *C, u32 cmd, u32 ls, u32 ea, u32 n, u32 pc)
{
    int no = (int)(X->no_); if (!(mode_ & 2) || !n) { dma1(C, cmd, ls, ea, n, pc); return; }
    if (cmd & 3) latetag(C, no, ch20 & 31);                                             /* fence or barrier: behind everything with this number */
    if (npq[no] >= 64) late1(C, no, 0);
    if (cmd & 0x40) { for (u32 i = 0; i < n; i++) LS[(ls + i) & 0x3ffff] = 0xb5 ^ (u8)(ls + i); for (u32 x = (ls & 0x3ffff) >> 2; x <= ((ls + n - 1) & 0x3ffff) >> 2; x++) IN[x].id = 0; }
    pend_ q = { cmd, ls, ea, n, ch20 & 31, pc, R[0].w[3], 0 }; pq[no][npq[no]++] = q;
}
static int mfc(cpu *C, u32 cmd, u32 pc)
{
    lcmd = cmd; lpc = pc;
    double t = cyc > mfcfree ? cyc : mfcfree; cmd &= 0xff;
    if (cmd == 0xd0) { rdblk(C, ch18 & ~127u, resline, 128); for (int i = 0; i < 128; i++) LS[(ch16 & 0x3ff80) + i] = resline[i]; resea = ch18 & ~127u; atomst = 4; atomt = cyc + ATL; natom++; logit(2, 128, ch18, pc); }
    else if (cmd == 0xb4) { u8 b[128]; rdblk(C, ch18 & ~127u, b, 128); atomst = 1; if (resea == (ch18 & ~127u) && !memcmp(b, resline, 128)) { memcpy(b, LS + (ch16 & 0x3ff80), 128); wrblk(C, resea, b, 128); atomst = 0; logit(3, 128, ch18, pc); } resea = 0; atomt = cyc + ATL * .7; natom++; }
    else if (cmd == 0xb0 || cmd == 0xb8) { u8 b[128]; memcpy(b, LS + (ch16 & 0x3ff80), 128); wrblk(C, ch18 & ~127u, b, 128); atomst = 2; atomt = cyc + ATL * .7; natom++; logit(3, 128, ch18, pc); if (cmd == 0xb8) tagt[ch20 & 31] = atomt; }
    else if ((cmd & 0xf4) == 0x40 || (cmd & 0xf4) == 0x20) { dma2(C, cmd, ch16, ch18, ch19 & 0x7fff, pc); mfcfree = t + (ch19 & 0x7fff) / BW; tagt[ch20 & 31] = t + LAT + (ch19 & 0x7fff) / BW; }
    else if ((cmd & 0xf4) == 0x44 || (cmd & 0xf4) == 0x24) { u32 ls = ch16, l = ch18 & 0x3fff8, e = l + (ch19 & 0x7fff); for (; l < e; l += 8) { u32 n = (LS[l + 2] << 8 | LS[l + 3]) & 0x7fff, ea = (u32)LS[l + 4] << 24 | LS[l + 5] << 16 | LS[l + 6] << 8 | LS[l + 7]; ls = (ls & ~15u) | (ea & 15); dma2(C, (cmd & 0x40) | (cmd & 0x40 ? 0 : 0x20) | (cmd & 3), ls, ea, n, pc); ls += (n + 15) & ~15u; t += n / BW + 20; } mfcfree = t; tagt[ch20 & 31] = t + LAT; }
    else if (cmd == 0xc0 || cmd == 0xc8 || cmd == 0xcc) { lateall(C, X->no_, ~0u); }
    else { snprintf(C->msg, sizeof C->msg, "spu: unknown transfer command %x at %x", cmd, pc); return -1; }
    return 0;
}
static u32 prog_of(void) { return X->prog_; }
static struct { u32 prog, pc[3]; } orc[8]; static int norc; static FILE *orf; static u64 orn[4];                      /* calls, 16-byte units compared, units that differ, -  */
static struct { int kind; u32 ea, n, buf, ret, lr; } ora[8];
static void oracle(cpu *C, u32 pc)
{
    int no = X->no_;
    if (ora[no].kind && pc == ora[no].ret) {
        u32 ea = ora[no].ea, n = ora[no].n; int k = ora[no].kind; ora[no].kind = 0; if (!n) return; u32 lo = ea & ~15u, hi = (ea + n + 15) & ~15u; static u8 b[0x4000]; if (hi - lo > sizeof b) return; rdblk(C, lo, b, hi - lo); orn[0]++;
        for (u32 i = 0; i < hi - lo; i += 16) { u8 q[16]; int bad; orn[1]++;
            if (k == 1) { bad = memcmp(b + i, LS + ((((ora[no].buf + (ea & 127)) & ~15u) + i) & 0x3ffff), 16) != 0; memcpy(q, LS + ((((ora[no].buf + (ea & 127)) & ~15u) + i) & 0x3ffff), 16); }
            else { u8 r[16]; for (int x = 0; x < 16; x++) r[x] = R[3].b[15 - x]; if (k == 3) { bad = r[3] != b[ea & 15] || r[0] || r[1] || r[2]; memcpy(q, r, 16); } else { for (int x = 0; x < 16; x++) q[(x + ea) & 15] = r[x]; bad = memcmp(q, b, 16) != 0; } }
            if (bad) { orn[2]++; if (orf) { u32 h[4] = { X->prog_, (u32)k, lo + i, ora[no].lr }; fwrite(h, 16, 1, orf); fwrite(q, 16, 1, orf); fwrite(b + i, 16, 1, orf); fflush(orf); } } }
        return; }
    for (int z = 0; z < norc; z++) if (orc[z].prog == X->prog_) for (int k = 0; k < 3; k++) if (pc == orc[z].pc[k] && !ora[no].kind) { ora[no].kind = k + 1; ora[no].ea = R[3].w[3]; ora[no].n = k == 0 ? R[4].w[3] : k == 1 ? 4 : 1; ora[no].buf = R[5].w[3]; ora[no].ret = ora[no].lr = R[0].w[3] & 0x3fffc; }
}
static void ccheck(cpu *C, u32 pc)
{
    for (int z = 0; z < 8 && cc[z].np; z++) if (X->prog_ == cc[z].kind[7]) for (int i = 0; i < cc[z].np; i++) if (pc == cc[z].pc[i]) {
        u32 ea = R[3].w[3], n = cc[z].kind[i] ? cc[z].kind[i] : R[4].w[3]; if (!n || n > 0x4000) continue; cc[z].seen++;
        for (u32 l = ea & ~127u; l < ea + n; l += 128) {
            u32 set = l >> 7 & (cc[z].n - 1), t = cc[z].tag + 16 * set; u32 v = (u32)LS[t] << 24 | LS[t + 1] << 16 | LS[t + 2] << 8 | LS[t + 3]; if (v != l) continue; cc[z].hit++;
            u8 b[128]; rdblk(C, l, b, 128); u32 lo = l > ea ? 0 : ea - l, hi = l + 128 < ea + n ? 128 : ea + n - l; lo &= ~3u; hi = (hi + 3) & ~3u; u8 *d = LS + cc[z].dat + 128 * set;
            for (u32 k = lo; k < hi; k += 4) if (memcmp(b + k, d + k, 4)) { cc[z].bad++; if (ccf) { u32 q[6] = { prog_of(), pc, l + k, R[0].w[3], (u32)d[k] << 24 | d[k + 1] << 16 | d[k + 2] << 8 | d[k + 3], (u32)b[k] << 24 | b[k + 1] << 16 | b[k + 2] << 8 | b[k + 3] }; fwrite(q, 24, 1, ccf); } }
        }
    }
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
    u32 prog = C->r[3], pn = C->r[4], job = C->r[5], wk = C->r[6], out = C->r[7], no = C->r[10] & 7, pc; vr Z; Z.m = _mm_setzero_si128(); if (!CX[no]) { CX[no] = aligned_alloc(64, (sizeof(ctx) + 63) & ~63ul); memset(CX[no], 0, sizeof(ctx)); } X = CX[no]; X->no_ = no;
    { u32 q = prog ? prog : X->prog_; mode_ = modeall; if (mprog[0]) { int f = 0; for (int i = 0; i < 8; i++) f |= mprog[i] && mprog[i] == q; if (!f) mode_ = 0; } }     /* the hard modes only for these programs */
    if (!prog) { pc = X->pc_; if (C->r[11] != 1) resea = 0; goto go; }
    static u8 buf[0x40000]; int same = (mode_ & 1) && loaded == prog && loadedn == pn; npq[no] = 0; memset(LS, 0, 0x4000); njob_++; gar_ = (seed0 * 2654435761u ^ njob_ * 40503u) | 1; for (int i = 0; i < 8; i++) grnd(); if (!(mode_ & 4)) memset(LS + 0x3a000, 0, 0x6000);
    else { for (u32 i = 0x3a000; i < 0x3fc00; i += 4) *(u32 *)(LS + i) = grnd(); if (!same) for (u32 i = 0x4000 + pn + 15 & ~15u; i < 0x3a000; i += 4) *(u32 *)(LS + i) = grnd(); }
    if (same) goto noload;
    rdblk(C, prog, buf, pn); if (loaded != prog || loadedn != pn || memcmp(LS + 0x4000, buf, 0x400)) { memcpy(LS + 0x4000, buf, pn); memset(IN, 0, sizeof IN); loaded = prog; loadedn = pn; } else { memcpy(LS + 0x4000, buf, pn); }
noload:
    if (wk) { u8 b[640]; rdblk(C, wk, b, 160); memcpy(LS + 0x3e00, b, 160); u32 g = (u32)b[0] << 24 | b[1] << 16 | b[2] << 8 | b[3]; rdblk(C, g, b, 640); memcpy(LS + 0x3800, b, 640); static const u8 h[20] = { 0, 0, 0x38, 0, 0, 0, 0, 0, 0, 0, 0x40, 0, 0, 3, 0xe0, 0, 0, 0, 0, 0 }; memcpy(LS + 0x3e00, h, 4); memcpy(LS + 0x3e08, h + 8, 12); }
    rdblk(C, job, LS + 0x3f80, 128); { u32 q[8] = { 0, C->r[8], 0, 31, 0, 0, 0, C->r[9] }; for (int i = 0; i < 32; i++) LS[0x1c0 + i] = q[i >> 2] >> (24 - 8 * (i & 3)); }      /* what the SPURS kernel keeps there: its record, number of the SPE, tag, number of the workload */
    FW ; memset(R, 0, sizeof R); if (mode_ & 4) for (int i = 2; i < 128; i++) FW R[i].w[i & 3 ? i & 3 : 0] = grnd(); FW R[1].w[i] = 0x3fc00; { vr v = Z; st(0x3fc00, v); st(0x3fc10, v); } P(R[0]) = 0x3fff0; pc = 0x4000;
    ora[no].kind = 0; cyc = ninst = waitdma = 0; memset(rdy, 0, sizeof rdy); lastpipe = 1; lastcyc = 0; haddr = ~0u; memset(tagt, 0, sizeof tagt); mfcfree = 0; ngets = nputs = natom = 0; bin_ = bout = 0; resea = 0; ch17 = 0; X->prog_ = prog; logit(4, pn, prog, job);
go:;
    if (slice_ > 0) X->end_ = cyc + (u64)slice_;
    u32 old = _mm_getcsr(); _mm_setcsr(RZ); int why = 0;
    for (;;) {
        if (pc == 0x3fff0) break;
        insn_ *s = IN + (pc >> 2); if (!s->id) { decode(pc); if (!s->id) { why = 1; snprintf(C->msg, sizeof C->msg, "spu: unknown instruction %02x%02x%02x%02x at %x", LS[pc], LS[pc + 1], LS[pc + 2], LS[pc + 3], pc); break; } }
        /* time of the start of this instruction */
        { int q[3], n = nsrc(s, q); u64 t = cyc; for (int k = 0; k < n; k++) if (rdy[q[k]] > t) t = rdy[q[k]];
          if (!(lastpipe == 0 && s->pipe == 1 && (pc & 7) == 4 && t <= lastcyc)) { if (t <= lastcyc && ninst) t = lastcyc + 1; } else t = lastcyc;
          if (profon) { profc[pc >> 2] += t - lastcyc; prof_[pc >> 2]++; } cyc = t; lastcyc = t; lastpipe = s->pipe; if (hasdst(s->id)) rdy[s->t] = t + s->lat; ninst++; lastpc = pc; }
        if (ninst > 400000000) { why = 2; snprintf(C->msg, sizeof C->msg, "spu: too long, at %x", pc); break; }
        if (unlikely_(pc == dmppc) && dmpf) dump(C, job);
        if (unlikely_(ntr) && trf) for (int i = 0; i < ntr; i++) if (pc == trpc[i]) { u32 q[10] = { job, pc, R[0].w[3], R[3].w[3], R[4].w[3], R[5].w[3], R[6].w[3], R[7].w[3], (u32)cyc, prog }; fwrite(q, 40, 1, trf); }
        if (unlikely_(cc[0].np)) ccheck(C, pc);
        if (unlikely_(norc)) oracle(C, pc);
        if (unlikely_(slice_ > 0) && cyc >= X->end_) { X->pc_ = pc; why = 101; ninst--; break; }
        if (R[1].w[3] < lowsp && R[1].w[3] > 0x4000) lowsp = R[1].w[3];
        u32 nx = pc + 4; vr *T = R + s->t; const vr A = R[s->a], B = R[s->b]; vr v; int I = s->imm; u32 n; int taken = 0;
        switch (s->id) {
        case I_nop: case I_lnop: case I_sync: case I_dsync: case I_syncd: case I_synce: case I_synccd: case I_synccde: case I_hbrp: break;
        case I_absdb: FB v.b[i] = A.b[i] > B.b[i] ? A.b[i] - B.b[i] : B.b[i] - A.b[i]; *T = v; break;
        case I_avgb: FB v.b[i] = (A.b[i] + B.b[i] + 1) >> 1; *T = v; break;
        case I_cntb: FB v.b[i] = __builtin_popcount(A.b[i]); *T = v; break;
        case I_sumb: FW { u32 x = 0, y = 0; for (int k = 0; k < 4; k++) { x += A.b[4 * i + k]; y += B.b[4 * i + k]; } v.w[i] = y << 16 | x; } *T = v; break;
        case I_gbb: n = 0; FB n |= (A.b[i] & 1) << i; *T = Z; P(*T) = n; break;
        case I_xorhi: T->m = _mm_xor_si128(A.m, _mm_set1_epi16(I)); break;
        case I_mpy: FW v.sw[i] = (i32)(i16)A.w[i] * (i16)B.w[i]; *T = v; break;
        case I_hlgti: if (P(A) > (u32)I) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (hlgti) at %x", pc); } break;
        case I_brasl: v = Z; P(v) = pc + 4; *T = v; nx = I; taken = 1; break;
        case I_bihz: if (!(P(*T) & 0xffff)) { nx = P(A) & 0x3fffc; taken = 1; } break;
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
        case I_fsmb: n = P(A); FB T->b[i] = -(n >> i & 1); break;
        case I_fsmh: n = P(A); FH T->h[i] = -(n >> i & 1); break;
        case I_clgtb: FB v.b[i] = -(A.b[i] > B.b[i]); *T = v; break;
        case I_rothi: FH { u32 h = A.h[i], k = I & 15; v.h[i] = h << k | h >> (16 - k); } *T = v; break;
        case I_mpyhha: FW T->sw[i] += (i32)((i16)(A.w[i] >> 16)) * (i16)(B.w[i] >> 16); break;
        case I_rotqbybi: T->q = qrol(A.q, 8 * (P(B) >> 3 & 15)); break;
        case I_fcmeq: { const __m128 m = _mm_castsi128_ps(_mm_set1_epi32(0x7fffffff)); T->f = _mm_cmpeq_ps(_mm_and_ps(A.f, m), _mm_and_ps(B.f, m)); break; }
        case I_heq: if (P(A) == P(B)) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (%s) at %x", iname[s->id], pc); } break;
        case I_hgt: if ((i32)P(A) > (i32)P(B)) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (%s) at %x", iname[s->id], pc); } break;
        case I_hgti: if ((i32)P(A) > I) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (%s) at %x", iname[s->id], pc); } break;
        case I_hlgt: if (P(A) > P(B)) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (%s) at %x", iname[s->id], pc); } break;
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
        case I_br: case I_bra: nx = I; taken = 1; break;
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
            case 21: if (mfc(C, n, pc) < 0) why = 6; break; case 22: tagmask = n; break; case 23: case 0: case 1: case 2: case 28: case 30: logit(6, s->a, n, pc); break; default: why = 7; snprintf(C->msg, sizeof C->msg, "spu: wrch %d at %x", s->a, pc); } break;
        case I_rdch: v = Z;
            switch (s->a) { case 8: P(v) = ~(u32)(cyc / 40); break; case 11: case 29: break; case 12: P(v) = tagmask; break; case 24: { if (npq[X->no_]) lateall(C, X->no_, tagmask); u64 t = 0; for (int i = 0; i < 32; i++) if (tagmask >> i & 1 && tagt[i] > t) t = tagt[i]; if (t > cyc) { waitdma += t - cyc; if (profon) profw[pc >> 2] += t - cyc; cyc = t; lastcyc = t; } P(v) = tagmask; break; }
            case 27: if (atomt > cyc) { waitdma += atomt - cyc; if (profon) profw[pc >> 2] += atomt - cyc; cyc = lastcyc = atomt; } P(v) = atomst; break; case 0: P(v) = 0x400; cyc += 2000; X->pc_ = nx; why = 100; break;
            default: why = 8; snprintf(C->msg, sizeof C->msg, "spu: rdch %d at %x", s->a, pc); } *T = v; break;
        case I_rchcnt: *T = Z; P(*T) = s->a == 0 || s->a == 29 ? 0 : 1; break;
        default: why = 9; snprintf(C->msg, sizeof C->msg, "spu: %s is not built, at %x", iname[s->id], pc); }
        if (why) break;
        /* branches: right hint = free (15 cycles after the hint), taken without a hint or hinted wrongly = 18 cycles */
        if (haddr == pc) { if (taken && nx == htarget) { if (cyc < htime + 15) cyc = htime + 15; lastpipe = 1; } else { cyc += 18; lastpipe = 1; } haddr = ~0u; } else if (taken) { cyc += 18; lastpipe = 1; }
        if (taken) { brl_[nbr_ & 15][0] = pc; brl_[nbr_++ & 15][1] = nx; }
        if (cyc >> 40) { why = 55; snprintf(C->msg, sizeof C->msg, "spu: clock %llx at %x %s lat %d ch %d; atomt %llx mfcfree %llx tag %llx", (unsigned long long)cyc, pc, iname[s->id], s->lat, s->a, (unsigned long long)atomt, (unsigned long long)mfcfree, (unsigned long long)tagt[ch20 & 31]); break; }
        pc = nx;
    }
    _mm_setcsr(old);
    if (out) { u64 x[10] = { cyc, ninst, waitdma, ngets, nputs, natom, bin_, bout, why, lastpc }; for (int i = 0; i < 10; i++) wrmem(C, out + 8 * i, 8, x[i]); }
    if (why == 101) { C->r[3] = 0x534c4943; return 0; }                              /* time slice over */
    if (!why && npq[no]) lateall(C, no, ~0u);
    if (why == 100) { C->r[3] = 0x59494c44; return 0; }                              /* the program sleeps until the line it watches changes: others first, then again with r3 = 0 */
    if (why) return -1;
    C->r[3] = P(R[3]); return 0;
}
int spu_opt(cpu *C)                                                                   /* r3: 1 = list on, 2 = list off, 3 = latencies r4 r5, bytes per cycle r6, 4 = profile to /tmp/spuprof.txt and clear it */
{
    if (!ready) setup();
    if (C->r[3] == 1) { if (lg) fclose(lg); lg = fopen("@BO3_WSL@/build/wf1/spe_draw/sim/out/spulog.bin", "wb"); } else if (C->r[3] == 2) { if (lg) fclose(lg); lg = 0; } else if (C->r[3] == 3) { LAT = C->r[4]; ATL = C->r[5]; BW = C->r[6]; }
    else if (C->r[3] == 9) { if (dmpf) fclose(dmpf); dmpf = 0; dmppc = C->r[4]; if (dmppc != ~0u) dmpf = fopen("@BO3_WSL@/build/wf1/spe_draw/sim/out/dump.bin", "wb"); }
    else if (C->r[3] == 10) { FILE *f = fopen("@BO3_WSL@/build/wf1/spe_draw/sim/out/lsmap.bin", "wb"); fwrite(lsmap, 1, 0x4000, f); fwrite(&lowsp, 4, 1, f); fclose(f); memset(lsmap, 0, 0x4000); lowsp = ~0u; }
    else if (C->r[3] == 11) { if (!wpc) wpc = calloc(0x10000, 1); if (C->r[4]) { wlo = C->r[4]; whi = C->r[5]; memset(wpc, 0, 0x10000); } else { FILE *f = fopen("@BO3_WSL@/build/wf1/spe_draw/sim/out/watch.bin", "wb"); fwrite(wpc, 1, 0x10000, f); fclose(f); wlo = ~0u; whi = 0; } }
    else if (C->r[3] == 12) { if (trf) fclose(trf); trf = 0; ntr = 0; if (C->r[4]) { trf = fopen("@BO3_WSL@/build/wf1/spe_draw/sim/out/trace.bin", "wb"); for (int i = 4; i < 10 && C->r[i]; i++) trpc[ntr++] = C->r[i]; } }
    else if (C->r[3] == 13) { modeall = C->r[4]; if (C->r[5]) rnd_ = seed0 = C->r[5]; njob_ = 0; for (int i = 0; i < 8; i++) if (CX[i] && C->r[6]) CX[i]->loaded_ = 0; }
    else if (C->r[3] == 14) slice_ = C->r[4];
    else if (C->r[3] == 17) { if (C->r[4]) { orc[norc & 7].prog = C->r[4]; orc[norc & 7].pc[0] = C->r[5]; orc[norc & 7].pc[1] = C->r[6]; orc[norc++ & 7].pc[2] = C->r[7]; if (!orf) orf = fopen("@BO3_WSL@/build/wf1/spe_draw/sim/out/oracle.bin", "wb"); } else { for (int i = 0; i < 4; i++) wrmem(C, C->r[5] + 8 * i, 8, orn[i]); if (C->r[6]) { norc = 0; memset(orn, 0, sizeof orn); memset(ora, 0, sizeof ora); if (orf) fclose(orf); orf = 0; } } }
    else if (C->r[3] == 16) { for (int i = 0; i < 7; i++) mprog[i] = C->r[4 + i]; }
    else if (C->r[3] == 15) { u32 b[20]; int z = C->r[4]; if (z >= 8) { if (ccf) fclose(ccf); ccf = 0; memset(cc, 0, sizeof cc); } else if (C->r[5]) { u8 q[80]; rdblk(C, C->r[5], q, 80); for (int i = 0; i < 20; i++) b[i] = (u32)q[4 * i] << 24 | q[4 * i + 1] << 16 | q[4 * i + 2] << 8 | q[4 * i + 3]; memset(cc + z, 0, sizeof *cc); cc[z].tag = b[0]; cc[z].dat = b[1]; cc[z].n = b[2]; cc[z].np = b[3]; for (int i = 0; i < 7; i++) { cc[z].pc[i] = b[4 + i]; cc[z].kind[i] = b[11 + i]; } cc[z].kind[7] = b[18]; if (!ccf) ccf = fopen("@BO3_WSL@/build/wf1/spe_draw/sim/out/ccheck.bin", "wb"); }
        else { if (ccf) fflush(ccf); wrmem(C, C->r[6], 8, cc[z].seen); wrmem(C, C->r[6] + 8, 8, cc[z].hit); wrmem(C, C->r[6] + 16, 8, cc[z].bad); } }
    else if (C->r[3] == 6) profon = 1; else if (C->r[3] == 7) profon = 0; else if (C->r[3] == 8) { profon = 0; memset(prof_, 0, 0x40000); memset(profc, 0, 0x80000); memset(profw, 0, 0x80000); }
    else if (C->r[3] == 5) { char *b = C->msg; int n = snprintf(b, sizeof C->msg, "last command %x at %x: ls %x ea %x size %x tag %x; r80.. ", lcmd, lpc, ch16, ch18, ch19, ch20); for (int i = 80; i < 90; i++) n += snprintf(b + n, sizeof C->msg - n, "%x ", R[i].w[3]); n += snprintf(b + n, sizeof C->msg - n, "jumps "); for (int i = 0; i < 16; i++) n += snprintf(b + n, sizeof C->msg - n, "%x>%x ", brl_[(nbr_ + i) & 15][0], brl_[(nbr_ + i) & 15][1]); return -1; }
    else if (C->r[3] == 4) { FILE *f = fopen("@BO3_WSL@/build/wf1/spe_draw/sim/out/spuprof.txt", "w"); for (u32 i = 0; i < 0x10000; i++) if (prof_[i]) fprintf(f, "%x %u %llu %llu\n", 4 * i, prof_[i], (unsigned long long)profc[i], (unsigned long long)profw[i]); fclose(f); memset(prof_, 0, 0x40000); memset(profc, 0, 0x80000); memset(profw, 0, 0x80000); }
    return 0;
}
