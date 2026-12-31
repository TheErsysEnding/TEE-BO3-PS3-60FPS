"""dma.py fire|r20c: which transfers do the figure jobs make, and what would a small cache of 128 byte lines save?"""
import sys, bisect, collections, numpy as np
from sl import load
H = '@BO3@/build/wf1/attack_cache/sim/'
T = load('entity_offload_spu'); F = sorted({int(T[a][1].split(',')[-1], 16) for a in T if T[a][0] == 'brsl'})
fn = lambda a: F[bisect.bisect_right(F, a) - 1]
def read(s):
    d = np.fromfile(H + 'dma_%s.bin' % s, '<u4').reshape(-1, 8); J = []
    for r in d:
        if r[0] == 0xffff: J.append((int(r[1]), int(r[2]), []))
        elif J: J[-1][2].append(tuple(int(x) for x in r))
    return J
if __name__ == '__main__':
    for s in sys.argv[1:]:
        J = read(s); print('==', s, 'jobs', len(J), 'transfers', sum(len(j[2]) for j in J))
        by = collections.Counter(); sz = collections.Counter(); fnc = collections.Counter()
        for n, h, L in J:
            for c, l, ea, k, pc, r0, r1, cy in L: by[(c, 'get' if c in (0x40, 0xd0) else 'put')] += 1; sz[(hex(c), k)] += 1; fnc[(hex(c), hex(fn(pc)))] += 1
        print('by command', dict(by)); print('by function', [(k, v) for k, v in fnc.most_common(30)]); print('by size', [(k, v) for k, v in sz.most_common(20)])
