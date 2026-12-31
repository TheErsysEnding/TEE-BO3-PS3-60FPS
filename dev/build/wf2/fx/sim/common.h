/* rsxsim: shared types, memory of the recording, state of one replay */
#ifndef COMMON_H
#define COMMON_H
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
#include <pthread.h>
#include <stdatomic.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <immintrin.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64; typedef int32_t i32; typedef int64_t i64;
#define ALN(n) __attribute__((aligned(n)))
#define i16_t_(x) ((int16_t)(x))
#define INL static inline __attribute__((always_inline))
#define NSTEP 48
#define MAXT 4
INL u32 be32(const void *p) { u32 x; memcpy(&x, p, 4); return __builtin_bswap32(x); }
INL u16 be16(const void *p) { u16 x; memcpy(&x, p, 2); return __builtin_bswap16(x); }
INL void wbe32(void *p, u32 x) { x = __builtin_bswap32(x); memcpy(p, &x, 4); }
INL float asf(u32 x) { float f; memcpy(&f, &x, 4); return f; }
INL u32 asu(float f) { u32 x; memcpy(&x, &f, 4); return x; }
INL float h2f(u16 h) { return _mm_cvtss_f32(_mm_cvtph_ps(_mm_cvtsi32_si128(h))); }
INL u16 f2h(float f) { return (u16)_mm_extract_epi16(_mm_cvtps_ph(_mm_set_ss(f), 0), 0); }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static u64 fnv(const void *p, size_t n) { const u8 *b = p; u64 h = 0xcbf29ce484222325ull; while (n--) { h ^= *b++; h *= 0x100000001b3ull; } return h; }

/* ---- statistics of one draw call ---- */
typedef struct {
    u32 no, addr, nidx, nvert, vp24, vp63, tri, tcull, tempty, tdraw, skipped; int step, sdraw, prim;
    u64 rast, qrast, qhz, qz, zpass, kill, written, same, hzkill;       /* pixels, 2x2 blocks, blocks that a perfect coarse test (8x8) lets through, blocks with a visible pixel, visible, thrown away by the program, written, written without a change */
    u64 fphash, vphash; u32 fpaddr, fpshape, ct, ninst, ntex, vpinst; u64 vprun;
    u32 zown, zread, final;   /* depth values that stay at the end of the step, of these: read later (shadow maps); pixels of the scene that stay */
    u32 color, zeta, blend, state; int x0, y0, x1, y1; u32 vaddr[16];
} DrawStat;

/* ---- one replay (A = as recorded, B = with changes) ---- */
typedef struct Ctx {
    int id; u8 *mem[2]; u32 msize[2];                                    /* 0 = memory of the chip, 1 = main memory */
    u32 r[0x800]; u32 vp[1024][4]; int vpl; u32 vpgen; float vc[1024][4]; int vcl; float imm[16][4];
    u32 *rep; u32 zcount; int cond;
    int prim; u32 *idx; int nidx, cidx; u32 *inl; int ninl, cinl; u32 daddr;
    void *surf; int nsurf; DrawStat *ds; int nds, cds; int step, sdraw; int off;     /* off: draw calls are left out */
} Ctx;
#define R(c, m) ((c)->r[(m) >> 2])
static u8 zero_page[1 << 16] ALN(4096); static u64 outside;
/* place of an offset; loc 0 = chip memory, 1 = main memory */
INL u8 *ptr(Ctx *c, int loc, u32 off) { off &= 0x7fffffff; if (__builtin_expect(off + 256 > c->msize[loc], 0)) { outside++; return zero_page; } return c->mem[loc] + off; }
/* owner of every depth value (number of the draw + 1) and mark 'was read', for the depth pictures between OWB and OWE of the chip memory */
#define OWB 0x01260000u
#define OWE 0x023b0000u
static u32 *own; static u8 *rdm;
extern int o_sub, o_threads, o_zround, o_hround, o_verbose;
#endif
