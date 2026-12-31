/* Remote control for automatic test runs of the original game (offline, own test console only).
 * A text file with one command per line is put on the console; the last line must be "end".
 *   pad ms buttons [lx ly rx ry]   buttons hex: high byte = second pad byte (X 4000, O 2000, square 8000, triangle 1000,
 *                                  R1 0800, L1 0400, R2 0200, L2 0100), low byte = first (up 10 right 20 down 40 left 80 start 8 select 1 L3 2 R3 4)
 *   wait ms | cmd text | shot | dump addr len | r32 addr n | w32 addr value | god 0/1 | tp x y z pitch yaw | where
 *   dvar slot 0/1                  switch of the game (yes/no kind only), written straight into its value; "cmd set" is refused:
 *                                  protected switches end in the game's error handler and froze the console on 2026-12-29
 *   mark text                      cuts the measuring window here; "mark ende" closes a phase | idle 0/1 measure free PPE time
 *   gpu 0/1                        time stamps of the graphics chip around the drawing steps (needs a build with "gpu" sites)
 *   skip step 0/1                  leave out a drawing step (index in the "gpu" list of the build)
 *   clip step w h                  tiny drawing window for one step (0 0 = off): what remains is the work on the vertices
 *   rsx n us                       n samples of the graphics chip's read position every us microseconds, into the dump file
 *   snap addr len [addr len ...]   stops the drawing thread after a picture and saves these ranges into the dump file
 *   load                           writes the blocks of the load file (address, length, data) into memory while the drawing thread stands still
 *   code addr word ...             changes program code of the running game through the kernel part of the custom firmware (Cobra)
 *   prio thread value              priority 1000 to 1100 of a game thread (smaller = first)
 *   call fn a b c d                direct call, for the start script (tee_auto_start.txt, runs before the game's main function)
 *   regs                           stack and thread pointer of main, server and drawing thread
 *   kvic                           finds the place where the kernel saves the registers of an interrupted thread (own test thread with known values)
 *   kpk offset n | kscan value [distance value2]   reads the first 8 MB of the kernel (read only), offset without the leading 80000000...
 *   kthr process                   all threads of the process with their places in the kernel | kstk place   user addresses on the kernel stack of a thread
 *   maps / snapall                         list of all readable memory ranges / their contents after a picture into tee_dump.bin
 *   words 0|1                              writes the pairs address, word of tee_words0/1.bin into the program while no game thread runs (switching between two layouts)
 *   prof ms us kPC kLR kR1 place ...               every us microseconds both hardware threads are stopped for a moment and the program counter,
 *                                  the return address and the call chain of the given threads are saved (order main, server, drawing, others)
 *   mcall/scall fn a b c d         call on the main / server thread | repeat n ... next | take 0/1 (own pad off/on) | mark text */
#define CMDF "/dev_hdd0/tmp/tee_auto.txt"
#define ACKF "/dev_hdd0/tmp/tee_auto_ok.txt"
#define SHOTF "/dev_hdd0/tmp/tee_shot.raw"
#define DUMPF "/dev_hdd0/tmp/tee_dump.bin"
#define LOADF "/dev_hdd0/tmp/tee_load.bin"
#ifdef STANDIN
#define CODE_END 0x20000u
#else
#define CODE_END 0xdd0000u   /* below this address the game's memory is read only */
#endif
#define STARTF "/dev_hdd0/tmp/tee_auto_start.txt"   /* same commands, run once before the game's main function */
#define STARTF2 "/app_home/tee_auto_start.txt"        /* the same for tests in RPCS3 */
#define GTOC   0xdf1e60
#define F_CBUF 0x5a657c      /* add text to the game's command buffer */
#define F_UNLINK 0x5eeaf4
#define F_LINK 0x5eec80
#define F_PS2ES 0x72831c
#define F_ANGLES 0x2ebe38
#define F_DISPINFO 0xa39d34
#define F_DISPID 0xa39ef4
#define STUB0 0xa39ad4
#define STUB1 0xa3c0f4
#define BOOLT 1u              /* type byte of a yes/no switch */
#define ENT0 0x17bb2e8u      /* entity 0 = the player */
#define LEVEL 0x1744a00u

typedef struct { u32 fn, toc; } opd_t;
static volatile struct { u32 on, btn; u8 lx, ly, rx, ry; u32 calls; } P = { 0, 0, 128, 128, 128, 128, 0 };
static volatile u32 god, tp_on; static volatile float tpv[5];
static volatile u32 m_req, s_req, m_res, s_res; static u32 m_a[7], s_a[7];
static char cbuf[4096], line_cmd[256]; static u64 boot_t;

static u32 my_toc(void) { u32 t; __asm__ volatile("mr %0,2" : "=r"(t)); return t; }
static u32 gcall(u32 fn, u32 toc, const u32 *a)
{
    volatile opd_t d; if (fn >= STUB0 && fn <= STUB1) toc = my_toc();   /* import stubs store r2 over the saved one */
    d.fn = fn; d.toc = toc;
    return ((u32 (*)(u32, u32, u32, u32))(uintptr_t)&d)(a[0], a[1], a[2], a[3]);
}

