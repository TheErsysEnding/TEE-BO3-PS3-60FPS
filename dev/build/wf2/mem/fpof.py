"""fpof.py hash ...: pixel program (hash as in the simulator's list) as text"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
import numpy as np
from tex import *; import fpdis
F = '@BO3@/build/wf2/sim/stat_draws.txt'; L = [l.split() for l in open(F)]; ix = {n: i for i, n in enumerate(L[0])}
m = Mem('frame1'); z, R = load('frame1'); pos = {(int(z['step'][i]), int(z['addr'][i])): i for i in range(len(z['step']))}
for h in sys.argv[1:]:
    r = max((r for r in L[1:] if r[ix['fp']].startswith(h)), key=lambda r: int(r[ix['shadedq']])); i = pos[int(r[ix['step']]), int(r[ix['addr']], 16)]; p = int(R[i][0x8e4 >> 2]); b = m.b((m.h[5] if p & 3 == 1 else m.h[4]) + (p & ~3), 0x3000); O, K, regs = fpdis.dec(b)
    print('==', r[ix['fp']], 'step', r[ix['step']], 'program at %x' % p, len(O), 'instructions, registers', len(regs), 'control %08x' % R[i][0x1d60 >> 2])
    for u, n in sorted(fpunits(m, p)[0].items()): d = desc(np.array(R[i]), u); print('   unit %d: %s %dx%d mip %d %s%s min %s mag %s aniso %d x%d' % (u, d['fmt'], d['w'], d['h'], d['mip'], 'cube ' if d['cube'] else '', '3D' if d['dim'] == 3 else '', d['min'], d['mag'], d['aniso'], n))
    print('\n'.join(O))
