/* spustate.c: local store, registers and channels for the translated SPE programs; main memory through two functions of the interpreter */
#include "spusim.h"
#include <stdlib.h>
#include <stdio.h>
Q R[128]; u8 LS[0x40000] __attribute__((aligned(16))); u64 cyc, ninst, taken, missed, rdy[129], lastcyc, hintt; u32 hintat, hintto; int lastpipe = 1, stopat, trace; u64 prof[0x10000], hits[0x10000], pcyc; u32 lastpc;
u64 dman, dmab, dmacyc; static u32 mfc[8]; extern void ea_get(u32 ea, void *p, u32 n), ea_put(u32 ea, const void *p, u32 n), spu_fail(const char *s, u32 a, u32 b);
u32 atomea; int natom; u64 atc[4096]; u32 ate[4096]; u64 atn[4096];
static u32 be(u32 x) { return __builtin_bswap32(x); }
FILE *dmalog; static void dl(u32 c, u32 l, u32 ea, u32 n) { if (dmalog) { u32 r[8] = { c, l, ea, n, lastpc, R[0].w[0], R[1].w[0], (u32)cyc }; fwrite(r, 4, 8, dmalog); } }
static void one(u32 c, u32 l, u32 ea, u32 n) { dl(c, l, ea, n);
    if (n > 0x4000 || (n > 15 ? ((l | ea | n) & 15) : n && ((l ^ ea) & 15 || (n & (n - 1)) || (ea & (n - 1))))) spu_fail("bad transfer", ea, n);
    if (n && ea < 0x10000) { FILE *e = fopen("@BO3_WSL@/build/wf1/attack_cache/sim/spuerr.txt", "a"); fprintf(e, "transfer cmd %x ls %x ea %x n %x pc %x r0 %x r1 %x\n", c, l, ea, n, lastpc, R[0].w[0], R[1].w[0]); u32 s = R[1].w[0], i; for (i = 0; i < 12 && s < 0x40000 && s; i++) { u32 b; memcpy(&b, LS + s, 4); s = be(b) & 0x3ffff; if (s) { memcpy(&b, LS + s + 16, 4); fprintf(e, " < %x", be(b)); } } fprintf(e, "\n"); fclose(e); }
    dman++; dmab += n; if (n) { if (c & 0x40) ea_get(ea, LS + l, n); else ea_put(ea, LS + l, n); } }
