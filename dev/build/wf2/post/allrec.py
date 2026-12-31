"""allrec.py rec: every draw / clear / wait of the whole picture behind the 3D part (2D, HUD, flip); also everything else that is not a draw but could cost time"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); ARGV = sys.argv[1:]; sys.argv = ["x"]
import passlist; from passlist import *; import cmdscan
from cmdseq import nm
def full(name):
    m = Mem(name); H = frame_start(m); R = [(s, sum(c['words'] for c in scan(m, s)[0].values())) for s in H]; start = max(R, key=lambda r: r[1])[0]; base, slot, ng = m.h[14], m.h[15], len(NAMES)
    st = []; G = {}; pend = []; ended = False
    for a, me, V in walk(m, start):
        if isinstance(me, str): yield a, tuple(st), 'STOP ' + me, None, 0; break
        if me >= 0x20000: continue
        nonincr = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            yield a, tuple(st), 'REPORT', V[0], k
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                else: st.append(k >> 1)
            continue
        for i, v in enumerate(V):
            x = me if nonincr else me + 4 * i
            G[x] = v
            if x in (0x1814, 0x1824): pend.append((v >> 24) + 1)
            if x == 0x1808 and v == 0: yield a, tuple(st), 'DRAW', dict(G), sum(pend); pend = []
            if x == 0x1d94: yield a, tuple(st), 'CLEAR', dict(G), v
            if x in (0x110, 0x64, 0x68, 0x6c, 0x1d6c, 0x1d70, 0x1d74, 0x50, 0xe920, 0xe924, 0xe944) or x >= 0x2000: yield a, tuple(st), nm(x), v, 0
if __name__ == '__main__':
    done = False; n = 0
    for a, st, kind, G, x in full(ARGV[0]):
        if kind == 'REPORT' and x == 3: done = True
        if not done: continue
        if kind == 'REPORT': print('%8x %s REPORT %x -> %s' % (a, st, G, (NAMES[x >> 1] + (' END' if x & 1 else ' BEGIN')) if 0 <= x < 96 else x)); continue
        if kind in ('DRAW', 'CLEAR'):
            n += 1; sc = (G.get(0x8c0, 0), G.get(0x8c4, 0)); clip = (G.get(0x200, 0), G.get(0x204, 0)); t = [tex(G, i) for i in range(16)]; t = [y for y in t if y]
            print('%8x %s %s %x Z %x/%x fmt %x p %x F %dx%d A %d,%d %dx%d FP %x ctl %x bl %x %x/%x M %x Z %x/%x at %x | %s' % (a, st, kind, x, G.get(0x210, 0), G.get(0x214, 0), G.get(0x208, 0), G.get(0x20c, 0), clip[0] >> 16, clip[1] >> 16, sc[0] & 0xffff, sc[1] & 0xffff, sc[0] >> 16, sc[1] >> 16, G.get(0x8e4, 0), G.get(0x1d60, 0), G.get(0x310, 0), G.get(0x314, 0), G.get(0x318, 0), G.get(0x324, 0), G.get(0xa74, 0), G.get(0xa70, 0), G.get(0x304, 0), '  '.join(t)))
            if n > 400: break
        else: print('%8x %s %s %s' % (a, st, kind, G if G is None else '%x' % G))