static volatile struct { u32 r1, r13, base, size; u64 id; } TR[3];        /* main, server, drawing thread */
static void cap(u32 i)
{
    u32 a, b; sys_ppu_thread_stack_t k; sys_ppu_thread_t id; if (TR[i].r13) return;
    __asm__ volatile("mr %0,1; mr %1,13" : "=r"(a), "=r"(b)); sys_ppu_thread_get_stack_information(&k); sys_ppu_thread_get_id(&id);
    TR[i].r1 = a; TR[i].base = k.pst_addr; TR[i].size = k.pst_size; TR[i].id = id; TR[i].r13 = b;
}
static int cb_pad(u32 port, u32 data, int ret)
{
    volatile uint16_t *b = (volatile uint16_t *)(uintptr_t)(data + 4); u32 i, v;
    if (!P.on || port) return ret;
    v = P.btn; *(vu32 *)(uintptr_t)data = 24; P.calls++;
    for (i = 0; i < 24; i++) b[i] = 0;
    b[2] = v & 255; b[3] = v >> 8 & 255; b[4] = P.rx; b[5] = P.ry; b[6] = P.lx; b[7] = P.ly;
    b[8] = v & 0x20 ? 255 : 0; b[9] = v & 0x80 ? 255 : 0; b[10] = v & 0x10 ? 255 : 0; b[11] = v & 0x40 ? 255 : 0;
    b[12] = v & 0x1000 ? 255 : 0; b[13] = v & 0x2000 ? 255 : 0; b[14] = v & 0x4000 ? 255 : 0; b[15] = v & 0x8000 ? 255 : 0;
    b[16] = v & 0x400 ? 255 : 0; b[17] = v & 0x800 ? 255 : 0; b[18] = v & 0x100 ? 255 : 0; b[19] = v & 0x200 ? 255 : 0;
    return 0;
}
/* without a switched on controller the game would pause: report port 0 as connected while the script plays */
static int cb_info(u32 info, u32 x, int ret)
{
    vu32 *w = (vu32 *)(uintptr_t)info; (void)x;
    if (!P.on) return ret;
    w[2] &= ~1u;                                       /* pad not taken by the system menu */
    if (ret || !(w[3] & 1)) { w[3] = 1; w[17] = 0; if (!w[1]) w[1] = 1; }
    return 0;
}
static void cb_main(void) { cap(0); if (m_req) { m_res = gcall(m_a[0], GTOC, m_a + 1); __asm__ volatile("lwsync"); m_req = 0; } }
static void cb_srv(void)
{
    cap(1);
#ifndef STANDIN
    u32 cl = rd(ENT0 + 468);
    if (cl > 0x10000 && cl < 0x10000000) {
        if (god == 1) *(vu32 *)(uintptr_t)(cl + 32) |= 1;
        else if (god == 2) { *(vu32 *)(uintptr_t)(cl + 32) &= ~1u; god = 0; }
        if (tp_on) {
            u32 a[4] = { ENT0, 0, 0, 0 }, i; static float ang[3];
            gcall(F_UNLINK, GTOC, a);
            for (i = 0; i < 3; i++) *(volatile float *)(uintptr_t)(cl + 48 + 4 * i) = tpv[i];
            if (rd(ENT0 + 840) != rd(LEVEL + 2412)) { *(vu32 *)(uintptr_t)(cl + 300) ^= 2; *(vu32 *)(uintptr_t)(ENT0 + 840) = rd(LEVEL + 2412); }
            a[0] = cl; a[1] = ENT0; a[2] = 1; a[3] = 1; gcall(F_PS2ES, GTOC, a);
            for (i = 0; i < 3; i++) *(volatile float *)(uintptr_t)(ENT0 + 432 + 4 * i) = tpv[i];
            a[0] = ENT0; gcall(F_LINK, GTOC, a);
            ang[0] = tpv[3]; ang[1] = tpv[4]; ang[2] = 0; a[1] = (u32)(uintptr_t)ang; gcall(F_ANGLES, GTOC, a);
            tp_on = 0;
        }
    }
#endif
    if (s_req) { s_res = gcall(s_a[0], GTOC, s_a + 1); __asm__ volatile("lwsync"); s_req = 0; }
}

/* waits until *p is no longer v, at most ms; measured by the clock, because a sleep can take far longer than asked when the processor is full */
static int waitn(volatile u32 *p, u32 v, u32 ms) { u64 e = tb() + (u64)ms * 79800; while (*p == v) { if (tb() > e) return 1; usl(1000); } return 0; }
/* ---------- time stamps of the graphics chip: written into the command stream before and after a drawing step ---------- */
static u32 g_calls, g_lab, g_clip, g_cw, g_ch, g_clipped; static volatile u32 g_snap;
#define LABEL 230u                                                        /* a label number the game does not use (it uses 64 and 247) */
static void gput(const u32 *w, u32 n)                                     /* writes graphics commands into the current command buffer */
{
#ifndef STANDIN
    u32 d = rd(0xa79bd4), c, p, i; if (d < 0x10000 || !(c = rd(d + 160))) return;
    p = rd(c + 8); if (p + 4 * n > rd(c + 4)) { g_miss++; return; }       /* no room before the next buffer change: leave it out */
    for (i = 0; i < n; i++) ((vu32 *)(uintptr_t)p)[i] = w[i];
    *(vu32 *)(uintptr_t)(c + 8) = p + 4 * n;
#else
    (void)w; (void)n;
#endif
}
static void gmark(u32 k)
{
    u32 w[6]; g_calls++;
    w[0] = 0x00041800u; w[1] = 0x01000000u | (g_base + g_slot * 2 * C.ngpu + k) << 4;
    w[2] = 0x00040064u; w[3] = LABEL * 16; w[4] = 0x0004006cu; w[5] = k + 1;   /* step number for the sampling, written when the chip reads it */
    gput(w, g_lab ? 6 : 2);
}
static void gwin(u32 w, u32 h) { u32 a[4]; a[0] = 0x000c02bcu; a[1] = 0; a[2] = (w - 1) << 16; a[3] = (h - 1) << 16; gput(a, 4); }
static volatile u32 g_skip[MAXGPU];                                       /* tests: leave a drawing step out and look at the picture and the frame rate */
static u32 gpu_begin(u32 i)
{
    if (!i) cap(2);
    if (gpu_on) gmark(2 * i);
    if (g_cw && i == g_clip && !g_clipped) { g_clipped = 1; gwin(g_cw, g_ch); }     /* test: tiny window, only the work on the vertices is left */
    return g_skip[i];
}
static void gpu_end(u32 i)
{
    if (g_clipped && i == g_clip) { gwin(4096, 4096); g_clipped = 0; }
    if (!i && g_snap == 1) { g_snap = 2; __asm__ volatile("lwsync"); while (g_snap == 2) usl(500); }
    if (!gpu_on) return;
    gmark(2 * i + 1); if (i) return;
    g_slot = (g_slot + 1) % GSLOTS;                                   /* step 0 is the last one of a picture: read the oldest set */
#ifndef STANDIN
    { vu64 *r = (vu64 *)(uintptr_t)(g_rep + 16 * (g_base + g_slot * 2 * C.ngpu)); u32 j;
      for (j = 0; j < C.ngpu; j++) {
          u64 a = r[4 * j], b = r[4 * j + 2];
          if (a && b >= a) { g_acc[j] += b - a; g_cnt[j]++; if (!j) { if (g_last && a > g_last) { g_per += a - g_last; g_pern++; } g_last = a; } }
          r[4 * j] = 0; r[4 * j + 2] = 0;
      } }
#endif
}
static u32 gpu_start(void)                                                /* takes free report numbers from the end of the game's range */
{
#ifndef STANDIN
    u32 a[4] = { 0, 0, 0, 0 }, next = rd(0x19874e8), end = rd(0x19874ec), need = 2 * C.ngpu * GSLOTS, lab;
    if (!C.ngpu || end > 0x10000 || next + need > end) return 0;
    a[1] = 1; lab = gcall(0xa39eb4, my_toc(), a);                          /* the game keeps its reports in main memory (place 1) */
    if (lab < 0x10000 || lab & 15 || lab >= 0xc0000000u) return 0;
    g_base = end - need; g_rep = lab;
#endif
    g_slot = 0; g_last = 0; __asm__ volatile("lwsync"); gpu_on = 1; return 1;
}

