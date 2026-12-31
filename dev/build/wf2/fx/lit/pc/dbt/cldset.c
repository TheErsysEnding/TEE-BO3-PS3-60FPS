/* cldset.c: makes the second copy of the places of the 1024 drops, in the order of the cells of the grid (one drop lies in every cell of 8 x 8 x 16 cells, the game shuffles the numbers with a shift register).
 * The game's own buffer stays as it is.  Work memory (16 bytes, read by the loaded piece of the job r_draw_lit): 0 switches (1 = clouds as the game draws them, 2 = no marks per draw),
 * 1 place of the game's buffer for the chip (0 = no copy), 2 place of the copy */
typedef unsigned int u32; typedef short s16;
#define WK ((volatile u32 *)CLW)
/* buf = buffer of the game (4 picture corners, 2048 places of 3 numbers with 16 bit), dst = room for 6144 bytes, both as the processor sees them */
void cld_setup(u32 buf, u32 dst) {
    volatile u32 *W = WK; const s16 *s = (const s16 *)(buf + 16); s16 *d = (s16 *)dst; u32 i, a = 0, r = 511, bad = buf & 15; W[1] = 0;
    for (i = 0; i < 1024; i++) {
        u32 x = i >> 7, y = i >> 4 & 7, z = i & 15; const s16 *p = s + 3 * a; s16 *q = d + 3 * (x << 7 | y >> 1 << 5 | z << 1 | (y & 1));
        q[0] = p[0]; q[1] = p[1]; q[2] = p[2];
        bad |= ((u32)(p[0] + 32770 - (int)(x << 13)) > 8196) | ((u32)(p[1] + 32770 - (int)(y << 13)) > 8196) | ((u32)(p[2] + 32770 - (int)(z << 12)) > 4100);         /* every drop has to lie in its cell */
        r = r >> 1 ^ (-(r & 1) & 576); a = r;
    }
    W[2] = ((dst & 0x7fffffff) - 0x30000000) | 0x80000000; __asm__ volatile("sync"); if (!bad) W[1] = (((buf + 16) & 0x7fffffff) - 0x30000000) | 0x80000000;
}
