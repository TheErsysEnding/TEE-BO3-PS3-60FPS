"""redun.py rec: uploads of vertex constants that change nothing (all rows already have these values): count per step, words saved, and how the neighbours could be joined"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
rec = sys.argv[1]; m = Mem(rec); H = starts(m); base, slot, ng = m.h[14], m.h[15], len(NAMES)
for s in H:
    st = []; n = 0; last = {}; T = collections.defaultdict(collections.Counter); EX = collections.defaultdict(list); G = {}; ctx = None; pend = []
    for a, me, V in walk(m, s):
        n += 1
        if isinstance(me, str): break
        if me >= 0x20000: continue
        x = me & 0xffff
        if x == 0x1800:
            q = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= q < 2 * ng:
                if q & 1:
                    if st and st[-1] == q >> 1: st.pop()
                    if q in (1, 3): break
                else: st.append(q >> 1)
                continue
        k = st[-1] if st else 99
        if x == 0x1efc:
            c0, nc = V[0], (len(V) - 1) // 4; ch = 0
            for i in range(nc):
                v = tuple(V[1 + 4 * i:5 + 4 * i]); ch += last.get(c0 + i) != v; last[c0 + i] = v
            t = T[k]; key = 'M178' if c0 == 0x178 else 'S188' if c0 == 0x188 else 'bones' if c0 < 0x170 else 'other'
            t[key] += 1; t[key + ' same'] += not ch; t['words'] += 2 + 4 * nc; t['words same'] += (2 + 4 * nc) * (not ch); pend.append((key, not ch))
        if x == 0x1808 and V[0]:
            t = T[k]; t['draws'] += 1; ch = [p for p in pend]; t['draws with upload'] += bool(ch); t['draws with only useless uploads'] += bool(ch) and all(z for _, z in ch); pend = []
    if n < 1000: continue
    print(rec); print('%-26s %6s | %6s %6s | %6s %6s | %6s %6s | %6s %6s | %7s %7s | %s' % ('step', 'draws', 'M178', 'same', 'S188', 'same', 'bones', 'same', 'other', 'same', 'words', 'useless', 'draws with uploads, of these only useless ones'))
    for k in sorted(T):
        t = T[k]
        if t['draws'] > 5: print('%2d %-23s %6d | %6d %6d | %6d %6d | %6d %6d | %6d %6d | %7d %7d | %d %d' % (k, NAMES[k] if k < 48 else '-', t['draws'], *[t[z] for z in ('M178', 'M178 same', 'S188', 'S188 same', 'bones', 'bones same', 'other', 'other same', 'words', 'words same', 'draws with upload', 'draws with only useless uploads')]))
    break
