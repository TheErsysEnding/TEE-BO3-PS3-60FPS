"""profile of a whole picture with the finished program: prof1.py snap main|server [n]"""
import sys; sys.stdout.reconfigure(encoding='utf8', errors='replace'); from base import *; import time
snap = sys.argv[1]; who = sys.argv[2]; top = int(sys.argv[3]) if len(sys.argv) > 3 else 80
m = mk(snap, who); m.costs('game'); m.option('mode', 2); m.option('coldcache'); r = go(m, who, snap); print('first run', r.n, m.where(r)[:80])
m.reset(); m.clearprofile(); r = go(m, who, snap); p = m.profile(); MS = 3192e3
f = p.functions(); tot = sum(x[2] for x in f); print('%s %s: %d instructions, %.2f ms by the model' % (snap, who, r.n, tot / MS))
print(' function     own ms   instr   calls   incl ms')
for x in f[:top]: print(' %-40s %7.3f %7d %7d %8.3f' % (m.name(x[0])[:40] if hasattr(m, 'name') else '%x' % x[0], x[2] / MS, x[1], x[4], x[6] / MS))
import pickle; pickle.dump([list(x) for x in f], open('prof_%s_%s.pkl' % (snap, who), 'wb'))
