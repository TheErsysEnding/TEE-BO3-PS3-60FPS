"""which SPE jobs of one whole picture touch the animation nodes (27b38f0 + 64 i), the objects (22ce060) or the handles (231e868)? All jobs with the real SPE programs"""
import sys, os, struct, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); sys.path.insert(0, '@BO3@/build/wf1/r2_main/sim'); sys.path.insert(0, '@BO3@/build/wf1/r2_main/an')
import numpy as np
from sim import *
LOGF = '@BO3@/build/wf1/r2_main/sim/out/spulog.bin'
R = {'nodes': (0x27b38f0, 0x27b38f0 + 64 * 0x3000), 'objects': (0x22ce060, 0x231e060), 'handles': (0x231e060, 0x2320000)}
for snap in sys.argv[1:] or ('fire', 'r20c'):
    s = Sim(snap, '@BO3@/build/patch/zm_t35s.elf', order='lazy'); C = collections.Counter(); PH = collections.defaultdict(collections.Counter); mark = ['before']
    run0 = s.run
    def run(j):
        r = 1
        n0 = s.name(j); s.m.call(SPUOPT, 1, check=False); r = run0(j); s.m.call(SPUOPT, 2, check=False)
        if os.path.exists(LOGF):
            d = np.fromfile(LOGF, dtype='<u4').reshape(-1, 4)
            for nm, (lo, hi) in R.items():
                k = d[(d[:, 2] >= lo) & (d[:, 2] < hi)]
                for x in np.unique(k[:, 0]).tolist(): C[(n0, nm, x)] += int((k[:, 0] == x).sum()); PH[(n0, nm)][mark[0]] += 1
        return r
    s.run = run
    for a, nm in ((0x16e2d0, 'physics'), (0x16e7a8, 'step'), (0x16e7b0, 'after step'), (0x16f42c, 'lists'), (0x16dee0, 'scene')): s.m.hook(a, py=(lambda nm: lambda m: (mark.__setitem__(0, nm), 'original')[1])(nm))
    r = s.picture(); print(snap, r); print('jobs', len(s.done)); [print('  ', k, v) for k, v in sorted(C.items())]; print({k: dict(v) for k, v in PH.items()})
    s.m.close()
