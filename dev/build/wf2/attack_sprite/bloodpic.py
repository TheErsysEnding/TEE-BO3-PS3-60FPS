"""bloodpic.py rec: draws of the effect step of a recorded picture with the material(s) that own the first picture, their elements' flags (= the marks the job must write) and the marks of the material"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, struct, pickle, collections; REC = sys.argv[1]; sys.argv = ['x', 'new', 'fire']
from tabchk import *
S = Snap('fire'); u = S.u32; M = collections.defaultdict(set); EF = collections.defaultdict(collections.Counter); PM = collections.defaultdict(set)
for e, nm, j, ms in elements(S):
    b = S.rd(e, 0x21c); fl = b[0xbc]; fade = struct.unpack_from('>f', b, 0x1f0)[0]; k = b[0xc8]
    for mt in ms:
        if S.ok(mt, 40):
            EF[mt]['%02x%s' % (fl, '' if fade else ' hard')] += 1
            for im in pictures(S, mt):
                if S.ok(im, 56): M[u(im + 4) & 0x0fffffff].add(im); PM[u(im + 4) & 0x0fffffff].add(mt)
L = {m: (w, o, b) for m, n, a, w, o, b, same in pickle.load(open('@BO3@/build/wf2/attack_fx/x/live2.pkl', 'rb'))}
sys.argv = ['x', REC]; from sprite import draws
m, D = draws(REC); T = collections.Counter()
for d in D:
    G = d['G']; t = G.get(0x1a00, 0) & 0x0fffffff; n = len(d['I']) // 3
    print('%4d tri  %-34s' % (n, '/'.join(sorted(S.cs(u(im), 40) for im in M.get(t, ()))) or '%x' % t), ' | '.join('%s marks %s flags %s' % (S.cs(u(x), 60)[-30:], L.get(x), dict(EF[x])) for x in list(PM.get(t, ()))[:4])[:330])
