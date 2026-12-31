"""vcache2.py record: like vcache.py, but only lists that lie completely in the recording itself (no stand-in data)"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/shadow'); sys.path.insert(0, '@BO3@/build/wf2/mem')
from sm import *; from vcache import fifo, lru, tipsify, greedy
rec = sys.argv[1]; m = M(rec); own = [r for r in m.R[:getattr(m, 'nrec', len(m.R))]]; ST = (8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 31); O = draws(m, ST); T = collections.defaultdict(collections.Counter); MEMO = {}
inside = lambda a, n: any(r[0] <= a and a + n <= r[0] + r[1] for r in own)
for d in O:
    if isinstance(d, tuple) or d.prim != 5 or not d.R or not d.idx: continue
    a = ea(m, d.G[0x181c] & 0x7fffffff, d.G[0x1820] & 1) + 2 * d.R[0][0]; n = sum(q for _, q in d.R); t = T[d.step]
    if not inside(a, 2 * n): t['missing idx'] += n; continue
    if a not in MEMO:
        I = indices(d); u, J = np.unique(I, return_inverse=True); J = J.astype(np.int64); r = {'idx': len(I), 'uniq': len(u), 'max': int(I.max())}
        for k in (16, 24, 32, 45): r['f%d' % k] = fifo(J, k)
        for k in (16, 24, 32):
            b = r['f%d' % k]
            for fn in (tipsify, greedy): K = J.reshape(-1, 3)[fn(J, len(u), k)].reshape(-1); b = min(b, fifo(K, k))
            r['b%d' % k] = b
        MEMO[a] = r
    for k, v in MEMO[a].items(): t[k] += v
    t['draws'] += 1
print(rec)
for s in ST:
    t = T[s]
    if not t['idx']: print('step', s, 'nothing inside; missing', t['missing idx']); continue
    n = t['idx'] / 3; print('step %2d %-22s valid %4d draws %6d indices (missing %6d) unique/tri %.3f | now fifo16 %.3f 24 %.3f 32 %.3f 45 %.3f | best 16 %.3f (%+.1f %%) 24 %.3f (%+.1f %%) 32 %.3f (%+.1f %%)' % (s, NAMES[s], t['draws'], t['idx'], t['missing idx'], t['uniq'] / n, t['f16'] / n, t['f24'] / n, t['f32'] / n, t['f45'] / n, t['b16'] / n, 100 * (t['b16'] / t['f16'] - 1), t['b24'] / n, 100 * (t['b24'] / t['f24'] - 1), t['b32'] / n, 100 * (t['b32'] / t['f32'] - 1)))
print('largest index numbers', sorted((r['max'] for r in MEMO.values()), reverse=True)[:5])
