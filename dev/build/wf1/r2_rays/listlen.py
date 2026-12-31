"""listlen.py: lengths of the entity lists in both walks (main picture, both snapshots) and how many boxes are touched"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
for snap in ('fire', 'r20c'):
    m = rig(snap, 'main'); m.option('cleanstack', 1); L = {'move': [], 'ray': []}
    def h(kind, ri, rc):
        def f(mm):
            r = [x & 0xffffffff for x in mm.regs.r]; i = r[ri] & 0xffff; R = mm.r32(0xdfef5c); n = 0
            while i and n < 200: n += 1; i = struct.unpack('>H', mm.read(R + 28 * (i - 1) + 2, 2))[0]
            L[kind].append(n); return 'original'
        return f
    m.hook(0x192d0c, py=h('move', 24, 27), args=0); m.hook(0x192354, py=h('ray', 21, 25), args=0); C = collections.Counter()
    for a, n in ((0x192928, 'test dobj'), (0x192938, 'hit dobj'), (0x192a9c, 'test other'), (0x192aac, 'hit other'), (0x1923d0, 'ray test'), (0x1923e0, 'ray hit')): m.hook(a, py=lambda mm, n=n: (C.update([n]), 'original')[1], args=0)
    run(m, 'main')
    for k, v in L.items(): print(snap, k, len(v), 'lists,', sum(v), 'entities; lengths', sorted(collections.Counter(v).items()))
    print('   ', dict(C)); m.close()
