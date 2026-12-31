"""Where the vertex programs with texture reads (TXL) lie in memory: vptxl.py name step -> build/vptxl.json {address of the word: [original, as MOV]}"""
import sys, json; sys.path.insert(0,'@BO3@/src')
from vpdis import *
def find(m, steps):
    H = frame_start(m); start = max(H, key=lambda s: sum(c['words'] for c in scan(m, s)[0].values())); W = {}; P = {}; n = 0; lst = None; cnt = 0
    base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; use = collections.Counter(); cur = None
    for a, me, V in walk(m, start):
        if isinstance(me, str): break
        if me == 0x20000: cur = ('fremd', V[0]); continue
        if me == 0x20001: lst = V[0]; continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3: break
                else: st.append(k >> 1)
            continue
        for i, v in enumerate(V):
            x = me if non else me + 4 * i; ad = a + 4 + 4 * i
            if x == 0x1e9c: cur = ad; P[cur] = []; buf = []
            elif 0xb80 <= x < 0xc00:
                buf.append((ad, v))
                if len(buf) == 4: P[cur].append(buf); buf = []
            elif x in (0x1824, 0x1814) and st and st[-1] in steps: use[(st[-1], cur)] += (v >> 24) + 1
    return P, use
if __name__ == '__main__':
    m = Mem(sys.argv[1]); steps = [int(x) for x in sys.argv[2].split(',')]; P, use = find(m, steps); J = {}
    for (s, c), n in use.most_common():
        if isinstance(c, tuple) or c is None: print('%-14s %7d Indizes  %s' % (NAMES[s], n, c)); continue
        T = [q for q in P[c] if q[1][1] >> 22 & 31 == 0x19]; print('%-14s %7d Indizes  Programm bei %x, %d Befehle, %d TXL' % (NAMES[s], n, c, len(P[c]), len(T)))
        for q in T: ad, v = q[1]; J['%x' % ad] = ['%x' % v, '%x' % (v & ~(31 << 22) | 1 << 22)]
    json.dump(J, open('@BO3@/build/vptxl.json', 'w'), indent=0); print(len(J), 'TXL-Befehle')
