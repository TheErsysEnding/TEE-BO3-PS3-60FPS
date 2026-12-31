"""p1.py snap who fn nth [top] [by]: cost of one call in the state of the running picture"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); a = sys.argv[1:]; from cap import *
snap, who, fn, nth = a[0], a[1], int(a[2], 16), int(a[3]); top = int(a[4]) if len(a) > 4 else 40; by = a[5] if len(a) > 5 else 'fn'
m = rig(snap, who); R = at(m, who, fn, nth)
print('args', ['%x' % x for x in R.r[3:11]], 'from', m.name(m.lr0))
m.costs('game'); m.option('mode', 2); m.option('coldcache')
t = m.go(R.copy(), 10 ** 8, False); m.reset(); m.clearprofile(); t = m.go(R.copy(), 10 ** 8, False); print(m.where(t)[:120]); print('%d instructions, %.0f cycles = %.3f ms (warm model)' % (t.n, t.cyc, t.cyc / 3192e3))
m.profile().show(top, by); m.close()
