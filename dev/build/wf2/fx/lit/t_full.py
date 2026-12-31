"""t_full.py [build] [scenes]: many clouds in one list, so that the pieces of the command memory end at many different places inside of the draws of the clouds: every visible drop is drawn, everything else the same;
prints where the pieces ended (words left in front of the jump)"""
import sys, os; A0 = sys.argv[1:]; sys.argv = ['x', A0[0] if A0 else 'bo3zmt35s']; from t_build import *
N = int(A0[1]) if len(A0) > 1 else 8; m = Mem(); base = program(); im, B, other = part(H + 'pc/live/part.json'); posb = m.u(0x1967880 + 108) + 16; buf = 0x30000000 + (posb & 0x7fffffff); pos = (2 * m.arr(buf, 3072, '>i2').reshape(-1, 3).astype(float) + 1) / 65535
W = [(a, b) for a, b in B if 0xd42000 <= a < 0x2000000] + [(WORK, P32(0, posb, (DST - 0x30000000) | 0x80000000, 0))]; fd = 0x1997400; V = m.u(fd + 0xda2cc); q = m.u(m.u(V + 1904) + 48 * 19); n = m.u(m.u(V + 1904) + 48 * 19 + 4); K = [int.from_bytes(m.arr(q + 8 * i, 2).tobytes(), 'big') for i in range(n)]
cl = [k for k in K if k >> 52 & 15 == 11]; sp = [k for k in K if k >> 52 & 15 == 9]; rng = np.random.default_rng(5); bv = m.arr(V, 0x60, '>f4').astype(np.float64); C = []
for t in range(N):
    keys = []
    for i in range(50): keys += [cl[j] for j in rng.permutation(len(cl))[:rng.integers(1, 7)]] + [sp[j] for j in rng.permutation(len(sp))[:rng.integers(0, 4)]]
    C.append(dict(put=[(V, newview(bv, rng, t))] if t else [], keys=keys))
a = multi('o' + BU[-4:], base, C, m, dump=0x80000); b = multi('n' + BU[-4:], im, [dict(c, put=c['put'] + W) for c in C], m, dump=0x80000); T = [0] * 4; J = collections.Counter(); P = 0
for x, y in zip(a, b):
    compare(x, y, pos, posb, T); O = follow2(y, True); P += sum(o[1] == 'jump' for o in O)
    for i, o in enumerate(O):
        if o[1] == 'jump' and i: J['cloud' if any(type(z[1]) is int and z[1] & 0xfffc in (0x1824, 0x1680, 0x1714) for z in O[max(0, i - 6):i + 6]) else 'other'] += 1
print('%d lists with clouds in all places: clouds %d, drops inside %d, drawn %d, clouds without a drop %d, missing 0, everything else the same; pieces %d, ends near the draw of a cloud %d; command bytes %s -> %s' % (N, T[0], T[1], T[2], T[3], P, J['cloud'], [x.used for x in a][:4], [x.used for x in b][:4]))
