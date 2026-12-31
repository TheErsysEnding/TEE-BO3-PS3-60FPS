"""trim2.py rec [K] [unit] [texel margin] [focal]: the RULE OF THE PART 'fxtrim' in Python: draws in the corners of the sprites of step 36 as the job will do it.
Table: per cell of the picture (level 0) how much is empty at left, right, top, bottom, in parts of the cell (unit 1/128, one texel margin: half for the bilinear filter, half for the rounding of the coordinates).
At run time a margin of K screen pixels is taken away again (the chip reads coarser picture levels for small sprites), worked out from distance and size of the sprite:
  m = K r / (2 f) * (|D| + 1.4143 a) * a * |D| / |(U x V) . D|     a = sqrt(|U|^2 + |V|^2), D = centre - camera, r = long side : short side of the cell in texels
Writes sim/trim_<rec>.bin and .arg for the simulator (-mem)."""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from sprite import *
from cells import dxt
rec = sys.argv[1]; K = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0; UNIT = int(sys.argv[3]) if len(sys.argv) > 3 else 128; TM = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; FOC = float(sys.argv[5]) if len(sys.argv) > 5 else 565.0
def tohalf(x): return int(np.array([x], np.float16).view(np.uint16)[0])
m, D = draws(rec); TX = {}; W = {}; stat = []; CAM = {}; mar = []
def camera(C, P):
    """position of the camera: vertex constant 411"""
    v = [struct.unpack('>f', struct.pack('>I', C.get(4 * 411 + c, 0)))[0] for c in range(4)]; return (1, np.array(v[:3])) if v[3] == 1 else None
def cut(off, w, h, five, c, nx, ny):
    """(l, r, t, b) in 1/UNIT of the cell"""
    key = (off, w, h, nx, ny)
    if key not in TX:
        q = dxt(m, off, w, h, five); A = q[0] > 0; cw, ch = w // nx, h // ny; T = []
        for k in range(nx * ny):
            Y = A[(k // nx) * ch:(k // nx + 1) * ch, (k % nx) * cw:(k % nx + 1) * cw]; ys, xs = np.nonzero(Y)
            if not len(ys): T.append(None); continue
            T.append([max(0, int(np.floor((v - TM) * UNIT / s))) for v, s in ((xs.min(), cw), (cw - 1 - xs.max(), cw), (ys.min(), ch), (ch - 1 - ys.max(), ch))])
        TX[key] = T
    return TX[key][c % (nx * ny)]
for d in D:
    G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0); f8 = G.get(0x1760, 0)
    if f0 & 0xffff != 0x2842 or f8 & 0xffff != 0x2843 or o0 >> 31: continue
    t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; fm = G[0x1a04] >> 8 & 0x9f
    if fm not in (0x86, 0x88): continue
    five = fm == 0x88; I = d['I']; n = 0; area = 0; S = []
    if len(I) % 6: continue
    for k in range(0, len(I), 6):
        q = [I[k], I[k + 1], I[k + 2], I[k + 4]]
        if I[k + 3] != I[k + 2] or I[k + 5] != I[k] or q != list(range(q[0], q[0] + 4)): continue
        raw = m.b(0xc0000000 + o0 + 40 * q[0], 160)
        if raw is not None: S.append((q[0], raw))
    if not S: continue
    A = np.array([struct.unpack_from('>3f', r, 40 * j) for q, r in S for j in range(4)]); key = tuple(d['C'].get(4 * 411 + i, 0) for i in range(4))
    if key not in CAM: CAM[key] = camera(d['C'], A); print('draw', d['n'], 'camera', CAM[key])
    if CAM[key] is None: print('draw', d['n'], 'no camera'); continue
    cam = CAM[key][1]
    for q0, raw in S:
        P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); H = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]
        u0, v0, g0, k0 = H[1]; cw, ch = H[2][0] - u0, H[0][1] - v0
        if cw <= 0 or ch <= 0 or cw > 1.01 or ch > 1.01: continue
        nx, ny = round(1 / cw), round(1 / ch); near = lambda x: int(x + 0.01)
        a = near(u0 * nx) + nx * near(v0 * ny); b = near(g0 * nx) + nx * near(k0 * ny); ta, tb = cut(t0, w, h, five, a, nx, ny), cut(t0, w, h, five, b, nx, ny)
        if ta is None and tb is None: continue
        T = [min(x, y) for x, y in zip(ta or tb, tb or ta)]
        U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2; Dv = c - cam; dd = np.linalg.norm(Dv); aa = np.sqrt(U @ U + V @ V); r = max(w * ny, h * nx) / min(w * ny, h * nx)
        nd = abs(np.cross(U, V) @ Dv); F = K * r * UNIT / (2 * FOC); mg = F * (dd + 1.4143 * aa) * aa * dd / max(nd, 1e-30); mi = int(min(mg, 1e6)) + 1; mar.append((d['n'], mi, dd, aa, T)); T = [max(0, x - mi) for x in T]
        X = [T[0] / UNIT, 1 - T[1] / UNIT, T[2] / UNIT, 1 - T[3] / UNIT]; n += 1
        if not any(T): area += 1; continue
        # coordinates: a half float number on the old line (cut off = towards the cell's left / top), the place follows from it; second picture: nearest half float number
        tr = lambda x: float((np.array([x], np.float32).view(np.uint32) & np.uint32(0xffffe000)).view(np.float32)[0]); nr = lambda x: float(((np.array([x], np.float32).view(np.uint32) + np.uint32(0x1000)) & np.uint32(0xffffe000)).view(np.float32)[0])
        A0 = [u0, u0, v0, v0]; DA = [H[2][0] - u0] * 2 + [H[0][1] - v0] * 2; G0 = [g0, g0, k0, k0]; DG = [H[2][2] - g0] * 2 + [H[0][3] - k0] * 2
        N = [tr(q + x * e) for q, x, e in zip(A0, X, DA)]; R = [(x - q) / e for x, q, e in zip(N, A0, DA)]; N2 = [nr(q + x * e) for q, x, e in zip(G0, R, DG)]; area += (R[1] - R[0]) * (R[3] - R[2])
        c = c + U * (R[0] + R[1] - 1) + V * (R[2] + R[3] - 1); U = U * (R[1] - R[0]); V = V * (R[3] - R[2]); new = bytearray(raw)
        for x in N + N2: assert float(np.float16(x)) == x, x
        for j, (p, u) in enumerate(((c - U + V, (N[0], N[3], N2[0], N2[3])), (c - U - V, (N[0], N[2], N2[0], N2[2])), (c + U - V, (N[1], N[2], N2[1], N2[2])), (c + U + V, (N[1], N[3], N2[1], N2[3])))):
            struct.pack_into('>3f', new, 40 * j, *p); struct.pack_into('>4H', new, 40 * j + 20, *[tohalf(x) for x in u])
        W[0xc0000000 + o0 + 40 * q0] = bytes(new)
    if n: stat.append((d['n'], n, area / n))