/* ---------- small text reader ---------- */
static const char *cp;
static void sp(void) { while (*cp == ' ') cp++; }
static int is(const char *w) { const char *a = cp; while (*w && *a == *w) { a++; w++; } if (*w || (*a != ' ' && *a != '\n' && *a != '\r' && *a)) return 0; cp = a; sp(); return 1; }
static u32 hx(void) { u32 v = 0; sp(); if (cp[0] == '0' && cp[1] == 'x') cp += 2; for (;; cp++) { char c = *cp; if (c >= '0' && c <= '9') v = v << 4 | (c - '0'); else if (c >= 'a' && c <= 'f') v = v << 4 | (c - 'a' + 10); else break; } return v; }
static int more(void) { sp(); return *cp && *cp != '\n' && *cp != '\r'; }
static int num(void) { int s = 0, v = 0; sp(); if (*cp == '-') { s = 1; cp++; } while (*cp >= '0' && *cp <= '9') v = v * 10 + *cp++ - '0'; if (*cp == '.') { cp++; while (*cp >= '0' && *cp <= '9') cp++; } return s ? -v : v; }

static char ab[12288]; static u32 an;                    /* answers */
static void as(const char *s) { while (*s && an < sizeof(ab) - 1) ab[an++] = *s++; }
static void ax(u32 v) { char b[10]; int i; for (i = 0; i < 8; i++) b[i] = "0123456789abcdef"[v >> (28 - 4 * i) & 15]; b[8] = 0; as(b); }
static void ai(int v) { char b[12]; u32 n = 0, u = v < 0 ? -v : v; if (v < 0) as("-"); do { b[n++] = '0' + u % 10; u /= 10; } while (u); while (n) { char c[2]; c[0] = b[--n]; c[1] = 0; as(c); } }
static void ams(void) { as(" t="); ai((int)((tb() - boot_t) / (TB / 1000))); as("ms\n"); }

static int fopenw(const char *p) { int fd = -1; system_call_6(801, (u32)(uintptr_t)p, 01101, (u32)(uintptr_t)&fd, 0666, 0, 0); return p1 ? -1 : fd; }
static void fwr(int fd, const void *buf, u32 len) { u64 done = 0; system_call_4(803, fd, (u32)(uintptr_t)buf, len, (u32)(uintptr_t)&done); }
static void fcl(int fd) { system_call_1(804, fd); }

static void shot(void)
{
#ifndef STANDIN
    static u32 row[640 * 6]; u32 a[4] = { 0, 0, 0, 0 }, di, id = 0, y, x, n = 0; int fd; vu32 *b;
    di = gcall(F_DISPINFO, my_toc(), a); a[0] = (u32)(uintptr_t)&id; gcall(F_DISPID, my_toc(), a); id >>= 24;
    if (di < 0x10000 || id > 7) { as("shot: no buffer"); ams(); return; }
    b = (vu32 *)(uintptr_t)(di + 16 * id);
    as("shot buffer "); ai(id); as(" offset "); ax(b[0]); as(" pitch "); ai(b[1]); as(" size "); ai(b[2]); as("x"); ai(b[3]); ams();
    if (!b[1] || b[2] < 640 || b[3] < 360) return;
    if ((fd = fopenw(SHOTF)) < 0) { as("shot: no file\n"); return; }
    for (y = 0; y < 360; y++) {
        vu32 *s = (vu32 *)(uintptr_t)(0xc0000000u + b[0] + (y * b[3] / 360) * b[1]); u32 w = b[2];
        for (x = 0; x < 640; x++) row[n++] = s[x * w / 640];
        if (n == 640 * 6) { fwr(fd, row, sizeof(row)); n = 0; }
    }
    fcl(fd);
#endif
}

