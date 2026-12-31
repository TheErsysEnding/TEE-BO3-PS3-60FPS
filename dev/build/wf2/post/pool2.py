"""pool2.py: which pixel programs of the pool are given the depth copy (code sampler)?  All techniques of all technique sets of the snapshot"""
import sys, struct, collections; A = sys.argv[1:]; sys.argv = ['x']
from snapfind import regions
S = A[0] if A else 'r20c'; R = regions(S)
def rd(a, n):
    for b, m, d, o in R:
        if b <= a and a + n <= b + m: return d[o + a - b:o + a - b + n]
    return None
def u(a, n=1):
    b = rd(a, 4 * n); return (None if n == 1 else (None,) * n) if b is None else struct.unpack('>I', b)[0] if n == 1 else struct.unpack('>%dI' % n, b)
def name(a, n=90): b = rd(a, n) or b''; return b.split(b'\0')[0].decode('latin1')
def pool(t):
    p, size, cnt, x, y, f = u(0x14f2780 + 24 * t, 6); free = set()
    while f and f >= p and f < p + size * cnt: free.add(f); f = u(f)
    return [p + size * i for i in range(cnt) if p + size * i not in free], size
def techs():
    """(technique set, index, technique, pass address) of all sets"""
    seen = set()
    for t in range(4, 12):
        L, size = pool(t); print('type', t, 'items', len(L), 'size %x' % size, name(u(L[0])) if L and u(L[0]) else '') if __name__ == '__main__' else None
if __name__ == '__main__':
    techs(); L, size = pool(6); x = [a for a in L if u(u(a)) and 'fx' in name(u(a))][:3]
    for a in x: print('material %x' % a, name(u(a)), ['%x' % v for v in u(a, 10)])
    ts = u(x[0] + 24); print('set %x' % ts, name(u(ts)), ['%x' % v for v in u(ts, 40)])
    for i in range(37):
        t = u(ts + 12 + 4 * i)
        if t:
            print('technique', i, '%x' % t, ['%x' % v for v in u(t, 14)]); pp = u(t + 8 + 8); print('   pixel program', name(u(pp)), ['%x' % v for v in u(pp, 4)]); ar = u(t + 8, 10)
            for q in ar:
                if q and q > 0x30000000 and q < 0x3a000000: print('     %x:' % q, ['%x' % v for v in u(q, 16)])
            break
