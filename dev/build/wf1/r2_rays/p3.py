"""p3.py snap who fn nth [least] [depth]: tree of one call with warm caches, after the whole picture ran once before (so that all tables of our own parts are filled)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); a = sys.argv[1:]; from cap import *
snap, who, fn, nth = a[0], a[1], int(a[2], 16), int(a[3]); least = float(a[4]) if len(a) > 4 else 0.002; depth = int(a[5]) if len(a) > 5 else 8
m = rig(snap, who); own(m); R = at(m, who, fn, nth); print('args', ['%x' % x for x in R.r[3:11]], 'from', m.name(m.lr0))
W = 0x2c96700; t = m.go(R.copy(), 10 ** 8, False); tab = m.read(W, 8320); m.reset(); m.write(W, tab); m.keep()
m.costs('game'); m.option('mode', 2); m.option('coldcache'); t = m.go(R.copy(), 10 ** 8, False); m.reset(); m.clearprofile(); t = m.go(R.copy(), 10 ** 8, False)
print('%d instructions, %.0f cycles = %.4f ms (warm model, table of the pose part filled)' % (t.n, t.cyc, t.cyc / 3192e3)); p = m.profile(); tree(m, p, fn, least, depth); m.close()
