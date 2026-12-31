"""soft.py rec: length of the soft edge (attribute t1.z x 63.75 units) of the effect sprites, with depth and depth range; by picture"""
import sys, collections; REC = sys.argv[1]; sys.argv = ['trim3.py', REC]
from trim3 import *
m, D = draws(REC); R = collections.defaultdict(lambda: [0, 0., [], [], []])
for d in D:
    G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0)
    if f0 & 0xffff != 0x2842 or o0 >> 31 or len(d['I']) % 6: continue
    A = [(i, G.get(0x1680 + 4 * i, 0), G.get(0x1740 + 4 * i, 0)) for i in range(16) if G.get(0x1740 + 4 * i, 0) & 0xf0]
    if not R: print('attributes:', [(i, '%x' % o, '%x' % f) for i, o, f in A])
    t0 = G[0x1a00] & 0x0fffffff; C = d['C']; cam = vec(C, 411)[:3]; VP = np.array([vec(C, i) for i in (372, 373, 374, 375)]); I = d['I']
    for k in range(0, len(I), 6):
        raw = m.b(0xc0000000 + o0 + 40 * I[k], 160)
        if raw is None: continue
        P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); F3 = VP[:3, 3]; U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; z = [(p - cam) @ F3 for p in P]; dl = abs(U @ F3) + abs(V @ F3); dep = sum(z) / 4
        if min(z) <= 1: continue
        area = 4 * np.linalg.norm(U) * np.linalg.norm(V) * 565 * 754 / dep ** 2; r = R[(t0, dl > .05)]; r[0] += 1; r[1] += area; r[2].append(dl); r[3].append(dep); r[4].append(raw[28:40].hex())
for k, r in sorted(R.items(), key=lambda q: -q[1][1])[:14]: print('pic %x %-12s %3d sprites %8.0f k px  dl %.2f..%.2f depth %.0f..%.0f  bytes 36..39: %s' % (k[0], 'NOT parallel' if k[1] else 'parallel', r[0], r[1] / 1e3, min(r[2]), max(r[2]), min(r[3]), max(r[3]), collections.Counter(q[16:24] for q in r[4]).most_common(4)))
