/* pc.c: runs flat.c on a recorded picture (frame.cmd) on the PC: pc frame.cmd out.bin pool(hex) used(hex) mode(hex) [mask]: out.bin = command memory of the picture from pool on afterwards */
#define _GNU_SOURCE
#define _FILE_OFFSET_BITS 64
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#define PC
#include "flat.c"
u8 *MEM; u32 SW = 0x1000;
static FILE *f;
static void load(u32 a, u32 n) {                            /* bytes a..a+n out of the file into MEM */
    u32 q[2]; long pos = 64; fseek(f, 64, SEEK_SET);
    while (fread(q, 4, 2, f) == 2) {
        u32 b = __builtin_bswap32(q[0]), l = __builtin_bswap32(q[1]);
        if (b <= a && a + n <= b + l) { fseek(f, pos + 8 + (a - b), SEEK_SET); if (fread(MEM + a, 1, n, f) != n) exit(2); return; }
        pos += 8 + (long)l; fseek(f, pos, SEEK_SET);
    }
    exit(3);
}
int main(int c_, char **v) {
    FILE *g; u32 pool = strtoul(v[3], 0, 16), top = strtoul(v[4], 0, 16), pb = 0x100000, i; f = fopen(v[1], "rb");
    MEM = mmap(0, 0x40000000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); load(0x30000000, 0x5000000); load(pool, 0x410000);
    pb = R(pool + 8); W(0xe0be58, pb); W(0x1987480, 0x30000000); W(pb + 0xca508, pool); W(pb + 0xda268, top); W(0x1b7e508, c_ > 7 ? strtoul(v[7], 0, 16) : 0x36c000); W(pb + 0xca60c, R(pool + 12)); W(SW, strtoul(v[5], 0, 16)); W(SW + 4, c_ > 6 ? strtoul(v[6], 0, 16) : 0);
    flat_all(); printf("replaced %d, open %d, given up %d (reason %d), words read %d, written %d, command memory %x -> %x\n", R(SW + 8), R(SW + 12), R(SW + 16) & 0xffff, R(SW + 16) >> 16, R(SW + 20), R(SW + 24), R(SW + 32), R(SW + 36));
    g = fopen(v[2], "wb"); i = R(SW + 36); fwrite(MEM + pool, 1, i, g); fclose(g); return 0;
}
