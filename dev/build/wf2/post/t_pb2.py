"""t_pb2.py: offline test of pb2.S / pb2.c with the real draw function of the game in the interpreter: every pass has the same state as before, the strips cover the target exactly once, scissor and 1d60 are put back"""
import sys, struct; AR = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post', '@BO3@/src']
import ppcrun, pb2, pb, pbsets
def draws(b):
    """[(state, inline data)] of all draws in a piece of command buffer"""
    w = struct.unpack('>%dI' % (len(b) // 4), b); i = 0; S = {}; D = []; inl = []; on = 0; ctl = []
    while i < len(w):
        h = w[i]
        if h & 0xa0000003: ctl.append(h); S['call'] = h; i += 1; continue
        n = h >> 18 & 2047; m = h & 0xfffc
        for k in range(n):
            r = m if h >> 30 & 1 else m + 4 * k; v = w[i + 1 + k]
            if r == 0x1808: on = v; (inl.clear() if v else D.append((dict(S), tuple(inl))))
            elif r == 0x1818: inl.append(v)
            elif r in (0x1800, 0x100, 0x110) or not r: pass
            elif r == 0x1efc: base = v
            elif 0x1f00 <= r < 0x1f80: S['c', base, r] = v
            else: S[r] = v
        i += 1 + n
    return D, S
m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); m.map(0x40100000, 0x100000); ctx = m.r32(0xa79bd4); c = m.r32(ctx + 160); m.w32(c + 8, 0x30100000); m.w32(c + 4, 0x30180000); m.hook(0xa3b684, ret=0); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc) + 2608 * m.r32(g + 0xda2c4)
m.map(0xc31c0000, 0x40000); [m.write(a, pbsets.orig(a, pbsets.LEN[a])) for a in pbsets.LEN]
if not m.mapped(0xd40000, 0x20000): m.map(0xd40000, 0x20000)
m.keep()
def run(f, *a): m.w32(c + 8, 0x30100000); r = m.call(f, *a); assert r.stop == 'ret' and not r.abi, (r.stop, r.abi); return draws(m.read(0x30100000, m.r32(c + 8) - 0x30100000)), r.n
A = [run(0x3d5ae0, vp) for _ in range(3)][-1]; A23 = [run(0x3cdba8, vp, 1) for _ in range(3)][-1] if 0 else None
print('original: %d draws, %d instructions' % (len(A[0][0]), A[1]))
bad = 0
for s in AR or ['strips', 'regs', 'both']:
    V = pb2.make([s]); o, y = pb2.blocks(V, 7744); m.reset(); m.write(0xd40000, o)
    for i, x in enumerate(pb.SITES): m.w32(x, pb.bl(x, y['pb_e0'] + 8 * i))
    for k in range(len(V)):
        m.keep() if 0 else None; r = m.call(y['pb_set'], k); assert r.stop == 'ret' and not r.abi
        for _ in range(3): (B, SB), n = run(0x3d5ae0, vp)
        G = []
        for st, inl in B:
            key = {q: v for q, v in st.items() if q not in (0x8c0, 0x8c4, 0x1d60)}
            sc = (st[0x8c0] & 0xffff, st[0x8c0] >> 16, st[0x8c4] & 0xffff, st[0x8c4] >> 16, st[0x1d60])
            if G and G[-1][0] == key and G[-1][1] == inl: G[-1][2].append(sc)
            else: G.append((key, inl, [sc]))
        e = []; A0 = A[0][0]
        if len(G) != len(A0): e.append('number of passes %d / %d' % (len(G), len(A0)))
        for j, ((st, inl), (key, il, sc)) in enumerate(zip(A0, G)):
            ka = {q: v for q, v in st.items() if q not in (0x8c0, 0x8c4, 0x1d60)}; ring = {q for q in ka if ka[q] != key.get(q)}
            W, X, HH, Y = st[0x8c0] >> 16, st[0x8c0] & 0xffff, st[0x8c4] >> 16, st[0x8c4] & 0xffff; p = X
            for x0, w, y0, h, rg in sc:
                if x0 != p or y0 != Y or h != HH: e.append('pass %d: strip %s' % (j, (x0, w, y0, h)))
                p = x0 + w
            if p != X + W or il != inl or ring: e.append('pass %d: end %d, corners %s, state %s' % (j, p, il == inl, sorted(map(str, ring))[:6]))
        SA = A[0][1]; z = {q for q in SA if SA[q] != SB.get(q)}
        if z: e.append('state at the end: %s' % sorted(map(str, z))[:6])
        bad += len(e); print('%-34s strips per pass %s  1d60 %s  %d instructions  %s' % (V[k][0], [len(x[2]) for x in G], ['%x' % (x[2][0][4] >> 24) for x in G], n, e or 'ok'))
print('errors', bad)
