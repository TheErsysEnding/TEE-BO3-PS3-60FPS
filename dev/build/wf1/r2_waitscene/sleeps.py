"""sleeps.py [names]: every place where the main thread sleeps inside the scene (16dee0), whole chain, without the two waits of the drawing: fire / calm, ms per picture and number of samples"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
NM = sys.argv[1].split(',') if len(sys.argv) > 1 else ('v20_1', 'v20_0'); O = collections.defaultdict(lambda: [0, 0, 0, 0])
for q, name in enumerate(NM):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw); th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(M)
    for r in M:
        if not int(r[0]) >> 31: continue
        c = prof.chain(r)
        if c[0] in (0x41d668,): continue
        s = ' < '.join('%x' % x for x in c[:9]); O[s][q] += k; O[s][2 + q] += 1
print('sum fire %.2f calm %.2f' % (sum(o[0] for o in O.values()), sum(o[1] for o in O.values())))
for x, o in sorted(O.items(), key=lambda t: -max(t[1][:2]))[:45]: print('  %5.3f %5.3f  %4d %4d  %s' % (*o, x))
