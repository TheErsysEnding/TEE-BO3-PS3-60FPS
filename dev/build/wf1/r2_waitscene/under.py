"""under.py fn [n]: own time of the functions below fn on the main thread, fire / calm"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
f = int(sys.argv[1], 16); O = collections.defaultdict(lambda: [0, 0])
for q, name in enumerate(('v20_1', 'v20_0')):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw); th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(M)
    for r in M:
        if r[0] >> 31: continue
        c = prof.chain(r)
        if f in c: O[c[0]][q] += k
print('%x awake fire %.2f calm %.2f' % (f, sum(o[0] for o in O.values()), sum(o[1] for o in O.values())))
for x, o in sorted(O.items(), key=lambda t: -t[1][0])[:int(sys.argv[2]) if len(sys.argv) > 2 else 40]: print('  %5.3f  %5.3f  %s' % (o[0], o[1], prof.nm(x)))
