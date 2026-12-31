"""boxcap.py: all calls of 966828 in main and server of both snapshots -> t/boxcap.pkl (caller, 5 x 16 bytes, answer, time) and how many of them a comparison without division can answer"""
import sys, pickle, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; import numpy as np
O = []
for snap in ('fire', 'r20c'):
    for w in ('main', 'server'):
        m = rig(snap, w); m.option('cleanstack', 1)
        def cap(mm):
            r = [x & 0xffffffff for x in mm.regs.r[3:9]]; O.append([snap, w, mm.regs.lr & 0xffffffff, r, [mm.read(a, 16) for a in r[:5]]]); return 'original'
        m.hook(0x966828, py=cap); x = run(m, w); m.unhook(0x966828); m.reset()
        for q in O:
            if q[0] == snap and q[1] == w and len(q) == 5:
                B = 0x2c9c000
                for i, d in enumerate(q[4]): m.write(B + 16 * i, d)
                m.write(B + 96, bytes(16)); x = m.call(0x966828, *[B + 16 * i for i in range(5)], B + 96); q += [x.r3 & 0xffffffff, m.read(B + 96, 4), x.n]; m.reset()
        m.close()
pickle.dump(O, open('@BO3@/build/wf1/r2_rays/t/boxcap.pkl', 'wb'))
for snap in ('fire', 'r20c'):
    for w in ('main', 'server'):
        Q = [q for q in O if q[0] == snap and q[1] == w]; C = collections.Counter()
        for q in Q:
            a0, a1, d, b0, b1 = [np.frombuffer(x, '>f4')[:3].astype(float) for x in q[4]]; tol = 2.0 ** -20 * (1 + abs(d)); sep = ((b0 - a1 - np.maximum(d, 0) > tol) | (np.minimum(d, 0) - (b1 - a0) > tol)).any()
            C['%x answer %d, simple no %d' % (q[2] - 4, q[5], sep)] += 1; C['aligned %d' % (all(x % 16 == 0 for x in q[3][:5]))] += 1; C['instructions'] += q[7]
        print(snap, w, len(Q), dict(C))
