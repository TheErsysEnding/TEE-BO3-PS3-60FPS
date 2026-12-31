"""snap.py: memory of the snapshots with PPE memory (r20, fire): rd(addr, n), W(addr, n words)"""
import json, struct
class Snap:
    def __init__(s, name='r20'):
        J = json.load(open('@BO3@/logs/snap/%s/snap.json' % name)); s.f = open('@BO3@/logs/snap/%s/mem.bin' % name, 'rb'); r = J['regions']; r = eval(r) if isinstance(r, str) else r; s.R = [(int(a, 16), n, o) for a, n, _, o in r]
    def rd(s, a, n):
        for b, l, o in s.R:
            if b <= a and a + n <= b + l: s.f.seek(o + a - b); return s.f.read(n)
        raise KeyError('%x' % a)
    def W(s, a, n): return struct.unpack('>%dI' % n, s.rd(a, 4 * n))
    def dump(s, a, n):
        for i in range(0, n, 8): print('%x' % (a + 4 * i), ' '.join('%08x' % w for w in s.W(a + 4 * i, min(8, n - i))))
if __name__ == '__main__':
    import sys
    S = Snap(sys.argv[1])
    for x in sys.argv[2:]: a, n = x.split(':'); S.dump(int(a, 16), int(n, 0)); print()
