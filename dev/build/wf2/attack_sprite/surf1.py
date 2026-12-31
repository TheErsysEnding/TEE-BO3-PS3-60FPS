"""surf1.py SNAP..: the effect surfaces that the running game wrote (frame data + 40000, 16 bytes each) and the records for the shortener in the snapshot"""
import sys, struct, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for sn in sys.argv[1:]:
    S = Snap(sn); u = S.u32; FE = u(0xe0be58); print(sn, 'frame data %x' % FE)
    for base in sorted({FE, u(0xe0be58)}):
        n = 0; last = 0; L = []
        for i in range(2048):
            if not S.ok(base + 0x40000 + 16 * i, 16): break
            w = S.words(base + 0x40000 + 16 * i, 4)
            if any(w): L.append((i, tuple(int(x) for x in w)))
        print('  surfaces not zero', len(L)); 
        for i, w in L[:12] + L[-3:]: print('   %4d tri %5d first %6d consts at %4d count %d last word %08x' % (i, w[0], w[1], w[2] >> 16, w[2] & 0xffff, w[3]))
        print('   last words', collections.Counter('%08x' % w[3] for i, w in L).most_common(6))