/* what the graphics chip is doing right now: its read position, the command there and the step number, n times every us microseconds */
static void rsx_samples(u32 n, u32 us)
{
#ifndef STANDIN
    u32 ea = 0, i, base = rd(0x1987480), a[4] = { LABEL, 0, 0, 0 }, *o, old = 0, lab; int fd; vu32 *ct = base < 0x10000 ? 0 : rsx_ctrl(); sys_ppu_thread_t me; u64 t0;
    if (n > 8000) n = 8000;
    if (us < 30) us = 30;
    if ((u32)(uintptr_t)ct < 0x10000) { as("rsx: not ready\n"); return; }
    lab = gcall(0xa3a094, my_toc(), a);
    { system_call_3(348, 0x20000, 0x200, (u32)(uintptr_t)&ea); if (p1 || !ea) { as("rsx: no memory "); ax(p1); as("\n"); return; } }
    o = (u32 *)(uintptr_t)ea; for (i = 0; i < 0x8000; i++) o[i] = 0;
    g_lab = lab; usl(200000); sys_ppu_thread_get_id(&me);
    { system_call_2(48, me, (u32)(uintptr_t)&old); } { system_call_2(47, me, 1000); }   /* before all game threads except the sound mixer */
    t0 = tb();
    for (i = 0; i < n; i++) {
        u32 g = ct[1]; o[4 * i] = (u32)(tb() - t0); o[4 * i + 1] = g; o[4 * i + 2] = g < 0x0f000000u ? rd(base + g) : 0; o[4 * i + 3] = rd(lab) << 24 | (ct[0] & 0xffffff);
        usl(us);
    }
    { system_call_2(47, me, old); }
    g_lab = 0; if ((fd = fopenw(DUMPF)) >= 0) { fwr(fd, o, 16 * n); fcl(fd); }
    { system_call_1(349, ea); }
    as("rsx "); ai(n); as(" samples, label at "); ax(lab); as(" old prio "); ai(old); ams();
#else
    (void)n; (void)us; as("rsx standin\n");
#endif
}
/* ---------- where the processor spends its time: the kernel saves the registers of every interrupted thread; read only, first 8 MB of the kernel ---------- */
#define KEND 0x800000u
#define VPAT 0x5445453141424300ULL
static u32 pk6;                                                           /* 1 = the short way (system call 6) works, 2 = only Cobra's own */
static u64 kraw(u64 a)
{
#ifndef STANDIN
    if (pk6 == 1) { system_call_1(6, a); return p1; }
    { system_call_3(8, 0x7777, 0x1006, a); return p1; }
#else
    return a & 0xffffff;
#endif
}
static void kinit(void)
{
#ifndef STANDIN
    u64 x, y; if (pk6) return;
    { system_call_3(8, 0x7777, 0x1006, 0x8000000000000100ULL); x = p1; } { system_call_1(6, 0x8000000000000100ULL); y = p1; }
    pk6 = x && x == y ? 1 : 2;
#endif
}
static u64 kpk(u32 o) { return o >= KEND || o & 7 ? 0 : kraw(0x8000000000000000ULL + o); }
static void ax64(u64 v) { ax((u32)(v >> 32)); ax((u32)v); }
static u64 hx64(void) { u64 v = 0; sp(); for (;; cp++) { char c = *cp; if (c >= '0' && c <= '9') v = v << 4 | (u64)(c - '0'); else if (c >= 'a' && c <= 'f') v = v << 4 | (u64)(c - 'a' + 10); else break; } return v; }
static u32 setprio(u32 v) { sys_ppu_thread_t me; u32 old = 0; sys_ppu_thread_get_id(&me); { system_call_2(48, me, (u32)(uintptr_t)&old); } { system_call_2(47, me, v); } return old; }
static volatile u32 v_go;
static void victim(uint64_t arg)                                          /* registers 14 to 31, LR and CTR carry known values */
{
    (void)arg;
    __asm__ volatile("mr 10,%0; lis 14,0x5445; ori 14,14,0x4531; sldi 14,14,32; oris 14,14,0x4142; ori 14,14,0x4300;"
        "addi 15,14,1; addi 16,14,2; addi 17,14,3; addi 18,14,4; addi 19,14,5; addi 20,14,6; addi 21,14,7; addi 22,14,8; addi 23,14,9; addi 24,14,10;"
        "addi 25,14,11; addi 26,14,12; addi 27,14,13; addi 28,14,14; addi 29,14,15; addi 30,14,16; addi 31,14,17; addi 9,14,32; mtlr 9; addi 9,14,33; mtctr 9;"
        "1: lwz 9,0(10); cmpwi 9,0; beq 1b; li 3,0; li 11,41; sc" : : "b"(&v_go) : "memory");
    for (;;) ;
}
static void kvic(void)
{
    sys_ppu_thread_t t; u32 a, i, hits = 0, old; u64 t0; v_go = 0;
    as("victim code "); ax(*(const u32 *)(const void *)victim); as(" first words "); ax64(kpk(0x100)); as(" "); ax64(kpk(0x1000)); as("\n");
    old = setprio(800);                                                    /* above the test thread, otherwise it would lock this one out */
    if (sys_ppu_thread_create(&t, victim, 0, 900, 0x4000, 0, "tee_victim")) { setprio(old); as("no thread\n"); return; }
    usl(3000); { system_call_2(47, t, 3060); } usl(20000);
    setprio(1008); t0 = tb();
    for (a = 0; a < KEND; a += 8) if (kpk(a) == VPAT) {
        if (hits++ < 3) { as("hit "); ax(a); for (i = 0; i < 76; i++) { if (!(i & 3)) { as("\n "); ax(a - 0x90 + 8 * i); as(":"); } as(" "); ax64(kpk(a - 0x90 + 8 * i)); } as("\n"); }
        else { as("hit "); ax(a); as("\n"); }
    }
    t0 = tb() - t0; v_go = 1; setprio(800); { system_call_2(47, t, 900); } usl(3000); setprio(old); as("hits "); ai(hits); as(" scan ms "); ai((int)(t0 / (TB / 1000))); ams();
}
static void kscan(void)
{
    u64 v = hx64(), v2 = 0; u32 d = 0, two = 0, a, hits = 0, old; if (more()) { d = hx(); v2 = hx64(); two = 1; }
    old = setprio(1008); for (a = 0; a < KEND; a += 8) if (kpk(a) == v && (!two || kpk(a + d) == v2)) { if (hits++ < 60) { ax(a); as(" "); } }
    setprio(old); as("\nhits "); ai(hits); ams();
}
static volatile u32 pb_run, pb_stop; static sys_semaphore_t pb_sem;
static void prof_b(uint64_t arg)                                          /* occupies the second hardware thread while a sample is taken */
{
    (void)arg; for (;;) { sys_semaphore_wait(pb_sem, 0); if (pb_stop) break; { u64 e = tb() + 40000; pb_run = 1; __asm__ volatile("lwsync"); while (pb_run && !pb_stop && tb() < e) ; pb_run = 0; } }   /* at most 0.5 ms */
    sys_ppu_thread_exit(0);
}
/* a place from an earlier start of the game leads to a dead kernel stack; reading there stopped the whole console on 2026-12-30: look first */
#ifdef STANDIN
#define thr_ok(k) 1                                                        /* test without the console's kernel */
#else
static int __attribute__((noinline)) thr_ok(u32 k)
{
    u64 s, sb, sz; if (k < 0x100 || k >= KEND - 0x140 || k & 7) return 0;
    s = kpk(k - 0x48); sb = kpk(k - 0x28); sz = kpk(k - 0x20);
    return s >> 32 == 0x80000000u && (u32)s < 0x20000000u && !(s & 0xfff) && kpk(k - 0x40) == 0x1000 && sb >= 0xd0000000ULL && sb < 0xe0000000ULL && !(sb & 0xfff) && sz && sz <= 0x200000 && !(sz & 0xfff) && kpk(k - 0x18) >> 32 == 0x80000000u && !(kpk(k - 0x18) & 7);
}
#endif
/* fixed data in front of the saved registers of a thread (place = register 0): -58 numbers, -48 kernel stack, -40 its size, -38 start function, -28 user stack, -20 its size,
 * -18 process, -10 thread pointer; behind: +8 r1, +68 r13, +110 LR, +120 program counter, +128 MSR. If r1 is a kernel address the thread sleeps in a system call. */
