"""trim1.py rec [margin]: draws in the corners of the sprites of step 36 to the box in which their picture has any effect, as a changed vertex memory for the simulator (-mem).
Position and picture coordinates are linear over the sprite, so nothing moves on the screen, only empty border is not drawn."""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from sprite import *
from cells import dxt, level
def tohalf(x): return int(np.array([x], np.float16).view(np.uint16)[0])
rec = sys.argv[1]; MARG = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; UNIT = int(sys.argv[3]) if len(sys.argv) > 3 else 0; LEV = int(sys.argv[4]) if len(sys.argv) > 4 else 3
m, D = draws(rec); TX = {}; lo, hi = 1 << 32, 0; W = {}; stat = []
def tex(off, w, h, five):
    if (off, w, h) not in TX: TX[off, w, h] = [None] * LEV
    r = []
    for l in range(LEV):
        if TX[off, w, h][l] is None:
            o, lw, lh = level(off, w, h, five, l); q = dxt(m, o, lw, lh, five); TX[off, w, h][l] = (q[0] if five else q[1].max(2)) > 0 if q else None
        r.append(TX[off, w, h][l])
    return r
def box(off, w, h, five, c, nx, ny):
    """box of the cell number c in parts of the cell: over the first LEV levels, each with MARG texels around (bilinear filter)"""
    b = [1.0, 1.0, 0.0, 0.0]; cx, cy = c % nx, c // nx
    for l, X in enumerate(tex(off, w, h, five)):
        H, V = X.shape; cw, ch = H // ny, V // nx; Y = X[cy * cw:(cy + 1) * cw, cx * ch:(cx + 1) * ch]; ys, xs = np.nonzero(Y)
        if cw < 8 or ch < 8 or not len(ys): continue
        b = [min(b[0], (xs.min() - MARG) / ch), min(b[1], (ys.min() - MARG) / cw), max(b[2], (xs.max() + 1 + MARG) / ch), max(b[3], (ys.max() + 1 + MARG) / cw)]
    b = [max(0, b[0]), max(0, b[1]), min(1, b[2]), min(1, b[3])]
    if UNIT: b = [np.floor(b[0] * UNIT) / UNIT, np.floor(b[1] * UNIT) / UNIT, np.ceil(b[2] * UNIT) / UNIT, np.ceil(b[3] * UNIT) / UNIT]
    return b
for d in D:
    G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0); f8 = G.get(0x1760, 0)
    if f0 & 0xffff != 0x2842 or f8 & 0xffff != 0x2843 or o0 >> 31: continue
    t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; fm = G[0x1a04] >> 8 & 0x9f
    if fm not in (0x86, 0x88): continue
    five = fm == 0x88; I = d['I']; n = 0; area = 0
    if len(I) % 6: continue
    for k in range(0, len(I), 6):
        q = [I[k], I[k + 1], I[k + 2], I[k + 4]]
        if I[k + 3] != I[k + 2] or I[k + 5] != I[k] or q != list(range(q[0], q[0] + 4)): continue
        P = []; raw = m.b(0xc0000000 + o0 + 40 * q[0], 160)
        if raw is None: continue
        P = [struct.unpack_from('>3f', raw, 40 * j) for j in range(4)]; U = [struct.unpack_from('>4H', raw, 40 * j + 20) for j in range(4)]; H = [[half(x) for x in u] for u in U]
        u0, u1, v0, v1 = H[1][0], H[2][0], H[1][1], H[0][1]; cw, ch = u1 - u0, v1 - v0
        if cw <= 0 or ch <= 0 or cw > 1.01 or ch > 1.01: continue
        nx, ny = round(1 / cw), round(1 / ch); a = round(u0 * nx) + nx * round(v0 * ny); b = round(H[1][2] * nx) + nx * round(H[1][3] * ny)
        ba, bb = box(t0, w, h, five, a, nx, ny), box(t0, w, h, five, b, nx, ny); B = [min(ba[0], bb[0]), min(ba[1], bb[1]), max(ba[2], bb[2]), max(ba[3], bb[3])]
        if B[2] <= B[0] or B[3] <= B[1]: B = [0, 0, 1 / 16, 1 / 16]
        # as the job does it: P(s, t) = centre + U (1 - 2 s) + V (1 - 2 t); corners 0 (0, 1)  1 (0, 0)  2 (1, 0)  3 (1, 1)
        # the picture coordinate of the new corner is a half float number on the old line (first picture exact), the place follows from it
        P = np.array(P, float); E1 = P[2] - P[1]; E2 = P[0] - P[1]; new = bytearray(raw); (hu0, hv0, gu0, gv0), (hu1, hv1, gu1, gv1) = H[1], H[3]
        def side(x, h0, h1, up):
            if x <= 0: return 0.0, h0
            if x >= 1: return 1.0, h1
            t = np.float16(h0 + x * (h1 - h0))
            while not up and t > h0 + x * (h1 - h0): t = np.nextafter(t, np.float16(-1))
            while up and t < h0 + x * (h1 - h0): t = np.nextafter(t, np.float16(9))
            t = float(t); r = (t - h0) / (h1 - h0); return (r, t) if 0 <= r <= 1 else (0.0, h0) if r < 0 else (1.0, h1)
        (sa, ua), (sb, ub), (ta, va), (tb, vb) = side(B[0], hu0, hu1, 0), side(B[2], hu0, hu1, 1), side(B[1], hv0, hv1, 0), side(B[3], hv0, hv1, 1)
        g = lambda x, a, b: a if x == 0 else b if x == 1 else float(np.float16(a + x * (b - a)))
        for j, (s, t, u, v) in enumerate(((sa, tb, ua, vb), (sa, ta, ua, va), (sb, ta, ub, va), (sb, tb, ub, vb))):
            struct.pack_into('>3f', new, 40 * j, *(P[1] + E1 * s + E2 * t)); struct.pack_into('>4H', new, 40 * j + 20, *[tohalf(x) for x in (u, v, g(s, gu0, gu1), g(t, gv0, gv1))])
        B = [sa, ta, sb, tb]
        W[0xc0000000 + o0 + 40 * q[0]] = bytes(new); n += 1; area += (B[2] - B[0]) * (B[3] - B[1])
    if n: stat.append((d['n'], n, area / n))
a0, a1 = min(W), max(W) + 160; buf = bytearray(m.b(a0, a1 - a0))
for a, b in W.items(): buf[a - a0:a - a0 + 160] = b
open('@BO3@/build/wf2/mem/sim/trim_%s.bin' % rec, 'wb').write(buf); print('sprites', len(W), 'memory %x+%x' % (a0, len(buf)), ' mean part of the area kept per draw:', ' '.join('%d:%.2f' % (n, x) for n, c, x in stat))
open('@BO3@/build/wf2/mem/sim/trim_%s.arg' % rec, 'w', newline='\n').write('-mem %x=trim_%s.bin' % (a0, rec))
