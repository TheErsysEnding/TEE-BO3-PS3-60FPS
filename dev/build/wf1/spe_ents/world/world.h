/* world.h: common parts of the new loops of r_add_bsp, r_add_bsp_sun, r_add_staticmodel, r_add_staticmodel_sun */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef int s32;
typedef vector float vf; typedef vector unsigned int vu; typedef vector unsigned char vb;
#define NI __attribute__((noinline))
#define IN static inline __attribute__((always_inline))
#define SEC(x) __attribute__((section(".text." x)))
IN vf FM(vf a, vf b) { vf r; asm("fm %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
IN vf FA(vf a, vf b) { vf r; asm("fa %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
IN vf FS(vf a, vf b) { vf r; asm("fs %0,%1,%2" : "=r"(r) : "r"(a), "r"(b)); return r; }
#define HI ((vb){0,1,2,3,16,17,18,19,4,5,6,7,20,21,22,23})
#define LO ((vb){8,9,10,11,24,25,26,27,12,13,14,15,28,29,30,31})
#define SPL(k) ((vb)spu_splats((u32)(0x00010203 + 0x04040404 * (k))))
#define BITS ((u32 *)0xde00)
#define TW 20                                       /* tags of the windows: 20, 21 (the old program uses 20 to 23 for its windows), 22 = flags */
IN void dma(u32 ls, u32 ea, u32 n, u32 tag, u32 cmd) { spu_writech(MFC_LSA, ls); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, ea); spu_writech(MFC_Size, n); spu_writech(MFC_TagID, tag); spu_writech(MFC_Cmd, cmd); }
IN void wait_tag(u32 t) { spu_writech(MFC_WrTagMask, 1u << t); spu_writech(MFC_WrTagUpdate, 2); spu_readch(MFC_RdTagStat); }
IN void clean_tags(void) { spu_writech(MFC_WrTagMask, 15u << TW); spu_writech(MFC_WrTagUpdate, 2); spu_readch(MFC_RdTagStat); }
IN vu ldu(const u8 *a) { vu p = *(vu *)((u32)a & ~15u), q = *(vu *)((u32)(a + 15) & ~15u); u32 s = (u32)a & 15; return spu_or(spu_slqwbyte(p, s), spu_rlmaskqwbyte(q, (s32)s - 16)); }
IN u32 mul16(u32 a, u32 b) { return spu_extract(spu_mulo((vector unsigned short)spu_promote(a, 0), (vector unsigned short)spu_promote(b, 0)), 0); }
/* a stream of records: windows of 64, two halves in the local store (the buffers of the old program: struct at a: base, room of a half, bytes, count; +32: address of record 0)
   starts window n of the stream into half h; answer: local store address of record 0 of the whole stream */
extern vu fetch2(u32 n, u32 h);
IN u32 fetch(u32 a, u32 n, u32 h)
{
    vu q = *(vu *)a, r = *(vu *)(a + 32), hh = spu_splats(h), bytes = spu_rlqwbyte(q, 8), off = (vu)spu_mulo((vector unsigned short)bytes, (vector unsigned short)spu_promote(n, 0)), ea = spu_add(r, off), m = spu_and(ea, 15), ls = spu_add(q, spu_and(spu_rlqwbyte(q, 4), spu_cmpgt(hh, 0)));
    spu_writech(MFC_LSA, spu_extract(ls, 0)); spu_writech(MFC_EAH, 0); spu_writech(MFC_EAL, spu_extract(spu_sub(ea, m), 0)); spu_writech(MFC_Size, spu_extract(spu_add(bytes, spu_and(spu_cmpgt(m, 0), 16)), 0)); spu_writech(MFC_TagID, TW + h); spu_writech(MFC_Cmd, 0x40);
    return spu_extract(spu_sub(spu_add(ls, m), off), 0);
}
/* four or five neighbours: x = quads at a, a + 16, ..; the pattern that moves the byte a to the front */
IN vb pat(u32 a) { return (vb)spu_add((vu)((vb){0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15}), (vu)spu_splats((u8)(a & 15))); }
#define Q(a) (*(vu *)((a) & ~15u))
#define HOIST(x) asm("" : "=r"(x) : "0"(x))
/* a loop inside an old function: that one has saved r80 to r98, everything above is saved here (r99 to r107, checked by mkw.py); n_entry falls through into the loop, n_exit goes back */
#define STUBS(sec) asm(".section .text.entry,\"ax\"\n.align 4\n.globl n_entry\nn_entry:\n stqd $99,-16($1)\n stqd $100,-32($1)\n stqd $101,-48($1)\n stqd $102,-64($1)\n stqd $103,-80($1)\n stqd $104,-96($1)\n stqd $105,-112($1)\n stqd $106,-128($1)\n stqd $107,-144($1)\n ai $1,$1,-176\n .section .text." sec ",\"ax\"\n.globl n_exit\nn_exit:\n ai $1,$1,176\n lqd $99,-16($1)\n lqd $100,-32($1)\n lqd $101,-48($1)\n lqd $102,-64($1)\n lqd $103,-80($1)\n lqd $104,-96($1)\n lqd $105,-112($1)\n lqd $106,-128($1)\n lqd $107,-144($1)\n br old_tail\n .previous\n");
/* a loop in the place of a whole old function whose frame was `old` bytes with n0 registers saved from r80 on: they are saved at the same places, r(80+n0) to r107 below the old frame, so everything the old function had on its stack
   (its list of surfaces) can stay where it was. n_entry moves r3, r5, r6 to r84, r81, r90; R - old = address of the old frame = r1 + LOWER */
#define LOWER 304
#define STUBF(sec, old) asm(".section .text.entry,\"ax\"\n.align 4\n.globl n_entry\nn_entry:\n stqd $0,16($1)\n .irp r,80,81,82,83,84,85,86,87,88,89,90\n stqd $\\r,-16*(\\r-79)($1)\n .endr\n .irp r,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107\n stqd $\\r,-" #old "-16*(\\r-91)($1)\n .endr\n ori $84,$3,0\n ori $81,$5,0\n ori $90,$6,0\n il $2,-" #old "-304\n ai $3,$1,0\n a $1,$1,$2\n stqd $3,0($1)\n .section .text." sec ",\"ax\"\n.globl n_exit\nn_exit:\n il $2," #old "+304\n a $1,$1,$2\n .irp r,80,81,82,83,84,85,86,87,88,89,90\n lqd $\\r,-16*(\\r-79)($1)\n .endr\n .irp r,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107\n lqd $\\r,-" #old "-16*(\\r-91)($1)\n .endr\n lqd $0,16($1)\n bi $0\n .previous\n");
