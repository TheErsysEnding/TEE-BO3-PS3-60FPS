/* ctest.c: old and new copy loop with the same arguments, whole memory and registers 2 to 6 compared.  Runs as a job program of its own in the interpreter. */
#include <spu_intrinsics.h>
typedef unsigned int u32; typedef unsigned char u8;
extern void oldcopy(void), newcopy(void);
static vector unsigned int A[256], B[256];
static u32 seed = 1; static u32 rnd(void) { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return seed; }
static void call(void (*f)(void), u32 t, u32 s, u32 n, vector unsigned int *r)
{
    register u32 r3 asm("3") = t, r4 asm("4") = s, r5 asm("5") = n; register vector unsigned int r2 asm("2"), r6 asm("6");
    asm volatile("ori $78,$0,0\n bisl $0,%5\n ori $0,$78,0" : "+r"(r3), "+r"(r4), "+r"(r5), "=r"(r2), "=r"(r6) : "r"(f) : "78", "7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "memory");
    r[0] = spu_splats(r3); r[1] = spu_splats(r4); r[2] = spu_splats(r5); r[3] = n >= 16 ? r2 : spu_splats(0u); r[4] = r6;
}
static u32 nr2, nr6;
static u32 one(u32 t, u32 s, u32 n)
{
    vector unsigned int x[5], y[5]; u32 bad = 0; int i;
    for (i = 0; i < 256; i++) A[i] = B[i] = spu_insert(rnd(), spu_splats((u32)i * 77), 1);
    call(oldcopy, (u32)A + t, (u32)A + s, n, x); call(newcopy, (u32)B + t, (u32)B + s, n, y); u32 d = (u32)B - (u32)A;
    for (i = 0; i < 256; i++) if (spu_extract(spu_gather(spu_cmpeq(A[i], B[i])), 0) != 15) bad++;
    for (i = 0; i < 3; i++) if (spu_extract(x[i], 0) + d != spu_extract(y[i], 0)) bad++;
    if (spu_extract(spu_gather(spu_cmpeq(x[3], y[3])), 0) != 15) bad++, nr2++;
    if (spu_extract(x[4], 0) != spu_extract(y[4], 0)) bad++, nr6++;                                    /* only the first word counts: the others depend on what stood in the unused parts of $4 and $5 */
    return bad != 0;
}
int main_(void)
{
    u32 bad = 0, n, k; vector unsigned int *w = A;
    for (n = 0; n <= 1100; n += n < 280 ? 1 : 13) bad += one(2048 + 64, 16, n);                    /* the way the game uses it, every size */
    for (k = 0; k < 1500; k++) { u32 s = rnd() % 1500, t = rnd() % 1500, m = rnd() % 900; bad += one(t, s, m); }      /* anywhere, any alignment, any overlap */
    for (k = 0; k < 330; k++) bad += one(600 + k, 600, 640);                                        /* target a little behind the source */
    for (k = 0; k < 200; k++) bad += one(600, 600 + k, 640);
    (void)w; return bad << 16 | (nr2 != 0) << 13 | (nr6 != 0) << 14 | 0x234;
}
