/* small stand-in for the game: same job structures, known run times */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <setjmp.h>
#include <sys/ppu_thread.h>
#include <sys/process.h>
#include <sys/timer.h>
#include <cell/gcm.h>
#include <cell/pad.h>
SYS_PROCESS_PARAM(1001, 0x10000)
typedef struct mod { const char *name; uint32_t type, code, spu, size, flag; volatile uint32_t queued, exec; struct mod *next; uint32_t pad; } mod_t;
#define NI __attribute__((noinline))
mod_t m_spe = { "test_spe", 0 }, m_ppe = { "test_ppe", 1 }, m_both = { "test_both", 2 };
mod_t *g_modlist; volatile uint32_t poolmem[32] __attribute__((aligned(128))); volatile uint32_t *g_pool;
uint64_t workmem[3][20] __attribute__((aligned(128))); void *g_workers; uint32_t g_nworkers = 0;
uint64_t g_threads[16]; static struct { uint32_t put, get, ref; } ctl; void *ctlfn(void) { return &ctl; } uint32_t g_ctrlslot;
struct dv { uint32_t a; uint8_t b, c, type, e; uint32_t val; } d_fps = { 0, 0, 0, 6, 0, 60 }, d_vs = { 0, 0, 0, 1, 0, 0x01000000 }, d_draw = { 0, 0, 0, 6, 0, 0 };
struct dv *g_maxfps = &d_fps, *g_vsync = &d_vs, *g_drawfps = &d_draw; char bigbss[300000]; const char filler[0x1400] = { 1 };
static uint64_t tb(void) { uint64_t t; do __asm__ volatile("mftb %0" : "=r"(t)); while (!(uint32_t)t); return t; }
static NI void spin(int us) { uint64_t e = tb() + us * 79800ULL / 1000; while (tb() < e); }
NI long long work_args(int a, int b, int c, int d, int e, int f, int g, int h, long long i9, double x, float y) { spin(2000); return a + 2*b + 3*c + 4*d + 5*e + 6*f + 7*g + 8LL*h + 9*i9 + (long long)(x * 100) + (long long)(y * 1000); }
NI double work_float(double x) { spin(1000); return x * 1.5; }
NI int work_rec(int n) { spin(100); return n ? n + work_rec(n - 1) : 0; }
static jmp_buf jb; volatile int thrown;
NI int work_jump(int n) { spin(200); if (n % 7 == 0) { thrown++; longjmp(jb, 5); } return n * 3; }
NI int work_shared(int n) { spin(50); return n ^ 0x5a5a; }
NI int both(int n) { int r = work_shared(n); return r + 1; }   /* one call site, two threads */
NI void swap(void) { spin(300); }
/* drawing steps: all argument registers must survive the wrapper, and both kinds of results */
NI long long draw_i(int a, int b, int c, int d, int e, int f, int g, int h) { spin(60); return a + 2LL*b + 3*c + 4*d + 5*e + 6*f + 7*g + 8*h; }
NI double draw_f(int n, double a, double b, double c, float d, double e, double f, double g) { spin(40); return n + a + 2*b + 3*c + 4*d + 5*e + 6*f + 7*g; }
/* same instructions and registers as the wait loop at 0x1935c and the pause at 0x153aac of the game */
void flushwait(volatile uint64_t *cnt, uint64_t target); void pause1ms(void);
__asm__(".text\n.globl .flushwait\n.type .flushwait,@function\n.flushwait:\n stdu 1,-144(1)\n std 29,112(1)\n std 31,120(1)\n mr 29,3\n mr 31,4\n"
".globl .fw_loop\n.fw_loop:\n ld 3,0(29)\n cmpld 3,31\n ble 1f\n.globl .fw_at\n.fw_at:\n li 11,141\n li 3,50\n sc\n b .fw_loop\n1: ld 29,112(1)\n ld 31,120(1)\n addi 1,1,144\n blr\n"
".globl .us_fn\n.us_fn:\n stdu 1,-112(1)\n mflr 0\n std 0,128(1)\n li 11,141\n sc\n ld 0,128(1)\n mtlr 0\n addi 1,1,112\n blr\n"
".globl .pause1ms\n.type .pause1ms,@function\n.pause1ms:\n stdu 1,-112(1)\n mflr 0\n std 0,128(1)\n b .ps_at\n nop\n.globl .ps_at\n.ps_at:\n li 3,1000\n.globl .ps_ret\n.ps_ret:\n bl .us_fn\n nop\n ld 0,128(1)\n mtlr 0\n addi 1,1,112\n blr\n"
".section \".opd\",\"aw\"\n.align 2\n.globl flushwait\nflushwait: .long .flushwait,.TOC.@tocbase32\n.globl pause1ms\npause1ms: .long .pause1ms,.TOC.@tocbase32\n.text\n");
volatile uint64_t group __attribute__((aligned(16))); volatile uint32_t kick, waitbad; uint64_t tw, tp;
volatile int stop; volatile uint32_t bad, otherok; volatile uint32_t sink;
NI void frame(int n)
{
    long long r; double f; int k;
    r = work_args(1, 2, 3, 4, 5, 6, 7, 8, n, 1.25, 2.5f); if (r != 1+4+9+16+25+36+49+64 + 9LL*n + 125 + 2500) bad |= 1;
    f = work_float(n); if (f != n * 1.5) bad |= 2;
    k = work_rec(3); if (k != 6) bad |= 4;
    k = setjmp(jb); if (!k) { k = work_jump(n); if (k != n * 3) bad |= 8; } else if (k != 5) bad |= 16;
    { uint64_t a = tb(), b; for (k = 0; k < 20; k++) { group = 3ULL << 32 | 1; kick = k * 9 + 1; flushwait(&group, 0); if (group) waitbad++; } b = tb(); tw += b - a; pause1ms(); tp += tb() - b; }
    if (draw_i(n, 2, 3, 4, 5, 6, 7, 8) != n + 4+9+16+25+36+49+64) bad |= 256;
    if (draw_f(n, 1.5, 2.5, 3.5, 4.5f, 5.5, 6.5, 7.5) != n + 1.5+5+10.5+18+27.5+39+52.5) bad |= 512;
    for (k = 0; k < 10; k++) if (both(n + k) != ((n + k) ^ 0x5a5a) + 1) bad |= 32;
}
uint32_t pframes, pcross, pstick, pconn, ppress;
NI void padframe(void)
{
    static CellPadInfo2 pi; static CellPadData pd; volatile int guard = 0x1234;
    if (cellPadGetInfo2(&pi) == 0 && (pi.port_status[0] & 1)) pconn++;
    if (cellPadGetData(0, &pd) == 0 && pd.len >= 8) { pframes++; if (pd.button[3] & 0x40) pcross++; if (pd.button[6] == 0 && pd.button[4] == 200) pstick++; if (pd.len == 24 && pd.button[14] == 255) ppress++; }
    if (guard != 0x1234) bad |= 128;
}
static void other(uint64_t a) { int n = 0; (void)a; while (!stop) { if (both(n) != (n ^ 0x5a5a) + 1) bad |= 64; n++; otherok++; if (!(n & 63)) sys_timer_usleep(500); } sys_ppu_thread_exit(0); }
/* finishes a job group after a given number of microseconds */
static void worker(uint64_t a) { (void)a; while (!stop) { uint32_t us = kick; if (us) { kick = 0; spin(us); group = 0; } } sys_ppu_thread_exit(0); }
/* job counters: 4 of 6 busy for half of the time */
static void jobs(uint64_t a) { (void)a; while (!stop) { m_spe.exec = 4; m_ppe.exec = 1; m_spe.queued = 10; poolmem[0x5c/4] = 5; poolmem[0x58/4] = 10; ctl.put = ctl.get = 16; sys_timer_usleep(5000); m_spe.exec = 0; m_ppe.exec = 0; m_spe.queued = 0; poolmem[0x5c/4] = 0; poolmem[0x58/4] = 0; ctl.put = 32; sys_timer_usleep(5000); } sys_ppu_thread_exit(0); }
int main(int argc, char **argv)
{
    sys_ppu_thread_t t; int n = 0; uint64_t next; FILE *o;
    printf("GAME main argc=%d argv0=%s\n", argc, argc ? argv[0] : "-");
    g_modlist = &m_spe; m_spe.next = &m_ppe; m_ppe.next = &m_both; g_ctrlslot = (uint32_t)(uintptr_t)ctlfn; bigbss[299999] = filler[n & 1023];
    cellPadInit(4); sys_ppu_thread_get_id(&t); g_threads[0] = t;
    sys_ppu_thread_create(&t, other, 0, 1002, 0x8000, 0, "other"); g_threads[1] = t;
    sys_ppu_thread_create(&t, jobs, 0, 500, 0x8000, 0, "jobs");
    sys_ppu_thread_create(&t, worker, 0, 1000, 0x4000, 0, "worker");
    sys_timer_sleep(1); g_workers = workmem; g_nworkers = 3; g_pool = poolmem;
    next = tb();
    for (n = 1; n < FRAMES; n++) { swap(); padframe(); frame(n); workmem[1][0x90/8] += 79800ULL * 3; while (tb() < next) sys_timer_usleep(200); next = (tb() > next + 7980000 ? tb() : next) + 79800000 / 50; }
    stop = 1; o = fopen("/dev_hdd0/tmp/tee_game_result.txt", "w");
    if (o) { fprintf(o, "frames=%d bad=%x thrown=%d other=%u waitbad=%u | pad gelesen %u verbunden %u kreuz %u druck %u stick %u\n", n, bad, thrown, otherok, waitbad, pframes, pconn, pcross, ppress, pstick); fclose(o); }
    printf("GAME done bad=%x thrown=%d other=%u\n", bad, thrown, otherok); sys_timer_sleep(1);
    return 0;
}