a0, a1 = min(W), max(W) + 160; buf = bytearray(m.b(a0, a1 - a0))
for a, b in W.items(): buf[a - a0:a - a0 + 160] = b
B = '@BO3@/build/wf2/mem/sim/trim_%s' % rec; open(B + '.bin', 'wb').write(buf); open(B + '.arg', 'w', newline='\n').write('-mem %x=trim_%s.bin' % (a0, rec))
print('sprites changed', len(W), 'memory %x+%x' % (a0, len(buf)), ' mean part of the area kept per draw (count):', ' '.join('%d:%.2f(%d)' % (n, x, c) for n, c, x in stat)); M = np.array([x[1] for x in mar]); print('margin in units: quartiles', np.percentile(M, (5, 25, 50, 75, 95)))
# option x: per draw: shaded pixels of the recorded picture (sim), sprites, margin, table, kept area
if len(sys.argv) > 6:
    f = {'frame3': 'stat3_draws.txt', 'frame2': 'stat_draws.txt', 'frame1': 'stat_frame1_draws.txt'}[rec]; L = [l.split() for l in open('@BO3@/build/wf2/sim/' + f)]; hd = L[0]; R = {int(q[2]): dict(zip(hd, q)) for q in L[1:] if q[1] == '36'}
    rows = []
    for n, c, x in stat:
        q = R.get(n); mm = [z for z in mar if z[0] == n]; G = [d for d in D if d['n'] == n][0]['G']
        if q: rows.append((4 * int(q['shadedq']), n, c, x, '%x' % (G[0x1a00] & 0xfffffff), '%dx%d' % (G[0x1a18] >> 16, G[0x1a18] & 0xffff), ' '.join('%d/%s(%.0f %.0f)' % (z[1], '-'.join(map(str, z[4])), z[2], z[3]) for z in mm[:4]), int(q['unchanged'])))
    rows.sort(reverse=True); tot = sum(r[0] for r in rows); print('shaded', tot, 'of', sum(4 * int(q['shadedq']) for q in R.values()))
    for r in rows[:26]: print('%8d unchanged %3d%% draw %d sprites %d kept %.2f pic %s %s  margin/table(dist size): %s' % (r[0], 100 * r[7] / max(1, r[0]), r[1], r[2], r[3], r[4], r[5], r[6]))
