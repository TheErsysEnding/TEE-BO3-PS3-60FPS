"""Draws of the given steps grouped by target and window (from a recorded picture): passgroups.py record step [step ...]"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); ARG = sys.argv[1:]; sys.argv = ['x']
from passlist import *
O = rec(ARG[0], None); W = set(int(x) for x in ARG[1:]); g = None; n = c = 0; F = collections.Counter(); V = collections.Counter()
def out():
    if g: print('%-9s Ziel %x/%x tiefe %x/%x fmt %x  Flaeche %s Ausschnitt %s Fenster %s  Zeichnungen %d Punkte %d  FP %s  Kulling %s' % (g[0], g[1], g[2], g[3], g[4], g[5], g[6], g[7], g[8], n, c, ' '.join('%x:%d' % x for x in F.most_common(4)), ' '.join('%x:%d' % x for x in V.most_common(3))))
for a, st, G, cnt in O:
    s = st[-1] if st else -1
    if s not in W: continue
    sc = '%d,%d %dx%d' % (G.get(0x8c0, 0) & 0xffff, G.get(0x8c4, 0) & 0xffff, G.get(0x8c0, 0) >> 16, G.get(0x8c4, 0) >> 16); vp = '%d,%d %dx%d' % (G.get(0xa00, 0) & 0xffff, G.get(0xa04, 0) & 0xffff, G.get(0xa00, 0) >> 16, G.get(0xa04, 0) >> 16)
    k = ('%d%s' % (s, ' LOESCH' if cnt < 0 else ''), G.get(0x210, 0), G.get(0x20c, 0), G.get(0x214, 0), G.get(0x22c, 0), G.get(0x208, 0), '%dx%d' % (G.get(0x200, 0) >> 16, G.get(0x204, 0) >> 16), sc, vp)
    if k != g: out(); g = k; n = c = 0; F.clear(); V.clear()
    n += 1; c += max(0, cnt); F[G.get(0x8e4, 0)] += 1; V[G.get(0x1830, 0) if G.get(0x183c, 0) else 0] += 1
out()
