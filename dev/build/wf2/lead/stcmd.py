"""which state commands (blend, alpha test, colour mask, depth) stand in the recorded picture for each draw of a step: stcmd.py frame3 36"""
import sys, collections, struct; A = sys.argv[1:]; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']; import cmdscan; from cmdscan import *
def load(rec):
    m = Mem.__new__(Mem); d = open('@BO3@/logs/snap/%s/frame.cmd' % rec, 'rb').read(); m.h = struct.unpack_from('>16I', d); o = 64; m.R = []
    while o + 8 <= len(d): a, n = struct.unpack_from('>2I', d, o); m.R.append((a, n, d[o + 8:o + 8 + n])); o += 8 + n
    m.base = m.h[4]; H = frame_start(m); R = [(s, sum(c['words'] for c in scan(m, s)[0].values())) for s in H]; return m, max(R, key=lambda r: r[1])[0]
def events(m, start):
    base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []
    for a, me, V in walk(m, start):
        if isinstance(me, str): return
        if me >= 0x20000: yield st[-1] if st else -1, a, me, V[0]; continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3: return
                else: st.append(k >> 1)
                continue
        for i, v in enumerate(V): yield st[-1] if st else -1, a + 4 + 4 * i, me if non else me + 4 * i, v
if __name__ == '__main__':
    m, s = load(A[0]); step = int(A[1]); W = (0x304, 0x308, 0x30c, 0x310, 0x314, 0x318, 0x320, 0x324, 0xa70, 0xa74, 0x328, 0x17cc, 0x17c8, 0x1800, 0x1e98); C = collections.Counter(); T = []; nd = 0
    for t, a, me, v in events(m, s):
        if t != step: continue
        if me == 0x1808 and v: nd += 1; T.append('D')
        elif me in W: C['%x = %08x' % (me, v)] += 1; T.append('%x=%x' % (me, v))
    print(nd, 'draws'); [print('  %-24s %d' % (k, n)) for k, n in sorted(C.items())]; print(' '.join(T[:120]))
