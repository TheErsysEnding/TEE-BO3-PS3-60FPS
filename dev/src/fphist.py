"""fphist.py record step: which instructions the pixel programs of a step consist of (mean per program, weighted by draw calls), precision and pairing"""
import sys, collections; A = sys.argv[1:]; sys.argv = ['x', A[0]]; sys.path.insert(0, '@BO3@/src')
from fpstat import *; from fpopt import parse
st = [int(x) for x in A[1:]] or [15, 16, 17, 18]; m = Mem(A[0]); H = collections.defaultdict(collections.Counter); W = collections.Counter(); X = collections.defaultdict(collections.Counter)
for s, a, ct, nd, nv, b in fps(m, st):
    if not b: continue
    P = parse(b); W[s] += nv
    for i in P:
        H[s][i.op] += nv; X[s]['half' if i.half else 'full'] += nv; X[s]['prec%d' % i.prec] += nv; X[s]['konst'] += nv * (i.c is not None); X[s]['breite%d' % bin(i.mask).count('1')] += nv; X[s]['cc'] += nv * i.cc
for s in st: n = W[s]; print('Schritt', s, 'Befehle %.1f' % (sum(H[s].values()) / n), ' '.join('%s %.1f' % (k, v / n) for k, v in H[s].most_common(24))); print('     ', ' '.join('%s %.1f' % (k, v / n) for k, v in sorted(X[s].items())))
