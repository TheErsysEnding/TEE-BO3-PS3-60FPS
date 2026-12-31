/* Shorter player prediction. The original starts again from the server's state with every new snapshot and calculates all inputs since then once more
 * (3 to 4 times the whole movement), although it had calculated them already. Here the history of the predicted state is kept: if the server's state for
 * input time T is the one that was predicted for T, the newest predicted state is still right and stays. Anything else: the whole way as before.
 * Uses no global data and no constants outside the code. TEST: only compares, the game goes on calculating the whole way (statistics in work). */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned long long u64;
#define N 2976u                                          /* words of the player state */
#define RN 16u                                           /* inputs remembered */
#define MC 60u                                           /* most words one input may change */
typedef struct { u32 time, n; u16 idx[MC]; u32 old[MC]; } ent;      /* before an input: time of the state and the old values of all changed words */
typedef struct {
    u32 off, valid, head, have, *ps, kept, whole, over;  /* off: 1 = like the original */
    u32 now[N]; ent ring[RN];
#ifdef TEST
    u32 st[16], mon, mtime, conf[32][2], diff[32][2], pat[32][2], nl, log[80][5], m[N], o3[3];
#endif
} work;
#define W ((work *)WORK)
#ifdef TEST
enum { SNAPS, SAME, CONFLICT, NOTIME, MOVER, OK_, BAD, OVER, MAXCH, SUMCH, MOVES, LOST, ENEW, EOLD, EMAX, STILL };       /* ENEW, EOLD: sum of the distance from the right position in 1/1000, with and without follow() */
static void lg(work *w, u32 k, u32 a, u32 b, u32 c, u32 d) { u32 *l = w->log[w->nl++ % 80]; l[0] = k; l[1] = a; l[2] = b; l[3] = c; l[4] = d; }
static void note(u32 (*l)[2], u32 k) { u32 i; for (i = 0; i < 32; i++) { if (!l[i][1]) l[i][0] = k; if (l[i][0] == k) { l[i][1]++; return; } } }
#define T_(x) x
#else
#define T_(x)
#endif

/* words with a rule of their own (byte offset / 4): 1 only the prediction writes them (times, angles of the input, -0): stay
 * 2 only the prediction moves them, by a fixed speed towards a goal, and starts again from the server's value: see again()
 * 3 the last digits differ: stay when the difference is tiny   4 bit 0x10 is found new for every input   5 angle: the same up to whole turns
 * 6 written by the server only: take it over   7 direction for lying down: server's value + change   8 counters of the events: upper half = happened,
 * lower half = played already, which the client notes itself afterwards: the upper one counts   9 position: up to a quarter of an inch (6 mm). In a
 * crowd the server's position is always a little beside the predicted one, because the client sees the zombies a little later. The difference is
 * followed up (follow()), so that it does not add up from state to state   0 when it differs, the whole calculation is needed */
static u32 rule(u32 k)
{
    k *= 4;
    if (k == 144 || k == 240 || k == 652 || k == 656 || k == 1764 || k == 1772 || k == 2364) return 1;
    if (k == 312 || k == 684 || k == 688) return 2;
    if (k >= 48 && k <= 56) return 9;
    if ((k >= 60 && k <= 68) || k == 1460 || k == 1464 || k == 1568 || k == 1572 || k == 2312 || k == 664) return 3;
    if (k == 304 || k == 1604 || k == 1648 || k == 2292) return 6;
    if (k >= 756 && k <= 1316 && (k - 756) % 40 == 0) return 6;             /* heat of the 15 weapons in hand: grows and cools down on the server */
    return k == 28 ? 4 : k >= 188 && k <= 196 ? 5 : k == 1456 ? 7 : k == 496 ? 8 : 0;
}
/* no float constants: they would need the table of the original program */
static float fl(u32 x) { volatile u32 v = x; return *(volatile float *)&v; }
static u32 un(float x) { volatile float v = x; return *(volatile u32 *)&v; }
static float ab(float x) { float z = x - x; return x < z ? z - x : x; }
static int near(u32 a, u32 b, u32 t) { return ab(fl(a) - fl(b)) < fl(t); }
#define F002 0x3ca3d70au                                 /* 0.02 */
#define F025 0x3e800000u                                 /* 0.25 */
#define F45 0x42340000u
#define F360 0x43b40000u
#define F0025 0x3b23d70au                                /* 0.0025 */
#define F1375 0x3b2ec33eu                                /* 1/375 */
#define F1250 0x3a51b717u                                /* 1/1250 */
#define F012 0x3df5c28fu                                 /* 0.12 */
#define F8 0x41000000u
static int turn(u32 a, u32 b) { float d = ab(fl(a) - fl(b)); return d < fl(F002) || ab(d - fl(F360)) < fl(F002); }
/* value that the whole calculation would reach from the server's value s: old = predicted for the same time, cur = newest prediction, ms between them */
static u32 again(u32 k, u32 s, u32 old, u32 cur, int ms)
{
    float a = fl(s), o = fl(old), c = fl(cur), d = c - o, t, up = 4 * k == 312 ? fl(F1375) : fl(F002), down = 4 * k == 312 ? fl(F1250) : up, z = d - d; volatile float m; volatile long long ml = ms; double q;
    __asm__ volatile("lfd %0,0(%1); fcfid %0,%0; frsp %0,%0" : "=f"(q) : "b"(&ml) : "memory"); m = (float)q;
    t = (d > z ? up : down) * m;
    if (ab(d) > t - t * fl(F002) - fl(F0025) && d != z) return un(a + d);      /* still moving: same distance */
    d = c - a; t = (d > z ? up : down) * m; return un(ab(d) <= t ? c : d > z ? a + t : a - t);     /* had arrived: from s towards the goal */
}

