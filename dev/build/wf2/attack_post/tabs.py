"""tabs.py [snap]: the table of the 71 drawing targets (1b8db80, 32 bytes each) and the picture records behind them: address in chip memory, size, format; marks what lies in the memory of the colour cube"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/fpload')
from snapmem import Snap
S = Snap(sys.argv[1] if len(sys.argv) > 1 else 'r20c')
for i in range(71):
    a = 0x1b8db80 + 32 * i; w = S.words(a, 8); s = []
    for k, nm in ((0, 'col'), (1, 'tex')):
        pass
    print('%2d %x: %s | w %d h %d' % (i, a, ' '.join('%08x' % x for x in w), S.u16(a + 28), S.u16(a + 30)), end='')
    for p in (int(w[0]), int(w[1]), int(w[3])):
        if p > 0x10000 and S.ok(p, 64): print(' | %x: %s' % (p, ' '.join('%08x' % x for x in S.words(p, 12))), end='')
    print()
