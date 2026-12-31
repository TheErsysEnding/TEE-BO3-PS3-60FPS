/* calculates with the original and the new function and compares; the game goes on with the original's answer */
typedef unsigned int u32; typedef unsigned long long u64; typedef struct { u32 calls, bad, none, maps[8], nodes, parts, planes, tests, ex[6], tb_o, tb_n; } st;
#define S ((st *)WORK)
u64 n_room(u64 xy, u64 z, int n, const u32 *m), o_room(u64 xy, u64 z, int n, const u32 *m);
static inline u32 tb(void) { u64 t; __asm__ volatile("mftb %0" : "=r"(t)); return (u32)t; }
u64 t_room(u64 xy, u64 z, int n, const u32 *m)
{
    u32 t0, t1, t2; u64 a, b; int i;
    if (S->calls & 1) { t0 = tb(); a = o_room(xy, z, n, m); t1 = tb(); b = n_room(xy, z, n, m); t2 = tb(); S->tb_o += t1 - t0; S->tb_n += t2 - t1; }
    else { t0 = tb(); b = n_room(xy, z, n, m); t1 = tb(); a = o_room(xy, z, n, m); t2 = tb(); S->tb_n += t1 - t0; S->tb_o += t2 - t1; }
    S->calls++; S->maps[n > 7 ? 7 : n]++; S->none += !a;
    for (i = 0; i < n; i++) { const u32 *w = (const u32 *)(unsigned long)m[i]; S->nodes += w[1] != 0; S->parts += w[5]; }
    if (a != b) { S->bad++; S->ex[0] = xy >> 32; S->ex[1] = xy; S->ex[2] = z >> 32; S->ex[3] = a; S->ex[4] = b; }
    return a;
}
