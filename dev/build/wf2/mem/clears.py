"""clears.py rec..: every clear of the picture: step, mask, clear values, surface (colour offset, pitch, depth offset, pitch), rectangle, bytes"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
for rec in sys.argv[1:]:
    m = Mem(rec); H = starts(m); base, slot = m.h[14], m.h[15]; G = {}; st = []
    print('==', rec)
    for h in H:
        for a, me, V in walk(m, h):
            if isinstance(me, str): break
            k = me & 0xffff; ni = me >> 16
            if k == 0x1800:
                q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
                if 0 <= q < 96:
                    if q & 1: st = [x for x in st if x != q >> 1]
                    else: st.append(q >> 1)
                continue
            for i, v in enumerate(V):
                x = k if ni else k + 4 * i
                if x == 0x1d94:
                    w = G.get(0x200, 0) >> 16; hh = G.get(0x204, 0) >> 16; sc = (G.get(0x8c0, 0), G.get(0x8c4, 0))
                    print('  at %x step %s mask %x colour value %x depth value %x | surface format %x size %dx%d colour %x pitch %x depth %x pitch %x location %x %x target %x | scissor %d+%d %d+%d | colour mask %x' % (a, '/'.join(map(str, st)), v, G.get(0x1d90, 0), G.get(0x1d8c, 0), G.get(0x208, 0), w, hh, G.get(0x210, 0), G.get(0x20c, 0), G.get(0x214, 0), G.get(0x22c, 0), G.get(0x194, 0), G.get(0x198, 0), G.get(0x220, 0), sc[0] & 0xffff, sc[0] >> 16, sc[1] & 0xffff, sc[1] >> 16, G.get(0x324, 0)))
                G[x] = v
