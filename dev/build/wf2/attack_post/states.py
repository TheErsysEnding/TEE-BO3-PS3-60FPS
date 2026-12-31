"""states.py frame...: everything the chip is told for the draws with the four full-screen programs (and the draws around them)"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import pm, struct
P = {0x31fcf40: 'fz', 0x31dc980: 'cc', 0x31dcd00: 'cn', 0x31c7840: 'fx', 0x31c7800: 'fx2', 0x31dc080: 'cc0', 0x31dc440: 'cn0'}; f = lambda v: struct.unpack('>f', struct.pack('>I', v))[0]
for r in A:
    m = pm.M(r, None); seen = {}
    for a, st, kind, G, x in pm.full(m):
        if kind != 'DRAW': continue
        p = G.get(0x8e4, 0); q = p & ~3
        if p & 3 == 1 and q in P:
            seen[P[q]] = seen.get(P[q], 0) + 1
            if seen[P[q]] > 1: continue
            print('==', r, P[q], 'step', st, 'at %x' % a, 'control %08x' % G.get(0x1d60, 0), 'inputs 1ff4 %08x' % G.get(0x1ff4, 0), 'target fmt %08x pitch %x offs %x' % (G.get(0x208, 0), G.get(0x20c, 0), G.get(0x210, 0)), 'size', '%x %x' % (G.get(0x200, 0), G.get(0x204, 0)), 'mask %x blend %x alpha %x depth %x cull %x' % tuple(G.get(k, 0) for k in (0x324, 0x310, 0x304, 0xa74, 0x183c)), 'srgb 1fec %x' % G.get(0x1fec, 0), 'aa 1d7c %x' % G.get(0x1d7c, 0))
            print('   texcoord control', ['%x' % G.get(0xb40 + 4 * i, 0) for i in range(10)], 'shade 368 %x' % G.get(0x368, 0), 'window 2c0 %x %x viewport %x %x' % tuple(G.get(k, 0) for k in (0x2c0, 0x2c4, 0xa00, 0xa04)))
            for u in range(4):
                o = 0x1a00 + 32 * u
                if G.get(o + 12, 0) >> 31: print('   unit', u, 'offset %x format %x address %x control %x remap %x filter %x size %x border %x control3 %x' % (*[G.get(o + 4 * k, 0) for k in range(8)], G.get(0x1840 + 4 * u, 0)))
            print('   corners', x['n'], 'inline', len(x['inl']), 'constants', {k // 4: ['%.7g' % f(x['C'].get(k // 4 * 4 + j, 0)) for j in range(4)] for k in sorted(x['C']) if k % 4 == 0 and (k // 4 < 20 or 210 <= k // 4)})
            vs = G.get(0x1ea0, 0); print('   vertex program start', vs, 'attributes %x outputs %x' % (G.get(0x1ff0, 0), G.get(0x1ff4, 0)))
    print(r, seen)
