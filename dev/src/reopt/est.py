"""est.py profile thread [n functions]: how much of the measured time lies on instructions a better compiler would not have produced (address arithmetic that fits into the load, copies, zero extensions of values that are already extended, dead results).
Works block by block with the live registers of the whole function; only counts, changes nothing."""
import sys, os, json, collections; sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout', '@BO3@/src/reopt']; A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = 'bo3zm19s'
import numpy as np, prof; from cfg import *; from dec import info, CA
G = CFG(); st = G.start; en = G.end; W = lambda a: int(G.w(a)); OWNED = collections.defaultdict(list)
for _b, _o in enumerate(G.owner.tolist()): OWNED[_o].append(_b)
LIVEOUT = sum(1 << r for r in [1, 2, 13] + list(range(14, 32)) + list(range(46, 64)) + list(range(84, 96)) + [98, 99, 100]) | 1 << 3 | 1 << 4 | 1 << 33 | 1 << 34 | 1 << 66
ARGS = sum(1 << r for r in list(range(3, 11)) + list(range(33, 46)) + list(range(66, 78))) | 1 << 1 | 1 << 2 | 1 << 13; CLOB = sum(1 << r for r in [0] + list(range(3, 13)) + list(range(32, 46)) + list(range(64, 84)) + [96, 97, 101, 102, 103, CA, 105, 106])
SAVED = LIVEOUT & ~(1 << 3 | 1 << 4 | 1 << 33 | 1 << 34 | 1 << 66)
def ins(b): return [(a, W(a)) for a in range(int(st[b]), int(en[b]), 4)]
def liveness(bs):
    """live registers at the end of every block of a function"""
    use, de, inn, out = {}, {}, {b: 0 for b in bs}, {}
    for b in bs:
        u = d = 0
        for a, w in ins(b):
            D, U, k, x = info(w)
            if k in ('bl', 'bctrl', 'sc'): u |= ARGS & ~d; d |= CLOB
            for r in U: u |= (1 << r) & ~d
            for r in D: d |= 1 << r
            if k in ('blr', 'bctr', 'bclr'): u |= (LIVEOUT if k != 'bctr' else LIVEOUT | ARGS) & ~d
        use[b], de[b] = u, d
    S = set(bs); ch = True; suc = {b: [int(s) for s in G.succ(b)] for b in bs}
    while ch:
        ch = False
        for b in reversed(bs):
            o = 0
            for s in suc[b]: o |= inn[s] if s in S else (ARGS | LIVEOUT)
            if not suc[b]: o = LIVEOUT if G.kind[b] != STOP else 0
            i = use[b] | o & ~de[b]; out[b] = o
            if i != inn[b]: inn[b] = i; ch = True
    return out
def needless(b, lo):
    """addresses of the instructions of block b which are not needed -> {address: reason}"""
    I = ins(b); cur = {}; N = []                                          # node: [address, op, parents, imm, zx, memory, defs]
    zx = lambda n: isinstance(n, int) and N[n][4]
    for a, w in I:
        D, U, k, x = info(w); o = w >> 26; par = [cur.get(r, ('in', r)) for r in U]; op = 'x'; imm = 0; z = False; mem = None
        if k == 'op':
            if o in (12, 14) and U and (w >> 21 & 31) != 1: op, imm = 'add', (w & 0xffff) - (w >> 15 & 1) * 65536
            elif o == 24 and not w & 0xffff or o == 31 and (w >> 1 & 1023) == 444 and (w >> 21 & 31) == (w >> 11 & 31) and not w & 1: op = 'copy'
            elif o == 30 and w & 0xffff == 0x0020: op = 'zext'; z = True
            elif o == 21 and (w >> 6 & 31) <= (w >> 1 & 31): z = True
            elif o in (28, 29): z = True
            if op == 'copy': z = zx(par[0])
        if k == 'load': z = o in (32, 34, 40) or o == 31 and (w >> 1 & 1023) in (23, 87, 279)
        if k in ('load', 'store') and x[3] in ('d', 'ds') and x[0]:
            p = par[-1] if k == 'store' else par[0]; off = x[1]; lim = 3 if x[3] == 'ds' else 0
            while isinstance(p, int):                                      # look through adds, copies and zero extensions
                n = N[p]
                if n[1] == 'add' and -32768 <= off + n[3] <= 32767 and not (off + n[3]) & lim: off += n[3]; p = n[2][0]
                elif n[1] in ('copy', 'zext'): p = n[2][0]
                else: break
            q = par[-1] if k == 'store' else par[0]; stop = p
            # a zero extension that is passed must stand on an extended value or on an add with one: checked at the root
            root_ok = not isinstance(p, int) or zx(p) or N[p][1] in ('x',) and False or not passes_zext(N, q, p)
            if isinstance(p, tuple) and passes_zext(N, q, p) and False: root_ok = False
            if q != p and root_ok and not x[5]: par = par[:-1] + [p] if k == 'store' else [p] + par[1:]
        N.append([a, op, par, imm, z, k, D]); i = len(N) - 1
        if op == 'copy' or op == 'zext' and zx(par[0]): N[i][1] = 'copy'; N[i][4] = zx(par[0]) or op == 'zext'
        if k in ('bl', 'bctrl', 'sc'):
            for r in range(107):
                if CLOB >> r & 1: cur[r] = ('call', a, r)
        for r in D: cur[r] = i
    need = set(); todo = []
    def want(p):
        while isinstance(p, int) and N[p][1] == 'copy' : p = N[p][2][0]
        if isinstance(p, int) and p not in need: need.add(p); todo.append(p)
    for i, n in enumerate(N):
        if n[5] != 'op' and not (n[5] == 'load'): need.add(i); todo.append(i)
    R = {}
    for r in range(107):                                                   # values the following blocks need, in the register they expect
        if lo >> r & 1 and isinstance(cur.get(r), int):
            i = cur[r]
            if i not in need: need.add(i); todo.append(i)
    for i, n in enumerate(N):                                              # arguments of calls stay in their registers
        pass
    while todo:
        i = todo.pop(); n = N[i]
        for p in n[2]: want(p)
    return {N[i][0]: N[i][1] if N[i][1] != 'x' else 'tot' for i in range(len(N)) if i not in need}, N
