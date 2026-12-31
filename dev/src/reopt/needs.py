"""needs.py: which registers are needed where, for the whole program, through all calls.

A function reads some registers at its entry (its arguments, and what it only passes on to functions it calls) and its callers read some registers after it has returned (its results).
Both are found here for every function by following the needs backwards through the whole program. A register that is not in a set is written before it is read on every way.

    L = Live(G)              G = src/layout/cfg.py CFG of the program
    L.args(addr)             registers that the function at addr reads at its entry (ARGS when it is not known: imported functions, calls through pointers)
    L.ret(i)                 volatile registers that somebody reads after a call of function number i (index into G.entry)
    L.livein(b), L.liveout(b)   needs at the begin and at the end of block b
Sets are integers, bit = number of the register as in dec.py.

Two passes, because "reads" has two meanings after a call:
  1. plain: only instructions read, calls read nothing, a return reads what the callers read plainly. Result: which volatile registers carry a result out of a function. In the game these are r3, f1, v2,
     r4 (two words in r3 and r4: 5dc200, 6dd18, 45a138, 62c1e4 ..), r5 (62173c), f2 (sine and cosine 9073e4 ..). There is no sign of a register that the compiler believes to be left alone by a certain function
     (the only candidate, f7 behind 973274, is a variable without a value in the first round of a loop).
  2. calls read what the called function needs (through a pointer: all argument registers). A volatile register keeps its value over a call only if pass 1 has shown it for this function or if it is r3, f1 or v2.
     Whatever else a called function leaves behind in r4..r10, f2..f13, v3..v13 is chance; functions with a variable number of arguments store such leftovers, nobody uses them."""
import os, sys, time
import numpy as np, numba as nb
sys.path[:0] = [p for p in ('@BO3@/src/layout', os.path.dirname(os.path.abspath(__file__))) if p not in sys.path]
import cfg
from cfg import FALL, COND, JUMP, TAIL, CALL, ICALL, RET, CRET, SWITCH, IJUMP, STOP, CTAIL, B
from dec import dec
M64 = (1 << 64) - 1
bits = lambda *r: sum(1 << x for x in r)
ARGS = bits(*range(3, 11), *range(33, 46), *range(66, 78), 1, 2, 13)                            # what a call may read by the rules of the PowerPC 64 ABI
VOL = bits(0, *range(3, 13), *range(32, 46), *range(64, 84), 96, 97, 101, 102, 103, 104, 105)   # what a called function may change
FLAGS = bits(96, 97, 101, 102, 103, 104, 105); LRB = 1 << 106; RETREG = bits(3, 33, 66)
OWNCODE = 0xa39a58                                                                          # behind .fini there are only import stubs, data and our own code
NONV = bits(1, 2, 13, *range(14, 32), *range(46, 64), *range(84, 96), 98, 99, 100)              # what it has to leave alone


def pair(m): return np.array([m & M64, m >> 64], np.uint64)


@nb.njit(cache=True)
def genkill(s, e, IX, md, mu, gen, kill):
    for b in range(len(s)):
        for h in range(2):
            g = np.uint64(0); k = np.uint64(0)
            for i in range(s[b], e[b]):
                x = IX[i]; g |= mu[x, h] & ~k; k |= md[x, h]
            gen[b, h] = g; kill[b, h] = k


@nb.njit(cache=True)
def solve(kind, nx, jb, cb, own, isopd, swi, swp, gen, kill, li, lo, R, Rind, plain, ARG, VO, NV, LRb, ALW, ALWind):
    """goes over all blocks from the last to the first until nothing changes"""
    n = len(kind); rounds = 0
    while True:
        ch = False; rounds += 1
        for b in range(n - 1, -1, -1):
            k = kind[b]; f = own[b]
            for h in range(2):
                x = np.uint64(0)
                if nx[b] >= 0: x |= li[nx[b], h]
                if k == 1 or k == 2:                                              # COND, JUMP
                    if jb[b] >= 0: x |= li[jb[b], h]
                elif k == 8:                                                      # SWITCH
                    for q in range(swi[b], swi[b + 1]): x |= li[swp[q], h]
                elif k == 6 or k == 7: x |= NV[h] | R[f, h]                       # RET, CRET
                elif k == 9:                                                      # jump through a pointer: call and return in one
                    x |= NV[h] | ARG[h] | LRb[h]; y = Rind[h] | R[f, h]
                    if y != Rind[h]: Rind[h] = y; ch = True
                elif k == 3 or k == 11:                                           # jump to another function
                    x |= NV[h] | LRb[h]
                    if jb[b] >= 0:
                        if not plain: x |= li[jb[b], h]
                        g = own[jb[b]]; y = R[g, h] | R[f, h]
                        if y != R[g, h]: R[g, h] = y; ch = True
                    else: x |= ARG[h]
                if k == 4 or k == 5 or k == 10:                                   # CALL, ICALL, STOP
                    v = x & VO[h]; x &= ~(VO[h] | LRb[h])
                    if cb[b] >= 0:
                        g = own[cb[b]]; y = R[g, h] | v & ALW[g, h]
                        if not plain: x |= li[cb[b], h] & ~LRb[h]
                        if y != R[g, h]: R[g, h] = y; ch = True
                    else:
                        x |= ARG[h]
                        if k == 5:
                            y = Rind[h] | v & ALWind[h]
                            if y != Rind[h]: Rind[h] = y; ch = True
                if x != lo[b, h]: lo[b, h] = x
                y = gen[b, h] | x & ~kill[b, h]
                if y != li[b, h]: li[b, h] = y; ch = True
        for f in range(len(R)):
            if isopd[f]:
                for h in range(2):
                    y = R[f, h] | Rind[h]
                    if y != R[f, h]: R[f, h] = y; ch = True
        if not ch: return rounds


