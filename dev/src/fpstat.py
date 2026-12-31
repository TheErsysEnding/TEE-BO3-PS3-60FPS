"""Pixel programs of one recorded picture (cmdscan.py take with the program copies cdfa0000 148000 ce3a0000 148000): fpstat.py name   registers reserved / used, length"""
import sys, struct, json, collections; sys.path.insert(0, '@BO3@/src')
from cmddraw import *; from fpdis import dec
def fps(m, steps):
    def rd(a, n=0x1800):
        for b, l, x in m.R:
            if b <= 0xc0000000 + a < b + l: return x[0xc0000000 + a - b:0xc0000000 + a - b + n]
    for s in steps:
        S = {}
        for d in draws(m, s):
            g = d['G'].get; q = S.setdefault((g(0x8e4, 0), g(0x1d60, 0)), [0, 0, 0]); q[0] += 1; q[1] += d['n']
        for (a, ct), (nd, nv, _) in S.items(): yield s, a, ct, nd, nv, rd(a & ~3) if a & 3 == 1 else None
if __name__ == '__main__':
    m = Mem(sys.argv[1]); W = {}; miss = collections.Counter()
    for s, a, ct, nd, nv, b in fps(m, (12, 14, 15, 16, 17, 18, 19, 20, 22, 31, 36)):
        if not b: miss[s] += 1; continue
        T, K, r = dec(b); W.setdefault(s, []).append((nd, nv, ct >> 24 & 255, max(r) + 1 if r else 0, len(T), K, '%x' % a, '%x' % ct))
    for s, L in W.items(): n = sum(x[0] for x in L); print('Schritt', s, len(L), 'Programme,', n, 'Aufrufe, Befehle im Mittel %.0f (hoechstens %d), Register (Steuerwort, benutzt):' % (sum(x[4] * x[0] for x in L) / n, max(x[4] for x in L)), sorted(collections.Counter((x[2], x[3]) for x in L).items(), key=lambda k: -k[1])[:14])
    print('fehlt', dict(miss))
