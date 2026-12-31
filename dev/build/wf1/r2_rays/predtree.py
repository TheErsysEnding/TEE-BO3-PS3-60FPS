"""predtree.py snap [least] [depth]: cost tree of the movement prediction 1197c8 on top of the newest build"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import own, tree
snap = A[0]; least = float(A[1]) if len(A) > 1 else 0.01; dep = int(A[2]) if len(A) > 2 else 9; m = rig(snap, 'main'); m.option('cleanstack', 1); W, S, K = load_parts(m, ['map', 'pbox'], regen=False); own(m); m._st = None
m.costs('game'); m.option('mode', 2); m.option('coldcache'); x = run(m, 'main'); p = m.profile(); m.option('mode', 0); print(snap, '%.3f ms' % (x.cyc / 3192e3)); [tree(m, p, int(f, 16), least, dep) for f in (A[3] if len(A) > 3 else "1197c8").split(",")]; m.close()
