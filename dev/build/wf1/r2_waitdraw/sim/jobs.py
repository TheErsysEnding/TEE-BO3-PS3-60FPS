"""jobs.py snap name...: arguments of the jobs with these names and their time"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
S = Sim(sys.argv[1], order='lazy', skip=['entity_offload_spu']); m = S.m; r = S.picture()
for j in S.done:
    if S.name(j) in sys.argv[2:]: x = struct.unpack('>32I', j.b); print('%-20s by %s grp %x %s | %s' % (S.name(j), j.by if isinstance(j.by, str) else '%x' % j.by, j.grp, '%.3f ms %d gets %d puts %d atomics %d in %d out' % (j.res[0] / 3.2e6, j.res[3], j.res[4], j.res[5], j.res[6], j.res[7]) if len(j.res) > 1 else '%d instr' % j.res[0], ' '.join('%x' % v for v in x[12:28])))
print('models', m.r32(0x1bf461c), 'dobj', m.r32(0x1bcfa14), 'brush', m.r32(0x1c0d220), 'glass', m.r32(0x1c18e24))
