"""boxcount.py snap: who calls the swept box test 966828 in the physics, with which answer"""
import sys, collections, struct; from pic import *
s = sys.argv[1]; m = pic(s, nuge=1); C = collections.Counter(); AL = collections.Counter(); K = collections.Counter(); S = []
rf = lambda a: struct.unpack('>3f', m.read(a, 12))
def f(mm):
    r = mm.regs; p = [int(r.r[i]) & 0xffffffff for i in range(3, 9)]; AL[tuple(x & 15 for x in p[:5])] += 1
    amin, amax, d, bmin, bmax = [rf(x) for x in p[:5]]; A = [b - a for a, b in zip(amax, bmin)]; B = [b - a for a, b in zip(amin, bmax)]
    rej = any(a > max(x, 0) for a, x in zip(A, d)) or any(b < min(x, 0) for b, x in zip(B, d)); acc = all(a < 0 for a in A) and all(b > 0 for b in B); K['reject' if rej else 'overlap' if acc else 'other'] += 1; S.append(p); return 'original'
m.hook(0x966828, py=f, log=False)
for a in (0x1cf14, 0x1d58c, 0x1d854, 0x1d8fc, 0x1d9e0, 0x1e828, 0x66abf8, 0x66aed0, 0x66b0d4, 0x966eec, 0x9670d4, 0x967128, 0x9672ac, 0x967300): m.hook(a, py=lambda mm, a=a: (C.update([('%x' % a, int(mm.regs.r[3]))]), 'original')[1], log=False)
m.hook(0x16e2d4, stop=True); r = go(m); print(s, m.where(r)[:80]); print('calls by place and answer', sorted(C.items())); print('alignment', AL.most_common(6)); print('kinds', K); m.close()
