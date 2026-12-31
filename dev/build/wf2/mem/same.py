# are the big index lists of the static models at the same place in hf0, frame1 and r20, and which draws share or split them
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/shadow')
from sm import *
A = {}
for rec in ('frame1', 'hf0'):
    m = M(rec); O = [d for d in draws(m, (8, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 22, 31)) if not isinstance(d, tuple) and d.prim == 5 and d.R and d.idx]; L = collections.defaultdict(lambda: collections.Counter())
    for d in O:
        a = 0x30000000 + (d.G[0x181c] & 0x7fffffff) + 2 * d.R[0][0]; n = sum(q for _, q in d.R); L[a, n][d.step] += 1
    A[rec] = L; print(rec, len(O), 'draws', len(L), 'different lists')
    # overlaps
    K = sorted(L); ov = 0; ex = []
    for (a, n), (b, k) in zip(K, K[1:]):
        if b < a + 2 * n: ov += 1; ex.append((hex(a), n, dict(L[a, n]), hex(b), k, dict(L[b, k])))
    print('  lists that overlap the next one:', ov); print('\n'.join('    %s' % (x,) for x in ex[:12]))
both = set(A['hf0']) & set(A['frame1']); print('lists in both recordings', len(both))
T = collections.Counter(); 
for k in A['frame1']:
    for s, c in A['frame1'][k].items(): T[s, k in both] += c * k[1]
print({('step %d' % s, 'in both' if b else 'only here'): v for (s, b), v in sorted(T.items())})
m = M('frame1'); r = M('hf0')
for a, n in ((0x36ff32b8, 24369), (0x37147e40, 2112), (0x339feec0, 3465)):
    x = m.arr(a, n, '>u2'); y = r.arr(a, n, '>u2'); print(hex(a), n, 'same in r20:', x is not None and y is not None and bool((x == y).all()), 'max', x.max(), 'steps', dict(A['frame1'][a, n]), 'hf0', dict(A['hf0'].get((a, n), {})))
