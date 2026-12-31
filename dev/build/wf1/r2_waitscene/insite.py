"""insite.py site[,site] [depth] [n] [names]: what runs below one call site (address of the bl) on the main thread: the chain of 'depth' functions below it, fire / calm"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
S = [int(x, 16) + 4 for x in sys.argv[1].split(',')]; D = int(sys.argv[2]) if len(sys.argv) > 2 else 3; N = int(sys.argv[3]) if len(sys.argv) > 3 else 40; O = collections.defaultdict(lambda: [0, 0, 0, 0]); NM = sys.argv[4].split(',') if len(sys.argv) > 4 else ('v20_1', 'v20_0')
for q, name in enumerate(NM):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw); th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(M)
    for r in M:
        pc = int(r[0]) & 0x7fffffff; w = [prof.back(int(x)) for x in r[1:] if x]; h = [i for i, x in enumerate(w) if x in S]
        if not h: continue
        i = h[-1]; L = [prof.nm(prof.fstart(pc))[:30]] + [prof.nm(prof.fstart(x - 4))[:30] for x in w[:i]]
        O[' > '.join(L[::-1][:D])][q + 2 * (int(r[0]) >> 31)] += k
print('awake fire, calm; asleep fire, calm; sum %s' % ' '.join('%.2f' % sum(o[i] for o in O.values()) for i in range(4)))
for x, o in sorted(O.items(), key=lambda t: -sum(t[1]))[:N]: print('  %5.3f %5.3f  %5.3f %5.3f  %s' % (*o, x))
