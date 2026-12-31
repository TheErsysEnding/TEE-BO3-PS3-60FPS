"""writers.py: who (main, first pc in the phase) writes the words that the read places read, during the time in which figure jobs run"""
import sys; from places import *; from bisect import bisect_right
import pickle
o = collections.defaultdict(collections.Counter); ex = {}
for s in S:
    L = np.load(H + 'mainwr_%s.npy' % s); w = L[(L['mw'] != 0)]; D = {}
    for a, p, pc in zip(w['a'].tolist(), w['ph'].tolist(), w['pw'].tolist()): D[a, p - 1] = pc
    for r in pl:
        for x in pl[r][s]:
            for p in (0, 1):
                if (x, p) in D: o[r][s, p, '%x' % D[x, p]] += 1; ex[r, s, p, D[x, p]] = x * 4
for r in sorted(o): print('%5x' % r, dict(o[r]), ' e.g. ', ['%x' % v for k, v in ex.items() if k[0] == r][:4])