/* The server's position S for time T is a little beside the one predicted for T (u), the newest prediction is c. Without a movement since T: the
 * server's position, as in the original. With one: the newest position follows by the same vector, at most 0.12 long. The game keeps 0.125 away from
 * every wall, so it cannot get into one. The remembered old positions of the inputs since T move along, otherwise the next comparison would count it twice. */
static void follow(work *w, const u32 *S, const u32 *P, u32 k)
{
    float d[3], s, z = fl(0); u32 i, j, still = 1; ent *e;
    for (i = 0; i < 3; i++) { d[i] = fl(S[12 + i]) - fl(P[12 + i]); if (w->now[12 + i] != P[12 + i]) still = 0; }
    s = ab(d[0]) + ab(d[1]) + ab(d[2]); if (!(s > z)) return;
    if (still) { for (i = 0; i < 3; i++) w->now[12 + i] = S[12 + i]; }
    else { if (s > fl(F012)) { s = fl(F012) / s; for (i = 0; i < 3; i++) d[i] *= s; } for (i = 0; i < 3; i++) w->now[12 + i] = un(fl(w->now[12 + i]) + d[i]); }
    for (j = 0; j < k; j++) { e = &w->ring[(w->head - 1 - j) & (RN - 1)]; for (i = 0; i < e->n; i++) if (e->idx[i] >= 12 && e->idx[i] <= 14) e->old[i] = un(fl(e->old[i]) + d[e->idx[i] - 12]); }
}

void pred_after(u32 *P)                                  /* after each calculated input: notes what it changed */
{
    work *w = W; u32 i, k, n = 0; ent *e; const u64 *a = (const u64 *)P, *b = (const u64 *)w->now;
    if (w->off || !w->valid || P != w->ps) return;
    e = &w->ring[w->head]; e->time = w->now[1];
    for (i = 0; i < N / 2; i++) if (a[i] != b[i]) for (k = 2 * i; k < 2 * i + 2; k++) if (P[k] != w->now[k]) {
        if (n < MC) { e->idx[n] = k; e->old[n] = w->now[k]; }
        n++; w->now[k] = P[k];
    }
    if (n > MC) { w->have = 0; w->over++; } else { e->n = n; w->head = (w->head + 1) & (RN - 1); if (w->have < RN) w->have++; }
#ifdef TEST
    w->st[MOVES]++; w->st[SUMCH] += n; if (n > w->st[MAXCH]) w->st[MAXCH] = n;
    if (n > MC) w->st[OVER]++;
    if (w->mon && (int)(P[1] - w->mtime) >= 0) {         /* the whole way has reached the time of the kept state */
        w->mon = 0; if (P[1] != w->mtime) { w->st[LOST]++; return; }
        for (i = k = 0; i < N; i++) if (P[i] != w->m[i] && !(rule(i) && turn(P[i], w->m[i])) && 4 * i != 2364 && 4 * i != 144 && !(4 * i == 496 && !((P[i] ^ w->m[i]) >> 16)) && !(rule(i) == 9 && near(P[i], w->m[i], F025))) { k++; note(w->diff, i); lg(w, 4 * i | 1u << 30, P[i], w->m[i], 0, P[1]); }
        w->st[k ? BAD : OK_]++;
        { float a = ab(fl(P[12]) - fl(w->m[12])) + ab(fl(P[13]) - fl(w->m[13])) + ab(fl(P[14]) - fl(w->m[14])), b = ab(fl(P[12]) - fl(w->o3[0])) + ab(fl(P[13]) - fl(w->o3[1])) + ab(fl(P[14]) - fl(w->o3[2])), c = fl(0x447a0000u); int x = (int)(a * c), y = (int)(b * c);
          w->st[ENEW] += x; w->st[EOLD] += y; if (x > (int)w->st[EMAX]) w->st[EMAX] = x; }
    }
#endif
}

