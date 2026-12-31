"""reach.py lo-hi[,lo-hi] fn... : which functions in the target ranges can be reached by direct calls from each fn (original program), with one path; indirect calls are only counted"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); A = sys.argv[1:]; sys.argv = ['x']; import callers as C, collections, numpy as np
E = C.E; B = E.B if hasattr(E, 'B') else 0x10000
import prof
ORG = prof.E if hasattr(prof, 'E') else E
def fs(a):
    try: return ORG.fstart(a)
    except Exception: return ORG.fn(a)
W = np.asarray(ORG.W).astype(np.int64); base = ORG.B; n = len(W); op = W >> 26; idx = np.nonzero(op == 18)[0]; d = W[idx] & 0x3fffffc; d = np.where(d & 0x2000000, d - 0x4000000, d); tgt = base + idx * 4 + d; lk = W[idx] & 1
G = collections.defaultdict(set); I = collections.Counter()
import bisect
ST = sorted(prof.starts) if hasattr(prof, 'starts') else None
def start(a): return C.fs(a)
for i, t, l in zip(idx.tolist(), tgt.tolist(), lk.tolist()):
    a = base + 4 * i
    if l or True:
        s = start(a)
        if s and (l or not s <= t < ORG.fend(s)): G[s].add(t)
for i in np.nonzero((W & 0xffffffff == 0x4e800421) | (W & 0xfc00ffff == 0x4c000421))[0].tolist():
    s = start(base + 4 * i)
    if s: I[s] += 1
def reach(f, R, stop=()):
    P = {f: None}; q = [f]; hit = []; ind = 0
    while q:
        x = q.pop(0); ind += I.get(x, 0)
        if any(a <= x < b for a, b in R) and x != f: hit.append(x); continue
        for y in G.get(x, ()):
            if y not in P and y not in stop: P[y] = x; q.append(y)
    return P, hit, ind
def path(P, x):
    r = []
    while x is not None: r.append('%x' % x); x = P[x]
    return ' < '.join(r)
if __name__ == '__main__':
    R = [tuple(int(y, 16) for y in x.split('-')) for x in A[0].split(',')]
    for f in A[1:]:
        f = int(f, 16); P, h, ind = reach(f, R); print('%x: %d functions reachable, %d indirect calls, %d hits' % (f, len(P), ind, len(h)))
        for x in sorted(h)[:40]: print('     ', path(P, x)[:200])
