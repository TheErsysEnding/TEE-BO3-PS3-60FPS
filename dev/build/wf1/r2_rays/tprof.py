"""tprof.py snap part,part..|- server|main|cross [least] [depth]: cost tree (model game, warm tables) with my parts"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import own, tree
snap, parts, w = A[:3]; least = float(A[3]) if len(A) > 3 else 0.01; depth = int(A[4]) if len(A) > 4 else 9
m = rig(snap, 'main' if w == 'cross' else w); m.option('cleanstack', 1); m.keep(); S = {}
if parts != '-': W, S, K = load_parts(m, parts.split(','))
own(m); m.symbols({k: v for k, v in S.items()}, True); m._st = None
r = go(m, w); wk = m.read(WLO, WHI - WLO); m.reset(); m.write(WLO, wk); m.keep()
m.costs('game'); m.option('mode', 2); m.option('coldcache'); r = go(m, w); p = m.profile(); m.option('mode', 0); print('%.3f ms %d instr' % (r.cyc / 3192e3, r.n))
f0 = {'cross': 0xd5d68, 'server': 0x328340, 'main': 0x1e4de4}[w]
if '-f' in A: f0 = int(A[A.index('-f') + 1], 16)
p.show(int(A[A.index('-n') + 1]) if '-n' in A else 25, 'fn')
if '-t' in A: tree(m, p, f0, least, depth)
if '-w' in A: p.causes(S.get(A[A.index('-w') + 1]) or int(A[A.index('-w') + 1], 16))
