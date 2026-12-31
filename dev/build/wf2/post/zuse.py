"""which steps use the depth/stencil memory 1260000..17b0000 (2D part), as surface or texture, in the complete recordings"""
import sys; sys.argv = ['x']
from pm import *; import collections
LO, HI = 0x1260000, 0x1260000 + 0x1400 * 1088
for r in ('hf0', 'hf1', 'frame1', 'frame2'):
    m = M(r, None); C = collections.OrderedDict()
    for a, st, k, G, x in full(m):
        if k not in ('DRAW', 'CLEAR'): continue
        s = st[-1] if st else None; zo = G.get(0x214, 0); p = G.get(0x22c, 0); h = (G.get(0x204, 0) >> 16) or 1088
        if zo < HI and zo + p * h > LO and G.get(0x198, 0) == 0xfeed0000: C.setdefault((s, 'Z surface %x' % zo, 'clear %x' % x if k == 'CLEAR' else 'draw', 'z test %d write %d stencil %d' % (G.get(0xa74, 0), G.get(0xa70, 0), G.get(0x328, 0)), 'mask %x' % G.get(0x324, 0) if G.get(0x328, 0) else ''), [0])[0] += 1
        co = G.get(0x210, 0); p = G.get(0x20c, 0) & 0xffff
        if G.get(0x220, 0) and co < HI and co + p * h > LO: C.setdefault((s, 'colour %x' % co, k, '', ''), [0])[0] += 1
        if k == 'DRAW':
            for t in range(16):
                if G.get(0x1a0c + 32 * t, 0) >> 31 and G.get(0x1a04 + 32 * t, 0) & 3 == 1:
                    o = G.get(0x1a00 + 32 * t, 0)
                    if LO <= o < HI: C.setdefault((s, 'texture %x' % o, k, '', ''), [0])[0] += 1
    print(r); [print('   ', k, v[0]) for k, v in C.items()]
