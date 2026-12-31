"""hudsnap.py snap..: the 2D draws (quads with x, y as float) that lie in the command memory of a snapshot of the running game: size on the screen, colour, program, texture, blending"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/fpload')
import numpy as np
from snapmem import Snap
for name in sys.argv[1:]:
    S = Snap(name); reg = [(hex(a), hex(n)) for a, n, m, o in S.R]; print('==', name, reg[:14]); G = {}; tot = {}
    lo, hi = 0x30000000, 0x30100000; W = np.frombuffer(S.rd(lo, hi - lo), '>u4'); i = 0; n = len(W); k = 0; bad = 0; rows = []
    while i < n - 40:
        w = int(W[i])
        if w & 0xa0030003 or not 0 < (w >> 18 & 0x7ff) < 600 or not 0x100 <= (w & 0xfffc) < 0x2000: i += 1; continue
        c = w >> 18 & 0x7ff; me = w & 0xfffc; ni = w >> 30 & 1
        for j in range(c):
            x = me if ni else me + 4 * j; v = int(W[i + 1 + j])
            if x == 0x1808 and v == 8: G['q'] = []
            elif x in (0x1814, 0x1824) and 'q' in G: G['q'].append((v & 0xffffff, (v >> 24) + 1, x))
            elif x == 0x1808 and v == 0 and 'q' in G:
                f, o = G.get(0x1740, 0), G.get(0x1680, 0); q = G.pop('q'); s = f >> 8 & 255
                if f & 0xff == 0x42 and s:
                    p = []; col = set()
                    for c0, m, t in q:
                        for z in range(c0, c0 + min(m, 256)):
                            a = 0x30000000 + (o & 0x7fffffff) + s * z
                            if t == 0x1824:
                                ia = 0x30000000 + G.get(0x181c, 0) + 2 * z
                                if not S.ok(ia, 2): continue
                                a = 0x30000000 + (o & 0x7fffffff) + s * S.u16(ia)
                            if S.ok(a, s): b = S.rd(a, s); p.append(struct.unpack('>4f', b[:16])); col.add(b[16:20].hex())
                    if p:
                        x0, x1, y0, y1 = min(z[0] for z in p), max(z[0] for z in p), min(z[1] for z in p), max(z[1] for z in p); area = 0
                        for z in range(0, len(p) - 3, 4): u = p[z:z + 4]; area += (max(t[0] for t in u) - min(t[0] for t in u)) * (max(t[1] for t in u) - min(t[1] for t in u))
                        rows.append((0x30000000 + 4 * i, len(p) // 4, x0, x1, y0, y1, area, G.get(0x8e4, 0), G.get(0x310, 0), G.get(0x314, 0), G.get(0x324, 0), G.get(0x210, 0), G.get(0x1a00, 0), G.get(0x1a18, 0), sorted(col)[:3]))
            else: G[x] = v
        i += c + 1
    print(len(rows), 'draws'); seen = set()
    for r in sorted(rows, key=lambda r: -r[6])[:40]: print('%x quads %3d x %7.0f..%-7.0f y %7.0f..%-7.0f area %9.0f fp %8x blend %x %08x mask %x target %x tex %x %x col %s' % r)
