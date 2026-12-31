import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
for sn in ('fire','r20c'):
    m = ppcrun.Machine(T35, snap='@BO3@/logs/snap/' + sn)
    print(sn, 'dynent', m.r32(0x1c23228), 'dynbrush', m.r32(0x1c2322c), 'world', hex(m.r32(0x198714c)), 'e13748', [hex(x) for x in m.r32(0xe13748, 8)]); w = m.r32(0x198714c)
    print('  world +174.. cells', m.r32(w + 0x174), 'dyn', [hex(x) for x in m.r32(0x1c23220, 16)]); m.close()
