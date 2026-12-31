"""vpcheck.py: does the test inside the filter (check(): 'this vertex program calculates the usual position') accept the vertex programs of the map as they are and as version 20 rewrites them?
input: attack_vp/progs.bin (all programs of the map) and attack_vp/ship/out6.bin (the same behind attack_vp's converter with the table exact6). The machine code of the filter does the test."""
import sys, struct, collections, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/models/v2']; sys.stdout.reconfigure(encoding='utf8', errors='replace'); import msim; from msim import P32
A = '@BO3@/build/wf2/attack_vp/'; SYM = {l.split()[2]: int(l.split()[0], 16) for l in open('@BO3@/build/wf2/models/v2/filt/filt.sym') if len(l.split()) == 3}
def load(f):
    d = np.fromfile(f, '<u4'); n = int(d[0]); k = 1; R = []
    for i in range(n): a, nw = int(d[k]), int(d[k + 1]); R.append((a, d[k + 2:k + 2 + nw])); k += 2 + nw
    return R
def ask(R):
    s = msim.Script(); blob = bytearray(open('@BO3@/build/wf2/models/v2/filt/filt.bin', 'rb').read()); blob[28:32] = P32(1); ea = 0x30000000 + 0x100; E = []
    for a, w in R: ea = (ea + 127 & ~127) + (a & 127); E.append(ea); s.M(ea, w.astype('>u4').tobytes() + P32(0x20000)); ea += 4 * len(w) + 4
    assert ea < 0x30200000
    for e in E: s.L(0x27000, blob); s.R(0, 0x3fffc); s.R(1, 0x3ff00, 0x3000); s.R(3, e); s.X(SYM['check'], None, 0); s.r(3)
    O, t, rc = msim.run('filt', [('-', 0x30000000, 0x200000, 0)], s, 'vpc'); assert rc == 0 and len(O) == 2 * len(R), (rc, t[-600:]); return [struct.unpack('>4I', O[2 * i + 1][2])[0] for i in range(len(R))]
F = sys.argv[1:] or [A + 'progs.bin', A + 'ship/out6.bin']; L = [load(f) for f in F]; Q = [ask(r) for r in L]; print([len(r) for r in L], [collections.Counter(q) for q in Q])
if len(L) == 2:
    assert [a for a, w in L[0]] == [a for a, w in L[1]]; T = collections.Counter(); B = []
    for (a, w), (b, v), x, y in zip(L[0], L[1], *Q):
        ch = len(w) != len(v) or (w != v).any(); fig = int(w[5]) >> 27 == 9 if len(w) > 7 else 0; T['rewritten' if ch else 'as it was', 'accepted' if x == 1 else 'refused %d' % x, '-> accepted' if y == 1 else '-> refused %d' % y] += 1
        if x == 1 and y != 1: B.append('%x' % a)
    for k, n in sorted(T.items()): print(n, *k)
    print('accepted before, not any more:', B)
