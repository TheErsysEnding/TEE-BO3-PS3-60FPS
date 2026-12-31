"""miss.py snap [n] [parts]: whole picture of main: the instructions that wait longest for memory (cycles), with function; and the sum per function"""
import sys, collections, pickle; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import own
snap = A[0]; N = int(A[1]) if len(A) > 1 else 60; parts = A[2].split(',') if len(A) > 2 else ['map', 'pbox']; m = rig(snap, 'main'); m.option('cleanstack', 1); W, S, K = load_parts(m, parts, regen=False); own(m); m._st = None
m.costs('game'); m.option('mode', 2); m.option('coldcache'); x = run(m, 'main'); p = m.profile(); m.option('mode', 0); WH = list(p.WHY); im = WH.index('memory'); i2 = WH.index('L2'); tot = x.cyc
L = [(q['w'][im] + q['w'][i2], q['w'][im], q['w'][i2], q['a'], q['n'], q['m'][2]) for q in p.A]; L.sort(reverse=True); s = sum(l[0] for l in L); print(snap, '%.3f ms, memory + L2 %.3f ms (%d instructions wait)' % (tot / 3192e3, s / 3192e3, sum(l[0] > 0 for l in L)))
F = collections.Counter(); 
for l in L: F[m.name(l[3]).split('+')[0]] += l[0]
pickle.dump(([(l[3], l[0], l[4], l[5]) for l in L if l[0] > 200], tot), open('miss_%s.pkl' % snap, 'wb'))
print('functions:', '  '.join('%s %.3f' % (f[:26], c / 3192e3) for f, c in F.most_common(70)))
for i, l in enumerate(L[:N]): print('%6.4f ms  L2 misses %5d  %6d times  %s' % (l[0] / 3192e3, l[5], l[4], m.name(l[3])[:60]))
m.close()
