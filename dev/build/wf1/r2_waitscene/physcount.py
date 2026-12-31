"""physcount.py snap: calls and instructions of the physics on the main thread (6753ac), the SPE jobs really run"""
import sys, collections; from pic import *
s = sys.argv[1]; m = pic(s, nuge=1); m.hook(0x16e2d0, stop=True); r = go(m); m.unhook(0x16e2d0); m.keep(); R = r.regs.copy(); m.option('mode', 1); m.hook(0x16e2d4, stop=True); r = m.go(R, check=False); print(s, m.where(r)[:100], r.n)
p = m.profile(); f = p.functions(); print('function  own instr  calls  incl')
for x in sorted(f, key=lambda x: -x[1])[:70]: print('  %-40s %7d %6d %8d' % (m.name(x[0])[:40] if hasattr(m, 'name') else '%x' % x[0], x[1], x[4], x[5] if len(x) > 5 else 0))
m.close()
