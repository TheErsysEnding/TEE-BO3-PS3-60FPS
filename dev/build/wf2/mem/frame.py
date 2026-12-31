"""frame.py record : reads a recorded picture (hf0, hf1, frame1) once and stores one row per draw / clear with the whole register file of the chip
at that moment: <record>.npz (step, kind, prim, indices, parts, address, vertex program list) + <record>_reg.npy (rows x 2048 words, use mmap)"""
import sys, os, struct, mmap, collections, json
import numpy as np
sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
D = '@BO3@/build/wf2/mem/'
NAMES = [n for a, n in json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']]
def path(name): return '@BO3@/logs/snap/%s/frame.cmd' % name if name.startswith('frame') else '@BO3@/logs/zm6/%s.cmd' % name
class Mem:
    def __init__(s, name):
        s.f = open(path(name), 'rb'); s.d = mmap.mmap(s.f.fileno(), 0, access=mmap.ACCESS_READ); s.h = struct.unpack_from('>16I', s.d); o = 64; s.R = []; n = len(s.d)
        while o + 8 <= n: a, l = struct.unpack_from('>2I', s.d, o); s.R.append((a, min(l, n - o - 8), o + 8)); o += 8 + l
        s.base = s.h[4]
    def u(s, a):
        for b, l, o in s.R:
            if b <= a and a + 4 <= b + l: return struct.unpack_from('>I', s.d, o + a - b)[0]
        return None
    def b(s, a, n):
        for b, l, o in s.R:
            if b <= a and a + n <= b + l: return s.d[o + a - b:o + a - b + n]
        return None
    def words(s, a, n): return struct.unpack('>%dI' % n, s.b(a, 4 * n))
def walk(m, start, maxn=4000000):
    a = start; ret = []; n = 0; u = m.u
    while n < maxn:
        n += 1; w = u(a)
        if w is None: yield a, 'MISSING', []; return
        if w & 0xe0000003 == 0x20000000:
            t = m.base + (w & 0x1ffffffc)
            if t == a: yield a, 'WAITS', []; return
            a = t; continue
        if w & 3 == 1: a = m.base + (w & 0xfffffffc); continue
        if w & 3 == 2:
            t = m.base + (w & 0x1ffffffc)
            if u(t) is None: yield a, 0x20000, [t]; a += 4; continue
            yield a, 0x20001, [t]; ret.append(a + 4); a = t; continue
        if w == 0x20000:
            if not ret: yield a, 'RETURN?', []; return
            a = ret.pop(); continue
        c = w >> 18 & 0x7ff; me = w & 0xfffc
        if not c: a += 4; continue
        b = m.b(a + 4, 4 * c); V = struct.unpack('>%dI' % c, b) if b else (0,) * c
        yield a, me | (0x10000 if w & 0x40000000 else 0), V; a += 4 + 4 * c
def starts(m):
    base, slot = m.h[14], m.h[15]; ng = len(NAMES); want = 0x01000000 | (base + slot * 2 * ng + 2) << 4; H = []; pat = struct.pack('>II', 0x00041800, want)
    for b, l, o in m.R:
        k = m.d.find(pat, o, o + l)
        while k >= 0: H.append(b + k - o); k = m.d.find(pat, k + 1, o + l)
    return H
def rows(m, start):
    base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; G = np.zeros(2048, np.uint32); prim = 0; ad = 0; idx = 0; parts = 0; first = 0; ext = 0; kind = 0; out = []; regs = []; maxi = 0; ln = 0
    for a, me, V in walk(m, start):
        if isinstance(me, str): print('end', hex(a), me); break
        if me >= 0x20000: ext = V[0]; continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3 or k == 1: print('picture ends at', hex(a)); break
                else: st.append(k >> 1)
                continue
        if me >= 0x2000: continue
        for i, v in enumerate(V):
            x = me if non else me + 4 * i
            if x >= 0x2000: break
            if x == 0x1808:
                if v: prim = v; ad = a; idx = parts = 0; kind = 0; first = None; maxi = 0; ln = len(out)
                else: out.append((st[-1] if st else 99, prim, idx, parts, ad, ext, kind, first or 0)); regs.append(G.copy())
            elif x in (0x1814, 0x1824): idx += (v >> 24) + 1; parts += 1; kind = 1 if x == 0x1824 else 2; first = v & 0xffffff if first is None else first
            elif x == 0x1818: kind = 3
            G[x >> 2] = v
            if x == 0x1d94: out.append((st[-1] if st else 99, 0, 0, 0, a, ext, 9, v)); regs.append(G.copy())
    return out, regs
def load(name):
    z = np.load(D + name + '.npz'); return z, np.load(D + name + '_reg.npy', mmap_mode='r')
if __name__ == '__main__':
    name = sys.argv[1]; m = Mem(name); print([hex(x) for x in m.h], [(hex(a), hex(l)) for a, l, o in m.R]); H = starts(m); best = None
    for s in H:
        r = rows(m, s); print(hex(s), len(r[0]))
        if best is None or len(r[0]) > len(best[0]): best = r
    o, g = best; A = np.array(o, dtype=np.int64); np.savez(D + name + '.npz', step=A[:, 0], prim=A[:, 1], idx=A[:, 2], parts=A[:, 3], addr=A[:, 4], vp=A[:, 5], kind=A[:, 6], first=A[:, 7]); R = np.array(g, dtype=np.uint32); np.save(D + name + '_reg.npy', R); print(R.shape)
