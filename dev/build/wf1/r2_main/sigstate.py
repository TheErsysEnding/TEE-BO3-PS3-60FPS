"""what the other threads do while the main thread is in the wake-up call (19158 / 192ec)"""
import sys, collections; from csites import *
nm = lambda f: '%x' % f
def st(r):
    sl = r[0] >> 31; c = [f for f in prof.chain([int(r[0]) & 0x7fffffff] + [int(x) for x in r[1:]]) if f != 0xdcffff]
    if not c: return ('?', sl)
    return (nm(c[0]), int(sl))
for n in ('v20_1', 'v20_0'):
    T = {t: load(n, t) for t in ('main', 'helper', 'server', 'async')}; us = T['main'][1]; M = T['main'][0]
    for f, e in ((0x19158, 0x19194), (0x192ec, 0x19464)):
        ix = []
        for i, r in enumerate(M):
            if not r[0] >> 31: continue
            c = [f2 for f2 in prof.chain([int(r[0]) & 0x7fffffff] + [int(x) for x in r[1:]]) if f2 != 0xdcffff]
            if c and c[0] == f: ix.append(i)
        print('==', n, '%x' % f, 'samples', len(ix), '%.3f ms' % (len(ix) * us))
        for t in ('helper', 'async', 'server'):
            C = collections.Counter(st(T[t][0][i]) for i in ix); print('  ', t, ', '.join('%s%s %d' % (k[0], ' asleep' if k[1] else '', v) for k, v in C.most_common(6)))
    for t in ('helper', 'async', 'server'):
        C = collections.Counter(st(r) for r in T[t][0]); print(' all', t, ', '.join('%s%s %.2f ms' % (k[0], ' asleep' if k[1] else '', v * us) for k, v in C.most_common(7)))
