"""order.py function [least ms]: the calls of one function on main in PROGRAM ORDER, awake and asleep ms per picture, fire (v20_1) and calm (v20_0): shows what stands in front of which wait"""
import sys, os, collections; os.environ.setdefault('BUILD', 'bo3zmt34m'); sys.path.insert(0, '@BO3@/src'); a = sys.argv[1:]; sys.argv = ['x']
import prof, json, numpy as np
F = [int(x, 16) for x in a[0].split(',')]; mn = float(a[1]) if len(a) > 1 else 0.02; D = {}; TN = a[2] if len(a) > 2 else 'main'
for name in ('v20_1', 'v20_0'):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); th = J['threads'].index(TN); pw = J.get('words', 14); R = prof.load(name, nt, pw); T = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(T)
    wt = T[:, 0] >> 31 != 0; T[:, 0] &= 0x7fffffff; C = collections.defaultdict(lambda: [0, 0, collections.Counter()])
    for row, w in zip(T, wt):
        pc, lr, *st = [int(x) for x in row]; q = [pc, prof.back(lr)] + [prof.back(x) for x in st if x]; c = [prof.fstart(pc)] + [prof.fstart(x - 4) if x else 0 for x in q[1:]]
        for f in F:
            i = next((i for i in range(len(c) - 1, -1, -1) if c[i] == f), None)
            if i is None: continue
            y = C[(f, q[i] - 4 if i else pc)]; y[int(w)] += k
            if i: y[2][c[i - 1]] += 1
    D[name] = C
for f in F:
    ks = sorted({k for n in D for k in D[n] if k[0] == f}); own = [0, 0]; tot = [0, 0]
    print('%s   (awake fire | calm, asleep fire | calm; running sum awake)' % prof.nm(f))
    for key in ks:
        A, B = D['v20_1'].get(key, [0, 0, {}]), D['v20_0'].get(key, [0, 0, {}]); t = A[2] or B[2]; tot[0] += A[0]; tot[1] += B[0]
        if max(A[0] + A[1], B[0] + B[1]) >= mn: print('  %x  %6.2f | %5.2f   %5.2f | %5.2f   sum %6.2f | %5.2f  %s' % (key[1], A[0], B[0], A[1], B[1], tot[0], tot[1], prof.nm(max(t, key=t.get)) if t else ''))
