import sys; sys.path[:0] = ['@BO3@/build/wf1/replay', '@BO3@/src/ppc']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
from run_sv import *
m = mainthread(); seen = []; quiet(m, seen); m.write(0x1238f8c, b'\0'); m.option('mode', 1); m.skipjobs()
u = lambda a: struct.unpack('>I', m.read(a, 4))[0]
import struct
print('time', u(0x27fc4b4)); m.w32(0x27fc4b4, u(0x27fc4b4) - 23)
r = m.call(0x6753ac, 0, limit=2 * 10 ** 7, check=False); print(m.where(r) if not r.ok else r, 'instr', r.n); p = m.profile(); p.show(45, 'fn')
print('jobs', [(k, v) for k, v in p.fns.items() if k in (0x61e640, 0x61e1a8, 0x61e10c, 0x192ec, 0x5934ec, 0x2552c, 0x25480, 0x1f24c, 0x209b8, 0x24cdc, 0x1f1a0)])
for a, o, n in m.changed()[:60]: print('%x %s -> %s' % (a, o.hex()[:64], n.hex()[:64]))
m.close()
