"""hudsync.py rec: the end of the picture: every draw of steps 41, 45 and 2 with its target, its textures (offsets) and the waits (0x110), texture cache clears (0x1fd8) and clears in front of it"""
import sys, os, struct, numpy as np
sys.path.insert(0, '@BO3@/build/wf2/sim'); import recfile
name = sys.argv[1]; F = recfile.Rec(name); H = F.H; b, l, o = [r for r in F.reg if r[0] == 0x30000000][0]; W = np.memmap(F.path, dtype='>u4', mode='r', offset=o, shape=(l // 4,))
a = F.start(); base = H[14] + H[15] * 96; ret = []; S = []; R = {}; n = 0; ev = []; nd = {}; tgt = {}; order = 0; last = {}
want = set(map(int, sys.argv[2].split(','))) if len(sys.argv) > 2 else {41, 45, 2}
while n < 4000000:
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
            if 0 <= q < 96:
                if q & 1: S = S[:-1] if S and S[-1] == q >> 1 else S
                else: S.append(q >> 1); nd[q >> 1] = 0
        elif x in (0x110, 0x1fd8, 0x1d94, 0x100, 0x1d70, 0x1d74, 0x6c, 0x64, 0x68, 0xe000, 0xe920, 0xeb00): ev.append('%x=%x' % (x, v))
        elif x in (0x208, 0x210, 0x214, 0x20c, 0x200, 0x204) and R.get(x) != v: ev.append('%x:%x' % (x, v)); R[x] = v
        elif x == 0x1808:
            if v: continue
            s = S[-1] if S else -1; t = []
            for u in range(16):
                if R.get(0x1a0c + 32 * u, 0) & 0x80000000:
                    of, fm = R.get(0x1a00 + 32 * u, 0), R.get(0x1a04 + 32 * u, 0); loc = fm & 3; k = (of, loc); wr = last.get(k); t.append('%x%s%s' % (of, 'm' if loc == 2 else '', '(written by %d:%d, %d draws ago)' % (wr[0], wr[1], order - wr[2]) if wr else ''))
            if s in want: print('%2d:%-3d target %x | %s | textures %s' % (s, nd.get(s, 0), R.get(0x210, 0), ' '.join(ev[-14:]), ' '.join(t)))
            ev = []; last[(R.get(0x210, 0), 1)] = (s, nd.get(s, 0), order); nd[s] = nd.get(s, 0) + 1; order += 1
        else: R[x] = v
    a += 4 + 4 * c
print('end', ev[-10:])
