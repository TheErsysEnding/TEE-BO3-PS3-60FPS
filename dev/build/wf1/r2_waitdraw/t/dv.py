import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
for sn in ('fire','r20c'):
    m = ppcrun.Machine(T35, snap='@BO3@/logs/snap/' + sn); p = m.r32(0xf84510); print(sn, 'dvar f84510 at %x:' % p, [hex(x) for x in m.r32(p, 16)], 'f843bc', [hex(x) for x in m.r32(m.r32(0xf843bc), 6)], 'f84230', [hex(x) for x in m.r32(m.r32(0xf84230), 6)])
    print('  FILL', [hex(x) for x in m.r32(0xdca900, 4)], 'Draw2D module', [hex(x) for x in m.r32(0xf14538, 10)], 'layout module', [hex(x) for x in m.r32(0x207be18, 10)], 'e0e8fc', hex(m.r32(0xe0e8fc)), 'e3e160', hex(m.r32(0xe3e160))); m.close()
