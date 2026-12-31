"""sets.py snap: which different lists of hit spheres exist over all figures (server and client), how many kinds use them"""
import sys, struct, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); snap = sys.argv[1]; from look1 import *
m = rig(snap, 'main'); B = 0x22ce060; S = {}; K = collections.Counter(); n1 = 0; UM = collections.Counter(); CT = collections.Counter()
for i in range(1, 2048):
    o = B + 160 * i
    try:
        w = m.r32(o, 40); n = w[38] >> 8 & 255; bones = w[38] >> 16
        if not (1 <= n <= 32 and 1 <= bones <= 400 and 0x10000 < w[2] < 0xd0000000 and w[11]): continue
        k = key(m, o); K[k] += 1; n1 += 1
        if K[k] > 1: continue
        L = []; b0 = 0; U = 0; und = 0
        for j, a in enumerate(k[5]):
            nb = m.read(a + 188, 1)[0]; bi = m.r32(a + 88); sh = m.r32(a + 120)
            for q in range(nb):
                x = m.r32(bi + 44 * q + 24, 5); r2 = struct.unpack('>f', struct.pack('>I', x[3]))[0]
                if x[3] and not r2 < 4.0 and not (k[3] >> j & 1) and not (k[4][(b0 + q) >> 5 if (b0 + q) < 96 else 0] >> (31 - (b0 + q & 31)) & 1): L.append((b0 + q, x[:4], x[4]))
            b0 += nb
        S.setdefault((tuple(x[1] for x in L)), []).append((k, o, tuple(x[0] for x in L), tuple(x[2] for x in L)))
    except Exception as e: continue
print(snap, n1, 'objects', len(K), 'kinds', len(S), 'different sphere lists')
for s, v in sorted(S.items(), key=lambda x: -sum(K[y[0]] for y in x[1])): print('  spheres %d: %d kinds, %d objects, %d different index lists, bones %s models %s, word +40: %s' % (len(s), len(v), sum(K[y[0]] for y in v), len({y[2] for y in v}), sorted({y[0][1] for y in v})[:12], sorted({y[0][0] for y in v}), sorted({x for y in v for x in y[3]})[:4]))
m.close()
