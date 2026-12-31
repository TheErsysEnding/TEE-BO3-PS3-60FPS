"""Which code is hot, in which order shall it lie, and what is a layout worth?

heat.py                                   makes build/wf1/heat/plan_tight.json, plan_full.json and plan_func.json for relayout.py and prints the numbers before and after (about 60 s, 20 s with the stored flow)
heat.py at ADDR ...                       blocks of the function around ADDR: class with its reason, visits per picture, samples
heat.py map MAP.json NEW.elf              judges a finished layout without the console (waiting for code per picture and thread, lines, pages)
heat.py straight IN.elf MAP.json OUT.elf [CHANGES.json] [running]
                                          second step after relayout.py: calls and jumps outside the copy go straight to the copy instead of over the jump at the old place; running = only those that run in the recordings
LAYOUT_BASE=path in the environment: another program than build/patch/zm_all10.elf (functions that became jumps to our own code are cold by themselves).  Nothing here talks to the console.

as module:  from heat import *; G, e, fl = load(); P = Plan(G, e, fl); P.chains(); order = P.order(P.select(650 << 10)); P.ranges(order)
            fl.f / UNIT = visits per picture of every block, fl.F = of every function, e.n = samples, P.cls = class of every block, evaluate(P, map, elf) = numbers of a layout

Parts: 1 evidence out of the recordings (Evidence)   2 visits per picture of every block and edge (Flow)   3 choice, order and packing (Plan, Writer)   4 value of a layout (evaluate)   5 straight()

What the recordings say about the price of code (details at KIND_NS):
  - the first instruction of a function costs 190 to 250 ns when it runs once per picture and 2 to 7 ns when it runs 300 times or more: it is the missing line that costs, not the call or the jump. Jumps inside a line cost nothing measurable
  - it goes with the visits of the line itself; how busy its 4 KB page is does not matter. So order between lines is worth nothing, only full lines count
  - in layout B of the leading session (recording b1_1) main and server spent 0.47 and 0.31 ms per picture at the jumps at the old places; 0.41 and 0.26 of it are ways that straight() removes (build/wf1/heat/tramp2.py)"""
import os, sys, json, collections, struct, pickle, hashlib, time
sys.path.insert(0, '@BO3@/src/layout')
os.environ.setdefault('NUMBA_CACHE_DIR', '@BO3@/build/wf1/heat/numba')
import numpy as np, numba as nb
from cfg import *

LOGS = HERE + 'logs/zm6/'
THREADS = ['main', 'server', 'helper', 'draw', 'sound', 'async']
# profile -> weight: how much one of its pictures counts. k = full horde with version 19 (newest), mgd/mgc = full horde with version 18/16, s = round 20 standing, h2/j1 = one zombie, mg0/mg1/mgb = horde, short.   1 = with fire, 0 = without
PROFILES = dict(k1=1.0, k0=1.0, mgd=.7, mgd0=.7, mgc=.4, mgc0=.4, mgb=.2, mg1=.2, mg0=.2, s5=.25, s4=.25, s3=.15, s2=.15, s1=.1, h2_hit=.1, h2_none=.1, j1_hit=.1, j1_none=.1, j1_noblood=.05, j1_nofx=.05)

NEWEST = ('k0', 'k1')


def frame_state(G):
    """for every word: 0 = the function has no stack frame here (return address is in LR), 1 = frame and return address saved in it, 2 = frame, but the function never saves its return address"""
    W = G.W; n = len(G.start); st = np.zeros(len(W), np.uint8); w16 = W >> 16
    push = (w16 == 0xf821) & (W & 3 == 1) | ((W & 0xffff07ff) == 0x7c21016a)       # stdu r1 / stdux r1
    pop = (w16 == 0x3821) & (W & 0x8000 == 0) | (W == 0xe8210000)                  # addi r1,r1,+n / ld r1,0(r1)
    mf = (W & 0xfc1fffff) == 0x7c0802a6
    ch = np.flatnonzero((push | pop) & (G.cls[:len(W)] == 1)); own = G.owner; saves = np.zeros(len(G.entry), bool)
    i = G.blocks(np.flatnonzero(mf & (G.cls == 1)) * 4 + B); saves[own[i[i >= 0]]] = True
    first = {};
    cb = G.blocks(ch * 4 + B)
    for k, c in zip(cb.tolist(), ch.tolist()): first.setdefault(k, []).append((c, 1 if push[c] else 0))
    has = np.zeros(len(G.entry), bool); has[own[cb[push[ch]]]] = True
    state = np.full(n, 255, np.uint8); nxt, jmp, kind, start, end = G.next, G.jump, G.kind, G.start, G.end
    for f in np.flatnonzero(has).tolist():
        todo = [(G.block(int(G.entry[f])), 0)]
        while todo:
            b, s = todo.pop()
            if state[b] != 255: continue
            state[b] = s; a = (int(start[b]) - B) >> 2; e = (int(end[b]) - B) >> 2; on = 1 if saves[f] else 2
            for c, t in first.get(b, ()):
                if s: st[a:c + 1] = on
                a = c + 1; s = t
            if s: st[a:e] = on
            for j in G.succ(b): todo.append((j, s))
    return st


def stub_exits(build):
    """timing stubs of a measuring build replace return addresses: (first exit stub, table: number -> address behind the original call)"""
    try: b = HERE + 'build/' + (build or 'bo3zm12'); j = json.load(open(b + '.json')); y = j['sym']; f = open(b + '.elf', 'rb').read()
    except OSError: return 0, []
    o = y['table'] - B + struct.unpack_from('>Q', f, struct.unpack_from('>Q', f, 32)[0] + 8)[0]
    return y['exits'], [struct.unpack_from('>I', f, o + 16 * i)[0] + 4 for i in range(j['sites'])]


def own_limit(G, build):
    """our own code behind the text lies in the measuring builds at the same place as in the base program up to this address (first instruction with another operation or register)"""
    try: f = open(HERE + 'build/' + (build or 'bo3zm12') + '.elf', 'rb').read()
    except OSError: return OWN
    w = np.frombuffer(f[OWN - B:G.lim - B], '>u4').astype(np.int64); b = G.W[(OWN - B) >> 2:(OWN - B >> 2) + len(w)]; ne = np.flatnonzero((w >> 21) != (b[:len(w)] >> 21)); return OWN + 4 * (int(ne[0]) if len(ne) else len(w))


