/* cap.c: plugin for ppcrun: 59347c(p) = start one worker of the physics: runs the SPE program at once and writes everything that the workers of one kind (collision, solver) need into a file:
   records: 'J' type, mod, def, arg0..2 (8 words) and 'P' address + 4096 bytes as they were before the first worker */
#define PLUGIN
#include "ppcrun.c"
#define spe spe_
#include "spucore.c"
static cpu *G; static FILE *cf; static u8 *seen; static u32 curtype; static int group; static u8 *img[2]; static u32 len[2]; static spe_ *S; static char dir[300] = "@BO3_WSL@/build/wf1/spe_phys/cap/x";
static void w4(FILE *f, u32 x) { x = __builtin_bswap32(x); fwrite(&x, 4, 1, f); }
static void page(u32 ea) { u32 p = ea >> 12; if (seen[p]) return; seen[p] = 1; u8 b[4096]; rdblk(G, (u64)p << 12, b, 4096); fwrite("P", 1, 1, cf); w4(cf, p << 12); fwrite(b, 1, 4096, cf); }
static void pages(u32 ea, u32 n) { for (u32 a = ea & ~4095u; a < ea + n; a += 4096) page(a); }
static void ea_get(spe_ *s, u32 ea, void *p, u32 n) { pages(ea, n); rdblk(G, ea, p, n); }
static void ea_put(spe_ *s, u32 ea, const void *p, u32 n) { pages(ea, n); wrblk(G, ea, p, n); }
static void ea_log(spe_ *s, int kind, u32 cmd, u32 ls, u32 ea, u32 n) { }
static void w32(u32 a, u32 v) { S->LS[a] = v >> 24; S->LS[a + 1] = v >> 16; S->LS[a + 2] = v >> 8; S->LS[a + 3] = v; }
#define DIR "@BO3_WSL@/build/wf1/r2_waitscene/"
static void load(int k, const char *f) { FILE *q = fopen(f, "rb"); img[k] = malloc(0x20000); len[k] = fread(img[k], 1, 0x20000, q); fclose(q); }
int cap_name(cpu *C) { u32 a = C->r[3]; rdblk(C, a, dir, 250); group = 0; curtype = 0; return 0; }
int cap_job(cpu *C)
{
    G = C; if (!S) { S = aligned_alloc(128, (sizeof *S + 127) & ~127ul); memset(S, 0, sizeof *S); load(0, DIR "spe_nuge_physics.bin"); load(1, DIR "spe_nuge_collision.bin"); seen = malloc(1 << 20); }
    u32 p = C->r[3], type = rdmem(C, p, 4), k = type == 0xe48f18 ? 0 : 1, def = k ? 0xe138b0 : 0xe13880, mod = k ? 0x212b678 : 0x212b650, a[3]; int i;
    if (type != curtype) { char n[400]; if (cf) fclose(cf); snprintf(n, sizeof n, "%s_%d_%s.bin", dir, group++, k ? "coll" : "phys"); cf = fopen(n, "wb"); if (!cf) { snprintf(C->msg, sizeof C->msg, "cannot write %s", n); return -1; } memset(seen, 0, 1 << 20); curtype = type; }
    pages(def, 16); for (i = 0; i < 3; i++) a[i] = rdmem(C, p + 4 * i, 4);
    fwrite("J", 1, 1, cf); w4(cf, k); w4(cf, mod); w4(cf, def); for (i = 0; i < 3; i++) w4(cf, a[i]);
    wrmem(C, def + 8, 4, rdmem(C, def + 8, 4) + 1);
    spe_reset(S); memcpy(S->LS + 0x4000, img[k], len[k]); w32(0x3f80 + 12, mod); w32(0x3f80 + 28, def); w32(0x3f80 + 36, 0x2552200); w32(0x3f80 + 40, 0xe13740); w32(0x3f80 + 44, 0xe137c0); for (i = 0; i < 3; i++) w32(0x3f80 + 48 + 4 * i, a[i]);
    FW S->R[1].w[i] = 0x3ffd0; S->R[1].w[2] = 0x3ffd0 - 0x30000; S->R[0].w[3] = 0x3fffc; FW S->R[3].w[i] = 0x3f80; S->pc = 0x4000;
    int r = spe_run(S, 0x3fffc, 0, 400000000ull); if (r != 1) { snprintf(C->msg, sizeof C->msg, "SPE program %d: %s", k, S->msg); return -1; }
    fprintf(stderr, "%s worker: %.1f us, %llu instructions, %llu gets %llu puts %llu atomics, %llu waits %.1f us + atomics %.1f us, polls %llu\n", k ? "coll" : "phys", S->cyc / 3200., S->ninst, S->nget, S->nput, S->natom, S->nwait, S->waitdma / 3200., S->waitatom / 3200., S->polls); fflush(cf); return 0;
}
