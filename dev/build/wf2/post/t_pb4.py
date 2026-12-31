"""t_pb4.py: offline test of pb4.S / pb4.c with the real draw function of the game in the interpreter: only the wanted words of the wanted pass are different, everything is put back behind it"""
import sys, struct; AR = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post', '@BO3@/src']
import ppcrun, pb4 as pb2, pb, pbsets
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
for s in AR or ['small', 'reads']:
    V = pb2.make([s]); o, y = pb2.blocks(V, 7744); m.reset(); m.write(0xd40000, o)
    for i, x in enumerate(pb.SITES): m.w32(x, pb.bl(x, y['pb_e0'] + 8 * i))
    for k in range(len(V)):
        r = m.call(y['pb_set'], k); assert r.stop == 'ret' and not r.abi
        for _ in range(3): (B, SB), n = run(0x3d5ae0, vp)
        A0, SA = A[0]; i = j = 0; diff = []
        while i < len(A0) and j < len(B):
            q = {str(z) if isinstance(z, (tuple, str)) else '%x' % z: '%x' % B[j][0].get(z, 0) for z in set(A0[i][0]) | set(B[j][0]) if A0[i][0].get(z) != B[j][0].get(z)}; cn = 1
            while j + cn < len(B) and B[j + cn][1] == B[j][1] and B[j + cn][0] == B[j][0] and (len(B) - len(A0)) >= cn: cn += 1
            if B[j][1] != A0[i][1]: diff.append((i, 'corners')); bad += 1
            [q.pop(r, None) for r in ('call', '181c', '1680', '16a0', '1824')]      # ring buffer of the game, moves on with every picture
            if q or cn > 1: diff.append((i, q, cn))
            i += 1; j += cn
        z = {q for q in SA if SA[q] != SB.get(q)} | {q for q in SB if q not in SA and q not in (0x110,)}; z -= {'call', 0x181c, 0x1680, 0x16a0, 0x1824}
        if z: bad += 1
        print('%-32s %s%s' % (V[k][0], diff or 'same', '  STATE AT THE END: %s' % sorted(map(str, z)) if z else ''))
print('errors', bad)
