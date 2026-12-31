"""weld.py record: identical corners: per draw the number of distinct corner numbers, of distinct corners when all attributes read by the draw are compared byte by byte, and of distinct positions
(with bone numbers and weights, and texture coordinate if the depth program reads it). Transforms with a queue of 24 after replacing every corner by the first identical one, present order and best order"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/shadow'); sys.path.insert(0, '@BO3@/build/wf2/mem')
from sm import *; from vcache import fifo, tipsify, greedy
SZ = {1: 2, 2: 4, 3: 2, 4: 1, 5: 2, 6: 4, 7: 1}
def raw(d, k, u):
    f = d.G.get(0x1740 + 4 * k, 2); o = d.G.get(0x1680 + 4 * k, 0); n = f >> 4 & 15; s = f >> 8 & 255; z = n * SZ.get(f & 15, 4); b = ea(d.m, o & 0x7fffffff, o >> 31); lo, hi = int(u.min()), int(u.max()); a = d.m.arr(b + lo * s, (hi - lo) * s + z, 'u1')
    return None if a is None else a[((u - lo) * s)[:, None] + np.arange(z)[None]]
def rep(rows, u):
    """for every corner the place of the first identical row"""
    v = np.ascontiguousarray(rows); q = v.view(np.dtype((np.void, v.shape[1]))).reshape(-1); _, first, inv = np.unique(q, return_index=True, return_inverse=True); return first[inv]
if __name__ == '__main__':
    rec = sys.argv[1]; m = M(rec); own = m.R[:getattr(m, 'nrec', len(m.R))]; ST = (8, 9, 12, 14, 15, 16, 17, 18, 19, 31); O = draws(m, ST); T = collections.defaultdict(collections.Counter); MEMO = {}
    inside = lambda a, n: any(r[0] <= a and a + n <= r[0] + r[1] for r in own)
    for d in O:
        if isinstance(d, tuple) or d.prim != 5 or not d.R or not d.idx: continue
        a = ea(m, d.G[0x181c] & 0x7fffffff, d.G[0x1820] & 1) + 2 * d.R[0][0]; n = sum(q for _, q in d.R); t = T[d.step]
        if not inside(a, 2 * n): t['missing'] += n; continue
        mask = d.G.get(0x1ff0, 0xffff); at = tuple(k for k in range(16) if mask >> k & 1 and d.G.get(0x1740 + 4 * k, 2) >> 4 & 15); key = (a, at, d.G.get(0x1680))
        if key not in MEMO:
            I = indices(d); u, J = np.unique(I, return_inverse=True); J = J.astype(np.int64); R = [raw(d, k, u) for k in at]
            if any(x is None for x in R): MEMO[key] = None; continue
            f = rep(np.concatenate(R, 1), u); P = [raw(d, k, u) for k in at if k in (0, 14, 15)]; p = rep(np.concatenate(P, 1), u); r = {'idx': len(I), 'uniq': len(u), 'full': len(np.unique(f)), 'pos': len(np.unique(p)), 't now': fifo(J, 24), 't full': fifo(f[J], 24), 't pos': fifo(p[J], 24)}
            for nm, q in (('full', f), ('pos', p)):
                K = np.unique(q[J], return_inverse=True)[1].astype(np.int64); b = r['t ' + nm]
                for fn in (tipsify, greedy): b = min(b, fifo(K.reshape(-1, 3)[fn(K, int(K.max()) + 1, 24)].reshape(-1), 24))
                r['b ' + nm] = b
            q = p[J].reshape(-1, 3); r['degenerate'] = int(((q[:, 0] == q[:, 1]) | (q[:, 1] == q[:, 2]) | (q[:, 0] == q[:, 2])).sum()); MEMO[key] = r
        r = MEMO[key]
        if r is None: t['no data'] += n; continue
        for k, v in r.items(): t[k] += v
        t['draws'] += 1
    print(rec, '(per triangle; transforms with a queue of 24)')
    for s in ST:
        t = T[s]; n = max(1, t['idx'] / 3); print('step %2d %-22s valid %4d draws %6d tri (missing %6d, no data %d) | distinct numbers %.3f, all attributes %.3f, positions %.3f | transforms now %.3f, welded all %.3f best order %.3f, welded positions %.3f best order %.3f | flat triangles %d' % (s, NAMES[s], t['draws'], n, t['missing'] / 3, t['no data'], t['uniq'] / n, t['full'] / n, t['pos'] / n, t['t now'] / n, t['t full'] / n, t['b full'] / n, t['t pos'] / n, t['b pos'] / n, t['degenerate']))
