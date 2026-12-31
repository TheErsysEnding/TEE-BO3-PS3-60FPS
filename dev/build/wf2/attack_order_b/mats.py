"""mats.py rec...: constants 372..379 and view state of all skinned draws per step"""
import sys, struct, collections; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/order'); import rd; from rd import D
import numpy as np
f32 = lambda a: np.frombuffer(np.asarray(a).astype('>u4').tobytes(), '>f4').reshape(np.asarray(a).shape)
for rec in ARG:
    m, L = rd.load(rec); L = [d for d in L if isinstance(d, D)]; print('=====', rec, len(L))
    for st in sorted({d.step for d in L}):
        S = [d for d in L if d.step == st and (d.G.get(0x1740 + 56, 2) >> 4 & 15) > 0]
        if not S: continue
        print('step', st, 'skinned draws', len(S), 'of', sum(d.step == st for d in L))
        for nm, a, b in (('372..375', 372, 376), ('376..378', 376, 379), ('379', 379, 380)):
            K = collections.Counter(d.C[a:b].tobytes() for d in S)
            for k, n in K.most_common(4): q = np.frombuffer(k, S[0].C.dtype).reshape(-1, 4); print('  %s x%d' % (nm, n), [['%.7g' % v for v in r] for r in f32(q).tolist()])
            if len(K) > 4: print('   ...', len(K), 'different')
        for r in (0x1830, 0x183c, 0x394, 0x398, 0x1740, 0x1778, 0x177c, 0x1ff0, 0x1820): print('   ', hex(r), collections.Counter(hex(d.G.get(r, 0)) for d in S).most_common(5))
