/* lit.c - own index lists for the RIGID draws of the job r_draw_lit: list 2 (movable models, step 15) and list 13 (weapon, step 14).
 * That job has no 80 KB free for filt.bin while it works, but at its very end nearly the whole local store is free. So this program is loaded at the last call
 * of the job ("list finished", stub.s), when the whole list lies in main memory and nobody can read it yet (the chip waits at the head of the list until
 * that last call has been made). It loads filt.bin, walks over the list in windows of 16 KB, lets filt.bin work on the draws, writes the changed draws back
 * and then calls the game's own last function. filt.bin is used as it is: functions and numbers by their addresses (lit/syms.ld out of filt.sym).
 * Draws of things with bones (format 11045) are not touched.
 * The job kernel does NOT load a program again when the next job on this SPE has the same one (kernel 12e0..1384), so everything of the job's program that is used as a buffer is loaded again at the end. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef vector unsigned int vu;
#define IO 0x30000000u                       /* main memory the graphics chip can read starts here */
#define JOB 0x3f80
#define FDS 0x3422080u                       /* the two picture blocks together (filt.c) */
#define LATE 0x36f080                        /* place of the number of idle pictures in the command memory (filt.c) */
#define PIECE 0x4000                         /* a list consists of pieces of 16 KB */
#define KEEP 0x32c00                         /* this part of the local store is still used by the last functions of the job: shared table 32d80.., variables 33100..33600 */
#define KEEPN 0xa00
#define ZN 512                               /* calls that can be taken out of a piece; more of them only cost time */
enum { GET = 0x40, PUT = 0x20 };
/* ---- of filt.bin ---- */
extern u8 _low[], _lend[];                   /* the part of the job's own code that is used as a buffer (lit.ld) */
extern volatile u32 head[8]; extern u32 S_fd, S_o, S_oe, S_fresh, st[16]; extern u8 out[]; extern u8 fbase[], fpart2[];
void walk(u32 *w, u32 *e); void run(void); void swap(int all); u32 clock_(void); void add(u32 t0);
/* ---- of the job ---- */
void fin(u32 *B);                            /* "list finished" (by way of fin0 in stub.s): counts down the number at the head of the list and opens it for the chip */

#define LOW __attribute__((section(".low,\"aw\",@nobits#"), aligned(128)))      /* over code of the job that is not needed any more */
static u8 buf[PIECE + 128] LOW; static vu keep[KEEPN / 16 + 3] LOW; static struct { u32 *w, v; } zc[ZN] LOW; static vu q[8] __attribute__((aligned(128)));
static struct { u32 *w, a, nw; } dr[PIECE / 44 + 2];                            /* the rigid draws of a piece: place, address of the indices before, number of words */
static u32 nr, nz, fmt, *pend, pool, nk, kea[64]; static u8 kpr[64];
static inline void dma(const void *ls, u32 ea, u32 n, u32 c) { spu_writech(MFC_LSA, (u32)ls); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, ea); spu_writech(MFC_Size, n); spu_writech(MFC_TagID, 0); spu_writech(MFC_Cmd, c); }
static inline void done(void) { spu_writech(MFC_WrTagMask, ~0u); spu_writech(MFC_WrTagUpdate, 2); (void)spu_readch(MFC_RdTagStat); }

static int program(u32 a) {                                                     /* does the block begin with the command that loads a vertex program? */
    u32 k; for (k = 0; k < nk; k++) if (kea[k] == a) return kpr[k];
    dma(q, a & ~15u, 16, GET); done(); k = ((u32 *)q)[a >> 2 & 3] == 0x81e9c; if (nk < 64) { kea[nk] = a; kpr[nk++] = k; } return k;
}
/* looks for the end of the piece (a jump; a jump to itself is the place of a pixel program that another job, r_shaderpatch, has not written yet: the chip waits there; that job only writes these
 * 32 bytes, they begin at a multiple of 16, so they never share 16 bytes with a draw), notes the rigid draws, and takes out of this copy the calls that no rigid draw needs: bone matrices and draws of figures (blocks of our own parts,
 * they lie behind the game's part of the command memory: pool + 371b00.. and 379b00.., and hold only constants 0.. or one draw) and vertex programs that are replaced by another one before the next rigid draw. (filt.bin would load and check each of these programs.) */
