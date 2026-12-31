"""behind.py: which registers that far.S leaves in another state than the game are written again before they matter behind the triangle of step 13?  (colour mask 324, blending 310 314 318 320)"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/sim'); import recfile, numpy as np
Q = (0x324, 0x310, 0x314, 0x318, 0x320)
for name in ('frame1', 'frame2', 'frame3'):
    try: F = recfile.Rec(name)
    except Exception as e: print(name, 'not there', e); continue
    H = F.H; b, l, o = [r for r in F.reg if r[0] == 0x30000000][0]; W = np.memmap(F.path, dtype='>u4', mode='r', offset=o, shape=(l // 4,)); a = F.start(); base = H[14] + H[15] * 96; ret = []; S = []; dr = {}; n = 0; act = 0; seen = {}; rep = []; R = {}; first = None; done = 0
    while n < 4000000 and not done:
        n += 1
        if a == H[2]: break
        w = int(W[(a - b) >> 2])
        if w & 0xe0000003 == 0x20000000 or w & 3 == 1: a = b + (w & (0x1ffffffc if w & 3 != 1 else 0xfffffffc)); continue
        if w & 3 == 2: ret.append(a + 4); a = b + (w & 0x1ffffffc); continue
        if w == 0x20000: a = ret.pop(); continue
        c = w >> 18 & 0x7ff; ni = w >> 30 & 1; me = w & 0xfffc
        for i in range(c):
            x = me if ni else me + 4 * i; v = int(W[(a - b + 4 + 4 * i) >> 2])
            if x == 0x1800:
                q = (v >> 4 & 0xfffff) - base
                if 0 <= q < 96: s = q >> 1; S = (S[:-1] if S and S[-1] == s else S) if q & 1 else S + [s]
            elif x in Q:
                if act and x not in seen: seen[x] = (act, S[-1:], v)
                R[x] = v
            elif x == 0x1808 and v:
                st = S[-1] if S else -1; dr[st] = dr.get(st, 0) + 1
                if act:
                    miss = [q for q in Q if q not in seen]
                    if 0x324 not in seen or (R.get(0x310) and [q for q in Q[1:] if q not in seen]) or 0x310 not in seen: rep.append(('draw', st, dr[st], ['%x' % q for q in miss], '324=%x 310=%x' % (R.get(0x324, 0), R.get(0x310, 0))))
                    act += 1
                    if not miss: done = 1
                if st == 13 and not act: act = 1; first = (R.get(0x324), R.get(0x310))
            elif x == 0x1d94 and act and 0x324 not in seen: rep.append(('clear', S[-1:], hex(v)))
        a += 4 + 4 * c
    print(name, 'state of the triangle in the game: 324=%x 310=%x' % (first[0], first[1] or 0) if first else 'no triangle', '| written again (number of the next draw, step, value):', {'%x' % k: (d, s, '%x' % v) for k, (d, s, v) in seen.items()}, '| draws or clears that would see the other state:', rep[:6], len(rep), '| all written before draw', act)
