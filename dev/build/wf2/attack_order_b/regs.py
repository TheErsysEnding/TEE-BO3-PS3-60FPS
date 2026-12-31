"""regs.py rec...: values of the registers that decide what of a triangle is painted (viewport, scissor, front side, window, samples, clipping), at every change with the step"""
import sys, struct, collections; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, '@BO3@/build/wf2/order'); import rd; sm = rd.sm
WANT = {0x200: 'surface clip x', 0x204: 'surface clip y', 0x208: 'surface format', 0x2b8: 'window offset', 0x2bc: 'window clip', 0x2c0: 'window clip x', 0x2c4: 'window clip y', 0xa00: 'viewport x', 0xa04: 'viewport y', 0x8c0: 'scissor x', 0x8c4: 'scissor y', 0x1834: 'front face', 0x1d88: 'shader window', 0x1d7c: 'antialias control', 0x1e94: 'transform feedback', 0x1d78: 'zmin max control', 0x1dac: 'restart on', 0x1db0: 'restart index', 0x1828: 'polygon front', 0x182c: 'polygon back', 0xa60: 'offset point', 0xa64: 'offset line', 0xa68: 'offset fill', 0x1738: 'base offset', 0x173c: 'base index', 0x1478: 'user clip', 0x1d64: 'viewport clip?', 0x1fc4: '?', 0x240: 'clip min', 0x244: 'clip max', 0x1d80: 'x', 0xa20: 'offset x', 0xa24: 'offset y', 0xa28: 'offset z', 0xa30: 'scale x', 0xa34: 'scale y', 0xa38: 'scale z', 0x1ee0: 'point size', 0x1454: '?', 0xb74: 'x', 0x1d94: 'clear mask'}
for rec in ARG:
    m = sm.M(rec); best = None
    for h in sm.frame_start(m):
        n = sum(1 for x in sm.walk(m, h))
        if best is None or n > best[0]: best = (n, h)
    base, slot, ng = m.h[14], m.h[15], len(sm.NAMES); st = []; G = {}; L = collections.OrderedDict(); nd = collections.Counter()
    for a, me, V in sm.walk(m, best[1]):
        if isinstance(me, str): break
        if me == 0x20001: continue
        ni = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k in (1, 3): break
                else: st.append(k >> 1)
            continue
        for i, v in enumerate(V):
            x = me if ni else me + 4 * i
            if x in WANT: G[x] = v
            if x == 0x1808 and v and st and st[-1] in (8, 14, 15, 16, 20, 31): L.setdefault((st[-1], tuple(sorted(G.items()))), [0])[0] += 1
    print('=====', rec, 'number of different states', len(L)); last = {}
    for (s, g), n in list(L.items()):
        if s not in (14, 15, 20, 31): continue
        g = dict(g); ch = {k: v for k, v in g.items() if last.get(k) != v}; last = g; print('step', s, 'draws', n[0], '; '.join('%s=%x' % (WANT[k], v) for k, v in sorted(ch.items())))
