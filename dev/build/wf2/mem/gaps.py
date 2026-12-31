"""gaps.py rec: the chip's time stamps of a recorded picture as one line of time: start and end of every step (ms from the first stamp), nesting, and the gaps that belong to no step"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
rec = sys.argv[1]; m = Mem(rec); base, slot = m.h[14], m.h[15]; F = 1e6
for sl in (slot, 1 - slot):
    T = []
    for k in range(48):
        a = struct.unpack('>QII', m.b(0x39d00000 + 16 * (base + sl * 96 + 2 * k), 16)); b = struct.unpack('>QII', m.b(0x39d00000 + 16 * (base + sl * 96 + 2 * k + 1), 16)); T.append((a[0], b[0], k, a[2], b[2]))
    t0 = min(t[0] for t in T if t[0]); print('== slot', sl, 'first stamp', t0)
    ev = sorted([(t[0], 1, -t[1], t[2]) for t in T if t[0]] + [(t[1], 0, 0, t[2]) for t in T if t[1]]); depth = 0; last = None; st = []
    for t, s, _, k in ev:
        if last is not None and t - last > 20000 and True: print('      %8.3f ms  %s' % ((t - last) / F, 'in ' + '/'.join(str(x) for x in st) if st else 'IN NO STEP'))
        if s: st.append(k); print('%9.3f %s> %d %s' % ((t - t0) / F, '  ' * len(st), k, NAMES[k] if k < len(NAMES) else ''))
        else:
            if k in st: st.remove(k)
        last = t
