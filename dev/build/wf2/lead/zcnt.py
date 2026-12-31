"""which draws have the pixel counter on (0x17cc) and which blend / colour mask / alpha test / depth state do they have: would an alpha test change a count?"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']; from cmdscan import *
import cmdscan, struct
for rec in ('frame2', 'frame3'):
    m = Mem.__new__(Mem); d = open('@BO3@/logs/snap/%s/frame.cmd' % rec, 'rb').read(); m.h = struct.unpack_from('>16I', d); o = 64; m.R = []
    while o + 8 <= len(d): a, n = struct.unpack_from('>2I', d, o); m.R.append((a, n, d[o + 8:o + 8 + n])); o += 8 + n
    m.base = m.h[4]; H = frame_start(m); R = [(s, sum(c['words'] for c in scan(m, s)[0].values())) for s in H]; start = max(R, key=lambda r: r[1])[0]
    base, slot, ng = m.h[14], m.h[15], len(NAMES); G = {}; st = []; C = collections.Counter(); 
    for a, me, V in walk(m, start):
        if isinstance(me, str): break
        if me >= 0x20000: continue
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
            x = me if non else me + 4 * i; G[x] = v
            if x == 0x1808 and v: C[st[-1] if st else -1, G.get(0x17cc), G.get(0x310, 0), '%x' % G.get(0x314, 0), '%x' % G.get(0x324, 0), G.get(0x304, 0), G.get(0xa74), G.get(0xa70), G.get(0x328)] += 1
    print(rec, '(step, counter on, blend, factors, colour mask, alpha test, depth test, depth write, stencil) draws')
    for k, n in sorted(C.items(), key=str):
        if k[1]: print('  ', k, n)
    print('   counter off and blend on:', {k[0]: 0 for k in C if not k[1] and k[2]}.keys())