static void kthr(void)
{
    u32 a, n = 0, old; u64 pr = hx64(), t0; kinit(); old = setprio(1008); t0 = tb();
    for (a = 0x40; a < KEND - 0x140; a += 8) if (kpk(a) == pr) {
        u64 sb = kpk(a - 0x10), sz = kpk(a - 8), ks = kpk(a - 0x30); u32 b = a + 0x18;
        if (sb < 0xd0000000ULL || sb >= 0xe0000000ULL || !sz || sz > 0x200000 || ks >> 32 != 0x80000000u) continue;
        n++; ax(b); as(" nr "); ax((u32)kpk(b - 0x58)); as(" kst "); ax((u32)ks); as(" fn "); ax((u32)kpk(b - 0x38)); as(" st "); ax((u32)sb); as(" "); ax((u32)sz); as(" r1 "); ax64(kpk(b + 8)); as(" pc "); ax64(kpk(b + 0x120)); as(" lr "); ax((u32)kpk(b + 0x110)); as("\n");
    }
    t0 = tb() - t0; setprio(old); as("threads "); ai(n); as(" way "); ai(pk6); as(" scan ms "); ai((int)(t0 / (TB / 1000))); ams();
}
static void kstk(void)                                                    /* user addresses on the kernel stack of a thread: where a system call keeps the caller's registers */
{
    u32 b = hx(), i, n = 0; u64 ks; kinit(); ks = kpk(b - 0x48); if (!thr_ok(b)) { as("kstk: no thread\n"); return; }
    as("r1 "); ax64(kpk(b + 8)); as("\n");
    for (i = 0; i < 0x1000; i += 8) { u64 v = kraw(ks + i); if ((v >= 0x10000 && v < 0x1000000) || (v >= 0xd0000000ULL && v < 0xe0000000ULL) || (v & ~0xfffULL) == 0x10007000) { ax(i); as("="); ax((u32)v); as(++n % 8 ? " " : "\n"); } if (n > 160) break; }
    as("\n");
}
#define PT 6                                                              /* threads per sample */
#define PW 26                                                             /* words per thread: program counter, return address, 24 levels of the call chain */
static void prof_run(u32 nreg)                                            /* prof ms us kPC kLR kR1 place ...  (k.. = where a system call keeps them on the kernel stack, 0 = unknown); nreg = 32: also the registers r0..r31 (low half) */
{
    u32 ms = num(), us = num(), oPC = hx(), oLR = hx(), oR1 = hx(), K[PT], lo[PT], hi[PT], nt = 0, i, j, n = 0, tot = 0, late = 0, old, rnd = 4711, rec, cap_n, *o, ea = 0, size; u64 ks[PT]; int fd; sys_ppu_thread_t t; u64 t0, spent = 0; sys_semaphore_attribute_t at;
    kinit(); while (more() && nt < PT) { u32 k = K[nt] = hx(); lo[nt] = (u32)kpk(k - 0x28); hi[nt] = lo[nt] + (u32)kpk(k - 0x20); ks[nt] = kpk(k - 0x48);
        if (!thr_ok(k)) { as("prof: no thread at "); ax(k); as("\n"); return; } nt++; }
    if (!nt || !ms || us < 200) { as("prof: wrong numbers\n"); return; }
    size = 0x10000; { system_call_3(348, size, 0x200, (u32)(uintptr_t)&ea); if (p1 || !ea) { as("prof: no memory "); ax(p1); as("\n"); return; } }        /* the measuring builds of version 20 leave only 180 KB: 64 KB here and 64 KB for the thread */
    sys_semaphore_attribute_initialize(at); if (sys_semaphore_create(&pb_sem, &at, 0, 1)) { as("prof: no semaphore\n"); goto out; }
    pb_stop = pb_run = 0; if (sys_ppu_thread_create(&t, prof_b, 0, 6, 0x4000, 0, "tee_prof_b")) { as("prof: no thread\n"); goto out2; }
    if ((fd = fopenw(DUMPF)) < 0) { as("prof: no file\n"); goto out3; }
    o = (u32 *)(uintptr_t)ea; rec = 4 + (PW + nreg) * nt; cap_n = size / 4 / rec; old = setprio(5); t0 = tb();
    while (tb() - t0 < (u64)ms * (TB / 1000)) {
        u32 *r = o + n * rec, w = 0; u64 a;
        rnd = rnd * 1103515245 + 12345; usl(us / 2 + (rnd >> 16) % us);
        a = tb(); sys_semaphore_post(pb_sem, 1); while (!pb_run && w++ < 20000) ;
        if (!pb_run) { late++; }
        r[0] = (u32)(a - t0); r[1] = (u32)(tb() - a) | (pb_run ? 0 : 0x80000000u); r[3] = g_calls;
        for (i = 0; i < nt; i++) {
            u32 *q = r + 4 + (PW + nreg) * i, s = 0; u64 s1 = kpk(K[i] + 8);
            if (s1 >> 32) {                                               /* sleeps in the kernel: the caller's registers are on the kernel stack */
                q[0] = 0x80000000u | (oPC ? (u32)kraw(ks[i] + oPC) : 0); q[1] = oLR ? (u32)kraw(ks[i] + oLR) : 0; if (oR1) s = (u32)kraw(ks[i] + oR1);
            } else { q[0] = (u32)kpk(K[i] + 0x120); q[1] = (u32)kpk(K[i] + 0x110); s = (u32)s1; }
            for (j = 2; j < PW; j++) {
                u32 up; if (s < lo[i] || s + 8 > hi[i] || s & 15) break;
                up = rd(s + 4); if (up <= s || up + 24 > hi[i] || up & 15) break;
                q[j] = rd(up + 20); s = up;
            }
            for (; j < PW; j++) q[j] = 0;
            for (j = 0; j < nreg; j++) q[PW + j] = s1 >> 32 ? 0 : (u32)kpk(K[i] + 8 * j);
        }
        r[2] = (u32)(tb() - a); spent += r[2]; __asm__ volatile("lwsync"); pb_run = 0; tot++;
        if (++n == cap_n) { fwr(fd, o, 4 * rec * n); n = 0; }
    }
    if (n) fwr(fd, o, 4 * rec * n);
    setprio(old); fcl(fd); as("prof "); ai(tot); as(" samples, words "); ai(rec); as(", late "); ai(late); as(", us per sample "); ai(tot ? (int)(spent / tot * 10 / 798) : 0); as(" way "); ai(pk6); ams();
out3: pb_stop = 1; pb_run = 0; sys_semaphore_post(pb_sem, 1); { u64 x; sys_ppu_thread_join(t, &x); }
out2: sys_semaphore_destroy(pb_sem);
out: { system_call_1(349, ea); }
}
/* stops the drawing thread after a picture and saves memory ranges: all drawing commands of one picture stay readable */
/* maps: all memory ranges the program can read (pages of 64 KB and more below 40000000, the stacks at d0000000).  With fd >= 0 their contents are written instead: snapshot of everything */
static void mapsf(int fd)
{
    u32 a, s = 0, e = 0, ps = 0, ac = 0, n = 0, st; u64 tot = 0;
    for (a = 0x10000; a < 0xd1000000u; a += st) {
        static u32 q[8]; u32 ok;
        if (a == 0x40000000) a = 0xd0000000u;
        st = a < 0x40000000 ? 0x10000 : 0x1000; q[3] = 0; { system_call_2(351, a, (u32)(uintptr_t)q); ok = !p1 && (q[3] & 8); }
        if (ok && a == e && q[4] == ps && q[3] == ac) { e = a + st; continue; }
        if (e) { u32 x; n++; tot += e - s; if (fd < 0) { ax(s); as(" "); ax(e - s); as(" page "); ax(ps); as(" "); ax(ac); as("\n"); } else { u32 h[2]; h[0] = s; h[1] = e - s; fwr(fd, h, 8); for (x = s; x < e; x += 0x40000) fwr(fd, (void *)(uintptr_t)x, e - x < 0x40000 ? e - x : 0x40000); } }
        if (ok) { s = a; e = a + st; ps = q[4]; ac = q[3]; } else e = 0;
    }
    as("maps "); ai(n); as(" ranges, KB "); ai((int)(tot >> 10)); as("\n");
}
/* the game's thread "hang detect" (5903d8) looks every 10 s: main loop silent for more than 30 s = it writes to address 23 on purpose and the whole process stands still (found 2026-12-30, two recordings died of it) */
#ifndef STANDIN
#define HANGF (*(volatile u8 *)(uintptr_t)0xe12f9c)
#else
static volatile u8 HANGF;
#endif
static void snapshot(int allm)
{
    u8 hf = HANGF; HANGF = 0;
    u32 h[16], i; int fd; g_snap = 1; waitn(&g_snap, 1, 2000);
    if (g_snap != 2) { g_snap = 0; HANGF = hf; as("snap: drawing thread did not stop"); ams(); return; }
    usl(allm ? 600000 : 80000);                                           /* the server thread still finishes its frame (50 ms and more under fire) and then waits for the main thread */
    if ((fd = fopenw(DUMPF)) >= 0) {
#ifndef STANDIN
        { u32 d = rd(0xa79bd4), c = d < 0x10000 ? 0 : rd(d + 160); vu32 *ct = rsx_ctrl(); for (i = 0; i < 4; i++) h[i] = c ? rd(c + 4 * i) : 0; for (i = 0; i < 8; i++) h[4 + i] = rd(0x1987480 + 4 * i); h[12] = ct ? ct[0] : 0; h[13] = ct ? ct[1] : 0; h[14] = g_base; h[15] = g_slot; }
#else
        for (i = 0; i < 16; i++) h[i] = i;
#endif
        fwr(fd, h, sizeof(h)); if (allm) mapsf(fd);
        /* memory of the graphics chip is copied in small pieces: a write call that takes 260 MB straight from there never came back (2026-12-30) */
        while (more()) {
            u32 a = hx(), n = hx(), r[2]; if (a < 0x10000 || !n) break;
            r[0] = a; r[1] = n; fwr(fd, r, 8);
            if (a < 0xc0000000u || a >= 0xd0000000u) { u32 x, k; for (x = 0; x < n; x += k) { k = n - x < 0x400000 ? n - x : 0x400000; fwr(fd, (void *)(uintptr_t)(a + x), k); } }
            else { static u64 cp[4096] __attribute__((aligned(128))); u32 x, k, i; for (x = 0; x < n; x += k) { const volatile u64 *q = (const volatile u64 *)(uintptr_t)(a + x); k = n - x < sizeof(cp) ? n - x : sizeof(cp); for (i = 0; i < k >> 3; i++) cp[i] = q[i]; fwr(fd, cp, k); if (!(x & 0xfffff)) usl(100); } }
        }
        fcl(fd);
    }
    g_snap = 0; usl(400000); HANGF = hf; as("snap ok"); ams();                /* the main loop has given a sign of life before the check is on again */
}

