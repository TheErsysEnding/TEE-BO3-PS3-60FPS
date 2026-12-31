"""mainself.py [thread] [n]: own time and inclusive time of the functions of a thread, fire (v20_1) and calm (v20_0) next to each other, ms per picture, only awake samples"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); sys.path.insert(0, '@BO3@/src'); a = sys.argv[1:]; sys.argv = ['x']
import prof, json, numpy as np
tn = a[0] if a else 'main'; N = int(a[1]) if len(a) > 1 else 40; want = [int(x, 16) for x in a[2].split(',')] if len(a) > 2 else None; D = {}
for name in ('v20_1', 'v20_0'):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); th = J['threads'].index(tn); pw = J.get('words', 14); R = prof.load(name, nt, pw); T = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(T)
    wt = T[:, 0] >> 31 != 0; T[:, 0] &= 0x7fffffff; S = collections.Counter(); I = collections.Counter(); W = 0
    for row, w in zip(T, wt):
        c = prof.chain(row)
        if w: W += 1
        else: S[c[0]] += 1
        if not w:
            for f in set(c): I[f] += 1
    D[name] = (S, I, k, W * k, sum(S.values()) * k)
A, B = D['v20_1'], D['v20_0']; print(tn, 'awake fire %.2f calm %.2f, asleep %.2f %.2f' % (A[4], B[4], A[3], B[3]))
fs = want or [f for f, v in A[0].most_common(N)]
print('%-44s %8s %8s | %8s %8s' % ('function', 'own fire', 'calm', 'incl fire', 'calm'))
for f in fs: print('%-44s %8.3f %8.3f | %8.3f %8.3f' % (prof.nm(f)[:44], A[0][f] * A[2], B[0][f] * B[2], A[1][f] * A[2], B[1][f] * B[2]))
