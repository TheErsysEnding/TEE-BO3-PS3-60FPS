"""pred1.py: the prediction in one picture of both snapshots: how often the movement is calculated, with which arguments, and the boxes / rays inside"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *
for snap in ('fire', 'r20c'):
    m = rig(snap, 'main'); L = []; cnt = collections.Counter()
    def h(name, f=None):
        def g(mm):
            r = mm.regs.r; cnt[name] += 1
            if f: L.append((name,) + tuple(f(r)))
            return 'original'
        return g
    q = lambda r, i: '%x' % (r[i] & 0xffffffff)
    for a in (0x1197c8, 0x118ac8, 0x73cdb8, 0x73cc64, 0x73b7e8): m.hook(a, py=h('%x' % a, lambda r: (q(r, 3), q(r, 4), q(r, 5))), args=0)
    for a in (0x670bf4, 0x66e764, 0x193050, 0x59e2e8, 0x73ecc4, 0x73e340, 0x73f838, 0x740418, 0x740db8, 0x192c40, 0x59b878, 0x59ace0, 0x59dda8, 0x59a8a8, 0x66db90, 0x66d990, 0x193aec, 0x667588): m.hook(a, py=h('%x' % a), args=0)
    x = run(m, 'main'); print(snap, x.stop, x.n); [print('   ', *l) for l in L[:14]]; print('   ', dict(cnt)); m.close()