/* program code can only be written through the kernel part of the custom firmware; afterwards the instruction cache is told */
static int kwrite(u32 a, const void *b, u32 n)
{
    u32 pid = 0, i; int r = -1;
    { system_call_0(1); pid = (u32)p1; }
    { system_call_6(8, 0x7777, 0x0032, (u64)pid, (u64)a, (u64)(u32)(uintptr_t)b, (u64)n); r = (int)p1; }
    for (i = a & ~127u; i < a + n; i += 128) __asm__ volatile("dcbst 0,%0; sync; icbi 0,%0; isync" : : "r"(i) : "memory");
    return r;
}
static void loadf(void)
{
    static u32 buf[1024]; u32 h[2], nb = 0, tot = 0, bad = 0; int fd = -1, r = 0; u64 got;
    { system_call_6(801, (u32)(uintptr_t)LOADF, 0, (u32)(uintptr_t)&fd, 0, 0, 0); if (p1) { as("load: no file\n"); return; } }
    g_snap = 1; waitn(&g_snap, 1, 2000);
    if (g_snap != 2) { g_snap = 0; fcl(fd); as("load: drawing thread did not stop"); ams(); return; }
    usl(80000);
    for (;;) {
        u32 a, n; got = 0; { system_call_4(802, fd, (u32)(uintptr_t)h, 8, (u32)(uintptr_t)&got); }
        a = h[0]; n = h[1]; if (got != 8 || a < 0x10000 || !n) break;
        nb++; tot += n;
        if (a >= CODE_END) { got = 0; { system_call_4(802, fd, a, n, (u32)(uintptr_t)&got); } if (got != n) { bad++; break; } }
        else while (n) {
            u32 k = n < sizeof(buf) ? n : sizeof(buf); got = 0; { system_call_4(802, fd, (u32)(uintptr_t)buf, k, (u32)(uintptr_t)&got); }
            if (got != k || (r = kwrite(a, buf, k))) { bad++; break; }
            a += k; n -= k;
        }
    }
    g_snap = 0; fcl(fd); as("load "); ai(nb); as(" blocks "); ai(tot); as(" bytes, "); ai(bad); as(" bad, kernel "); ax(r); ams();
}

/* words 0..35: the pairs address, word in tee_words0.bin .. tee_words9.bin, tee_wordsa.bin (10) .. are written into the program one by one in the order of the file.
 * Both hardware threads belong to the plugin meanwhile (slices of 0.3 ms), no thread of the game can fetch a line that is just being changed. */
static void wordsf(void)
{
    static char fn[] = "/dev_hdd0/tmp/tee_words0.bin"; u32 k = num(), ea = 0, i, n, tot = 0, bad = 0, late = 0, calls = 0, old; int fd = -1; u64 got, a, t0, sum = 0; sys_ppu_thread_t t; sys_semaphore_attribute_t at;
    fn[23] = (char)(k < 10 ? '0' + k : 'a' + (k - 10) % 26);
    { system_call_6(801, (u32)(uintptr_t)fn, 0, (u32)(uintptr_t)&fd, 0, 0, 0); if (p1) { as("words: no file\n"); return; } }
    { system_call_3(348, 0x10000, 0x200, (u32)(uintptr_t)&ea); if (p1 || !ea) { as("words: no memory "); ax(p1); as("\n"); fcl(fd); return; } }
    sys_semaphore_attribute_initialize(at); if (sys_semaphore_create(&pb_sem, &at, 0, 1)) { as("words: no semaphore\n"); goto out; }
    pb_stop = pb_run = 0; if (sys_ppu_thread_create(&t, prof_b, 0, 6, 0x4000, 0, "tee_prof_b")) { as("words: no thread\n"); goto out2; }
    old = setprio(5); t0 = tb();
    for (;;) {
        u32 *p = (u32 *)(uintptr_t)ea; got = 0; { system_call_4(802, fd, ea, 0x10000, (u32)(uintptr_t)&got); } n = (u32)got / 8; if (!n) break;
        for (i = 0; i < n;) {
            u32 w = 0; a = tb(); sys_semaphore_post(pb_sem, 1); while (!pb_run && w++ < 20000) ;
            if (!pb_run) late++;
            while (i < n && tb() - a < 24000) {                           /* one kernel call costs 40 us whatever its size: all words of a page together, the bytes between them stay as they are */
                static u32 page[1024]; u32 pg = p[2 * i] & ~4095u, lo = 1023, hi = 0, j, m = i;
                if (pg >= 0x2ca0000 && pg < 0x2d60000) { *(vu32 *)(uintptr_t)p[2 * i] = p[2 * i + 1]; i++; continue; }   /* SPE programs moved behind the data (measuring build): ordinary memory */
                if (pg < 0x10000 || pg >= CODE_END) { bad++; i++; continue; }
                for (; m < n && (p[2 * m] & ~4095u) == pg; m++) { u32 o = (p[2 * m] & 4095) >> 2; if (o < lo) lo = o; if (o > hi) hi = o; }
                for (j = lo; j <= hi; j++) page[j] = ((vu32 *)(uintptr_t)pg)[j];
                for (; i < m; i++) page[(p[2 * i] & 4095) >> 2] = p[2 * i + 1];
                if (kwrite(pg + 4 * lo, page + lo, 4 * (hi - lo + 1))) bad++;
                calls++;
            }
            sum += tb() - a; __asm__ volatile("lwsync"); pb_run = 0; usl(200);
        }
        tot += n;
    }
    t0 = tb() - t0; setprio(old); pb_stop = 1; pb_run = 0; sys_semaphore_post(pb_sem, 1); { u64 x; sys_ppu_thread_join(t, &x); }
    as("words "); ai(k); as(": "); ai(tot); as(" written in "); ai(calls); as(" pieces, "); ai(bad); as(" bad, "); ai(late); as(" late, us "); ai((int)(sum * 10 / 798)); as(" of "); ai((int)(t0 * 10 / 798)); ams();
out2: sys_semaphore_destroy(pb_sem);
out: { system_call_1(349, ea); } fcl(fd);
}

