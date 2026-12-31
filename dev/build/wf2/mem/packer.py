"""packer.py rec method...: every place of the picture where one of these registers is written, with the steps and draws around it"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
rec = sys.argv[1]; X = [int(x, 16) for x in sys.argv[2:]]; m = Mem(rec); H = starts(m); base, slot, ng = m.h[14], m.h[15], len(NAMES)
for s in H:
    L = []; st = []; n = 0; d = 0
    for a, me, V in walk(m, s):
        n += 1
        if isinstance(me, str): break
        if me >= 0x20000: continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    L.append(('end   %2d %s' % (k >> 1, NAMES[k >> 1]), d)); d = 0
                    if st and st[-1] == k >> 1: st.pop()
                    if k in (1, 3): break
                else: L.append(('begin %2d %s' % (k >> 1, NAMES[k >> 1]), d)); d = 0; st.append(k >> 1)
                continue
        if me == 0x1808 and V[0]: d += 1
        for i, v in enumerate(V):
            x = me if non else me + 4 * i
            if x in X: L.append(('      %08x: %04x = %08x' % (a, x, v), d)); d = 0
    if n < 1000: continue
    for t, d in L: print('%5d draws before | %s' % (d, t))
    break
