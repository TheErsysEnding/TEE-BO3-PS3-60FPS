"""luac.py: the display scripts (98b4a0) on the main thread: which function of the game do they call, how long is it there (awake / asleep), fire / calm"""
import sys; sys.path.insert(0, '@BO3@/src'); import prof, json, numpy as np, collections
O = collections.defaultdict(lambda: [0, 0, 0, 0]); W = collections.defaultdict(lambda: [0, 0, 0, 0]); I = collections.defaultdict(lambda: collections.Counter())
for q, name in enumerate(('v20_1', 'v20_0')):
    J = json.load(open(prof.D + name + '.prj')); nt = len(J['threads']); pw = J.get('words', 14); R = prof.load(name, nt, pw); th = J['threads'].index('main'); M = R[:, 4 + pw * th:4 + pw * th + pw].astype(np.int64); k = J['frame_ms'] / len(M)
    for r in M:
        c = prof.chain(r); s = int(r[0]) >> 31
        if 0x98b4a0 not in c and 0x448bcc not in c: continue
        i = c.index(0x98b4a0) if 0x98b4a0 in c else c.index(0x448bcc); f = c[i - 1] if i else c[0]
        O[f][2 * q + s] += k; I[f][c[0]] += k if q == 0 else 0
        j = c.index(0x448bcc) if 0x448bcc in c else 0; W[' < '.join('%x' % x for x in c[j + 1:j + 5])][2 * q + s] += k
print('called by the display scripts (awake, asleep fire | awake, asleep calm); sums', ' '.join('%.3f' % sum(o[i] for o in O.values()) for i in range(4)))
for x, o in sorted(O.items(), key=lambda t: -sum(t[1][:2]))[:40]: print('  %5.3f %5.3f | %5.3f %5.3f  %-34s %s' % (*o, prof.nm(x), ' '.join('%x:%.3f' % z for z in I[x].most_common(6))))
print('called from'); 
for x, o in sorted(W.items(), key=lambda t: -sum(t[1][:2]))[:14]: print('  %5.3f %5.3f | %5.3f %5.3f  %s' % (*o, x))