static void run(void)
{
    const char *loop = 0; u32 left = 0; int sc;
    while (*cp) {
        sp();
        if (is("end")) break;
        if (is("wait")) usl((u32)num() * 1000);
        else if (is("pad")) {
            u32 ms = num(), b = hx(); u8 s[4] = { 128, 128, 128, 128 }; int i; for (i = 0; i < 4 && more(); i++) s[i] = num();
            P.lx = s[0]; P.ly = s[1]; P.rx = s[2]; P.ry = s[3]; P.btn = b; usl(ms * 1000); P.btn = 0; P.lx = P.ly = P.rx = P.ry = 128;
        }
        else if (is("take")) P.on = num();
        else if (is("mark")) {                          /* ends the running window exactly here; "ende" closes a phase */
            u32 i = 0, w = 0; char n[32]; rec_t *R = (rec_t *)(uintptr_t)C.recs;
            as("mark "); while (cp[i] && cp[i] != '\n' && cp[i] != '\r' && i < 31) { char c[2]; n[i] = cp[i]; c[0] = cp[i++]; c[1] = 0; as(c); } n[i] = 0;
            if (n[0] == 'e' && n[1] == 'n' && n[2] == 'd') n[0] = 0;
            if (stage) {                                /* before that the measuring part does not run yet */
                w = waitn(&ph_cut, 1, 3000);
                for (i = 0; i < 32; i++) ph_name[i] = n[i];
                __asm__ volatile("lwsync"); ph_cut = 1; w = waitn(&ph_cut, 1, 6000);
            }
            as(w ? " (Fenster klemmt)" : ""); as(" n="); ai(C.i_swap < C.nsites ? *(vu32 *)&R[C.i_swap].cnt : 0); ams();
        }
        else if (is("idle")) { idle_req = num(); as("idle ok\n"); }
        else if (is("gpu")) { if (num()) as(gpu_start() ? "gpu on " : "gpu REFUSED "); else { gpu_on = 0; as("gpu off "); } ai(C.ngpu); as(" steps, base "); ai(g_base); as(" reports "); ax(g_rep); as(" calls "); ai(g_calls); as("\n"); }
        else if (is("skip")) { u32 k = num(), v = num(); if (k < C.ngpu) { g_skip[k] = v; as("skip "); ai(k); as(v ? " on " : " off "); as((const char *)(uintptr_t)rd(C.gtab + 8 * k + 4)); as("\n"); } else as("skip: no such step\n"); }
        else if (is("clip")) { u32 k = num(), w = num(), h = num(); if (k < C.ngpu && w <= 4096 && h <= 4096) { g_cw = 0; g_clip = k; g_ch = h; __asm__ volatile("lwsync"); g_cw = w; } as("clip "); ai(k); as(" "); ai(w); as("x"); ai(h); as("\n"); }
        else if (is("rsx")) { u32 n = num(), us = num(); rsx_samples(n, us); }
        else if (is("snap")) snapshot(0);
        else if (is("snapall")) snapshot(1);
        else if (is("maps")) mapsf(-1);
        else if (is("regs")) { u32 i; for (i = 0; i < 3; i++) { as(i == 0 ? "main" : i == 1 ? "server" : "draw"); as(" r1 "); ax(TR[i].r1); as(" r13 "); ax(TR[i].r13); as(" stack "); ax(TR[i].base); as(" "); ax(TR[i].size); as(" id "); ax64(TR[i].id); as("\n"); } }
        else if (is("kvic")) kvic();
        else if (is("kscan")) { kinit(); kscan(); }
        else if (is("kthr")) kthr();
        else if (is("kstk")) kstk();
        else if (is("kpk")) { u32 a = hx(), n = hx(); ax(a); as(":"); while (n--) { as(" "); ax64(kpk(a)); a += 8; } as("\n"); }
        else if (is("prof")) prof_run(0);
        else if (is("profr")) prof_run(32);
        else if (is("prio")) {                          /* prio thread value: 0 main 1 render 4 server 5 files 7 streaming 9 sound, 20 job worker, 21 async worker */
            u32 i = num(), v = num(), old = 0; u64 id = i < 16 ? *(vu64 *)(uintptr_t)(C.threads + 8 * i) : i == 20 ? *(vu64 *)(uintptr_t)0xe48990u : i == 21 ? *(vu64 *)(uintptr_t)0xe48988u : 0; int e1 = -1, e2 = -1;
            as("prio "); ai(i);
            if (!id || v < 1000 || v > 1100) as(" REFUSED\n");
            else { { system_call_2(48, id, (u32)(uintptr_t)&old); e1 = (int)p1; } { system_call_2(47, id, v); e2 = (int)p1; } as(" old "); ai(old); as(" new "); ai(v); as(" ret "); ax(e1); as(" "); ax(e2); as("\n"); }
        }
        else if (is("dvar")) {
            u32 a = hx(), v = num(), d = rd(a); as("dvar "); ax(a);
            if (d < 0x10000 || d >= 0x40000000 || (rd(d + 4) >> 8 & 255) != BOOLT || v > 1) { as(" REFUSED ptr "); ax(d); if (d >= 0x10000 && d < 0x40000000) { as(" "); ax(rd(d + 4)); } }
            else { as(" flags "); ax(rd(d + 4)); as(" old "); ai(*(volatile u8 *)(uintptr_t)(d + 8)); *(volatile u8 *)(uintptr_t)(d + 8) = v; as(" new "); ai(*(volatile u8 *)(uintptr_t)(d + 8)); }
            ams();
        }
        else if (is("cmd")) {
            if (is("set") || is("seta")) { as("cmd set REFUSED, use dvar\n"); goto eol; }
            u32 i = 0, w = 0; while (cp[i] && cp[i] != '\n' && cp[i] != '\r' && i < 250) { line_cmd[i] = cp[i]; i++; } line_cmd[i++] = '\n'; line_cmd[i] = 0;
            m_a[0] = F_CBUF; m_a[1] = 0; m_a[2] = (u32)(uintptr_t)line_cmd; __asm__ volatile("lwsync");
#ifndef STANDIN
            m_req = 1; w = waitn(&m_req, 1, 3000);
#endif
            as(w ? "cmd TIMEOUT" : "cmd ok"); ams();
        }
        else if ((sc = is("scall")) || is("mcall")) {
            int s = sc; u32 i, w = 0, *a = s ? s_a : m_a; for (i = 0; i < 5; i++) a[i] = more() ? hx() : 0;
            __asm__ volatile("lwsync"); if (s) { s_req = 1; w = waitn(&s_req, 1, 20000); } else { m_req = 1; w = waitn(&m_req, 1, 5000); } if (w) s_req = m_req = 0;
            as(w ? "call TIMEOUT " : "call -> "); ax(s ? s_res : m_res); ams();
        }
        else if (is("call")) {                          /* direct call on this thread, only sensible in the start script */
            u32 i, a[5]; for (i = 0; i < 5; i++) a[i] = more() ? hx() : 0;
            as("call "); ax(a[0]); as(" -> "); ax(gcall(a[0], GTOC, a + 1)); as("\n");
        }
        else if (is("sys")) {                           /* raw system call from this thread: sys number a b c d e f */
            u32 num_ = num(), i; u64 a[6]; for (i = 0; i < 6; i++) a[i] = more() ? hx() : 0;
            { system_call_6(num_, a[0], a[1], a[2], a[3], a[4], a[5]); as("sys "); ai(num_); as(" -> "); ax64((u64)p1); as("\n"); }
        }
        else if (is("god")) { god = num() ? 1 : 2; as("god ok\n"); }
        else if (is("tp")) { u32 i; for (i = 0; i < 5; i++) tpv[i] = (float)num(); tp_on = 1; }
        else if (is("where")) {
#ifndef STANDIN
            u32 cl = rd(ENT0 + 468), i; as("client "); ax(cl); as(" pos"); for (i = 0; i < 3; i++) { as(" "); ai((int)*(volatile float *)(uintptr_t)(ENT0 + 432 + 4 * i)); }
            as(" ang"); for (i = 0; i < 3; i++) { as(" "); ai((int)*(volatile float *)(uintptr_t)(ENT0 + 444 + 4 * i)); } as(" health "); ax(rd(ENT0 + 540)); as(" leveltime "); ai(rd(LEVEL + 2412)); ams();
#endif
        }
        else if (is("shot")) shot();
        else if (is("dump")) { u32 a = hx(), n = hx(); int fd = fopenw(DUMPF); if (fd >= 0) { fwr(fd, (void *)(uintptr_t)a, n); fcl(fd); } as("dump "); ax(a); as(" "); ax(n); ams(); }
        else if (is("r32")) { u32 a = hx(), n = more() ? hx() : 1; ax(a); as(":"); while (n--) { as(" "); ax(rd(a)); a += 4; } as("\n"); }
        else if (is("w32")) { u32 a = hx(); *(vu32 *)(uintptr_t)a = hx(); as("w32 ok\n"); }
        else if (is("load")) loadf();
        else if (is("words")) wordsf();
        else if (is("code")) { u32 a = hx(), w[32], n = 0; while (more() && n < 32) w[n++] = hx(); if (a >= 0x2ca0000 && a < 0x2d60000) { u32 j; for (j = 0; j < n; j++) ((vu32 *)(uintptr_t)a)[j] = w[j]; as("code (memory) "); ax(a); as("\n"); goto eol; } as("code "); ax(a); as(" "); ai(n); as(a >= 0x10000 && a < CODE_END && n ? " words, kernel " : " REFUSED "); ax(a >= 0x10000 && a < CODE_END && n ? kwrite(a, w, 4 * n) : 0); as("\n"); }
        else if (is("repeat")) { left = num(); while (*cp && *cp != '\n') cp++; loop = cp; }
        else if (is("next")) { if (loop && left > 1) { left--; cp = loop; } }
    eol:
        while (*cp && *cp != '\n') cp++;
        if (*cp) cp++;
    }
}

