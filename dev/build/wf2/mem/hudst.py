"""hudst.py rec..: 2D step of a recording: every clear and draw with its stencil and colour state. Question: is the stencil that the masks write ever read?"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
def run(rec, out=print):
    m = Mem(rec); base, slot = m.h[14], m.h[15]; H = starts(m); G = {}; st = set(); cur = None; n = 0; rows = []; ev = []
    for h in H[:3]:
        G.clear(); st = set(); ev = []; n = 0; order = 0
        for a, me, V in walk(m, h):
            if isinstance(me, str): break
            k = me & 0xffff; ni = me >> 16 & 1
            if me == 0x20001: continue
            if k == 0x1800:
                q = ((V[0] & 0xffffff) >> 4) - base - slot * 96
                if 0 <= q < 96:
                    if q & 1: st.discard(q >> 1)
                    else: st.add(q >> 1)
                continue
            if k == 0x1efc: continue
            for i, v in enumerate(V):
                x = k if ni else k + 4 * i
                if x == 0x1d94 and 2 in st: ev.append(('clear', a, v, G.get(0x1d8c, 0), G.get(0x32c, 0), G.get(0x8c0, 0), G.get(0x8c4, 0), G.get(0x214, 0)))
                elif x == 0x1808:
                    if v: cur = [v, 0]
                    elif cur:
                        if 2 in st: ev.append(('draw', a, cur[0], cur[1], G.get(0x324, 0), G.get(0x328, 0), G.get(0x330, 0), G.get(0x334, 0), G.get(0x338, 0), G.get(0x33c, 0), G.get(0x340, 0), G.get(0x344, 0), G.get(0x32c, 0), G.get(0x8c0, 0), G.get(0x8c4, 0), G.get(0x8e4, 0), G.get(0x1a00, 0), G.get(0x304, 0), G.get(0x310, 0), G.get(0xa74, 0), G.get(0x210, 0)))
                        cur = None
                elif x in (0x1824, 0x1814):
                    if cur: cur[1] += (v >> 24) + 1
                else: G[x] = v
        if any(e[0] == 'draw' for e in ev): return ev
    return ev
if __name__ == '__main__':
    for rec in sys.argv[1:]:
        try: ev = run(rec)
        except Exception as e: print('==', rec, 'not readable:', e); continue
        dr = [e for e in ev if e[0] == 'draw']; te = [e for e in dr if e[5] and e[6] != 0x207]; wr = [e for e in dr if e[5] and e[12]]
        print('==', rec, 'draws', len(dr), ' stencil clears', sum(e[0] == 'clear' for e in ev), ' draws that write stencil', len(wr), ' draws that TEST it', len(te), ' colour mask 0:', sum(e[4] == 0 for e in dr))
        if len(sys.argv) == 2:
            for e in ev: print('  ', e[0], ' '.join('%x' % v for v in e[1:]))
