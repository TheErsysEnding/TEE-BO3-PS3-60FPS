"""sciss.py: scissor, viewport and clip rectangle of the target between the clear of the scene and the triangle on the far plane in the recordings: who writes them, what is set at both"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/sim'); import recfile, numpy as np
Q = {0x8c0: 'sc_x', 0x8c4: 'sc_y', 0xa00: 'vp_x', 0xa04: 'vp_y', 0x200: 'clip_x', 0x204: 'clip_y', 0x210: 'colour', 0x214: 'depth', 0x2b8: 'window', 0x2c0: 'win0x', 0x2c4: 'win0y'}
for name in ('frame1', 'frame2', 'frame3'):
    F = recfile.Rec(name); H = F.H; b, l, o = [r for r in F.reg if r[0] == 0x30000000][0]; W = np.memmap(F.path, dtype='>u4', mode='r', offset=o, shape=(l // 4,)); a = F.start(); base = H[14] + H[15] * 96; ret = []; S = []; n = 0; R = {}; out = []; on = 0; dr = 0
    while n < 4000000:
        n += 1
        if a == H[2]: break
        w = int(W[(a - b) >> 2])
        if w & 0xe0000003 == 0x20000000 or w & 3 == 1: a = b + (w & (0x1ffffffc if w & 3 != 1 else 0xfffffffc)); continue
        if w & 3 == 2: ret.append(a + 4); a = b + (w & 0x1ffffffc); continue
        if w == 0x20000: a = ret.pop(); continue
        c = w >> 18 & 0x7ff; ni = w >> 30 & 1; me = w & 0xfffc; stop = 0
        for i in range(c):
            x = me if ni else me + 4 * i; v = int(W[(a - b + 4 + 4 * i) >> 2])
            if x == 0x1800:
                q = (v >> 4 & 0xfffff) - base
                if 0 <= q < 96: s = q >> 1; S = (S[:-1] if S and S[-1] == s else S) if q & 1 else S + [s]
            if x in Q:
                R[x] = v
                if on: out.append((S[-1:] or [-1], 'depth %d' % len(ret), '%s=%x' % (Q[x], v), 'draws before %d' % dr))
            if x == 0x1808 and v: dr += 1
            if x == 0x1808 and v and S[-1:] == [13]: stop = 1
            if x == 0x1d94 and v == 0xf3 and R.get(0x210) in (0xf80000, 0x9c0000) and not on: on = 1; dr = 0; print(name, 'clear at step', S[-1:], {Q[k]: '%x' % z for k, z in R.items()})
        a += 4 + 4 * c
        if stop and on: break
    print('   triangle:', {Q[k]: '%x' % z for k, z in R.items()}, '\n   written in between:', out[:40], len(out))
