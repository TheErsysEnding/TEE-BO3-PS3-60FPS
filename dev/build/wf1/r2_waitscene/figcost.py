"""figcost.py snap [game|alone] [live.json|-] [by]: what does the own list of the figures (loop around e506c -> e3484 -> e2630) cost in the model, and what for"""
import sys, collections; from partpic import *
s = sys.argv[1]; cs = sys.argv[2] if len(sys.argv) > 2 else 'game'; cfg = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None; by = sys.argv[4] if len(sys.argv) > 4 else 'why'
m = pic(s, nuge=1); sym = load(m, cfg) if cfg else {}; m.costs(cs); m.hook(0xe506c, stop=True); r = go(m); m.unhook(0xe506c); m.keep(); R = r.regs.copy()
m.option('mode', 2); m.option('coldcache'); m.hook(0xe5088, stop=True); r = m.go(R, check=False); p = m.profile(); tot = sum(float(x) for x in p.A['c']); print(s, cs, cfg or 'old', '| own list:', r.n, 'instructions, %.3f ms' % (tot / 3192e3), 'e2630 calls', p.fns.get(0xe2630, (0,))[0], 'e3484 calls', p.fns.get(0xe3484, (0,))[0]); print('misses', dict(zip(p.EV, p.A['m'].sum(0).tolist())))
p.show(int(sys.argv[5]) if len(sys.argv) > 5 else 40, by); m.close()
