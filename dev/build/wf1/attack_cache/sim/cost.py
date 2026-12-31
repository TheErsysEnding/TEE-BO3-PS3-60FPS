"""cost.py snap from to [by] [top]: cost model of the piece of the scene between two addresses (hooks as borders), with the physics jobs really running"""
import sys; from pic import *
snap, a0, a1 = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16); by = sys.argv[4] if len(sys.argv) > 4 else 'fn'; top = int(sys.argv[5]) if len(sys.argv) > 5 else 45
m = pic(snap); m.hook(a0, stop=True); r = go(m); print(m.where(r)[:80], r.n); m.unhook(a0); R = r.regs.copy()
m.option('mode', 2); m.costs('game'); m.option('coldcache'); m.hook(a1, stop=True); m.clearprofile() if hasattr(m, 'clearprofile') else 0
r = m.go(R, check=False); print(m.where(r)[:80], 'instructions', r.n, 'cycles %.0f = %.3f ms' % (r.cyc, r.cyc / 3.2e6)); p = m.profile(); p.show(top, by)
m.close()
