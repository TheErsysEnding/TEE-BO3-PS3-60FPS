"""which values stand in the depth picture that the depth copy reads: exponent byte, and which values the clears write"""
import sys; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import pm, numpy as np
for r in ('frame1', 'frame2', 'frame3'):
    m = pm.M(r, None)
    for off, w, h, pitch in ((0x1260000, 960, 720, 0x1000), ):
        a = m.arr(0xc0000000 + off, pitch * h // 4, '>u4').reshape(h, -1)[:, :w]; e = a >> 24; z = a >> 8; u, n = np.unique(e, return_counts=True); print(r, '%x' % off, 'exponent byte: count', dict(zip(['%02x' % x for x in u], n.tolist()))); top = z[e >= 0x7f]; print('   values with exponent 7f or more: different', len(np.unique(top)), ['%06x' % x for x in np.unique(top)[-6:]], 'smallest', '%06x' % z.min(), 'largest', '%06x' % z.max())
    clr = {}
    for a, st, kind, G, x in pm.full(m):
        if kind == 'CLEAR' and x & 3: clr.setdefault((st[-1] if st else None, '%08x' % G.get(0x1d8c, 0), '%x' % x, 'zeta %x' % G.get(0x214, 0)), []).append(1)
        if kind == 'DRAW' and st and st[-1] == 23: break
    print('   clears before the copy:', {k: len(v) for k, v in clr.items()})
    D = {}
    for a, st, kind, G, x in pm.full(m):
        if kind == 'DRAW' and G.get(0x214) == 0x1260000: D.setdefault((round(__import__('struct').unpack('>f', __import__('struct').pack('>I', G.get(0x394, 0)))[0], 6), round(__import__('struct').unpack('>f', __import__('struct').pack('>I', G.get(0x398, 0)))[0], 6), '1d78 %x' % G.get(0x1d78, 0)), []).append(st[-1] if st else 0)
    print('   depth range (0x394, 0x398) of the draws into this depth picture:', {k: (len(v), sorted(set(v))) for k, v in D.items()})
