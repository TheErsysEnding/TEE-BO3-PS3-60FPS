"""sumdiff.py snap list: the finished list of both pictures of a snapshot, cut into the groups of the command sum: which groups are different"""
import sys, collections
from pr import *
M64 = (1 << 64) - 1
def walk(s, h):
    a = h + 128; out = []
    for _ in range(60000):
        w = r32(s, a)[0]
        if w & 0xe0000003 == 0x20000000:
            a = 0x30000000 + (w & 0x1ffffffc)
            if a == h + 16: return out
            continue
        if w & 3 == 2: out.append((a, 'call', [0x30000000 + (w & 0x1ffffffc)])); a += 4; continue
        if not w: a += 4; continue
        n = w >> 18 & 0x7ff; out.append((a, '%x' % (w & 0xfffc), [w] + list(r32(s, a + 4, n)) if n else [w])); a += 4 + 4 * n
def groups(o, pool):
    G = []; g = []
    for a, m, v in o:
        if m == '1efc' and v[1] == 376: G.append(g); g = []
        if m == '1efc' and v[1] not in range(372, 380) and v[1] != 392: v = v[:2]
        if m == 'call' and v[0] - pool < 0x402000 and v[0] >= pool: v = ['bones']; g[0] = (g[0][0], g[0][1], ['eye']) 
        g.append((a, m, v))
    return G + [g]
if __name__ == '__main__':
    s, L = sys.argv[1], int(sys.argv[2]); X = []
    for d in (0x1997400, 0x1a8ac80):
        h = r32(s, d + 0xda2d0 + 128 + 48 * L + 20)[0]; X.append(groups(walk(s, h), r32(s, d + 0xca508)[0]))
    key = lambda g: tuple((m, tuple(v)) for a, m, v in g); C = [collections.Counter(key(g) for g in x) for x in X]; print(s, L, [len(x) for x in X], 'groups; only in one of them', [sum((C[i] - C[1 - i]).values()) for i in (0, 1)])
    for i in (0, 1):
        for g in X[i]:
            if (C[i] - C[1 - i])[key(g)]: print('  block', i, 'group at %x' % g[0][0]); print('\n'.join('      %x %s %s' % (a, m, ' '.join('%x' % y if isinstance(y, int) else y for y in v[:14])) for a, m, v in g[:30]))