class Evidence:
    """what the samples prove.  Arrays per block and thread (columns = THREADS); n = plain counts over all profiles, w = counts weighted with the profile:
      n, w        samples whose program counter lies in the block (thread awake)
      act, wact   samples in which the call at the end of the block runs
      last        samples whose return address register points behind the block's call (it was made shortly before)
    links: {(block of the call, called function): weighted samples per thread}
    lam, lamw: samples per (ms per picture), plain and weighted, per thread;  so w / lamw = ms per picture"""
    def __init__(s, G, profiles=PROFILES, verbose=True, drop_old=True):
        nb_ = len(G.start); nt = len(THREADS); s.profiles = profiles
        for k in ('n', 'w', 'act', 'wact', 'last'): setattr(s, k, np.zeros((nb_, nt)))
        s.links = {}; s.lam = np.zeros(nt); s.lamw = np.zeros(nt); s.pcs = {}; s.per = {}; s.stats = collections.Counter(); s.own = {}; st = frame_state(G); eidx = {int(e): i for i, e in enumerate(G.entry)}
        endof = {int(G.end[i]): i for i in np.flatnonzero((G.kind == CALL) | (G.kind == ICALL) | (G.kind == STOP)).tolist()}; ends = np.array(sorted(endof), np.int64); eblk = np.array([endof[int(a)] for a in ends], np.int64)
        tails = collections.defaultdict(set)                                   # function -> functions it jumps to at its end
        for i in np.flatnonzero((G.kind == TAIL) | (G.kind == CTAIL)).tolist():
            if G.jump[i] >= 0: tails[int(G.owner[i])].add(int(np.searchsorted(G.entry, G.start[G.jump[i]])))
        def reach(f, g, d=4): return f == g or d and any(reach(x, g, d - 1) for x in tails.get(f, ()))
        callee = s.callee = np.full(nb_, -1, np.int64); ck = np.isin(G.kind, (CALL, STOP)); callee[ck] = [eidx.get(int(a), -2) for a in G.call[ck]]      # -2 = import
        ownf = np.array([a >= OWN for a in G.entry]); good = {}
        def fits(f, c):
            """can function f be running directly below the call at the end of block c?"""
            t = callee[c]
            return G.kind[c] == ICALL or f < 0 or t < 0 or ownf[t] or reach(int(t), int(f))
        nf = len(G.entry); per_new = np.zeros((nb_, nt)); per_old = np.zeros((nb_, nt)); lam_new = np.zeros(nt); lam_old = np.zeros(nt)
        for name, wp in profiles.items():
            J = json.load(open(LOGS + name + '.prj')); TH = J['threads']; pw = J.get('words', 14); r = 4 + pw * len(TH); a = np.fromfile(LOGS + name + '.prf', '>u4'); a = a[:len(a) // r * r].reshape(-1, r); N = len(a); xb, xt = stub_exits(J.get('build')); xt = np.array(xt + [0], np.int64); new = name in NEWEST; ol = own_limit(G, J.get('build')); s.own[name] = ol
            for ti, th in enumerate(TH):
                t = THREADS.index(th); T = a[:, 4 + pw * ti:4 + pw * ti + pw].astype(np.int64); aw = T[:, 0] >> 31 == 0; pc = T[:, 0] & 0x7fffffff; lam = N / J['frame_ms']; s.lam[t] += lam; s.lamw[t] += lam * wp
                if new: lam_new[t] += lam
                else: lam_old[t] += lam
                if len(xt) > 1:                                                # timing stubs back to the real return address
                    q = T[:, 1:]; m = (q >= xb) & (q < xb + 16 * (len(xt) - 1)); q[m] = xt[(q[m] - xb) >> 4]
                tx = (pc >= TEXT[0]) & (pc < TEXT[1]) | (pc >= OWN) & (pc < ol); b = np.full(N, -1, np.int64); b[tx] = G.blocks(pc[tx]); m = aw & (b >= 0)
                c = np.bincount(b[m], minlength=nb_); s.n[:, t] += c; s.w[:, t] += c * wp; (per_new if new else per_old)[:, t] += c
                u, uc = np.unique(pc[aw & tx], return_counts=True)
                for x, y in zip(u.tolist(), uc.tolist()): z = s.pcs.setdefault(x, np.zeros((2, nt))); z[0, t] += y; z[1, t] += y * wp
                s.per[name, th] = (N, J['frame_ms'], int(aw.sum()), int((aw & tx).sum()), int(m.sum()))
                # call chain: columns of return addresses from the inside to the outside; cur = function that runs below the return address looked at
                fn = np.full(N, -1, np.int64); fn[b >= 0] = G.owner[b[b >= 0]]
                state = np.zeros(N, np.int64); state[tx] = st[(pc[tx] - B) >> 2]; state[~tx] = 1; state[~aw] = 1
                lr = T[:, 1].copy(); cols = [np.where(state == 0, lr, np.where(state == 2, lr, T[:, 2]))] + [np.where(state == 0, T[:, 1 + j], T[:, 2 + j] if 2 + j < pw else 0) for j in range(1, pw - 2)]
                ka = np.searchsorted(ends, lr); ka[ka == len(ends)] = 0; m = (ends[ka] == lr) & aw & tx; s.last[:, t] += np.bincount(eblk[ka[m]], minlength=nb_)
                cur = fn.copy()
                for ra in cols:
                    m = ((ra >= TEXT[0]) & (ra < TEXT[1]) | (ra >= OWN) & (ra < ol)) & (ra & 3 == 0)
                    if not m.any(): continue
                    k2 = np.searchsorted(ends, ra); k2[k2 == len(ends)] = 0; ok = m & (ends[k2] == ra); s.stats['frames'] += int(m.sum()); s.stats['no call in front'] += int((m & ~ok).sum())
                    cb = np.where(ok, eblk[k2], -1); idx = np.flatnonzero(ok); key = (cur[idx] + 1) * nb_ + cb[idx]; uk, inv, cn = np.unique(key, return_inverse=True, return_counts=True); fit = np.zeros(len(uk), bool)
                    for j, (x, y) in enumerate(zip(uk.tolist(), cn.tolist())):
                        f, c0 = x // nb_ - 1, x % nb_; g = good.get((f, c0))
                        if g is None: g = good[f, c0] = bool(fits(f, c0))
                        fit[j] = g
                        if not g: s.stats['call goes to another function'] += y; continue
                        s.act[c0, t] += y; s.wact[c0, t] += y * wp
                        if f >= 0: s.links.setdefault((c0, f), np.zeros(nt))[t] += y * wp
                    g = fit[inv]; j = idx[g]; cur[j] = G.owner[cb[j]]; j = idx[~g]; cur[j] = -1                      # after a wrong link the function further out is unknown: -1 fits everything
        # functions that ran in older versions but not in the newest one (replaced by our own code since then): their old samples do not count
        s.gone = []
        if drop_old and lam_new[0] > 0 and lam_old[0] > 0:
            fo = np.bincount(G.owner, weights=per_old.sum(1), minlength=nf); fn_ = np.bincount(G.owner, weights=per_new.sum(1), minlength=nf); exp = fo * lam_new[0] / lam_old[0]
            for f in np.flatnonzero((exp >= 5) & (fn_ < .05 * exp)).tolist():
                I = np.flatnonzero(G.owner == f); s.gone.append(int(G.entry[f])); s.n[I] = per_new[I]; s.w[I] = per_new[I]
                for (c0, g) in [k for k in s.links if k[1] == f]: z = s.links.pop((c0, g)); s.wact[c0] = np.maximum(0, s.wact[c0] - z)
        s.ms = s.w / np.maximum(s.lamw, 1e-9); s.ams = s.wact / np.maximum(s.lamw, 1e-9)
        if verbose: print('call chains:', dict(s.stats)); print('not run any more in the newest version:', ' '.join('%x' % x for x in s.gone))


# ---- how often does every block run? -----------------------------------------------------------------------------------------------------
# The samples tell only where time was spent. How often a block runs follows from two things together: the time spent in it (seen samples against the samples expected per
# visit) and the rule that everything that flows into a block flows out of it again. For every function the flow that contradicts the samples least is searched
# (minimum cost flow; the cost of a unit of flow through a block = samples expected for it; the same method as "profi" of LLVM uses).
UNIT = 1000                                                                    # flow units per visit and picture
INF = 1 << 60


@nb.njit(cache=True)
def mcmf(nn, s, t, head, nxt, to, cap, cost):
    """minimum cost maximum flow; arcs come in pairs (i, i^1); returns the cost. SPFA for the distances, then all shortest paths are filled at once"""
    dist = np.empty(nn, np.int64); inq = np.zeros(nn, np.uint8); q = np.empty(nn + 1, np.int64); cur = np.empty(nn, np.int64); on = np.zeros(nn, np.uint8); st = np.empty(nn + 1, np.int64); pe = np.empty(nn + 1, np.int64); total = 0
    while True:
        dist[:] = INF; dist[s] = 0; q[0] = s; qh = 0; qt = 1; inq[s] = 1; size = nn + 1
        while qh != qt:
            u = q[qh]; qh = (qh + 1) % size; inq[u] = 0; e = head[u]
            while e >= 0:
                if cap[e] > 0:
                    v = to[e]; d = dist[u] + cost[e]
                    if d < dist[v]:
                        dist[v] = d
                        if not inq[v]:
                            inq[v] = 1
                            if qh != qt and d < dist[q[qh]]: qh = (qh - 1) % size; q[qh] = v
                            else: q[qt] = v; qt = (qt + 1) % size
                e = nxt[e]
        if dist[t] >= INF: return total
        cur[:] = head; on[:] = 0; sp = 0; st[0] = s; on[s] = 1
        while sp >= 0:                                                         # depth first over arcs on shortest paths
            u = st[sp]
            if u == t:
                f = INF
                for k in range(1, sp + 1): f = min(f, cap[pe[k]])
                for k in range(1, sp + 1): cap[pe[k]] -= f; cap[pe[k] ^ 1] += f
                total += f * dist[t]; k = 1
                while cap[pe[k]] > 0: k += 1                                   # back to the first arc that is full now
                for j in range(k, sp + 1): on[st[j]] = 0
                sp = k - 1; continue
            e = cur[u]
            while e >= 0:
                v = to[e]
                if cap[e] > 0 and not on[v] and dist[v] == dist[u] + cost[e]: break
                e = nxt[e]
            cur[u] = e
            if e < 0:
                dist[u] = -INF; on[u] = 0; sp -= 1                             # dead end
                if sp >= 0: cur[st[sp]] = nxt[cur[st[sp]]]
            else: sp += 1; st[sp] = v; pe[sp] = e; on[v] = 1


@nb.njit(cache=True)
def detour(nn, src, dst, head, nxt, to, cap, cost, dist, inq, q):
    """cheapest way for one more unit of flow from src to dst through the finished network (all other flows may be shifted)"""
    dist[:] = INF; dist[src] = 0; q[0] = src; qh = 0; qt = 1; size = nn + 1; inq[src] = 1; n = 0
    while qh != qt:
        u = q[qh]; qh = (qh + 1) % size; inq[u] = 0; e = head[u]; n += 1
        if n > 400000: break
        if dist[u] >= dist[dst]: continue
        while e >= 0:
            if cap[e] > 0:
                v = to[e]; d = dist[u] + cost[e]
                if d < dist[v]:
                    dist[v] = d
                    if not inq[v]: inq[v] = 1; q[qt] = v; qt = (qt + 1) % size
            e = nxt[e]
    inq[:] = 0
    return dist[dst]


@nb.njit(cache=True)
def solve(n, eu, ev, ecost, want, up, up2, dn, dn2, entry, entrycost, leave, low, prices, pup):
    """n blocks, edges eu -> ev; want = flow the samples ask for, up/dn = cost per unit above/below it, up2/dn2 = the same more than a factor of 8 away; entry[b] = 1: flow may come in from outside, leave[b] >= 0: flow may leave (cost)
    low = flow that must pass at least (the block was seen running); returns flow of blocks, flow of edges, flow coming in, flow leaving, price of one more unit through every block without flow"""
    ne = len(eu); nn = 2 * n + 4; S, T, S1, T1 = 2 * n, 2 * n + 1, 2 * n + 2, 2 * n + 3; m = 2 * (ne + 8 * n + 1); head = np.full(nn, -1, np.int64); nxt = np.empty(m, np.int64); to = np.empty(m, np.int64); cap = np.empty(m, np.int64); cost = np.empty(m, np.int64); k = 0
    def add(u, v, c, w, k):
        to[k] = v; cap[k] = c; cost[k] = w; nxt[k] = head[u]; head[u] = k; k += 1
        to[k] = u; cap[k] = 0; cost[k] = -w; nxt[k] = head[v]; head[v] = k; return k + 1
    for e in range(ne): k = add(2 * eu[e] + 1, 2 * ev[e], INF >> 2, ecost[e], k)
    base = k
    for b in range(n):
        z = max(low[b], want[b] >> 3)
        k = add(2 * b, 2 * b + 1, 7 * want[b], up[b], k); k = add(2 * b, 2 * b + 1, INF >> 2, max(up[b], up2[b]), k)     # base + 16 b, + 2: more than the samples ask for
        k = add(2 * b + 1, 2 * b, want[b] - z, dn[b], k); k = add(2 * b + 1, 2 * b, z - low[b], max(dn[b], dn2[b]), k)     # + 4, + 6: less
        k = add(S1, 2 * b + 1, want[b], 0, k); k = add(2 * b, T1, want[b], 0, k)
        k = add(S, 2 * b, (INF >> 2) if entry[b] else 0, entrycost[b], k); k = add(2 * b + 1, T, (INF >> 2) if leave[b] >= 0 else 0, max(0, leave[b]), k)
    k = add(T, S, INF >> 2, 0, k)
    mcmf(nn, S1, T1, head, nxt, to, cap, cost)
    f = np.empty(n, np.int64); fe = np.empty(ne, np.int64); fi = np.empty(n, np.int64); fo = np.empty(n, np.int64); price = np.zeros(n, np.int64)
    for b in range(n):
        a = base + 16 * b; f[b] = want[b] + cap[a + 1] + cap[a + 3] - cap[a + 5] - cap[a + 7]; fi[b] = cap[a + 13]; fo[b] = cap[a + 15]
    for e in range(ne): fe[e] = cap[2 * e + 1]
    if not prices: return f, fe, fi, fo, price
    dist = np.empty(nn, np.int64); inq = np.zeros(nn, np.uint8); q = np.empty(nn + 1, np.int64)
    for b in range(n):
        if f[b] == 0:
            up[b] = max(up[b], up2[b], pup[b])
            for j in range(0, 4, 2): cost[base + 16 * b + j] = up[b]; cost[base + 16 * b + j + 1] = -up[b]
    for b in range(n):
        if f[b] == 0: price[b] = detour(nn, 2 * b + 1, 2 * b, head, nxt, to, cap, cost, dist, inq, q) + up[b]
    return f, fe, fi, fo, price


# What a block shows when it runs exactly once per picture (measured on 786 blocks that every picture must run: the way through the frame functions of main and server):
# the chance of no sample at all in the 20 recordings is exp(-e) with e = 0.10 per instruction + 0.80 per line of 128 bytes that the block opens.
E_INSTR, E_LINE = .10, .80                                                     # in plain samples over all recordings
# The mean is higher than that, because few long stalls carry most of the time: 0.44 samples per instruction. A typical function lies at half of the mean (ten functions that are known to run once per
# picture came out at 0.55 on average with the mean). Time of N visits per picture and instruction (weighted samples):
# MEAN * N up to one visit, then HOT * N + (MEAN - HOT) * sqrt(N): the waiting for code and data grows slower than the number of visits (the exponent is an assumption).
MEAN, HOT = .075, .008                                                         # HOT = 1.2 ns
SC = 10000                                                                     # cost 1 of the network = 1 / SC weighted samples per visit and picture
BIG = 200 * SC
KUP, KDOWN = 2.0, 6.0                                                          # the counts are right within a factor of about 3 only: a deviation by the whole amount may cost at most so many samples (more / less than said)
ANCHOR = {0x5b5160: 1.0}                                                       # visits per picture that are known: the frame function of the main thread


def visits(w, L):
    """visits per picture that explain w weighted samples in a block of L instructions"""
    y = w / (L + 2.0); r = (-(MEAN - HOT) + np.sqrt((MEAN - HOT) ** 2 + 4 * HOT * y)) / (2 * HOT)
    return np.where(y <= MEAN, y / MEAN, r * r)


def marginal(N):
    """time of one more visit, compared with the first one"""
    return (HOT + (MEAN - HOT) * .5 / np.sqrt(np.maximum(1, N))) / (HOT + (MEAN - HOT) * .5)


class Flow:
    """visits per picture of every block (f), of every edge (ef; edges eu -> ev, et: 0 falls through, 1 branch, 2 jump table) and of every function start (F); price = plain samples that one more visit
    per picture would have shown on the cheapest way through the block (only for blocks with f = 0)"""
    def __init__(s, G, e, rounds=8, verbose=True):
        s.G, s.e = G, e; n = len(G.start); nf = len(G.entry); L = (G.end - G.start) // 4; s.L = L; q = e.lamw[0] / e.lam[0]; s.q = q; own = G.owner
        lines = ((G.end - 4) >> 7) - ((G.start - 4) >> 7); s.cold = q * (E_INSTR * L + E_LINE * lines)
        w = e.w.sum(1); wact = e.wact.sum(1); s.proof = (e.n.sum(1) > 0) | (e.act.sum(1) > 0) | (e.last.sum(1) > 0)
        # edges
        a = np.flatnonzero(G.next >= 0); c = np.flatnonzero((G.jump >= 0) & np.isin(G.kind, (COND, JUMP))); u = [a, c]; v = [G.next[a], G.jump[c]]; t = [np.zeros(len(a), np.int64), np.ones(len(c), np.int64)]
        for i in np.flatnonzero(G.kind == SWITCH).tolist(): x = np.array(sorted(set(G.succ(i))), np.int64); u.append(np.full(len(x), i)); v.append(x); t.append(np.full(len(x), 2))
        assert len(c) > 150000, 'edges are missing'
        s.eu, s.ev, s.et = np.concatenate(u).astype(np.int64), np.concatenate(v).astype(np.int64), np.concatenate(t); same = own[s.eu] == own[s.ev]
        o = np.lexsort((s.ev, s.eu, own[s.eu])); s.eu, s.ev, s.et, same = s.eu[o], s.ev[o], s.et[o], same[o]; s.ef = np.zeros(len(o), np.int64); eo = np.where(same, own[s.eu], -1)
        k = np.flatnonzero(same); s.ek = k; s.efirst = np.searchsorted(own[s.eu[k]], np.arange(nf + 1))
        bo = np.argsort(own, kind='stable'); s.bo = bo; s.bfirst = np.searchsorted(own[bo], np.arange(nf + 1)); loc = np.empty(n, np.int64); loc[bo] = np.arange(n) - s.bfirst[own[bo]]
        leave = np.full(n, BIG, np.int64); leave[np.isin(G.kind, (RET, CRET, TAIL, CTAIL, IJUMP, STOP))] = 0; leave[s.eu[~same]] = 0; enter = np.zeros(n, np.int64); enter[s.ev[~same]] = 1; ent = G.blocks(G.entry); enter[ent[ent >= 0]] = 1; s.ent = ent; s.cross = np.flatnonzero(~same)
        # functions: what is called where
        cal = e.callee.copy(); m = np.isin(G.kind, (TAIL, CTAIL)) & (G.jump >= 0); cal[m] = np.searchsorted(G.entry, G.start[G.jump[m]]); s.cal = cal; site = np.flatnonzero(cal >= 0); s.site = site; dead = np.array([int(x) in G.noret for x in G.entry]); s.dead = dead
        incl = np.zeros(nf); LK = s.LK = collections.defaultdict(list)
        for (c, f), z in e.links.items(): incl[f] += z.sum(); LK[c].append((f, z.sum()))
        s.through(LK, cal); LK_ = np.zeros(n); LK_[list(LK)] = 1; s.incl = incl; s.tmin = s.cheapest(cal)
        s.f = np.zeros(n, np.int64); s.F = np.zeros(nf); s.price = np.zeros(n); s.want_in = np.zeros(nf); active = np.zeros(nf, bool); active[own[s.proof]] = True; s.active = active; low = np.zeros(n, np.int64); low[s.proof] = 1
        s.anchor = {int(np.searchsorted(G.entry, a)): v for a, v in ANCHOR.items()}; sown = np.bincount(own, weights=w, minlength=nf); s.sown = sown; Le = L + 2.0; p = np.where(s.proof, 1.0, 0.0); N = np.ones(nf); T = np.maximum(incl, s.tmin); ic = [(c, z) for c, z in LK.items() if G.kind[c] == ICALL]
        def owntime(N):
            """expected weighted samples of every function in its own code at N visits per picture"""
            y = N[own] * p; return np.bincount(own, weights=Le * np.where(y <= 1, MEAN * y, HOT * y + (MEAN - HOT) * np.sqrt(y)), minlength=nf)
        for r in range(rounds):
            last = r == rounds - 1
            # visits per picture of every function: out of its own time, out of the calls of its callers; both are right within a factor of 2 to 4 only, so the geometric mean is taken
            lo, hi = np.full(nf, -10.0), np.full(nf, 14.0)
            for _ in range(40): mid = (lo + hi) / 2; m = owntime(np.exp(mid)) < sown; lo, hi = np.where(m, mid, lo), np.where(m, hi, mid)
            Nt = np.exp((lo + hi) / 2); Nc = np.zeros(nf)
            for f, v in s.anchor.items(): Nt[f] = v
            if r:
                np.add.at(Nc, cal[site], s.f[site] / UNIT)
                for c, z in ic:
                    v = [x / T[f] for f, x in z]; k = s.f[c] / UNIT / max(sum(v), 1e-12)
                    for (f, x), y in zip(z, v): Nc[f] += k * y
            g = sown / (sown + 3.0); N = np.where(Nc > 0, np.exp(np.where(sown > 0, .5 * g * np.log(np.maximum(Nt, 1e-6)), 0) + (1 - .5 * g) * np.log(np.maximum(Nc, 1e-6))), np.where(sown > 0, Nt, 0))
            for f, v in s.anchor.items(): N[f] = v
            active |= (N > 0) & ~dead; s.Nt, s.Nc, s.N = Nt, Nc, N; T = np.where(incl > 0, incl / np.maximum(N, 1e-3), np.maximum(1e-3, s.tmin)); s.T = T
            ratio = np.clip(owntime(np.maximum(N, 1e-3)) / np.maximum(sown, 1e-9), 1 / 30, 30); vb = visits(w * ratio[own], L); want = np.minimum(1e9, UNIT * vb).astype(np.int64); in_est = N * UNIT; s.in_est = in_est; want_n = np.minimum(1e9, in_est).astype(np.int64)
            scale = np.maximum(np.maximum(1., vb), np.maximum(1., N)[own]) if not r else np.where(s.f > UNIT, s.f / UNIT, np.sqrt(np.maximum(1., N))[own])
            mg = marginal(scale); cost = np.maximum(1, s.cold * mg * SC).astype(np.int64); stop = (G.kind == STOP) & ~s.proof; cost = cost + np.where(stop, BIG, 0)
            for fi in np.flatnonzero(active).tolist():
                B0 = bo[s.bfirst[fi]:s.bfirst[fi + 1]]; nb_ = len(B0)
                if not nb_: continue
                K = s.ek[s.efirst[fi]:s.efirst[fi + 1]]; eu, ev = loc[s.eu[K]], loc[s.ev[K]]; wb = vb[B0]; near = (wb > N[fi] / 3) & (wb < 3 * N[fi]); W = np.where(near, want_n[fi], want[B0]); rl = SC / np.maximum(np.where(near, N[fi], wb), 1e-3); U2 = cost[B0].copy(); D2 = np.maximum(1, cost[B0] // 2); U = np.where(wb > 0, np.minimum(U2, KUP * rl), U2).astype(np.int64); D = np.where(wb > 0, np.minimum(D2, KDOWN * rl), D2).astype(np.int64); E, LV, LO = enter[B0].copy(), leave[B0], low[B0].copy(); EC = np.zeros(len(K), np.int64); XC = np.zeros(nb_, np.int64)
                D = np.maximum(1, D); xu, xv, xw, xup, xdn, xu2, xd2 = [], [], [], [], [], [], []; m = nb_; back = {}
                # second statement about the blocks with a call: the time the called function was seen running for it
                for j in np.flatnonzero(cal[B0] >= 0).tolist() + [j for j in np.flatnonzero(G.kind[B0] == ICALL).tolist() if B0[j] in LK]:
                    c = int(B0[j]); z = LK.get(c, ()); g = int(cal[c])
                    if g >= 0: tt = s.tmin[g]
                    else: tt = max(s.tmin[f] for f, x in z)
                    if g == fi: continue
                    vis = sum(x / incl[f] * Nt[f] for f, x in z if sown[f] > 0); rel = sum(x * sown[f] / (sown[f] + 3) for f, x in z) / max(sum(x for f, x in z), 1e-9) if z else 0; tt *= mg[c]      # only what the called function knows by itself (its own time), otherwise caller and callee push each other up
                    q2 = int(tt * SC) if not z else 0; U[j] += q2; U2[j] += q2
                    if vis: xu.append(j); xw.append(int(min(1e9, vis * UNIT))); vis = N[fi] if N[fi] / 3 < vis < 3 * N[fi] else vis; xw[-1] = int(min(1e9, vis * UNIT)); xup.append(max(1, int(min(tt * rel, KUP / vis) * SC))); xdn.append(max(1, int(min(tt * rel, KDOWN / vis) * SC))); xu2.append(max(1, int(tt * rel * SC))); xd2.append(max(1, int(tt * rel * SC))); back[j] = m; m += 1
                # first node: how often the callers call
                j0 = int(loc[ent[fi]]); root = m; m += 1; tp = max(1, int(min(50., s.tmin[fi]) * SC)); xw.append(int(min(1e9, in_est[fi]))); known = in_est[fi] > 0; k = 20 if fi in s.anchor else 1; tp = max(1, int(tp * marginal(in_est[fi] / UNIT))); rf = SC / max(N[fi], 1e-3); xup.append(max(1, int(k * min(tp, 2 * KUP * rf))) if known else 0); xdn.append(max(1, int(k * min(3 * tp, KDOWN * rf))) if known else 0); xu2.append(max(1, 2 * k * tp) if known else 0); xd2.append(max(1, 3 * k * tp) if known else 0)
                if xu or True:                                                 # the node of a call sits between the block and its successors
                    eu = np.array([back.get(int(x), int(x)) for x in eu], np.int64) if back else eu
                    au = np.array(xu + [root], np.int64); av = np.array([back[j] for j in xu] + [j0], np.int64); eu = np.concatenate((eu, au)); ev = np.concatenate((ev, av)); EC = np.concatenate((EC, np.zeros(len(au), np.int64)))
                    LV = np.concatenate((LV, np.full(m - nb_, -1, np.int64)))
                    for j, k in back.items(): LV[k] = LV[j]; LV[j] = -1
                    W = np.concatenate((W, np.array(xw, np.int64))); U = np.concatenate((U, np.array(xup, np.int64))); D = np.concatenate((D, np.array(xdn, np.int64))); U2 = np.concatenate((U2, np.array(xu2, np.int64))); D2 = np.concatenate((D2, np.array(xd2, np.int64))); E[j0] = 0; E = np.concatenate((E, np.zeros(m - nb_, np.int64))); E[root] = 1; XC = np.zeros(m, np.int64); LO = np.concatenate((LO, np.zeros(m - nb_, np.int64)))
                LO[root] = 1 if in_est[fi] > 0 or LO.any() else 0; W = np.maximum(W, LO)
                PU = U2.copy(); PU[:nb_] = np.maximum(U2[:nb_], ((s.cold[B0] + np.where((cal[B0] >= 0) & (cal[B0] != fi), s.tmin[cal[B0]], 0) * (LK_[B0] == 0)) * SC).astype(np.int64) + np.where(stop[B0], BIG, 0))
                y, fe, fi_, fo, price = solve(m, eu, ev, EC, W, U, U2, D, D2, E, XC, LV, LO, last, PU)
                s.f[B0] = y[:nb_]; s.ef[K] = fe[:len(K)]; s.F[fi] = y[root] / UNIT; s.price[B0] = price[:nb_] / SC / q
            p = s.f / UNIT / np.maximum(s.F, 1e-3)[own]
            if verbose: print('  round %d: %d functions run, blocks with flow %d (%d KB), functions without any sample that must run %d' % (r + 1, active.sum(), (s.f > 0).sum(), L[s.f > 0].sum() >> 8, (active & (np.bincount(own[s.proof], minlength=nf) == 0)).sum()))

    def through(s, LK, cal):
        """a call was seen with another function below it than the one it names: this one jumped on at its end (tail call). The blocks with these jumps ran as often"""
        G, e = s.G, s.e; T = collections.defaultdict(list)
        for i in np.flatnonzero(np.isin(G.kind, (TAIL, CTAIL)) & (cal >= 0)).tolist(): T[int(G.owner[i])].append((i, int(cal[i])))
        add = collections.defaultdict(float)
        for (c, f), z in e.links.items():
            g = int(cal[c])
            if g < 0 or g == f or G.kind[c] not in (CALL, STOP): continue
            todo = [(g, ())]; seen = {g}; way = None
            while todo and way is None:
                nxt = []
                for x, w in todo:
                    for i, y in T.get(x, ()):
                        if y == f: way = w + ((i, y),); break
                        if y not in seen and len(w) < 4: seen.add(y); nxt.append((y, w + ((i, y),)))
                    if way: break
                todo = nxt
            for i, y in way or ():
                add[i, f] += z.sum(); s.proof[i] = True
        for (i, f), x in add.items(): LK[i].append((f, x))

    def cheapest(s, cal):
        """for every function: weighted samples that its cheapest way from start to end would show per visit, together with the functions called on this way"""
        G = s.G; nf = len(G.entry); t = np.zeros(nf); out = np.isin(G.kind, (RET, CRET, TAIL, CTAIL, IJUMP))
        out[s.eu[s.cross]] = True
        return cheapest(nf, s.bo, s.bfirst, s.ek, s.efirst, s.eu, s.ev, s.cold, cal, out, s.ent, len(G.start))


@nb.njit(cache=True)
def cheapest(nf, bo, bfirst, ek, efirst, eu, ev, cold, cal, out, ent, n):
    t = np.zeros(nf); d = np.empty(n)
    for r in range(6):
        for f in range(nf):
            a, b = bfirst[f], bfirst[f + 1]
            if a == b or ent[f] < 0: continue
            for i in range(a, b): d[bo[i]] = 1e18
            c = ent[f]; d[c] = cold[c] + (t[cal[c]] if cal[c] >= 0 else 0.); go = True; k = 0
            while go and k < 200:
                go = False; k += 1
                for j in range(efirst[f], efirst[f + 1]):
                    x, y = eu[ek[j]], ev[ek[j]]
                    if d[x] < 1e17:
                        z = d[x] + cold[y] + (t[cal[y]] if cal[y] >= 0 else 0.)
                        if z < d[y] - 1e-12: d[y] = z; go = True
            m = 1e18
            for i in range(a, b):
                if out[bo[i]] and d[bo[i]] < m: m = d[bo[i]]
            if m > 1e17: m = 20.
            t[f] = min(m, 50.)
    return t


# ---- which blocks, in which order --------------------------------------------------------------------------------------------------------
# Never moved: functions that use a return address (their own or the caller's) as a value or keep other data in the link register, setjmp and longjmp. Found by following every mflr / mtlr.
EXCLUDE = {0x953304: 'setjmp', 0x953428: 'longjmp', 0x927bb4: 'keeps data in LR', 0xa1d288: 'keeps data in LR', 0xa20f50: 'keeps data in LR', 0xa21528: 'keeps data in LR', 0xa21eb8: 'keeps data in LR', 0xa23920: 'keeps data in LR',
           0x9627dc: 'passes its return address on', 0x962e44: 'passes its return address on', 0x960ee4: 'reads the return address of its caller', 0x7db638: 'reads the return address of its caller'}
ROOM = (0xd15580, 0xdc3600)                                                    # 696 KB with the jumps and pools that relayout.py adds
LEAVE = .13                                                                    # leaving the copy and coming back: two taken jumps, in units of a line from memory
sublinear = lambda v: np.where(v <= 1, v, np.sqrt(np.maximum(v, 1)))           # how often a line with v entries per picture has to be fetched
CLASS = ['the function does not run', 'hot: seen running', 'inferred: no sample, but the flow goes through it', 'warm: no sample, but fewer than %g expected per visit and picture' % 5, 'cold: no sample although more than %g expected per visit and picture' % 5,
         'cold: ends in an error call that never returns', 'never moved']
NO_FN, SEEN, INFERRED, WARM, UNSEEN, ERROR, FIXED = range(7)


class Plan:
    """C = chains (lists of blocks), sizes and heat of the chains; order() puts them in a row"""
    def __init__(s, G, e, fl):
        s.G, s.e, s.fl = G, e, fl; n = len(G.start); s.L = (G.end - G.start) // 4; own = G.owner; f = fl.f / UNIT; act = fl.active[own]; s.w0 = None
        bad = np.array([int(a) in EXCLUDE for a in G.entry]) | (G.entry >= OWN); s.ok = (G.start >= TEXT[0]) & (G.end <= TEXT[1]) & ~bad[own]
        # blocks without flow in functions that run: expected frequency after seeing no sample although one visit per picture would have given "price" samples.
        # Before: 30 % of such blocks run, with a mean of one visit per picture (exponential); STOP blocks (error, never returns) count as never
        x = 1 + fl.price; s.fh = fh = np.where(f > 0, f, np.where(act & (fl.price < 1e3), .3 / x ** 2 / (.7 + .3 / x), 0)); fh[(G.kind == STOP) & (f <= 0)] = 0; s.f = f
        ef = fl.ef / UNIT; z = (ef <= 0) & (np.minimum(fh[fl.eu], fh[fl.ev]) > 0) & ((f[fl.eu] <= 0) | (f[fl.ev] <= 0)); s.ef = np.where(z, .5 * np.minimum(fh[fl.eu], fh[fl.ev]), ef)
        s.threads(); s.thread = s.share.argmax(1); c = np.where(~act, NO_FN, np.where(fl.proof, SEEN, np.where(f > 0, INFERRED, np.where(G.kind == STOP, ERROR, np.where(fl.price < 5, WARM, UNSEEN))))); s.cls = np.where(s.ok, c, FIXED)

    def threads(s):
        """share of the threads in every function: own samples and samples below its calls; functions without samples take the shares of their callers"""
        G, e, fl = s.G, s.e, s.fl; nf = len(G.entry); own = G.owner; S = np.zeros((nf, len(THREADS))); np.add.at(S, own, e.w); np.add.at(S, own, e.wact); site = fl.site; w = fl.f[site] / UNIT
        t = S.sum(1); P = S / np.maximum(t, 1e-9)[:, None]
        for _ in range(8):
            Q = np.zeros_like(S); np.add.at(Q, fl.cal[site], P[own[site]] * w[:, None]); q = Q.sum(1); m = (t <= 0) & (q > 0); P[m] = Q[m] / q[m][:, None]
        s.share = P

    def setchains(s, C):
        fh, L = s.fh, s.L; s.C = C; s.cid = np.full(len(fh), -1, np.int64)
        for i, c in enumerate(C): s.cid[c] = i
        s.csize = np.array([int(L[c].sum()) * 4 for c in C]); s.cf = np.array([float((fh[c] * L[c]).sum() / L[c].sum()) for c in C]); s.cost_in = np.array([float((sublinear(fh[c]) * L[c]).sum()) / 32 for c in C]); s.cown = np.array([s.G.owner[c[0]] for c in C]); s.cseen = np.array([bool((s.f[c] > 0).any()) for c in C])

    def chains(s, cut=.1):
        """joins blocks to chains, most used edges first (Pettis and Hansen); cut: an edge that carries less than this share of the busier block does not join (a loop shall not lie between code that runs once)"""
        G, fl = s.G, s.fl; n = len(G.start); fh = s.fh; tl = np.flatnonzero((G.kind == TAIL) & (G.jump >= 0)); eu = np.concatenate((fl.eu, tl)); ev = np.concatenate((fl.ev, G.jump[tl])); w = np.concatenate((s.ef, fh[tl])); et = np.concatenate((fl.et, np.full(len(tl), 1)))
        m = (w > 0) & s.ok[eu] & s.ok[ev] & (et < 2) & (eu != ev); m &= w >= cut * np.maximum(fh[eu], fh[ev]) * (np.maximum(fh[eu], fh[ev]) > 1)
        I = np.flatnonzero(m); natural = (et[I] == 0) & (G.end[eu[I]] == G.start[ev[I]]); I = I[np.lexsort((G.start[eu[I]], ~natural, -np.round(w[I], 6)))]
        nx = np.full(n, -1, np.int64); pv = np.full(n, -1, np.int64); top = np.arange(n)
        def find(x):
            while top[x] != x: top[x] = top[top[x]]; x = top[x]
            return x
        for u, v in zip(eu[I].tolist(), ev[I].tolist()):
            if nx[u] >= 0 or pv[v] >= 0: continue
            a, b = find(u), find(v)
            if a != b: nx[u] = v; pv[v] = u; top[b] = a
        C = []
        for b in np.flatnonzero((pv < 0) & s.ok & (fh > 0)).tolist():
            c = [b]
            while nx[c[-1]] >= 0: c.append(int(nx[c[-1]]))
            C.append(c)
        s.setchains(C)

    def functions(s):
        """whole functions instead of chains (blocks in their old order, with everything that never runs)"""
        G = s.G; m = s.ok & (s.fl.F > 0)[G.owner]; I = np.flatnonzero(m); I = I[np.lexsort((G.start[I], G.owner[I]))]; k = np.flatnonzero(np.diff(G.owner[I])) + 1; s.setchains([x.tolist() for x in np.split(I, k)])

    def before(s):
        """line fetches per picture in the original place, shared out to the blocks"""
        G = s.G; fh = s.fh; I = np.flatnonzero((fh > 0) & s.ok); a = G.start[I] >> 7; b = (G.end[I] - 4) >> 7; k = b - a + 1; blk = np.repeat(I, k); ln = np.repeat(a, k) + (np.arange(k.sum()) - np.repeat(np.cumsum(k) - k, k))
        q = (np.minimum(G.end[blk], (ln + 1) << 7) - np.maximum(G.start[blk], ln << 7)) // 4; u, inv = np.unique(ln, return_inverse=True); V = np.zeros(len(u)); np.maximum.at(V, inv, fh[blk]); wt = q * sublinear(fh[blk]); W = np.bincount(inv, weights=wt)
        return np.bincount(blk, weights=sublinear(V)[inv] * wt / np.maximum(W[inv], 1e-12), minlength=len(G.start))

    def select(s, budget):
        """chains worth their room: saved line fetches against bytes; the price of a byte (lam) is chosen so that the room is filled"""
        G = s.G; bef = s.before(); bc = np.array([bef[c].sum() for c in s.C]); lines = np.array([len({l for b in c for l in range(int(G.start[b]) >> 7, (int(G.end[b]) - 4 >> 7) + 1)}) for c in s.C])
        cmean = sublinear(s.cf); out = np.minimum(cmean * lines, np.maximum(bc, cmean)) + LEAVE * s.cf; nf = len(G.entry); lo, hi = 0., .2; best = None
        for _ in range(40):
            lam = (lo + hi) / 2; inc = out - s.cost_in > lam * s.csize; gain = np.bincount(s.cown, weights=np.where(inc, bc - s.cost_in - lam * s.csize, bc - out), minlength=nf); sel = inc & (gain > 0)[s.cown]
            if s.csize[sel].sum() + 4 * sel.sum() > budget: lo = lam
            else: hi = lam; best = sel
        s.lam = hi; return best

    def hottest(s, budget):
        """chains with the most line fetches per byte (used for whole functions, where nothing gets denser)"""
        o = np.argsort(-s.cost_in / s.csize, kind='stable'); sel = np.zeros(len(o), bool); sel[o[np.cumsum(s.csize[o]) <= budget]] = True; s.lam = .0088; return sel

    def warm(s, sel, budget):
        """chains without any sample in functions of the selected ones, most likely ones first"""
        fn = np.zeros(len(s.G.entry), bool); fn[s.cown[sel]] = True; m = np.flatnonzero(~sel & ~s.cseen & fn[s.cown] & np.array([all(s.cls[b] == WARM for b in c) for c in s.C])); m = m[np.argsort(-s.cf[m], kind='stable')]; r = np.zeros(len(sel), bool); r[m[np.cumsum(s.csize[m] + 4) <= budget]] = True; return r

    def links(s, sel):
        """flow between the chains (jumps, falling through, calls): {chain: {other chain: per picture}}"""
        G, fl, fh = s.G, s.fl, s.fh; cid = np.where((s.cid >= 0) & sel[s.cid], s.cid, -1); E = collections.defaultdict(lambda: collections.defaultdict(float))
        def add(a, b, w): E[a][b] += w; E[b][a] += w
        a, b = cid[fl.eu], cid[fl.ev]
        for k in np.flatnonzero((a >= 0) & (b >= 0) & (a != b) & (s.ef > 0)).tolist(): add(int(a[k]), int(b[k]), float(s.ef[k]))
        for c in np.flatnonzero((fl.cal >= 0) & (cid >= 0)).tolist():
            t = fl.ent[fl.cal[c]]
            if t >= 0 and cid[t] >= 0 and cid[t] != cid[c]: add(int(cid[c]), int(cid[t]), 2 * float(fh[c]))
        for c, z in fl.LK.items():
            if G.kind[c] == ICALL and cid[c] >= 0:
                v = [x / fl.T[f] for f, x in z]
                for (f, x), y in zip(z, v):
                    t = fl.ent[f]
                    if t >= 0 and cid[t] >= 0 and cid[t] != cid[c]: add(int(cid[c]), int(cid[t]), 2 * float(fh[c]) * y / sum(v))
        return E

    def cluster(s, sel, limit=16384, ratio=8.0):
        """clusters along the calls and jumps, busiest connection first, up to limit bytes, never of very different heat; per thread the hottest cluster first. For chains it brings nothing over sorting by heat
        (model: 6.37 against 6.32 ms, the 4 KB page of a function does not matter in the recordings either), so only whole functions use it"""
        th = s.thread[s.cown]; K = np.flatnonzero(sel).tolist(); up = {k: k for k in K}; mem = {k: [k] for k in K}; size = {k: int(s.csize[k]) for k in K}; heat = {k: float(s.cost_in[k]) for k in K}; E = s.links(sel)
        def find(x):
            while up[x] != x: up[x] = up[up[x]]; x = up[x]
            return x
        for w, a, b in sorted(((w, a, b) for a, z in E.items() for b, w in z.items() if a < b), key=lambda q: (-q[0], q[1], q[2])):
            x, y = find(a), find(b)
            if x == y or th[a] != th[b] or size[x] + size[y] > limit: continue
            dx, dy = heat[x] / size[x], heat[y] / size[y]
            if max(dx, dy) > ratio * min(dx, dy): continue
            mem[x] += mem.pop(y); up[y] = x; size[x] += size[y]; heat[x] += heat[y]
        return [c for k in sorted(mem, key=lambda k: (th[k], -heat[k] / size[k])) for c in mem[k]]

    def order(s, sel, row=None, last=None, window=64, alpha=4., beta=1., fill=.3):
        """puts the chains in a row: per thread by heat (or in the order of row), but out of the next "window" chains the one that fits best into the rest of the line of 128 bytes is taken, so that small chains do not lie
        across a line border (28 % of them did without this). If none fits, a block that never ran fills the line up. alpha = how much the place in the row counts, beta = the same for connections to chains in the
        same line; last = chains that lie behind those of their thread.  Returns a list of chains; -1 - b stands for a filling block b"""
        G = s.G; w = Writer(G, s.w0); s.w0 = w; th = s.thread[s.cown]; d = s.cost_in / s.csize; K = np.flatnonzero(sel); size = {}; last = last if last is not None else np.zeros(len(sel), bool)
        for c in K.tolist() + np.flatnonzero(last).tolist(): z = Writer(G, w); z.add(s.C[c]); size[c] = z.pos - ROOM[0] + z.e - z.a
        rows = [[c for c in row if th[c] == t] if row is not None else K[th[K] == t][np.argsort(-d[K[th[K] == t]], kind='stable')].tolist() for t in range(len(THREADS))]; q = [np.flatnonzero(last & (th == t)) for t in range(len(THREADS))]
        F = s.fillers(sel | last, w) if fill else {}; E = s.links(sel); out = []; first = {c: int(G.start[s.C[c][0]]) for c in size}; inl = []; ln = -1; s.filled = 0
        for t in range(len(THREADS)):
            Q = list(rows[t])
            while Q:
                best = 0; bs = -1e9; p0 = w.where(-5); near = (w.e, w.jt[w.b], w.ct[w.b]) if w.a is not None else ()
                for j, c in enumerate(Q[:window]):
                    a = first[c]; o = (w.where(a) if a in near else p0) & 127; r = 128 - o; m = (size[c] - 1) % 128 + 1; x = (1000 + m / r * 100 if m <= r else -m) - j * alpha * 100 / window
                    if o and inl and beta and c in E: x += beta * 100 * min(1., sum(E[c].get(y, 0.) for y in inl) / max(s.cf[c], 1e-6))
                    if x > bs: bs = x; best = j
                c = Q[best]; r = 128 - (w.where(first[c]) & 127); m = (size[c] - 1) % 128 + 1
                if m > r and float(sublinear(s.cf[c])) * fill > r * s.lam and F.get(r):
                    b = F[r].pop()
                    if w.where(w.st[b]) == p0 and w.en[b] != first[Q[0]]: w.add([b]); out.append(-1 - b); s.filled += r; continue
                a = w.where(first[c]); w.add(s.C[c]); out.append(Q.pop(best)); z = (a + size[c] - 1) >> 7; inl = inl + [c] if z == ln else [c]; ln = z
            for c in q[t].tolist(): w.add(s.C[c]); out.append(c)
        return out

    def fillers(s, sel, w):
        """blocks that were never seen, in functions of the selected chains, by the bytes they take (with the jump behind them); no conditional branch at the end, because its far jump would take room too"""
        G = s.G; hot = np.zeros(len(G.start), bool)
        for c in np.flatnonzero(sel).tolist(): hot[s.C[c]] = True
        fn = np.bincount(G.owner[hot], minlength=len(G.entry)) > 0; I = np.flatnonzero(s.ok & ~hot & fn[G.owner] & (s.f <= 0) & np.isin(G.kind, (FALL, CALL, RET, JUMP))); I = I[np.argsort(-s.fl.price[I], kind='stable')]; F = collections.defaultdict(list)
        for b in I.tolist(): F[w.en[b] - w.st[b] + (4 if w.fall[b] else 0)].append(b)                      # the last one is the one that runs most likely
        return F

    def ranges(s, order):
        G = s.G; R = []
        for c in order:
            for b in (s.C[c] if c >= 0 else [-1 - c]):
                a, e = int(G.start[b]), int(G.end[b])
                if R and R[-1][1] == a: R[-1][1] = e
                else: R.append([a, e])
        return R


class Writer:
    """says at which address relayout.py will put the next range: the same rules for dropped jumps, turned branches, jumps behind a range and pools of far jumps (checked: every address equal)"""
    def __init__(s, G, like=None):
        s.pos = ROOM[0]; s.k = 0; s.starts = set(); s.need = set(); s.a = None
        if like: s.ct, s.jt, s.fall, s.inv, s.st, s.en, s.chunk = like.ct, like.jt, like.fall, like.inv, like.st, like.en, like.chunk; return                   # the tables once only
        from relayout import falls, invert, CHUNK
        w = G.W[(G.end - 4 - B) >> 2]; op = w >> 26; x = w.astype(np.int64); s.chunk = CHUNK; s.st = G.start.tolist(); s.en = G.end.tolist(); s.fall = [falls(int(v)) for v in x]; s.ct = np.where(op == 16, G.end - 4 + ((x & 0xfffc) ^ 0x8000) - 0x8000, -1).tolist()
        s.jt = np.where((op == 18) & (x & 1 == 0), G.end - 4 + ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000, -1).tolist(); s.inv = [bool(o == 16 and not v & 1 and invert(int(v)) is not None) for v, o in zip(x.tolist(), op.tolist())]

    def end(s, nx):
        """(words more or less behind the open range if a block at nx follows, does nothing run on from here into the next range)"""
        b = s.b
        if s.jt[b] == nx: return -1, False
        if not s.fall[b]: return 0, True
        return (0, False) if s.ct[b] == nx and s.inv[b] else (1, True)

    def where(s, nx):
        """address of a block at nx if it came next (-5: any other block)"""
        if s.a is None: return s.pos
        if s.e == nx: return s.pos + s.e - s.a
        d, stop = s.end(nx); n = (s.e - s.a >> 2) + d; p = s.pos + 4 * n
        if stop and 4 * (s.k + n) >= s.chunk: p += 4 * len({t for t in s.need | ({s.ct[s.b]} if s.ct[s.b] >= 0 else set()) if t not in s.starts})
        return p

    def add(s, blocks):
        for b in blocks:
            a = s.st[b]
            if s.a is not None:
                q = s.ct[s.b]
                if s.e == a:                                                   # the range goes on
                    if q >= 0: s.need.add(q)
                    s.e = s.en[b]; s.b = b; s.starts.add(a); continue
                d, stop = s.end(a); n = (s.e - s.a >> 2) + d; s.pos += 4 * n; s.k += n
                if q >= 0: s.need.add(s.e if q == a and s.inv[s.b] else q)
                if stop and 4 * s.k >= s.chunk: s.pos += 4 * len([t for t in s.need if t not in s.starts]); s.k = 0; s.starts = set(); s.need = set()
            s.a = a; s.e = s.en[b]; s.b = b; s.starts.add(a)


# ---- what a finished layout is worth --------------------------------------------------------------------------------------------------------
# Waiting for a line of code, measured as time of the first instructions of a block minus simple instructions beside them (all recordings; build/wf1/heat/waits.py, entries.py, pagecost.py):
#   straight on into the next line: main 103 ns per visit at 0.3-1 visits per picture, 60 at 1-3, 37 at 3-10, 13 at 10-30, 20 at 30-100, 5 at 100-300; server 102, 62, 23, 25, 17, 9: about 110 ns / sqrt(visits)
#   jump into another line of the function: main 113, 35, 42, 1; server 23, 66, 31, 12, 7, 6 (few places)      jump inside the line: 0 to 5, also at 1 visit per picture
#   start of a function: main 188 ns / sqrt(visits), server 247 ns / sqrt(visits)       return behind a call: 3 to 8 at every frequency
# The 4 KB page of a function start does not matter (fit over 2,400 functions: line 188 / 247 ns, page 8 / 6 ns), so there is no term for pages.
KIND_NS = np.array([110., 90., 215., 5.])                                      # straight, jump, function start, return point
# Check against the console: layout B of the leading session (plan1) is worth nothing here and nothing there (+0.04 +- 0.24 ms).


@nb.njit(cache=True)
def _enter(Q, addr, base, x, t, share, kind):
    l = (addr >> 7) - base
    for k in range(6): Q[l, k, kind] += x * share[t, k]


@nb.njit(cache=True)
def _count(A, E, O, cop, direct, tgt1, via, tgt2, glue_at, f, ef, eu, ev, iscall, cal, ent, lc, lf, lx, share, base, nl):
    """entries into every line by thread and kind (0 straight on, 1 jump, 2 function start, 3 return point); tgt1 = target of the last instruction of a copied block, via = 1 if this target is a pool jump
    (its target: tgt2), glue_at = 1 if a glue jump stands behind the block"""
    Q = np.zeros((nl, 6, 4)); jumps = 0.; extra = 0.
    for k in range(len(eu)):
        x = ef[k]
        if x <= 0: continue
        u, v = eu[k], ev[k]; a = A[v]; z = E[u]; at = z - 4                    # at = where the thread is now
        if cop[u] and z == A[u]: continue                                      # nothing is left of this block (a jump to what follows now): the thread is there already
        if iscall[u]:                                                          # comes back from a call to z
            at = z; _enter(Q, z if cop[u] else O[v], base, x, u, share, 3)
            if not cop[u]: at = O[v]
            if at != a:                                                        # there stands a jump to the place where it goes on
                extra += x; jumps += x
                if a >> 7 != at >> 7: _enter(Q, a, base, x, u, share, 1)
            continue
        if z == a and cop[u] == cop[v]:
            if a >> 7 != at >> 7: _enter(Q, a, base, x, u, share, 0)
            continue
        jumps += x
        if not cop[u]:
            if cop[v] and not direct[u]:                                                         # over the jump at the old place
                o = O[v]; extra += x
                if o >> 7 != at >> 7: _enter(Q, o, base, x, u, share, 0 if o == z else 1)
                if o != z: jumps += x
                at = o
        elif tgt1[u] == a: pass
        elif via[u] and tgt2[u] == a:
            jumps += x; extra += x; q = tgt1[u]
            if q >> 7 != at >> 7: _enter(Q, q, base, x, u, share, 1)
            at = q
        elif glue_at[u]:
            extra += x
            if z >> 7 != at >> 7: _enter(Q, z, base, x, u, share, 0)
            at = z
        if a >> 7 != at >> 7: _enter(Q, a, base, x, u, share, 1)
    for b in range(len(A)):
        x = f[b]
        if x <= 0: continue
        for l in range((A[b] >> 7) + 1, ((E[b] - 4) >> 7) + 1): _enter(Q, l << 7, base, x, b, share, 0)
        c = cal[b]
        if c >= 0 and ent[c] >= 0:
            v = ent[c]; jumps += x
            if cop[v] and not cop[b] and not direct[b]: _enter(Q, O[v], base, x, b, share, 2); jumps += x; extra += x
            _enter(Q, A[v], base, x, b, share, 2)
    for k in range(len(lc)):
        if ent[lf[k]] >= 0: _enter(Q, A[ent[lf[k]]], base, lx[k], lc[k], share, 2); jumps += lx[k]
    return Q, jumps, extra


def evaluate(P, J=None, elf=None):
    """waiting for code (ms per picture and thread), lines and pages per picture and jumps of a layout: J = map of relayout.py, elf = the program it wrote (bytes); None = the program as it is"""
    from seg import off
    G, fl = P.G, P.fl; n = len(G.start); A = G.start.copy(); E = G.end.copy(); cop = np.zeros(n, bool); t1 = np.zeros(n, np.int64); t2 = np.zeros(n, np.int64); via = np.zeros(n, bool); ga = np.zeros(n, bool); direct = np.zeros(n, bool)
    if J:
        M = np.array(sorted([int(q[2], 16), int(q[2], 16) + int(q[1], 16) - int(q[0], 16), int(q[0], 16)] for q in J['map'])); i = np.searchsorted(M[:, 0], G.start, 'right') - 1; k = np.maximum(i, 0); cop = (i >= 0) & (G.start < M[k, 1]); A = np.where(cop, G.start - M[k, 0] + M[k, 2], A)
        last = G.end - 4; i = np.searchsorted(M[:, 0], last, 'right') - 1; k = np.maximum(i, 0); ok = (i >= 0) & (last < M[k, 1]); E = np.where(cop & ok, last - M[k, 0] + M[k, 2] + 4, np.where(cop, A + (G.end - G.start) - 4, E))       # a dropped jump: one instruction less
        lo = int(J['room'][0], 16); hi = int(J['room'][1], 16); W = np.frombuffer(elf[off(elf, lo):off(elf, lo) + hi - lo], '>u4').astype(np.int64); g = np.zeros((hi - lo) // 4, bool); g[[(int(a, 16) - lo) >> 2 for a, _ in J['glue']]] = True
        c = np.flatnonzero(cop & (E > A)); x = W[(E[c] - 4 - lo) >> 2]; o = x >> 26; t = np.where(o == 18, E[c] - 4 + ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000, np.where(o == 16, E[c] - 4 + ((x & 0xfffc) ^ 0x8000) - 0x8000, 0)); t1[c] = t
        m = (t >= lo) & (t < hi) & (o == 16); q = c[m]; w = (t[m] - lo) >> 2; p = g[w]; q, w = q[p], w[p]; via[q] = True; y = W[w]; t2[q] = lo + 4 * w + ((y & 0x3fffffc) ^ 0x2000000) - 0x2000000; m = E[c] < hi; ga[c[m]] = g[(E[c[m]] - lo) >> 2]
        # a block that was nothing but a dropped jump is missing in the map: its old place leads to where it would stand, or its target stands right behind the instruction in front of it
        to = {int(q[2], 16): int(q[0], 16) for q in J['map']}; I = np.flatnonzero(~cop & (G.kind == JUMP) & (G.end - G.start == 4)); q = G.start[I] - 4; i = np.maximum(np.searchsorted(M[:, 0], q, 'right') - 1, 0); behind = np.where((M[i, 0] <= q) & (q < M[i, 1]), q - M[i, 0] + M[i, 2] + 4, -1)
        for b, x in zip(I.tolist(), behind.tolist()):
            q = J['old_changed'].get('%x' % G.start[b])
            if q: v = int(q[1], 16); x = int(G.start[b]) + ((v & 0x3fffffc) ^ 0x2000000) - 0x2000000
            elif x < 0 or G.jump[b] < 0 or to.get(int(G.start[G.jump[b]])) != x: continue
            A[b] = E[b] = x; cop[b] = True
        # calls and jumps outside the copy that lead straight into it (see straight())
        c = np.flatnonzero(~cop & np.isin(G.kind, (CALL, JUMP, TAIL))); x = np.frombuffer(elf[:G.lim - B], '>u4')[(G.end[c] - 4 - B) >> 2].astype(np.int64); t = G.end[c] - 4 + ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000; direct[c] = (x >> 26 == 18) & (t >= lo) & (t < hi)
    S = P.share[G.owner]; lc, lf, lx = [], [], []
    for c, z in fl.LK.items():
        if G.kind[c] == ICALL and fl.f[c] > 0:
            v = [y / fl.T[a] for a, y in z]
            for (a, y), q in zip(z, v): lc.append(c); lf.append(a); lx.append(fl.f[c] / UNIT * q / sum(v))
    base = B >> 7; nl = (0xdd0000 >> 7) - base; Q, jumps, extra = _count(A, E, G.start, cop, direct, t1, via, t2, ga, fl.f / UNIT, fl.ef / UNIT, fl.eu, fl.ev, np.isin(G.kind, (CALL, ICALL)), fl.cal, fl.ent, np.array(lc, np.int64), np.array(lf, np.int64), np.array(lx, float), S, base, nl)
    V = Q.sum(2); tot = V.sum(1); miss = sublinear(tot) / np.maximum(tot, 1e-12); kinds = (Q * miss[:, None, None]).sum(0) * KIND_NS * 1e-6; w = (Q @ KIND_NS) * miss[:, None] * 1e-6; pg = V.reshape(-1, 32, 6).max(1); big = V[:nl // 512 * 512].reshape(-1, 512, 6).max(1)
    return dict(wait=w.sum(0), kinds=kinds, w=w, lines=np.minimum(V, 1).sum(0), all=np.minimum(tot, 1).sum(), pages=np.minimum(pg, 1).sum(0), big=np.minimum(big, 1).sum(0), jumps=jumps, extra=extra, V=V, Q=Q, base=base, A=A, E=E, cop=cop, t1=t1, via=via, ga=ga)


def straight(G, f, J, only=None):
    """Second step after relayout.py: a call or jump (bl, b) outside the copy that leads to a copied place finds a jump there. It costs a line of its own, and this line is cold now, because everything around it moved
    away: in the model half of the gain is lost there. So these words get the address of the copy. Changes nothing but the way: "b x" with x: "b y" becomes "b y". Only words that the control flow graph knows as code;
    only = blocks (True / False) whose words may be changed, for example fl.f > 0.
    f = program out of relayout.py, J = its map; returns the program and {address: [word before, word now]}"""
    f = bytearray(f); W = np.frombuffer(bytes(f[:G.lim - B]), '>u4').astype(np.int64); lo, hi = [int(x, 16) for x in J['room']]; sx = lambda x: ((x & 0x3fffffc) ^ 0x2000000) - 0x2000000; go = {}
    for a, (_, w) in J['old_changed'].items(): a = int(a, 16); w = int(w, 16); assert w >> 26 == 18 and not w & 3; go[a] = a + sx(w)
    i = np.flatnonzero((W >> 26 == 18) & (W & 2 == 0) & (G.cls[:len(W)] == 1)); a = i * 4 + B; keep = ~((a >= lo) & (a < hi)); a, i = a[keep], i[keep]; t = a + sx(W[i]); ch = {}
    if only is not None: k = G.blocks(a); a, t, i = [x[(k >= 0) & only[np.maximum(k, 0)]] for x in (a, t, i)]
    for a, t, w in zip(a.tolist(), t.tolist(), W[i].tolist()):
        if t in go and a not in go: n = w & 0xfc000003 | (go[t] - a) & 0x3fffffc; assert a + sx(n) == go[t]; struct.pack_into('>I', f, a - B, n); ch['%x' % a] = ['%08x' % w, '%08x' % n]
    return bytes(f), ch


def density(P, r):
    """share of a line that is used per thread: instructions of the blocks that run in a picture against the lines entered"""
    f = np.minimum(1, (P.fl.f / UNIT)[:, None] * P.share[P.G.owner]); n = (np.maximum(r['E'] - r['A'], 0) // 4)[:, None] * f; return n.sum(0) / (32 * np.maximum(r['lines'], 1e-9))


def line(r, name=''):
    return '%-30s waits main %.2f server %.2f helper %.2f draw %.2f sum %.2f ms | lines main %5.0f server %5.0f helper %4.0f | 4 KB main %4.0f server %4.0f helper %4.0f | 64 KB %3.0f %3.0f %3.0f | jumps %4.0fk extra %5.1fk' % (name, *r['wait'][:4], r['wait'].sum(), *r['lines'][:3], *r['pages'][:3], *r['big'][:3], r['jumps'] / 1e3, r['extra'] / 1e3)


def plans(P, folder=CACHE, write=True):
    """makes the three plans, lays each of them out once with relayout.py (in memory) and compares the numbers"""
    from relayout import relayout
    from quick import quick
    g = open(BASE, 'rb').read(); r0 = evaluate(P); print(line(r0, 'as it is')); print('%30s used part of a line: ' % '' + ' '.join('%s %.0f %%' % (t, 100 * x) for t, x in zip(THREADS, density(P, r0)[:4]))); out = {}
    def make(name, about, build):
        for kb in range(690, 500, -5):                                         # as much as fits
            order = build(kb << 10); R = P.ranges(order); pl = dict(about=about, base=os.path.basename(BASE), ranges=[['%x' % a, '%x' % b] for a, b in R])
            try: f, J, info = relayout(g, pl)
            except AssertionError as x:
                if 'room too small' in str(x): continue
                raise
            if info['kb'] <= 694 and info['instr'] <= 690 * 256: break
        f2, ch = straight(P.G, f, J); r = evaluate(P, J, f); r2 = evaluate(P, J, f2); n, bad = quick(g, f, J); print(line(r, name)); print(line(r2, '  + straight() %d words' % len(ch))); few, ch2 = straight(P.G, f, J, P.fl.f > 0); rf = evaluate(P, J, few); print('%30s only the %d words that run: sum %.2f ms' % ('', len(ch2), rf['wait'].sum())); k = collections.Counter()
        for c in order:
            for b in (P.C[c] if c >= 0 else [-1 - c]): k[int(P.cls[b])] += int(P.L[b])
        print('%30s used part of a line: ' % '' + ' '.join('%s %.0f %%' % (t, 100 * x) for t, x in zip(THREADS, density(P, r2)[:4]))); print('%30s %d ranges, %.0f KB of instructions (%s), room %.0f of %.0f KB, %d places checked, %d wrong %s' % ('', len(R), info['instr'] / 256, ', '.join('%s %.0f' % (CLASS[c].split(':')[0] + (' error' if c == ERROR else ''), x / 256) for c, x in sorted(k.items())), info['kb'], (ROOM[1] - ROOM[0]) / 1024, n, len(bad), bad[:3]), flush=True)
        if write:
            with open(folder + name + '.json', 'w', newline='\n') as h: json.dump(pl, h)
        out[name] = dict(plan=pl, map=J, elf=f, r=r, r2=r2, info=info, wrong=len(bad)); return out[name]
    P.chains(); make('plan_tight', 'blocks that run (seen or inferred), chosen by the line fetches they save, packed into lines', lambda q: P.order(P.select(q)))
    def full(q): a = P.select(int(q * .86)); b = P.warm(a, int(q * .14)); return P.order(a, last=b)
    make('plan_full', 'as plan_tight, but the least useful part of it gave way to blocks that may run (no sample, few expected); they lie behind the code of their thread', full)
    P.functions(); make('plan_func', 'whole functions, hottest per byte, along the calls; for comparison only', lambda q: (lambda a: P.order(a, row=P.cluster(a), fill=0))(P.hottest(q))); P.chains(); return out


def show(P, a):
    """the blocks of the function at a: class, visits per picture, samples, price"""
    G = P.G; k = int(np.searchsorted(G.entry, G.func(a))); print('%x: %.2f visits per picture, threads %s' % (G.entry[k], P.fl.F[k], ' '.join('%s %.0f %%' % (t, 100 * x) for t, x in zip(THREADS, P.share[k]) if x > .005)))
    for b in np.flatnonzero(G.owner == k).tolist(): print('  %x-%x %-26s %8.2f per picture, %4d samples, %6d while its call ran, price %6.1f  %s' % (G.start[b], G.end[b], KIND[G.kind[b]], P.f[b], P.e.n[b].sum(), P.e.act[b].sum(), P.fl.price[b], CLASS[P.cls[b]]))


def names_clean():
    """the constants of cfg.py (block kinds and so on) must not be hidden by a name of this file"""
    import cfg; bad = [k for k, v in vars(cfg).items() if not k.startswith('_') and isinstance(v, (int, float, tuple, str)) and k in globals() and globals()[k] is not v and globals()[k] != v]; assert not bad, bad


def load(verbose=False):
    """graph, evidence and flow; the result is kept in build/wf1/heat (key: this file, the graph and the list of recordings)"""
    names_clean(); G = CFG(); src = open(os.path.abspath(__file__), 'rb').read(); part = src[:src.index(b'# ---- which blocks, in which order')]
    key = hashlib.sha1(part + repr([(k, os.path.getsize(LOGS + k + '.prf')) for k in PROFILES]).encode() + hashlib.sha1(G.f[:G.lim - B]).digest() + hashlib.sha1(open(os.path.dirname(os.path.abspath(__file__)) + '/cfg.py', 'rb').read()).digest()).hexdigest()[:12]; name = CACHE + 'flow_%s.pkl' % key
    if os.path.exists(name):
        e, fl = Evidence.__new__(Evidence), Flow.__new__(Flow); e.__dict__, fl.__dict__ = pickle.load(open(name, 'rb')); fl.G = G; fl.e = e; return G, e, fl
    e = Evidence(G, verbose=verbose); fl = Flow(G, e, verbose=verbose)
    for x in os.listdir(CACHE):
        if x.startswith('flow_'): os.remove(CACHE + x)
    fl.G = fl.e = None; pickle.dump((e.__dict__, fl.__dict__), open(name, 'wb'), 4); fl.G = G; fl.e = e; return G, e, fl


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]; G, e, fl = load(True); P = Plan(G, e, fl)
    if A[:1] == ['at']: [show(P, int(x, 16)) for x in A[1:]]
    elif A[:1] == ['map']: print(line(evaluate(P), 'as it is')); print(line(evaluate(P, json.load(open(A[1])), open(A[2], 'rb').read()), os.path.basename(A[1])))
    elif A[:1] == ['straight'] and len(A) > 3:
        run = 'running' in A; A = [x for x in A if x != 'running']; J = json.load(open(A[2])); f, ch = straight(G, open(A[1], 'rb').read(), J, fl.f > 0 if run else None); open(A[3], 'wb').write(f); print(len(ch), 'words changed')
        if len(A) > 4: json.dump(ch, open(A[4], 'w', newline='\n'))
    elif A: print(__doc__)
    else:
        c = np.bincount(P.cls, weights=P.L, minlength=7) / 256; print('\n'.join('%8.0f KB  %s' % (x, y) for x, y in zip(c, CLASS))); plans(P)
