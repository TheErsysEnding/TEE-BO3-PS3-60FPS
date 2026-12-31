"""tree.py fn [min] [depth] [names]: tree of calls below fn on the main thread by function, awake ms per picture, fire / calm (own time behind it)"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
f = int(sys.argv[1], 16); mn = float(sys.argv[2]) if len(sys.argv) > 2 else .02; dp = int(sys.argv[3]) if len(sys.argv) > 3 else 8; NM = sys.argv[4].split(',') if len(sys.argv) > 4 else ('v20_1', 'v20_0')
O = collections.defaultdict(lambda: [0, 0, 0, 0])
for q, name in enumerate(NM):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw); th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(M)
    for r in M:
        if int(r[0]) >> 31: continue
        c = prof.chain(r)
        if f not in c: continue
        w = [f]
        for x in c[:c.index(f)][::-1]:
            if x != w[-1]: w.append(x)
        for i in range(1, len(w) + 1): O[tuple(w[:i])][q] += k
        O[tuple(w)][2 + q] += k
def show(t):
    o = O[t]; print('  %5.3f %5.3f  %s%s  (%.3f %.3f)' % (o[0], o[1], '  ' * (len(t) - 1), prof.nm(t[-1]), o[2], o[3]))
    if len(t) > dp: return
    for u in sorted((u for u in O if len(u) == len(t) + 1 and u[:len(t)] == t and max(O[u][:2]) >= mn), key=lambda u: -sum(O[u][:2])): show(u)
show((f,))
