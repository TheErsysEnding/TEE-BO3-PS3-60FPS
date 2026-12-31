/* ents.c: new light calculation of the SPE program r_sceneents_model (one new light set for every moving model, 0.115 ms each in the old program).
   The same numbers in the same order as before, bit by bit; what is new:
   - static world data (tree of the map, probes, light grid) is read in lines of 128 bytes that stay in the local store until the job ends
   - the 56 directions are calculated four at a time, their products once per job
   - the 64 pixels are made four at a time
   Local store: 15ba0..15bff state (the start code of the program clears 15800..15cff at the start of EVERY job), 1f000..30fff tables and lines. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef int s32;
typedef vector float vf; typedef vector unsigned int vu; typedef vector signed int vi; typedef vector unsigned char vb; typedef vector unsigned short vh;
struct state { u32 init, novol, old3, ring, turn; };
#define ST ((volatile struct state *)0x15ba0)
#define GLOB (*(u8 **)0x15c50)
#define DIRS ((float *)0x15810)                     /* 56 directions, 12 bytes each, made by the old code at 6008 */
#define BASIS ((vf *)0x1f000)                       /* 14 x 8 vectors */
#define TAGS ((u32 *)0x1f800)                       /* 512 addresses of the lines */
#define LINES ((u8 *)0x20000)                       /* 512 lines */
#define ACC ((vf *)0x30100)                         /* 3 x 14 vectors: red, green, blue */
#define AOS ((vf *)0x30400)                         /* 56 vectors, the form the old functions use */
#define PIX ((vu *)0x30800)                         /* 14 vectors of pixels and the pixel of the empty places */
#define TEX ((vu *)0x30c00)                         /* 4 x 256 bytes on their way to the graphics memory */
#define TL 5                                        /* tag of the lines */
#define TP 6                                        /* 6..9 tags of the four pixel buffers */
#define SEC(x) __attribute__((section(".text." x)))
#define NI __attribute__((noinline))
#define IN static inline __attribute__((always_inline))
/* old functions that stay */
extern void old_consts(const float *coefs, float *blk);                          /* 7ef0 */
extern void old_lights(vf *vals, const float *pos);                              /* 6188 */
extern void old_default(u32 tex, float *inten, float *blk);                      /* 7dc0 */
extern u32 old_box(const float *pos, const float *lo, const float *hi);          /* 6690 */
extern void old_eval168(const u8 *src, vf *vals, vf scale);                      /* 67e0 */
/* one instruction each, so that the compiler can not melt them into others */
IN vf FM(vf a, vf b) { vf r; asm("fm %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
IN vf FA(vf a, vf b) { vf r; asm("fa %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
IN vf FS(vf a, vf b) { vf r; asm("fs %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
#define FMA(a, b, c) spu_madd(a, b, c)
#define FMS(a, b, c) spu_msub(a, b, c)
#define FNMS(a, b, c) spu_nmsub(a, b, c)             /* c - a * b */
#define V(x) spu_splats(x)
#define FBITS(x) ((vf)spu_splats((u32)(x)))
IN vf RECIP(vf x, vf num) { vf e = spu_re(x), t = FM(num, e); return FMA(FNMS(t, x, num), e, t); }   /* num / x like the compiler of the game does it */

/* ---- lines: 512 places of 128 bytes; a line stands in its first place or, when that one is taken, in its second place */
#define SPAN ((vu *)0x31000)                        /* 256 bytes: a piece that lies in two lines */
#define P1(ea) ((ea) >> 7 & 511)
#define P2(ea) ((((ea) >> 7) + 171 + ((ea) >> 16) * 37) & 511)
IN void start(u32 t, u32 i)
{
    spu_writech(MFC_LSA, (u32)LINES + i * 128); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, t); spu_writech(MFC_Size, 128); spu_writech(MFC_TagID, TL); spu_writech(MFC_Cmd, 0x40); TAGS[i] = t;
}
IN void settle(void) { spu_writech(MFC_WrTagMask, 1 << TL); spu_writech(MFC_WrTagUpdate, 2); spu_readch(MFC_RdTagStat); }
/* place of a line that is not in its first place; loads it when it is in none; bit 31 = the transfer still runs */
extern u32 place(u32 ea); extern u8 *miss(u32 ea); extern u8 *two(u32 ea); extern void pre(u32 ea); extern u32 rd32(u32 ea); extern u32 rd8(u32 ea); extern u8 *spanf(u32 ea, u32 n); extern vf ld4f(u32 ea); extern void begin(void);
extern void n_paint(u32 tex); extern void n_eval(u32 ea, vf *coef, vf scale, int add); extern u32 walk(u32 W, vf px, vf py, vf pz); extern void fromaos(int add, const vf *s); extern vu n_rows(const u32 *H, const u32 *v, u32 *def);
extern void n_finish(const u32 *H, const u16 *idx, const vf *scale, u32 n, const float *pos, u32 tex, float *blk);
IN u8 *at(u32 ea) { u32 i = P1(ea); if (__builtin_expect(TAGS[i] != (ea & ~127u), 0)) return miss(ea); return LINES + i * 128 + (ea & 127); }
IN u8 *span(u32 ea, u32 n) { if (__builtin_expect((ea & 127) + n > 128, 0)) return two(ea); return at(ea); }
IN u32 rd16(u32 ea) { return *(u16 *)at(ea); }
IN vu ldu(const u8 *a)                              /* 16 bytes from any local address */
{
    vu p = *(vu *)((u32)a & ~15u), q = *(vu *)((u32)(a + 15) & ~15u); u32 s = (u32)a & 15;
    return spu_or(spu_slqwbyte(p, s), spu_rlmaskqwbyte(q, (s32)s - 16));
}
IN vf ld4(u32 ea) { return (vf)ldu(span(ea, 16)); }