class Live:
    def __init__(s, G, masks=None):
        """masks: another decoder, function (words, array for written, array for read), for the comparison"""
        s.G = G; n = len(G.start); m = len(G.entry); W = G.W; code = G.cls == 1; U, inv = np.unique(W[code], return_inverse=True); md = np.zeros((len(U), 2), np.uint64); mu = np.zeros((len(U), 2), np.uint64)
        if masks is None:
            for i, w in enumerate(U.tolist()):
                q = dec(w); d, u = q.dm, q.um
                if q.k in ('bl', 'bctrl'): d &= ~LRB                                # the call itself is handled in solve
                md[i] = d & M64, d >> 64; mu[i] = u & M64, u >> 64
        else: masks(U, md, mu)
        IX = np.zeros(len(W), np.int32); IX[code] = inv; z = lambda *q: np.zeros(q, np.uint64); fr, to = (G.start - B) >> 2, (G.end - B) >> 2; muc = mu.copy(); muc[U == 0x44000002] = 0
        s.blk = {int(a): i for i, a in enumerate(G.start)}; cb = np.array([s.blk.get(c, -1) if c > 1 else -1 for c in G.call.tolist()], np.int64)
        swi = np.zeros(n + 1, np.int64); swp = []
        for b in range(n):
            if G.kind[b] == SWITCH: swp += G.succ(b)
            swi[b + 1] = len(swp)
        own = G.owner.astype(np.int64).copy()                                       # every function start owns its first block, also when a block belongs to several functions
        for i, e in enumerate(G.entry.tolist()):
            if e in s.blk: own[s.blk[e]] = i
        opd = np.frombuffer(G.f, '>u4', cfg.OPDSIZE // 4, cfg.OPD - G.seg[1][3] + G.seg[1][2]).reshape(-1, 2)[:, 0]; isopd = np.isin(G.entry, opd); s.own = own
        X = (G.kind.astype(np.int64), G.next.astype(np.int64), G.jump.astype(np.int64), cb, own, isopd, swi, np.array(swp + [0], np.int64)); Y = (pair(VOL), pair(NONV), pair(LRB)); al = np.tile(pair(VOL & ~FLAGS & ~1), (m, 1))
        gen = z(n, 2); kill = z(n, 2); genkill(fr, to, IX, md, muc, gen, kill); s.R1 = z(m, 2); s.Rind1 = z(2); s.rounds = solve(*X, gen, kill, z(n, 2), z(n, 2), s.R1, s.Rind1, True, pair(0), *Y, al, al[0])
        genkill(fr, to, IX, md, mu, gen, kill); s.li = z(n, 2); s.lo = z(n, 2); s.R = s.R1.copy(); s.Rind = s.Rind1.copy(); s.rounds += solve(*X, gen, kill, s.li, s.lo, s.R, s.Rind, False, pair(ARGS), *Y, s.R1 | pair(RETREG), s.Rind1 | pair(RETREG))

    def _m(s, a, i): return int(a[i, 0]) | int(a[i, 1]) << 64
    def livein(s, b): return s._m(s.li, b)
    def liveout(s, b): return s._m(s.lo, b)
    def ret(s, i): return s._m(s.R, i)
    def carried(s, a):
        """volatile registers that may carry a result out of the function at address a"""
        b = s.blk.get(a, -1); return (s._m(s.R1, s.own[b]) if b >= 0 else int(s.Rind1[0]) | int(s.Rind1[1]) << 64) | RETREG
    def isown(s, a):
        """is this our own code (behind the code of the game)? It is written by hand: flags, r0 and preserved registers may be arguments, flags and r0 results"""
        return a >= OWNCODE and a in s.blk
    def args(s, a):
        """needs at the entry of the function at address a (without the return address); ARGS when it is not known"""
        b = s.blk.get(a, -1); return s.livein(b) & ~LRB if b >= 0 else ARGS


def name(r): return 'r%d' % r if r < 32 else 'f%d' % (r - 32) if r < 64 else 'v%d' % (r - 64) if r < 96 else {104: 'ca', 105: 'ctr', 106: 'lr'}.get(r, 'cr%d' % (r - 96))
def names(m): return ' '.join(name(r) for r in range(107) if m >> r & 1)


if __name__ == '__main__':
    import collections
    if os.environ.get('CFGCACHE'): cfg.CACHE = os.environ['CFGCACHE']
    t = time.time(); G = cfg.CFG(sys.argv[1] if len(sys.argv) > 1 else cfg.BASE); print('graph %.1f s' % (time.time() - t)); t = time.time(); L = Live(G); print('%d rounds, %.1f s' % (L.rounds, time.time() - t))
    print('results of calls through pointers:', names(int(L.Rind[0]) | int(L.Rind[1]) << 64)); C = collections.Counter(); D = collections.Counter(); X = collections.defaultdict(list)
    for i, e in enumerate(G.entry.tolist()):
        C[names(L.ret(i))] += 1; a = L.args(e); D[names(a & ~NONV)] += 1
        for r in range(107):
            if a >> r & 1 and VOL >> r & 1 and not ARGS >> r & 1: X[name(r)].append(e)
    print('results of functions:', C.most_common(30)); print('arguments of functions:', D.most_common(30)); print('functions that read more than arguments:', {k: (len(v), ' '.join('%x' % x for x in v[:12])) for k, v in X.items()})
