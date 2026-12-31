"""joins.py rec step: draws whose indices follow directly: where are their corners?"""
from lists import *; rec, st = sys.argv[1], int(sys.argv[2]); D_ = [d for d in sm.draws(sm.M(rec), (st,)) if not isinstance(d, tuple) and d.prim == 5]
P = None; gaps = []; runs = []; cur = None; cost = collections.Counter()
for d in D_:
    I = sm.indices(d)
    if I is None: P = None; continue
    k = (d.G.get(0x1680), d.G.get(0x1740), d.C[376:380].tobytes(), d.C[392].tobytes()); lo, hi = int(I.min()), int(I.max()); n = len(I); ea = d.G[0x181c]; j = P is not None and P[0] == k and P[1] == ea
    cost['own'] += (hi + 4 - lo) & ~3
    if j: gaps.append(lo - P[3] - 1)
    if j and cur[2] + n <= 768 and max(cur[1], hi) - min(cur[0], lo) + 1 <= cur[3] + hi - lo + 1 + 32: cur[0] = min(cur[0], lo); cur[1] = max(cur[1], hi); cur[2] += n; cur[3] += hi - lo + 1; cur[4] += 1
    else:
        if cur: runs.append(cur)
        cur = [lo, hi, n, hi - lo + 1, 1]
    P = (k, ea + 2 * n, lo, hi)
runs.append(cur); print(rec, st, len(D_), 'draws', len(gaps), 'joined; gap to the corners of the one before: ', np.percentile(gaps, [1, 5, 10, 25, 50, 75, 90, 95, 99]).tolist() if gaps else '')
print('runs with rule union <= sum + 32:', len(runs), 'corners loaded', sum((r[1] - r[0] + 4) & ~3 for r in runs), 'against own', cost['own'], 'draws per run', collections.Counter(min(r[4], 12) for r in runs).most_common(14))
