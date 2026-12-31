"""reads the memory snapshots without loading them: M = Snap('fire'); M.u(addr), M.f(addr), M.b(addr, n)"""
import json, mmap, os, struct
class Snap:
    def __init__(s, name):
        s.dir = '@BO3@/logs/snap/' + name; J = json.load(open(s.dir + '/snap.json')); s.J = J; s.R = []; files = {}
        for a, n, f, o in J['regions']:
            p = f if os.path.isabs(f) or ':' in f else os.path.join(s.dir, f)
            if p not in files: fh = open(p, 'rb'); files[p] = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
            s.R.append((int(a, 16), n, files[p], o))
    def b(s, a, n):
        for r, l, f, o in s.R:
            if r <= a and a + n <= r + l: return f[o + a - r:o + a - r + n]
        raise KeyError('%x+%x not in the snapshot' % (a, n))
    def u(s, a): return struct.unpack('>I', s.b(a, 4))[0]
    def i(s, a): return struct.unpack('>i', s.b(a, 4))[0]
    def f(s, a): return struct.unpack('>f', s.b(a, 4))[0]
    def us(s, a, n): return struct.unpack('>%dI' % n, s.b(a, 4 * n))
    def fs(s, a, n): return struct.unpack('>%df' % n, s.b(a, 4 * n))
    def has(s, a):
        return any(r <= a < r + l for r, l, f, o in s.R)
