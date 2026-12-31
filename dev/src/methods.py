"""Every use of some commands in a recorded picture, with the drawing step: methods.py name hex [hex ...]   |  methods.py name all  = how often each command occurs"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from cmdscan import *
def stream(name):
    m = Mem(name); H = frame_start(m); start = max(H, key=lambda s: sum(c['words'] for c in scan(m, s)[0].values())); base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []
    for a, me, V in walk(m, start):
        if isinstance(me, str): return
        if me in (0x20000, 0x20001): continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3: return
                else: st.append(k >> 1)
        for i, v in enumerate(V): yield a + 4 + 4 * i, me if non else me + 4 * i, v, st[-1] if st else -1
if __name__ == '__main__':
    if sys.argv[2] == 'all':
        C = collections.Counter(); S = collections.defaultdict(set)
        for a, x, v, s in stream(sys.argv[1]): C[x] += 1; S[x].add(s)
        for x, n in sorted(C.items()):
            if not (0x1f00 <= x < 0x1fc0 or 0xb00 <= x < 0xc00 or 0x1a00 <= x < 0x1c00 or 0x900 <= x < 0xa00 or 0x1840 <= x < 0x1880): print('%5x %6d  %s' % (x, n, sorted(S[x])))
    else:
        W = [int(x, 16) for x in sys.argv[2:]]
        for a, x, v, s in stream(sys.argv[1]):
            if x in W: print('%08x  %4x = %08x   Schritt %d %s' % (a, x, v, s, NAMES[s] if s >= 0 else ''))
