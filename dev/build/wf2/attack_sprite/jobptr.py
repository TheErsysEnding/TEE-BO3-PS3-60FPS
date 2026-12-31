"""jobptr.py: every word in the snapshots and in the builds that points into the image of the job fx_draw (ce1900) or fx_draw_sprite_geo (cf1d00): who loads which image"""
import sys, struct, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for sn in ('fire', 'r20c', 'r20', 'post'):
    try: S = Snap(sn)
    except Exception as e: print(sn, e); continue
    for nm, img in (('fx_draw', 0xce1900), ('sprite_geo', 0xcf1d00)):
        H = []
        for b, l, m, o in S.R:
            if b >= 0x40000000: continue
            for p in range(0, l, 1 << 24):
                x = np.frombuffer(m[o + p:o + p + min(1 << 24, l - p) // 4 * 4], '>u4'); k = np.nonzero((x == img) | (x == img + 1) | (x == img + 2))[0]; H += [b + p + 4 * int(i) for i in k]
        print(sn, nm, 'pointers at', ['%x' % h for h in H][:20])
        for h in H[:3]:
            if S.ok(h - 16, 64): print('     ', ' '.join('%08x' % w for w in S.words(h - 16, 16)))
    print('  words at ce8970:', ' '.join('%08x' % w for w in S.words(0xce8970, 4)), ' first bytes of the image', bytes(S.rd(0xce1900, 16)).hex())
