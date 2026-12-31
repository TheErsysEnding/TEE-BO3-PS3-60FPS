"""attrs.py record: per pixel program the interpolated inputs it reads (components), the 2D flag of each texture coordinate (0xb40 + 4 i) and the output mask of the vertex program (0x1ff4)"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
import fpdis
OPN = fpdis.OP; NS = fpdis.N; TX = {23, 24, 25, 47, 49, 51, 52, 53}
def inputs(b, cube):
    """{input number: set of components}, number of reads per input; b = program, cube = set of units with cube or 3D pictures"""
    o = 0; U = collections.defaultdict(set); n = collections.Counter(); C = 0
    while o + 16 <= len(b):
        w = [x >> 16 | (x & 0xffff) << 16 for x in struct.unpack_from('>4I', b, o)]; d, s = w[0], w[1:]; op = d >> 24 & 63; br = s[1] >> 31; o += 16; C += 1
        if any(v & 3 == 2 for v in s[:max(1, NS[op])]) and not br or br and s[0] & 3 == 2: o += 16
        if not br:
            m = [i for i in range(4) if d >> 9 + i & 1]
            for k in range(NS[op]):
                if s[k] & 3 != 1: continue
                sw = [s[k] >> 9 + 2 * i & 3 for i in range(4)]
                if op in TX and k == 0: use = [0, 1, 2] if (d >> 17 & 15) in cube else [0, 1]
                elif op in (5, 57, 36): use = [0, 1, 2]
                elif op == 6: use = [0, 1, 2, 3]
                elif op == 56: use = [0, 1]
                elif op in (26, 27, 28, 29, 34, 35, 59, 58) and not (op in (58, 59) and k == 0): use = [0]
                else: use = m
                if op == 24 and k == 0: use = use + [3]
                a = d >> 13 & 15; U[a] |= {sw[i] for i in use}; n[a] += 1
        if d & 1: break
    return U, n, C
if __name__ == '__main__':
    rec = sys.argv[1]; m = Mem(rec); z, R = load(rec); from tex import desc; T = collections.defaultdict(collections.Counter); EX = {}
    for i in np.nonzero((z['kind'] != 9) & np.isin(z['step'], [8, 9, 12, 14, 15, 16, 17, 18, 19, 20, 22, 31, 36, 41, 45, 46]))[0]:
        r = np.array(R[i]); p = int(r[0x8e4 >> 2]); s = int(z['step'][i]); b = None
        for k in (0x3000, 0x800, 0x200):
            b = m.b((m.h[5] if p & 3 == 1 else m.h[4]) + (p & ~3), k)
            if b: break
        if not b: T[s]['no program'] += 1; continue
        cube = {u for u in range(16) if (lambda q: q['cube'] or q['dim'] == 3)(desc(r, u))}; U, n, C = inputs(b, cube); T[s]['draws'] += 1; T[s]['idx'] += int(z['idx'][i]); mask = int(r[0x1ff4 >> 2]); have = set()
        for bit, a in ((0, 1), (1, 2), (4, 3), (12, 12), (13, 13)): have |= {a} if mask >> bit & 1 else set()
        for t in range(8): have |= {4 + t} if mask >> 14 + t & 1 else set()
        T[s]['outputs'] += len(have); T[s]['read'] += len([a for a in U if a in have]); T[s]['not read'] += len([a for a in have if a not in U]); T[s]['read but not in mask'] += len([a for a in U if a not in have and a not in (0, 14)])
        for a in U:
            if 4 <= a < 14:
                f = int(r[(0xb40 >> 2) + a - 4]) & 0x11; c = ''.join('xyzw'[q] for q in sorted(U[a])); T[s]['TEX reads .%s flag %x' % (c, f)] += 1
                if c in ('x', 'y', 'xy') and not f & 1: EX.setdefault((s, a - 4, c, f), (p, i))
            else: T[s]['%s .%s' % (fpdis.IN[a], ''.join('xyzw'[q] for q in sorted(U[a])))] += 1
    for s in sorted(T): print('== step', s, NAMES[s], ' | '.join('%s %d' % t for t in sorted(T[s].items(), key=lambda t: -t[1])))
    for k, v in sorted(EX.items()): print('2D possible but not set:', k, '%x row %d' % v)
