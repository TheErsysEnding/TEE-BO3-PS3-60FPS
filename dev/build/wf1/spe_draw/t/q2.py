import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from draw import *
S = DSim('fire'); m = S.m; r = S.picture(); S.rest()
for j in S.jobs:
    if S.name(j) == 'r_shaderpatch_ps3': print(j.nr, 'cond %x val %x now %x' % (j.cond, j.val, m.r32(j.cond) if j.cond else 0), ' '.join('%x' % v for v in struct.unpack('>32I', j.b)))
print(['%x' % v for v in m.r32(0x1c24e20, 12)])
for p in m.r32(0x1c24e28, 2): print('%x' % p, ['%x' % v for v in m.r32(p, 16)])
