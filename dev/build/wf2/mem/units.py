"""units.py record step : per texture unit which kinds of texture are bound (draws), and how many draws bind a unit that the program does not read"""
import sys, collections; A = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/mem')
from tex import *
z, R = load(A[0]); m = Mem(A[0]); st = z['step']; kind = z['kind']; idx = z['idx']
for s in [int(x) for x in A[1:]]:
    T = collections.defaultdict(collections.Counter); I = collections.defaultdict(collections.Counter); nd = ni = 0; sm = collections.Counter(); smi = collections.Counter(); nt = nti = 0
    for n in np.nonzero(st == s)[0]:
        if kind[n] in (0, 9): continue
        r = R[n]; U, k = fpunits(m, int(r[0x8e4 >> 2]))
        if U is None: continue
        nd += 1; ni += idx[n]; c = 0
        for u, q in U.items():
            d = desc(r, u); s1 = '%s%s %dx%d %s' % (d['fmt'], ' CUBE' if d['cube'] else ' 3D' if d['dim'] == 3 else '', d['w'], d['h'], ('%s an%d' % (d['min'], d['aniso']))); T[u][s1] += 1; I[u][s1] += idx[n]; nt += q; nti += q * idx[n]
            if d['w'] <= 8 and d['h'] <= 8: c += 1
        sm[c] += 1; smi[c] += idx[n]
    print('== step', s, NAMES[s], nd, 'draws', ni, 'indices; texture reads per program %.2f (by indices %.2f); tiny textures (<=8x8) per draw' % (nt / nd, nti / ni), dict(sm), 'by indices', {k: round(v / ni, 3) for k, v in smi.items()})
    for u in sorted(T): print('  unit %2d: %4d draws ' % (u, sum(T[u].values())), '; '.join('%s: %d (%.0f%%)' % (k, v, 100 * I[u][k] / ni) for k, v in T[u].most_common(9)))
