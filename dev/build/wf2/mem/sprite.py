"""sprite.py: vertices of the effect draws (step 36) of a recording, decoded; helper for the question of the empty sprite borders"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
def draws(rec, step=36):
    """list of dicts: n, addr, regs (copy), idx (vertex numbers), C (vertex constants)"""
    m = Mem(rec); base, slot = m.h[14], m.h[15]; G = {}; C = {}; st = set(); cur = None; n = 0; out = []
    for h in starts(m):
        for a, me, V in walk(m, h):
            if isinstance(me, str): break
            k = me & 0xffff; ni = me >> 16 & 1
            if me == 0x20001: continue
            if k == 0x1800:
                q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
                if 0 <= q < 96: (st.discard if q & 1 else st.add)(q >> 1)
                continue
            if k == 0x1efc:
                for i, v in enumerate(V[1:]): C[4 * V[0] + i] = v
                continue
            for i, v in enumerate(V):
                x = k if ni else k + 4 * i
                if x == 0x1808:
                    if v: cur = [v, []]
                    elif cur:
                        if step in st:
                            ib = G.get(0x181c, 0); it = G.get(0x1820, 0); ia = (ib & 0x7fffffff) + (0x30000000 if it & 1 else 0xc0000000); big = it >> 4 & 1; I = []
                            for c0, c in cur[1]:
                                b = m.b(ia + (2 if big else 4) * c0, (2 if big else 4) * c)
                                I += list(struct.unpack('>%d%s' % (c, 'H' if big else 'I'), b)) if b else [None] * c
                            out.append(dict(n=n, a=a, G=dict(G), I=I, C=dict(C), prim=cur[0])); n += 1
                        cur = None
                elif x == 0x1824:
                    if cur: cur[1].append((v & 0xffffff, (v >> 24) + 1))
                else: G[x] = v
        if n: break
    return m, out
def half(h):
    s = -1 if h >> 15 else 1; e = h >> 10 & 31; f = h & 1023
    return s * (f / 1024 * 2 ** -14 if e == 0 else (1 + f / 1024) * 2.0 ** (e - 15)) if e < 31 else float('nan')
def vert(m, G, i):
    r = {}; b0 = G.get(0x1738, 0); b1 = G.get(0x173c, 0)
    for j in range(16):
        f = G.get(0x1740 + 4 * j, 0); o = G.get(0x1680 + 4 * j, 0); t, s, st = f & 15, f >> 4 & 15, f >> 8 & 255
        if not s: continue
        ad = (0x30000000 if o >> 31 else 0xc0000000) + (((o & 0x7fffffff) + (b0 & 0xfffffff)) & 0x1fffffff) + st * (i + b1); n = {1: 2, 2: 4, 3: 2, 4: 1, 5: 2, 6: 4, 7: 1}[t] * s; b = m.b(ad, n)
        if b is None: r[j] = 'missing %x' % ad; continue
        r[j] = struct.unpack('>%df' % s, b) if t == 2 else tuple(half(x) for x in struct.unpack('>%dH' % s, b)) if t == 3 else tuple(b) if t in (4, 7) else tuple(x / 32767 for x in struct.unpack('>%dh' % s, b)) if t == 1 else struct.unpack('>%dh' % s, b) if t == 5 else b.hex()
    return r
if __name__ == '__main__':
    m, D = draws(sys.argv[1]); want = [int(x) for x in sys.argv[2:]]
    for d in D:
        if want and d['n'] not in want: continue
        G = d['G']; print('draw', d['n'], 'at %x' % d['a'], 'prim', d['prim'], 'indices', len(d['I']), d['I'][:12], ' formats', ' '.join('%d:%x@%x' % (j, G.get(0x1740 + 4 * j, 0), G.get(0x1680 + 4 * j, 0)) for j in range(16) if G.get(0x1740 + 4 * j, 0) >> 4 & 15), 'base %x %x' % (G.get(0x1738, 0), G.get(0x173c, 0)))
        for i in sorted(set(d['I']))[:8]:
            v = vert(m, G, i); print('   ', i, ' '.join('%d:%s' % (j, '(' + ' '.join('%.4g' % x if isinstance(x, float) else str(x) for x in q) + ')' if isinstance(q, tuple) else q) for j, q in v.items()))
