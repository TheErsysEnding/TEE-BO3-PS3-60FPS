"""before.py: the last targets that are set in front of the clear of the scene (recordings), and the numbers of the game's record 'present target' in the snapshots"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/sim'); import recfile, numpy as np
for name in ('frame1', 'frame2', 'frame3'):
    F = recfile.Rec(name); H = F.H; b, l, o = [r for r in F.reg if r[0] == 0x30000000][0]; W = np.memmap(F.path, dtype='>u4', mode='r', offset=o, shape=(l // 4,)); a = F.start(); base = H[14] + H[15] * 96; ret = []; S = []; n = 0; L = []; R = {}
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
            R[x] = v
            if x == 0x214: L.append((S[-1:] or [-1], 'colour %x depth %x' % (R.get(0x210, 0), v)))
            if x == 0x1d94 and v == 0xf3 and R.get(0x210) == 0xf80000: stop = 1
        a += 4 + 4 * c
        if stop: break
    print(name, 'targets in front of the clear of the scene, in order:', L[-6:], 'number', len(L))
