"""whocube.py: every word in the memory snapshots that points into the memory of the colour cube (local offset 2e50000..2e70000, also as c2e5....), and the words just behind it"""
import numpy as np, sys; sys.path.insert(0, '@BO3@/build/wf2/fpload')
from snapmem import Snap
for sn in ('r20', 'fire'):
    S = Snap(sn); print('==', sn, [('%x' % r[0], '%x' % r[1]) for r in S.R])
    for b, l, m, o in S.R:
        l &= ~3
        for q in range(0, l, 1 << 24):
            n = min(1 << 24, l - q); a = np.frombuffer(m[o + q:o + q + n].tobytes(), '>u4').astype(np.uint32)
            for lo, hi, nm in ((0x02e50000, 0x02e80000, 'loc'), (0xc2e50000, 0xc2e80000, 'ea')):
                for k in np.flatnonzero((a >= lo) & (a < hi))[:60]:
                    v = int(a[k]); ad = b + q + 4 * int(k)
                    if ad >= 0x30000000 and nm == 'loc' and v & 127: continue
                    print('  %s %x: %08x' % (nm, ad, v))
