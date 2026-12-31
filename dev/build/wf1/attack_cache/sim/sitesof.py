"""sitesof.py fn [min]: samples of the main thread by call site inside one function, in address order: fire / calm, asleep in brackets, and the function called there"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
f = int(sys.argv[1], 16); mn = float(sys.argv[2]) if len(sys.argv) > 2 else .04; e = prof.E.fend(f); O = {}
for q, name in enumerate(('v20_1', 'v20_0')):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw); th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(M)
    for r in M:
        s = r[0] >> 31 != 0; pc = int(r[0]) & 0x7fffffff; A = [pc, prof.back(int(r[1]))] + [prof.back(int(x)) for x in r[2:] if x]
        a = next((x for x in A if f <= x < e), None)
        if a is None: continue
        a = a if a == pc else a - 4 if (prof.E.u(a - 4) >> 26) == 18 or True else a
        o = O.setdefault(a, [0, 0, 0, 0]); o[2 * q] += k; o[2 * q + 1] += k * s
tot = [sum(o[i] for o in O.values()) for i in range(4)]; print('%x total fire %.2f (%.2f) calm %.2f (%.2f)' % ((f,) + tuple(tot)))
for a in sorted(O):
    o = O[a]
    if max(o[0], o[2]) < mn: continue
    w = prof.E.u(a); t = a + (((w & 0x3fffffc) ^ 0x2000000) - 0x2000000) if w >> 26 == 18 else 0
    print('  %x  %5.2f (%.2f)  %5.2f (%.2f)  %s' % ((a,) + tuple(o) + (prof.nm(t) if t else 'own',)))
