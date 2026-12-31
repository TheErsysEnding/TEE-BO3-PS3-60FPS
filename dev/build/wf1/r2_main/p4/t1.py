"""first look: whole picture with set 1, counters of the part"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
B, V = build('@BO3@/build/wf1/r2_main/p4/live.json')
for snap in ('fire', 'r20c'):
    m = mach(snap, 'main', B, V['1']); A = 0x2c9e200
    m.w32(A + 8, m.regs.r[13] & 0xffffffff); print('r13 %x' % (m.regs.r[13] & 0xffffffff))
    L = []; [m.hook(a, trace=True, args=4) for a in (0x1f37c, 0x20b28, 0x16e7a8, 0x61e640)]
    r = go(m, 'main', snap); print(snap, r.stop, r.n, 'on/main/next/n', [hex(x) for x in m.r32(A, 10)], 'stat', m.r32(A + 152, 4), collections.Counter('%x' % x[0] for x in r.ext if x[0] in (0x1f37c, 0x20b28, 0x16e7a8, 0x61e640))); print('busy words', m.read(m.r32(0xe13880) + 24, 8).hex(), m.read(m.r32(0xe138b0) + 24, 8).hex(), 'e490d4', m.r32(0xe490d4)); m.close()
