"""kernel time / sleeps of the main thread outside of the job waits, by chain"""
import sys, collections; from csites import *
nmx = lambda f: '%x' % f
for th in (['main'] if not A else A):
    T = collections.defaultdict(lambda: [0, 0])
    for i, n in enumerate(('v20_1', 'v20_0')):
        P, us = load(n, th)
        for r in P:
            if not r[0] >> 31: continue
            c = [f for f in prof.chain([int(r[0]) & 0x7fffffff] + [int(x) for x in r[1:]]) if f != 0xdcffff]
            if not c or c[0] == 0xdc81f8: continue
            T[' < '.join(nmx(f) for f in c[:7])][i] += us
    s = [sum(v[i] for v in T.values()) for i in (0, 1)]; print(th, 'sum fire %.3f calm %.3f' % tuple(s))
    for k, v in sorted(T.items(), key=lambda x: -max(x[1])):
        if max(v) >= 0.007: print('%.3f / %.3f  %s' % (*v, k))
