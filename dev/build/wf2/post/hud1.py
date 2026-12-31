import sys
from hudwalk import *
import numpy as np, collections
sn, s0 = (ARG + ['fire', '3000ce8c'])[:2] if len(ARG) > 1 else ('fire', '3000ce8c'); m = S(sn); D = draws(m, int(s0, 16), 160)
f = lambda x: struct.unpack('>f', struct.pack('>I', x))[0]
T = {1: ('>i2', 32767.), 2: ('>f4', 1.), 3: ('>f2', 1.), 4: ('u1', 255.), 5: ('>i2', 1.), 7: ('u1', 1.)}
def mem(m, o): return (0xc0000000 if not o >> 31 else 0x30000000) + (o & 0x7fffffff)
def verts(m, G, x):
    """indices and attributes of a draw"""
    I = []; bo = G.get(0x1738, 0)
    for k, v in x['ptr']:
        n = (v >> 24) + 1; f0 = v & 0xffffff
        if k == 0x1814: I += list(range(f0, f0 + n))
        else:
            ia = G[0x181c]; loc = G[0x1820]; ty = loc >> 4 & 15; ad = (0xc0000000 if loc & 1 == 0 else 0x30000000) + ia; sz = 2 if ty else 4; z = m.arr(ad + f0 * sz, n, '>u2' if ty else '>u4'); I += [int(q) for q in z] if z is not None else []
    A = {}
    for i in range(16):
        w = G.get(0x1740 + 4 * i, 2); sz = w >> 4 & 15; ty = w & 7; st = w >> 8 & 255
        if not sz: continue
        if not I: break
        lo, hi = min(I), max(I); o = G.get(0x1680 + 4 * i, 0); base = mem(m, o)
        if ty == 6: A[i] = None; continue
        dt, sc = T[ty]; z = np.zeros((len(I), sz)); ok = True
        for q, j in enumerate(I):
            r = m.arr(base + (j + G.get(0x173c, 0)) * st, sz, dt)
            if r is None: ok = False; break
            z[q] = r / sc
        A[i] = z if ok else None
    return I, A
if __name__ == '__main__':
    n = 0
    for a, k, G, x in D:
        if k != 'DRAW': print('%x %s' % (a, k)); continue
        n += 1
        if G.get(0x210) not in (0x2900000, 0x23b0000, 0x6e0000): continue
        I, A = verts(m, G, x); C = x['C']; M4 = [[round(f(C.get((372 + r) * 4 + c, 0)), 5) for c in range(4)] for r in range(8)]
        print('%2d %x T %x FP %x bl %x %x/%x M %x st %x at %x prim %d n %d vb %x %s | tex %s | sc %d,%d %dx%d' % (n, a, G[0x210], G[0x8e4], G.get(0x310, 0), G.get(0x314, 0), G.get(0x318, 0), G.get(0x324, 0), G.get(0x328, 0), G.get(0x304, 0), G.get(0x1808, 0), x['n'], G.get(0x1680, 0), {i: ('%x' % G.get(0x1740 + 4 * i, 0)) for i in A}, [tex(G, i) for i in range(16) if tex(G, i)], G.get(0x8c0, 0) & 0xffff, G.get(0x8c4, 0) & 0xffff, G.get(0x8c0, 0) >> 16, G.get(0x8c4, 0) >> 16))
        if n <= 14:
            for i, z in A.items(): print('      attr', i, 'none' if z is None else np.round(z[:4], 3).tolist())
            print('      ', M4[:4], M4[4:])
