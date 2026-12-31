"""Which steps read which of the picture's own targets as texture: texuse.py record"""
import sys, collections; ARG = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src')
import passlist; from passlist import *
O = rec(ARG[0], None); T = collections.OrderedDict()
for a, st, G, cnt in O:
    s = st[-1] if st else -1
    for k in ((G.get(0x1a04 - 0x1a04 + 0x210, 0)),): T.setdefault(k, collections.Counter())['Ziel %d' % s] += 1
    z = G.get(0x214, 0); T.setdefault(z, collections.Counter())['Tiefe %d' % s] += 1
R = collections.OrderedDict((k, collections.Counter()) for k in T)
for a, st, G, cnt in O:
    if cnt < 0: continue
    s = st[-1] if st else -1
    for i in range(16):
        o = 0x1a00 + 32 * i
        if G.get(o + 12, 0) >> 31 and G.get(o, 0) in R and G.get(o + 4, 0) & 3 == 1: R[G[o]][s] += 1
for k in T: print('%8x  geschrieben: %s   gelesen in Schritt: %s' % (k, dict(T[k].most_common(4)), dict(R[k])))
