"""masks.py rec..: 2D draws that write the stencil (masks): colour of their corners, alpha test, blending. Question: may a mask get the alpha test 'greater than 0'?"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
for rec in sys.argv[1:]:
    m = Mem(rec); base, slot = m.h[14], m.h[15]; G = {}; st = set(); cur = None; n = 0; W = {}
    for h in starts(m)[:3]:
        n = 0
        for a, me, V in walk(m, h):
            if isinstance(me, str): break
            k = me & 0xffff; ni = me >> 16 & 1
            if me == 0x20001: continue
            if k == 0x1800:
                q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
                if 0 <= q < 96: (st.discard if q & 1 else st.add)(q >> 1)
                continue
            if k == 0x1efc: continue
            for i, v in enumerate(V):
                x = k if ni else k + 4 * i
                if 2 in st and x in (0x304, 0x308, 0x30c, 0x310, 0x314, 0x318): W.setdefault((x, v), [0, a])[0] += 1
                if x == 0x1808:
                    if v: cur = [v, []]
                    elif cur:
                        if 2 in st:
                            n += 1; mask = G.get(0x324, 0) == 0
                            if mask or len(sys.argv) == 2:
                                print('%s %3d at %x prim %d fp %x  blend %x %08x %08x  alpha test %x %x %x  mask %08x stencil %x op %x %x' % ('MASK' if mask else 'draw', n, a, cur[0], G.get(0x8e4, 0), G.get(0x310, 0), G.get(0x314, 0), G.get(0x318, 0), G.get(0x304, 0), G.get(0x308, 0), G.get(0x30c, 0), G.get(0x324, 0), G.get(0x328, 0), G.get(0x33c, 0), G.get(0x344, 0)))
                                if mask:
                                    for j in range(16):
                                        f = G.get(0x1740 + 4 * j, 0); o = G.get(0x1680 + 4 * j, 0)
                                        if f >> 4 & 15:
                                            s = f >> 8 & 255; L = []
                                            for c0, c in cur[1]:
                                                for z in range(min(c, 8)):
                                                    b = m.b((0x30000000 if o >> 31 else 0xc0000000) + (o & 0x7fffffff) + s * (c0 + z), 16); L.append(b.hex() if b else '-')
                                            print('       attribute %d format %x offset %x:' % (j, f, o), ' '.join(L[:4]))
                        cur = None
                elif x in (0x1824, 0x1814):
                    if cur: cur[1].append((v & 0xffffff, (v >> 24) + 1))
                else: G[x] = v
        if n: break
    print('==', rec, n, 'draws; writes in the 2D step:', ' '.join('%x=%x x%d' % (x, v, c[0]) for (x, v), c in sorted(W.items())))
