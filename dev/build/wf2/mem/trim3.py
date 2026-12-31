"""trim3.py rec [K=3] [focal=400] [flat=0.05] [x]: the RULE OF THE PART 'fxtrim' in Python, final form (trim2.py = the form before): draws in the corners of the sprites of step 36 as the job does it.
Only sprites that stand parallel to the picture plane (depth of all corners equal within 'flat' units; that is every normal billboard): then depth, soft edge and fading near the camera are the same everywhere on the sprite and cutting changes nothing of them.
Table: boxes.py (all picture levels, neighbour cells).  Run time: margin m = F w / min(|U|, |V|) in 1/128 of the cell, F = K r 128 / (2 focal), w = depth of the sprite, r = long side : short side of the cell in texels.
focal: 565 is right for the normal picture (960x720), 400 leaves room for a view 1.4 times as wide (split screen).
Writes sim/trim_<rec>.bin and .arg for the simulator (-mem)."""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from sprite import *
from boxes import table
ARG = sys.argv[1:]; rec = ARG[0]; K = float(ARG[1]) if len(ARG) > 1 else 3.0; FOC = float(ARG[2]) if len(ARG) > 2 else 400.0; FLAT = float(ARG[3]) if len(ARG) > 3 else 0.0498046875
def tohalf(x): return int(np.array([x], np.float16).view(np.uint16)[0])
def vec(C, i): return np.array([struct.unpack('>f', struct.pack('>I', C.get(4 * i + c, 0)))[0] for c in range(4)])
def entries(T, nx, ny):
    """8 entries as in the element: union of the cells that share one"""
    n = nx * ny; sh = max(0, n.bit_length() - 1 - 3); E = [None] * 8
    for i in range(max(8, n)):
        t = T[i % n]; k = i >> sh & 7 if n > 8 else i
        if n <= 8 and i >= 8: break
        if t is not None: E[k] = t if E[k] is None else tuple(map(min, E[k], t))
    return [e or (0, 0, 0, 0) for e in E], sh
if __name__ == '__main__':
    m, D = draws(rec); TX = {}; W = {}; stat = []; mar = []; why = {}
    for d in D:
        G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0); f8 = G.get(0x1760, 0)
        if f0 & 0xffff != 0x2842 or f8 & 0xffff != 0x2843 or o0 >> 31: continue
        t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; fm = G[0x1a04] >> 8 & 0x9f; mips = G[0x1a04] >> 16 & 15
        if fm not in (0x86, 0x88): continue
        I = d['I']; n = 0; area = 0; cam = vec(d['C'], 411); assert cam[3] == 1; F3 = np.array([vec(d['C'], i)[3] for i in (372, 373, 374)])
        if len(I) % 6: continue
        for k in range(0, len(I), 6):
            q = [I[k], I[k + 1], I[k + 2], I[k + 4]]
            if I[k + 3] != I[k + 2] or I[k + 5] != I[k] or q != list(range(q[0], q[0] + 4)): continue
            raw = m.b(0xc0000000 + o0 + 40 * q[0], 160)
            if raw is None: continue
            n += 1; P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); H = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]; u0, v0, g0, k0 = H[1]; cw, ch = H[2][0] - u0, H[0][1] - v0
            def no(x): why[x] = why.get(x, 0) + 1
            if cw <= 0 or ch <= 0 or cw > 1.01 or ch > 1.01: area += 1; no('odd coordinates'); continue
            nx, ny = round(1 / cw), round(1 / ch); near = lambda x: int(x + 0.01); a = near(u0 * nx) + nx * near(v0 * ny); b = near(g0 * nx) + nx * near(k0 * ny); key = (t0, w, h, nx, ny)
            U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2; dep = (c - cam[:3]) @ F3; dl = abs(U @ F3) + abs(V @ F3); mi = min(np.linalg.norm(U), np.linalg.norm(V))
            if dl >= FLAT or dep <= 1: area += 1; no('not parallel to the picture'); continue
            if key not in TX: TX[key] = entries(table(m, t0, w, h, fm == 0x88, mips, nx, ny), nx, ny) if w // nx >= 8 and h // ny >= 8 and nx * ny <= 64 else ([(0,) * 4] * 8, 0)
            E, sh = TX[key]; T = list(map(min, E[a >> sh & 7], E[b >> sh & 7])); r = max(w * ny, h * nx) / min(w * ny, h * nx); F = K * r * 128 / (2 * FOC); mg = int(min(F * dep / max(mi, 1e-9), 1e6)) + 1; mar.append(mg)
            T = [max(0, x - mg) for x in T]; X = [T[0] / 128, 1 - T[1] / 128, T[2] / 128, 1 - T[3] / 128]
            if not any(T): area += 1; no('nothing to cut'); continue
            tr = lambda x: float((np.array([x], np.float32).view(np.uint32) & np.uint32(0xffffe000)).view(np.float32)[0]); nr = lambda x: float(((np.array([x], np.float32).view(np.uint32) + np.uint32(0x1000)) & np.uint32(0xffffe000)).view(np.float32)[0])
            A0 = [u0, u0, v0, v0]; DA = [H[2][0] - u0] * 2 + [H[0][1] - v0] * 2; G0 = [g0, g0, k0, k0]; DG = [H[2][2] - g0] * 2 + [H[0][3] - k0] * 2
            N = [tr(q_ + x * e) for q_, x, e in zip(A0, X, DA)]; R = [(x - q_) / e for x, q_, e in zip(N, A0, DA)]; N2 = [nr(q_ + x * e) for q_, x, e in zip(G0, R, DG)]; area += (R[1] - R[0]) * (R[3] - R[2]); no('cut')
            c = c + U * (R[0] + R[1] - 1) + V * (R[2] + R[3] - 1); U = U * (R[1] - R[0]); V = V * (R[3] - R[2]); new = bytearray(raw)
            for j, (p, u) in enumerate(((c - U + V, (N[0], N[3], N2[0], N2[3])), (c - U - V, (N[0], N[2], N2[0], N2[2])), (c + U - V, (N[1], N[2], N2[1], N2[2])), (c + U + V, (N[1], N[3], N2[1], N2[3])))):
                struct.pack_into('>3f', new, 40 * j, *p); struct.pack_into('>4H', new, 40 * j + 20, *[tohalf(x) for x in u])
            W[0xc0000000 + o0 + 40 * q[0]] = bytes(new)
        if n: stat.append((d['n'], n, area / n))
    a0, a1 = min(W), max(W) + 160; buf = bytearray(m.b(a0, a1 - a0))
    for a, b in W.items(): buf[a - a0:a - a0 + 160] = b
    B = '@BO3@/build/wf2/mem/sim/trim_%s' % rec; open(B + '.bin', 'wb').write(buf); open(B + '.arg', 'w', newline='\n').write('-mem %x=trim_%s.bin' % (a0, rec))
    print(rec, 'sprites', why, 'memory %x+%x' % (a0, len(buf)), ' mean part of the area kept per draw (count):', ' '.join('%d:%.2f(%d)' % (n, x, c) for n, c, x in stat)); print('margin in 1/128 of the cell, percentiles 5 25 50 75 95:', np.percentile(mar, (5, 25, 50, 75, 95)))