static void autot(uint64_t arg)
{
    u32 k = 0; (void)arg;
    for (;;) {
        int fd = -1; u64 got = 0; u32 i;
        usl(300000);
        { system_call_6(801, (u32)(uintptr_t)CMDF, 0, (u32)(uintptr_t)&fd, 0, 0, 0); if (p1) continue; }
        { system_call_4(802, fd, (u32)(uintptr_t)cbuf, sizeof(cbuf) - 1, (u32)(uintptr_t)&got); }
        fcl(fd); cbuf[got] = 0;
        for (i = 0; i + 3 <= got; i++) if (cbuf[i] == 'e' && cbuf[i + 1] == 'n' && cbuf[i + 2] == 'd' && (!i || cbuf[i - 1] == '\n') && (i + 3 == got || cbuf[i + 3] == '\n' || cbuf[i + 3] == '\r')) break;
        if (i + 3 > got) continue;                      /* upload not finished yet */
        { system_call_1(814, (u32)(uintptr_t)CMDF); }
        an = 0; as("run "); ai(++k); ams(); cp = cbuf; run(); as("done "); ai(k); ams();
        wr_file(ACKF, ab, an, 1);
    }
}

/* before main: sets values that the game only reads while it starts (video mode, buffer sizes) */
static char startmsg[600];
static void start_script(void)
{
    static const char *const F[2] = { STARTF, STARTF2 }; u32 k, i;
    for (k = 0; k < 2; k++) {
        int fd = -1; u64 got = 0;
        { system_call_6(801, (u32)(uintptr_t)F[k], 0, (u32)(uintptr_t)&fd, 0, 0, 0); if (p1) continue; }
        { system_call_4(802, fd, (u32)(uintptr_t)cbuf, sizeof(cbuf) - 1, (u32)(uintptr_t)&got); }
        fcl(fd); cbuf[got] = 0; if (!got) continue;
        an = 0; cp = cbuf; run(); ab[an] = 0;
        for (i = 0; i < sizeof(startmsg) - 1 && ab[i]; i++) startmsg[i] = ab[i];
        startmsg[i] = 0; return;
    }
}

static opd_t cbo[6];
static void auto_start(void)
{
    static const void *const f[4] = { (const void *)cb_pad, (const void *)cb_info, (const void *)cb_main, (const void *)cb_srv }; u32 i; sys_ppu_thread_t t;
    boot_t = tb(); start_script();
    for (i = 0; i < 4; i++) cbo[i] = *(const opd_t *)f[i];
    __asm__ volatile("lwsync");
    for (i = 0; i < 4; i++) ((vu32 *)(uintptr_t)C.cbw)[i] = (u32)(uintptr_t)&cbo[i];
    if (C.ngpu) {
        cbo[4] = *(const opd_t *)(const void *)gpu_begin; cbo[5] = *(const opd_t *)(const void *)gpu_end; __asm__ volatile("lwsync");
        for (i = 4; i < 6; i++) ((vu32 *)(uintptr_t)C.cbw)[i] = (u32)(uintptr_t)&cbo[i];
    }
    sys_ppu_thread_create(&t, autot, 0, 1008, 0x4000, 0, "tee_auto");
}
