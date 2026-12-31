"""time in system libraries and the kernel by the game function that called (all of it: library code + kernel), all threads; without usleep of the job waits"""
import sys, collections; from csites import *
for th in (A or ['main', 'helper', 'server', 'async']):
    T = collections.defaultdict(lambda: [0, 0, 0, 0])
    for i, n in enumerate(('v20_1', 'v20_0')):
        P, us = load(n, th)
        for r in P:
            sl = r[0] >> 31; full = prof.chain([int(r[0]) & 0x7fffffff] + [int(x) for x in r[1:]]); 
            if full and full[0] == 0xdcffff or sl:
                c = [f for f in full if f != 0xdcffff]
                if not c or c[0] == 0xdc81f8: continue
                k = '%x' % c[0]; T[k][2 * i] += us; T[k][2 * i + 1] += us * sl
    print('==', th, 'sum fire %.3f calm %.3f' % (sum(v[0] for v in T.values()), sum(v[2] for v in T.values())))
    for k, v in sorted(T.items(), key=lambda x: -max(x[1][0], x[1][2]))[:22]: print('%.3f (asleep %.3f) / %.3f (%.3f)  %s' % (*v, k))
