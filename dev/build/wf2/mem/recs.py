"""recs.py snap: finds the lists of the job fx_draw in a memory copy: 16 byte records (effect, address of the indices, first trail corner, first corner, trail count, count) by their index addresses"""
import sys, struct, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/fpload', '@BO3@/build/wf2/mem']
from snapmem import Snap
def find(name):
    S = Snap(name); P = [struct.unpack('>12I', bytes(S.rd(0x1b8da30 + 48 * i, 48))) for i in range(3)]; found = []
    for b, l, m, o in S.R:
        if b >= 0xc0000000: continue
        for c in range(0, l, 1 << 24):
            n = min(1 << 24, l - c) & ~15; W = np.frombuffer(bytes(m[o + c:o + c + n]), '>u4').reshape(-1, 4); a = W[:, 1]
            for k, p in enumerate(P):
                q = np.nonzero((a >= p[4]) & (a < p[4] + 2 * p[2]) & (a & 15 == p[4] & 15) & (W[:, 0] > 0x10000) & (W[:, 0] < 0x40000000) & (W[:, 3] & 0xffff < 200) & (W[:, 3] & 0xffff > 0))[0]
                found += [(b + c + 16 * int(i), k) + tuple(int(x) for x in W[i]) for i in q]
    return S, P, sorted(found)
if __name__ == '__main__':
    S, P, F = find(sys.argv[1]); print(len(F)); last = 0
    for a, k, e, ix, w2, w3 in F: print('%s%x pool %d effect %x index %5d corner %4d count %3d | %04x %04x' % ('' if a == last + 16 else '\n', a, k, e, (ix - P[k][4]) // 2, w2 & 0xffff, w3 & 0xffff, w2 >> 16, w3 >> 16)); last = a
