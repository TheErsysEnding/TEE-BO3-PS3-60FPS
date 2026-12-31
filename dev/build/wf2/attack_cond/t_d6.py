"""t_d6.py: the bad lists that are left, draw by draw"""
from t_d2 import *
import glob, difflib
def dif(a, b):
    if isinstance(a[0], str) or isinstance(b[0], str): return [str(a)[:200], str(b)[:200]]
    o = [] if a[0] == b[0] else ['primitive']
    for i, n in ((1, 'state'), (2, 'constants')):
        A, B = dict(a[i]), dict(b[i]); q = [(k, A.get(k), B.get(k)) for k in sorted(set(A) | set(B)) if A.get(k) != B.get(k)]
        if q: o.append(n + ' ' + ' '.join('%x:%s/%s' % (k, '%x' % x if x is not None else '-', '%x' % y if y is not None else '-') for k, x, y in q[:20]))
    return o + [n for i, n in ((3, 'corners'), (4, 'number'), (5, 'inline'), (6, 'stencil')) if a[i] != b[i]]
for sn in ('r20', 'fire'):
    m, c = machine(sn); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888)
    for f in sorted(glob.glob(H + 'out/bad_%s_*.bin' % sn)):
        blob = open(f, 'rb').read(); A = once(m, c, lst, vp, 'game', blob); B = once(m, c, lst, vp, 'mine', blob); a, b = visible(A[1]), visible(B[1]); print(f[-16:], len(a), len(b), 'draws', len(A[1]), len(B[1]))
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y: print('   entry', i, dif(x, y))
        print('   ', [('%d' % ty) + ('e' if fl & 128 else '') + ('(%d%s)' % (blob[p + 18], 'W' if blob[p + 19] & 128 else '') if ty == 23 else '(%x)' % blob[p + 8] if ty == 5 else '') for p, ty, fl, sz in parse(blob)])
    m.close()
