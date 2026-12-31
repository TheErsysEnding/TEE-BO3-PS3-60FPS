"""proj.py snap stage: which words of the camera record change the matrix (constants 372..379) that r_draw_lit writes for this step? One process, one run of the job per word."""
import sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); import msim, simlib, struct, numpy as np, collections
import snap, litjob
name, stage = ARG[0], int(ARG[1]); m = snap.S(name); cur = m.u(0xe0be58); fd = {0x1a8ac80: 0x1997400, 0x1997400: 0x1a8ac80}[cur]; cmd = litjob.cmdwords(m, fd, stage); v = cmd[2]; pool = m.u(fd + 0xca508); used = m.u(fd + 0xda268); base = pool + used; N = 0x30000 if stage == 2 else 0x8000
rec = m.arr(v, 128); W = [None] + [k for k in range(0, 0x150 // 4)]; s = msim.Script(); IMG = open('@BO3@/build/spe/new/r_draw_lit.bin', 'rb').read(); a0 = m.arr(fd + 0xda260, 4).tobytes()
for k in W:
    s.L(0, bytes(0x40000)); s.L(0x4000, IMG); s.M(fd + 0xda260, a0); s.M(base, bytes(N)); s.M(v, rec.tobytes())
    if k is not None:
        x = m.f(v + 4 * k); s.M(v + 4 * k, struct.pack('>f', x * 1.25 + 0.125) if 1e-6 < abs(x) < 1e6 or x == 0 else struct.pack('>I', m.u(v + 4 * k)))
    litjob.start(s, m, cmd); s.D(base, N)
O, txt, rc = msim.run('lit19', litjob.setup(name), s, 'proj', dict(SECS=300)); print('rc', rc, txt[-300:])
def follow(rd, a, lo, hi):
    """like litjob.follow, but stops at a jump to a place that was already read"""
    O = []; seen = set()
    while 1:
        x = rd(a)
        if x is None or len(O) > 60000: return O
        if x & 0xe0000003 == 0x20000000:
            t = 0x30000000 + (x & 0x1ffffffc)
            if t in seen or not lo <= t < hi: return O
            seen.add(t); a = t; continue
        if x & 3 == 2 or x == 0x20000 or x == 0: O.append((a, 0, ())); a += 4; continue
        n = x >> 18 & 0x7ff; O.append((a, x, tuple(rd(a + 4 + 4 * k) or 0 for k in range(n)))); a += 4 + 4 * n
def consts(d):
    w = np.frombuffer(d, '>u4'); rd = lambda a: int(w[(a - base) // 4]) if base <= a < base + N else None; S = follow(rd, base, base, base + N); K = collections.OrderedDict(); nd = 0
    for a, x, V in S:
        if x in ('jump', 'call', 'return', 'outside', 0): continue
        if x & 0xffff == 0x1efc:
            for i in range(0, len(V) - 1, 4): K.setdefault(V[0] + i // 4, []).append(tuple(V[1 + i:5 + i]))
        if x & 0xffff == 0x1808 and V[0]: nd += 1
    return K, nd
D = [o[2] for o in O if o[0] == 'D']; K0, n0 = consts(D[0]); f = lambda t: ['%.7g' % struct.unpack('>f', struct.pack('>I', q))[0] for q in t]
print('draws', n0, 'constants written', {k: len(set(v)) for k, v in K0.items() if 372 <= k < 396})
for k in range(372, 380): print(k, [f(t) for t in sorted(set(K0.get(k, [])))][:4])
print('view +0x80', [f(rec[32 + 4 * i:36 + 4 * i].tolist()) for i in range(4)], 'eye', f(rec[64:68].tolist()))
R = {}
for k, d in zip(W[1:], D[1:]):
    K, n = consts(d); ch = [c for c in range(372, 380) if K.get(c) != K0.get(c)]
    comp = sorted({(c, i) for c in ch for p, q in zip(K.get(c, []), K0.get(c, [])) for i in range(4) if p[i] != q[i]}); oth = [c for c in K if K.get(c) != K0.get(c) and not 372 <= c < 380]
    if comp or n != n0: R[k] = comp; print('view +%03x (%.6g) changes %s%s' % (4 * k, m.f(v + 4 * k), ' '.join('c%d.%s' % (c, 'xyzw'[i]) for c, i in comp), '' if n == n0 else '  DRAWS %d' % n))
