"""vfmt.py rec steps: vertex attributes of the draws (stream address, offset, type, stride), weighted by indices"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
TY = {1: 's16n', 2: 'f32', 3: 'f16', 4: 'u8n', 5: 's16', 6: 'cmp', 7: 'u8'}
SZ = {1: 2, 2: 4, 3: 2, 4: 1, 5: 2, 6: 4, 7: 1}
def attrs(r):
    o = []
    for i in range(16):
        f = int(r[(0x1740 >> 2) + i]); n = f >> 4 & 15
        if not n: continue
        a = int(r[(0x1680 >> 2) + i]); o.append((i, TY[f & 15], n, f >> 8 & 255, f >> 16, 'main' if a >> 31 else 'chip', a & 0x7fffffff))
    return o
if __name__ == '__main__':
    rec = sys.argv[1]; m = Mem(rec); z, R = load(rec)
    for s in map(int, sys.argv[2].split(',')):
        C = collections.Counter(); N = collections.Counter(); EX = {}
        for i in np.nonzero(z['step'] == s)[0]:
            if z['kind'][i] == 9: continue
            A = attrs(R[i]); base = {}
            for a in A: base.setdefault((a[3], a[5]), []).append(a)
            mask = int(R[i][0x1ff0 >> 2]); key = tuple((a[0], a[1], a[2], a[3], a[5], a[6] - min(x[6] for x in A if x[3] == a[3] and x[5] == a[5]), mask >> a[0] & 1) for a in A)
            C[key] += int(z['idx'][i]); N[key] += 1; EX.setdefault(key, (hex(int(z['addr'][i])), int(R[i][0x173c >> 2]), int(R[i][0x1738 >> 2])))
        print('== step', s)
        for k, v in C.most_common(5): print('  %7d indices %4d draws base index %s, offset %x  | %s' % (v, N[k], EX[k][1], EX[k][2], ' '.join('%d:%s%d%s/%d@%s+%d' % (a[0], a[1], a[2], '' if a[6] else '(unused)', a[3], a[4], a[5]) for a in k)))
