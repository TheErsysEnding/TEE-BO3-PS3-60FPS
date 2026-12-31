"""insn.py snap part symbol [n]: the instructions from one symbol to the next: how often, cycles, causes (main picture)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import own
snap, part, sy = A[0], A[1], A[2]; N = int(A[3]) if len(A) > 3 else 200; m = rig(snap, 'main'); m.option('cleanstack', 1); W, S, K = load_parts(m, part.split(',')); own(m); m.symbols(S, True); m._st = None
m.costs('game'); m.option('mode', 2); m.option('coldcache'); x = run(m, 'main'); p = m.profile(); m.option('mode', 0); a0 = S.get(part.split(',')[0] + ':' + sy) or int(sy.split('-')[0], 16); a1 = int(sy.split('-')[1], 16) if '-' in sy else min([v for v in S.values() if v > a0] + [a0 + 4096])
X = sorted((x for x in p.A if a0 <= x['a'] < a1), key=lambda x: x['a']); print('%s %x..%x: %d instructions, first runs %d times, %.0f cycles' % (sy, a0, a1, len(X), X[0]['n'], sum(float(x['c']) for x in X)))
for x in X[:N]: w = dict(sorted(zip(p.WHY, x['w']), key=lambda y: -y[1])[:3]); print('   %x n %d  %6.1f each (%s)' % (x['a'], x['n'], x['c'] / x['n'], ' '.join('%s %.0f' % (k, v / x['n']) for k, v in w.items() if v)))
m.close()