static void where(const char *w, u32 a, u32 b) { FILE *e = fopen("@BO3_WSL@/build/wf1/attack_cache/sim/spuerr.txt", "a"); fprintf(e, "%s %x %x pc %x r0 %x r1 %x", w, a, b, lastpc, R[0].w[0], R[1].w[0]); u32 s = R[1].w[0], i; for (i = 0; i < 14 && s < 0x40000 && s; i++) { u32 b; memcpy(&b, LS + s, 4); s = be(b) & 0x3ffff; if (s) { memcpy(&b, LS + s + 16, 4); fprintf(e, " < %x", be(b)); } } fprintf(e, "\n"); fclose(e); }
#include "spusv.h"
static u32 mask11; void (*spu_yield)(int); int rsv_on; static u32 rsv_ea; static u8 rsv_cp[128]; static int rsv_ok, atst; extern void ea_peek(u32 ea, void *p, u32 n); static u8 line_[128]; u64 nlost;
void spu_save(SV *s) { memcpy(s->R, R, sizeof R); memcpy(s->LS, LS, sizeof LS); s->cyc = cyc; s->ninst = ninst; s->taken = taken; s->missed = missed; memcpy(s->rdy, rdy, sizeof rdy); s->lastcyc = lastcyc; s->hintt = hintt; s->hintat = hintat; s->hintto = hintto; s->lastpipe = lastpipe; s->pcyc = pcyc; s->lastpc = lastpc; s->dman = dman; s->dmab = dmab; s->natom = natom; memcpy(s->mfc, mfc, sizeof mfc); s->mask11 = mask11; s->rsv_ea = rsv_ea; memcpy(s->rsv_cp, rsv_cp, 128); s->rsv_ok = rsv_ok; s->atst = atst; }
void spu_load(const SV *s) { memcpy(R, s->R, sizeof R); memcpy(LS, s->LS, sizeof LS); cyc = s->cyc; ninst = s->ninst; taken = s->taken; missed = s->missed; memcpy(rdy, s->rdy, sizeof rdy); lastcyc = s->lastcyc; hintt = s->hintt; hintat = s->hintat; hintto = s->hintto; lastpipe = s->lastpipe; pcyc = s->pcyc; lastpc = s->lastpc; dman = s->dman; dmab = s->dmab; natom = s->natom; memcpy(mfc, s->mfc, sizeof mfc); mask11 = s->mask11; rsv_ea = s->rsv_ea; memcpy(rsv_cp, s->rsv_cp, 128); rsv_ok = s->rsv_ok; atst = s->atst; }
void wrch(int c, Q v) {
    if (ninst > 40000000) { where("too many instructions, channel, value", c, v.w[0]); where("last transfer ls, ea", mfc[0], mfc[2]); spu_fail("too long", c, lastpc); }
    if (c == 1) { mask11 = v.w[0]; return; } if (c == 2) return;
    if (c >= 16 && c <= 23) mfc[c - 16] = v.w[0];
    if (c == 21) { u32 l = mfc[0] & 0x3ffff, ea = mfc[2], n = mfc[3], cmd = v.w[0] & 0xff; if (spu_yield) spu_yield(cmd >= 0xb0); atst = 0;
        if (ea < 0x1000 && (cmd == 0xd0 || cmd == 0xb4 || cmd == 0xb0 || cmd == 0xb8)) { if (cmd == 0xd0) memset(LS + (l & 0x3ff80), 0, 128); mfc[6] = 0; return; }      /* wake-up of the job system (address from the kernel, not here) */
        if (cmd >= 0xb0) dl(cmd, l, ea, 128); if (cmd == 0xd0) { ea_get(ea & ~127, LS + (l & ~127), 128); rsv_ea = ea & ~127; rsv_ok = 1; memcpy(rsv_cp, LS + (l & ~127), 128); } else if (rsv_on && cmd == 0xb4 && (!rsv_ok || rsv_ea != (ea & ~127) || (ea_peek(ea & ~127, line_, 128), memcmp(line_, rsv_cp, 128)))) { atst = 1; rsv_ok = 0; nlost++; } else if (cmd == 0xb4 || cmd == 0xb0 || cmd == 0xb8) { rsv_ok = 0; ea_put(ea & ~127, LS + (l & ~127), 128); atomea = ea; if (natom < 4096) atc[natom] = cyc, ate[natom] = ea, atn[natom] = dman; natom++; }
        else if ((cmd & 0xf8) == 0x40 || (cmd & 0xf8) == 0x20) {
            if (cmd & 4) { u32 a = ea & 0x3ffff, e = a + n; u32 to = l; for (; a < e; a += 8) { u32 s, x; memcpy(&s, LS + a, 4); memcpy(&x, LS + a + 4, 4); s = be(s) & 0x7fff; x = be(x); to = (to & ~15u) | (x & 15); one(cmd & 0xf8, to, x, s); to = (to + s + 15) & ~15u; } }
            else one(cmd & 0xf8, l, ea, n); }
        else if (cmd == 0xcc || cmd == 0xc8 || cmd == 0xc0) ; else spu_fail("dma command", cmd, lastpc); }
    else if (c >= 28) spu_fail("channel", c, v.w[0]); }
Q rdch(int c) { Q q = {{ 0 }}; if (c == 24) dl(0xfff0, mfc[6], mfc[7], 0); if (c == 24) q.w[0] = mfc[6]; else if (c == 27) q.w[0] = atst; else if (c == 0) q.w[0] = 0x400; else if (c == 11) q.w[0] = mask11; else if (c == 8) q.w[0] = ~(u32)(cyc / 40); return q; }
Q rchcnt(int c) { Q q = {{ c != 29 }}; return q; }
void spu_clear(void) { memset(LS, 0, sizeof LS); memset(R, 0, sizeof R); memset(rdy, 0, sizeof rdy); cyc = ninst = lastcyc = hintt = pcyc = 0; lastpipe = 1; dman = dmab = 0; natom = 0; }
