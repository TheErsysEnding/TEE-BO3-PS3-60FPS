"""physmodel.py snap [live.json ...]: cycles of the cost model for the physics on the main thread (16e2d0 .. 16e2d4), old and with parts"""
import sys; from partpic import *
s = sys.argv[1]
for cfg in [None] + sys.argv[2:]:
    for costs in ('game', 'alone'):
        m = pic(s, nuge=1); sym = load(m, cfg) if cfg else {}; m.costs(costs); m.hook(0x16e2d0, stop=True); r = go(m); m.unhook(0x16e2d0); m.keep(); R = r.regs.copy(); m.option('mode', 2); m.option('coldcache'); m.hook(0x16e2d4, stop=True); r = m.go(R, check=False)
        m.reset() if False else None; p = m.profile(); f = p.functions(); tot = sum(x[2] for x in f); print(s, cfg or 'old', costs, r.n, 'instructions, %.3f ms by the model' % (tot / 3192e3)); 
        top = sorted(f, key=lambda x: -x[2])[:14]; print('   ', ', '.join('%x %.3f' % (x[0], x[2] / 3192e3) for x in top)); print('    box:', ['%x %.4f ms %d calls' % (x[0], x[2] / 3192e3, x[4]) for x in f if x[0] == 0x966828 or 0xd84d00 <= x[0] < 0xd84e00]); m.close()