int pred_snap(const u32 *cg, const u32 *S, u32 *P)       /* before the server's state S is copied to P: 1 = not needed, P is up to date */
{
    work *w = W; u32 i, j, k, T = S[1], nc = 0, ci[32], cv[32], bad = 0, mv; ent *e; const u64 *a = (const u64 *)S, *b = (const u64 *)P; u64 *p = (u64 *)P, *q = (u64 *)w->now;
    if (w->off) { w->valid = 0; return 0; }
    if (w->ps != P) { w->ps = P; w->valid = 0; }
    if (*(const u32 *)((const char *)S - 8) == *(const u32 *)((const char *)cg + 0x91a30)) { T_(w->st[MOVER]++;) goto whole; }   /* same snapshot: standing on something that moves */
    T_(w->st[SNAPS]++;) if (!w->valid) goto whole;
    if (w->now[1] == T) k = 0;
    else { for (k = 0; k < w->have; k++) if (w->ring[(w->head - 1 - k) & (RN - 1)].time == T) break; if (k == w->have) { T_(w->st[NOTIME]++;) goto whole; } k++; }
    for (i = 0; i < N / 2; i++) p[i] = q[i];
    for (j = 0; j < k; j++) { e = &w->ring[(w->head - 1 - j) & (RN - 1)]; for (i = 0; i < e->n; i++) P[e->idx[i]] = e->old[i]; }        /* P = what was predicted for T */
    for (i = 0; i < N / 2; i++) if (a[i] != b[i]) for (j = 2 * i; j < 2 * i + 2; j++) if (S[j] != P[j]) {
        u32 v = S[j], u = P[j], c = w->now[j], r = rule(j);
        if (r == 9) { mv = w->now[12] != P[12] || w->now[13] != P[13] || w->now[14] != P[14]; if (near(v, u, mv ? F025 : F8)) continue; r = 0; }
        if (r == 1 || (r && v == c) || (r == 3 && near(v, u, F002)) || (r == 4 && !((v ^ u) & ~0x10u)) || (r == 5 && turn(v, u)) || (r == 8 && !((v ^ u) >> 16))) continue;
        if (r == 2) v = again(j, v, u, c, (int)(w->now[1] - T));
        else if (r == 7 && near(v, u, F45)) v = un(fl(v) + (fl(c) - fl(u)));
        else if (r != 6 || c != u) { bad++; T_(note(w->conf, j); lg(w, 4 * j | 1u << 31, v, u, c, T); continue;) goto whole; }
        T_(if (r == 6) note(w->pat, j);)
        if (nc == 32) { bad++; goto whole; }
        ci[nc] = j; cv[nc++] = v;
    }
#ifdef TEST
    if (bad) { w->st[CONFLICT]++; goto whole; }
    for (i = 0; i < 3; i++) w->o3[i] = w->now[12 + i]; if (w->now[12] == P[12] && w->now[13] == P[13] && w->now[14] == P[14]) w->st[STILL]++;
    follow(w, S, P, k); for (i = 0; i < N; i++) w->m[i] = w->now[i];
    for (i = 0; i < nc; i++) w->m[ci[i]] = cv[i];
    w->st[SAME]++; w->mon = 1; w->mtime = w->now[1]; goto whole;
#endif
    for (i = 0; i < nc; i++) w->now[ci[i]] = cv[i];
    follow(w, S, P, k);
    for (i = 0; i < N / 2; i++) p[i] = q[i];
    w->have = k; w->kept++; return 1;
whole:
    for (i = 0; i < N / 2; i++) q[i] = a[i];
    w->head = w->have = 0; w->valid = 1; w->whole++; return 0;
}
