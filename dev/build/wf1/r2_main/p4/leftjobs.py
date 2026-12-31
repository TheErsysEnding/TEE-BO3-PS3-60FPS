"""lazy order (a job runs only when somebody waits for it): which jobs are left at the end of the picture = may still run in the next one"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); sys.path.insert(0, '@BO3@/build/wf1/r2_main/sim')
from sim import *
for snap in ('fire', 'r20c'):
    s = Sim(snap, '@BO3@/build/patch/zm_t35s.elf', order='lazy'); L = []; E = {}
    for a, nm in ((0x16e2d0, 'physics'), (0x16e7a8, 'step'), (0x16f42c, 'lists'), (0x16dee0, 'scene')):
        s.m.hook(a, py=(lambda nm: lambda m: (L.append((nm, dict(collections.Counter(s.name(j) for j in s.jobs)))), 'original')[1])(nm))
    r = s.picture(); s.fetch(); print(snap, r); [print('  ', x) for x in L]; print('   end', dict(collections.Counter(s.name(j) for j in s.jobs))); s.m.close()
