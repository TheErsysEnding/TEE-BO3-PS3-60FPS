"""under.py fn [n]: recorded own time (awake, ms per picture, fire and calm) of everything below one function of the main thread"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); sys.path.insert(0, '@BO3@/src'); a = sys.argv[1:]; sys.argv = ['x']
import prof, json, numpy as np
F = int(a[0], 16); N = int(a[1]) if len(a) > 1 else 30; D = {}
for name in ('v20_1', 'v20_0'):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); th = J['threads'].index('main'); pw = J.get('words', 14); R = prof.load(name, nt, pw); T = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(T)
    wt = T[:, 0] >> 31 != 0; T[:, 0] &= 0x7fffffff; S = collections.Counter(); I = collections.Counter(); tot = 0; sl = 0
    for row, w in zip(T, wt):
        c = prof.chain(row)
        if F not in c: continue
        if w: sl += 1; continue
        c = c[:c.index(F) + 1]; tot += 1; S[c[0]] += 1
        for x in set(c): I[x] += 1
    D[name] = {f: v * k for f, v in S.items()}, {f: v * k for f, v in I.items()}, tot * k, sl * k
f, c = D['v20_1'], D['v20_0']; print('%x: awake fire %.2f calm %.2f, asleep %.2f %.2f' % (F, f[2], c[2], f[3], c[3])); print('%-44s %8s %8s | %8s %8s' % ('function', 'own fire', 'calm', 'incl fire', 'calm'))
for x in sorted(f[0], key=lambda q: -f[0][q])[:N]: print('%-44s %8.3f %8.3f | %8.3f %8.3f' % (prof.nm(x) if hasattr(prof, 'nm') else '%x' % x, f[0].get(x, 0), c[0].get(x, 0), f[1].get(x, 0), c[1].get(x, 0)))
print('inclusive'); 
for x in sorted(f[1], key=lambda q: -f[1][q])[:N]: print('%-44s %8.3f %8.3f' % (prof.nm(x) if hasattr(prof, 'nm') else '%x' % x, f[1].get(x, 0), c[1].get(x, 0)))
