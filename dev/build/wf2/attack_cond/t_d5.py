"""t_d5.py: which registers differ at a clear with other bits, all bad lists"""
from t_d2 import *
import glob
for sn in ('r20', 'fire'):
    m, c = machine(sn); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888)
    for f in sorted(glob.glob(H + 'out/bad_%s_*.bin' % sn)):
        blob = open(f, 'rb').read(); A = once(m, c, lst, vp, 'game', blob); B = once(m, c, lst, vp, 'mine', blob); a, b = visible(A[1]), visible(B[1]); print(f[-16:], len(a), len(b), [(ty, blob[p + 8]) for p, ty, fl, sz in parse(blob) if ty == 5])
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y:
                if isinstance(x[0], str): p, q = dict(x[2]), dict(y[2]); print('   entry', i, x[0], x[1], y[1], ['%x: %s / %s' % (k, *['%x' % z if z is not None else '-' for z in (p.get(k), q.get(k))]) for k in sorted(set(p) | set(q)) if p.get(k) != q.get(k)])
                else: print('   entry', i, 'draw')
    m.close()