def passes_zext(N, q, p):
    while isinstance(q, int) and q != p:
        if N[q][1] == 'zext': return True
        q = N[q][2][0]
    return False
def callargs(b, D):
    """arguments of calls are written just before them: those instructions are needed although the block only shows a call"""
    I = ins(b); seen = 0; keep = set()
    for a, w in reversed(I):
        d, u, k, x = info(w)
        if k in ('bl', 'bctrl', 'sc', 'b', 'bctr'): seen = ARGS
        for r in d:
            if seen >> r & 1: keep.add(a); seen &= ~(1 << r)
    return keep
if __name__ == '__main__':
    k, t = A[0], A[1]; J = json.load(open(prof.D + k + '.prj')); nt = len(J['threads']); i = J['threads'].index(t); R = prof.load(k, nt, 26); us = J['frame_ms'] * 1000 / len(R); P = R[:, 4 + 26 * i].astype(np.int64); P = P[P >> 31 == 0]; u, c = np.unique(P, return_counts=True); T = {int(x): y * us for x, y in zip(u, c)}
    own = {}; 
    for a, m in T.items():
        b = G.block(a) if 0x10230 <= a < 0xa39a34 else -1
        if b is not None and b >= 0: own.setdefault(int(G.owner[b]), collections.Counter())[int(b)] += m
    F = sorted(own, key=lambda f: -sum(own[f].values())); tot = sum(T.values()); C = collections.Counter(); IC = collections.Counter(); best = []; cov = 0
    for f in F[:int(A[2]) if len(A) > 2 else 400]:
        bs = OWNED[f]
        if not bs: continue
        out = liveness(bs); s = 0
        for b, m in own[f].items():
            if b not in out: continue
            cov += m; D, N = needless(b, out[b]); keep = callargs(b, D); I = ins(b); lod = {n[0]: any(isinstance(p, int) and N[p][5] == 'load' for p in n[2]) for n in N}
            for a, w in I:
                x = T.get(a, 0); IC['alle'] += x and 1
                if a in D and a not in keep: C[D[a] + (' (nach Laden)' if lod[a] else '')] += x; s += 0 if lod[a] else x; IC[D[a]] += 1
        best.append((s, int(G.entry[f]), sum(own[f].values())))
    print('%s %s: wach %.2f ms je Bild, untersucht %.2f ms; auf ueberfluessigen Befehlen:' % (k, t, tot / 1000, cov / 1000), '  '.join('%s %.2f ms' % (n, x / 1000) for n, x in C.most_common()))
    print('Summe ohne Wartende: %.2f ms' % (sum(x for n, x in C.items() if 'Laden' not in n) / 1000)); print('  '.join('%x %.0f von %.0f us' % (f, s, m) for s, f, m in sorted(best, reverse=True)[:24]))
