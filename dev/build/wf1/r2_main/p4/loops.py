"""how many objects does the animation step walk through, first and second loop, which are stepped, which events start"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
M32 = 0xffffffff; T = (0x16e7a8, 0xe5d20, 0x6375d0, 0x9c0c4, 0x98e90, 0x1f37c, 0x20b28, 0x668a24, 0x154ee0, 0x636d38, 0x636900, 0x653188)
if __name__ == '__main__':
    for snap in ('fire', 'r20c'):
        m = mach(snap, 'main')
        for a in T: m.hook(a, trace=True, args=8, name='%x' % a)
        r = go(m, 'main', snap); S = [x for x in r.ext if x[0] in T]; print(snap, r.stop, r.n, len(S)); seq = []
        for x in S:
            if seq and seq[-1][0] == x[0]: seq[-1][1] += 1
            else: seq.append([x[0], 1])
        print(' '.join('%x*%d' % tuple(q) for q in seq)[:2500]); print([['%x' % (y & M32) for y in x[1]] for x in S if x[0] in (0x9c0c4, 0x98e90)][:4])
        cg = m.r32(0xf373f4); sn = m.r32(cg + 36); print('objects in the server picture', m.r32(sn + 11920), 'own bits', sum(bin(x).count('1') for x in m.r32(0xf36780, 16)), 'queues', m.r32(0x27fc0a0), m.r32(0x27fc074)); m.close()