static inline void off(u32 *w) { if (nz < ZN) { zc[nz].w = w; zc[nz++].v = *w; *w = 0; } }
#define NO(c) __builtin_expect(!!(c), 0)
#define YES(c) __builtin_expect(!!(c), 1)
static u32 *scan(u32 *w, u32 *e, u32 a) {
    nr = nz = 0; pend = 0;
    while (YES(w < e)) {
        const vu *p = (const vu *)((u32)w & ~15u); vu v = (vu)spu_or(spu_slqwbyte(p[0], (u32)w & 15), spu_rlmaskqwbyte(p[1], (int)((u32)w & 15) - 16)); u32 x = spu_extract(v, 0), n, k;
        if (NO(x == 0x41714 && w + 8 <= e && w[2] == 0x8181c && w[5] == 0x41808 && (w[7] & ~(0x7ffu << 18)) == 0x40001824)) {
            n = w[7] >> 18 & 0x7ff; if (NO(w + 10 + n > e)) return w;
            if (fmt != 0x11045) { dr[nr].w = w; dr[nr].a = w[3]; dr[nr++].nw = 10 + n; pend = 0; }
            w += 10 + n; continue;
        }
        if (YES(x && !(x & 0xa0030003))) {
            n = x >> 18 & 0x7ff; if (NO(w + 1 + n > e || x == 0x41714 && w + 8 > e)) return w;                          /* the command goes on behind this window */
            k = (0x1740 - (x & 0xfffc)) >> 2;                                                                            /* commands of other subchannels (bits 13..15) never match */
            if (NO(k < n)) { if (!(x >> 30)) fmt = w[1 + k]; else if (!k) fmt = w[n]; }
            w += 1 + n; continue;
        }
        if (!x) { w += spu_extract(spu_cntlz(spu_xor(spu_sl(spu_gather(spu_cmpeq(v, 0)), 28), spu_splats(0xf8000000u))), 0); continue; }   /* up to four zero words at once */
        k = (x & 0x1ffffffc) + IO; if ((x & 3) != 2) { if (k != a + ((u32)w - (u32)buf)) return w; w++; continue; }
        if (k - pool - 0x36fb00 < 0x90500) off(w); else if (program(k)) { if (pend) off(pend); pend = w; }
        w++;
    }
    return e;
}
static __attribute__((noinline)) void list(u32 hd, u32 end) {                   /* a function of its own: branch hints to filt.bin must not come before it is there */
    u32 pos = hd + 0x80, k, a, t0 = 0; if (head[1] & 2) t0 = clock_();
    S_fresh = 0; S_fd = *(u32 *)(JOB + 48); S_o = (u32)out; for (k = 0; k < 16; k++) st[k] = 0; st[13] = 1; nk = fmt = 0;                               /* nothing clears the variables of this program */
    dma(q, S_fd + 0xca500, 16, GET); done(); pool = ((u32 *)q)[2];
    for (k = 0; k < 400; k++) {
        u32 *w, *e, *l; a = pos & ~127u; dma(buf, a, PIECE, GET); done(); l = end - a < PIECE ? (u32 *)(buf + (end - a)) : (u32 *)(buf + PIECE);
        w = (u32 *)(buf + (pos - a)); e = scan(w, l, a); walk(w, e); run();
        { u32 i; for (i = 0; i < nz; i++) *zc[i].w = zc[i].v;                                                           /* a call can share 16 bytes with a changed draw */
          for (i = 0; i < nr; i++) { u32 *d = dr[i].w, s, t; if (d[0] && d[3] == dr[i].a) continue; s = (u32)d & ~15u; t = ((u32)(d + dr[i].nw) + 15) & ~15u; dma((void *)s, a + (s - (u32)buf), t - s, PUT); } }
        done(); pos = a + ((u32)e - (u32)buf); if (pos == end) break;
        if (e < l && (*e & 0xa0030003)) { if (*e >> 29 != 1 || *e & 3) break; pos = (*e & 0x1ffffffc) + IO; if (pos == hd + 0x10) break; }      /* a jump: the next piece; the last word of the list jumps to its head; anything unknown: stop */
        else if (e == w) break;                                                                                         /* pieces that lie one behind the other have no jump between them: go on with the first command that did not fit */
    }
    if (S_oe) swap(1);
    done(); if ((head[1] & 2) && head[4]) add(t0);
}
/* $3 = the position of the list (copy in the local store: +8 end, +20 head), $6 = place of this program in main memory; filt.bin lies directly in front of it */
__attribute__((section(".start"), noinline)) void lit(u32 *B, u32 x, u32 y, u32 ea) {
    u32 f = ea - (u32)FSIZE, hd = B[5], end = B[2], k, s;
    dma(q, f, 32, GET); done(); s = ((u32 *)q)[1];
    if (s & 0x40) { dma(q, FDS - *(u32 *)(JOB + 48) + 0xca500, 16, GET); done(); dma(q, ((u32 *)q)[2] + LATE, 16, GET); done(); if (((int *)q)[2] > 3) s = 0; }   /* the chip waits for us: see idle() in filt.c */
    if ((s & (*(u8 *)(JOB + 67) == 13 ? 0x10 : 0x20)) && hd) {                                                                 /* switch: 10 = list 13 (weapon, step 14), 20 = list 2 (step 15) */
        for (k = 0; k < KEEPN / 16; k++) keep[k] = ((vu *)KEEP)[k]; for (k = 0; k < 3; k++) keep[KEEPN / 16 + k] = ((vu *)B)[k];               /* B lies at 2f200, where filt.bin has its corners */
        dma(fbase, f, 0x4000, GET); dma(fpart2, f + 0x4000, FSIZE - 0x4000, GET); done(); spu_sync();
        list(hd, end);
        for (k = 0; k < KEEPN / 16; k++) ((vu *)KEEP)[k] = keep[k]; for (k = 0; k < 3; k++) ((vu *)B)[k] = keep[KEEPN / 16 + k];
        /* the job kernel does not load a program again when the next job on this SPE has the same one: so the code that lay here must come back. Job + 120 = place of the program in main memory, it lies at 4000 */
        f = *(u32 *)(JOB + 120) + ((u32)_low - 0x4000); dma(_low, f, 0x4000, GET); dma(_low + 0x4000, f + 0x4000, _lend - _low - 0x4000, GET);
        /* and so must the notes 'this block is already loaded' in the data of the job (24584, 24590, 245b0, 245c4, 245d4, 24630): their buffers lay between 24800 and 3b000. Fresh from the program = nothing is loaded */
        dma((void *)0x24580, *(u32 *)(JOB + 120) + 0x20580, 0xc0, GET); done(); spu_sync();
    }
    fin(B);
}
