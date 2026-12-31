"""regw.py rec reg..: every write of a register, per step: value and count, and from which piece of the command memory it comes"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
rec = sys.argv[1]; R = [int(x, 16) for x in sys.argv[2:]]; m = Mem(rec); base, slot = m.h[14], m.h[15]; C = collections.OrderedDict(); st = []
for h in starts(m):
    for a, me, V in walk(m, h):
        if isinstance(me, str): break
        k = me & 0xffff; ni = me >> 16 & 1
        if me == 0x20001: continue
        if k == 0x1800:
            q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
            if 0 <= q < 96:
                if q & 1: st = [x for x in st if x != q >> 1]
                else: st.append(q >> 1)
            continue
        for i, v in enumerate(V):
            x = k if ni else k + 4 * i
            if x in R: C.setdefault((st[-1] if st else -1, x, v), []).append(a)
for (s, x, v), l in C.items(): print('step %3d  %4x = %08x  %5d times, first at %x, last %x' % (s, x, v, len(l), l[0], l[-1]))
