"""callers.py fn [n]: who calls fn on the main thread (chain of 5), awake, fire / calm"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
F = [int(x, 16) for x in sys.argv[1].split(',')]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 6; O = {f: collections.defaultdict(lambda: [0, 0]) for f in F}
for q, name in enumerate(('v20_1', 'v20_0')):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw); th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(M)
    for r in M:
        if r[0] >> 31: continue
        c = prof.chain(r)
        if c[0] in O: O[c[0]][' < '.join('%x' % x for x in c[1:7])][q] += k
for f in F:
    print('%s  %.3f %.3f' % (prof.nm(f), sum(o[0] for o in O[f].values()), sum(o[1] for o in O[f].values())))
    for x, o in sorted(O[f].items(), key=lambda t: -sum(t[1]))[:N]: print('    %5.3f %5.3f  %s' % (*o, x))
