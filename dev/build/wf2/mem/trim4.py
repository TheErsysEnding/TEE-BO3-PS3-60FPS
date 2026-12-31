"""trim4.py rec [tilt] [alev] [name=x]: the rule of the part 'trimtab', second form, in Python (trim3.py = first form). New:
tilt: sprites that do not stand parallel to the picture are cut too, when they have no soft edge (byte 38 of the corner = 0) and every corner is at least 20 units away (no fading near the camera): then nothing but place and picture coordinate
      differs between the corners (and the fog, by less than one step).  Margin for all sprites: 3 pixels at the place where the picture is squeezed most:
      Wu = U - (U.F / z) D, Wv = V - (V.F / z) D (D = centre - camera, z = D.F), h = |Wu x Wv|, e = (|U.F| + |V.F|) / z,   m = F z (1 + e) (1 + 2 e) sqrt(max(|Wu|^2, |Wv|^2) + |Wu.Wv|) / h      (parallel sprite: F z / min(|U|, |V|) as before)
alev: pictures with 1, 2 or 4 cells: 8, 4, 2 tables per cell for the brightness of the sprite: level l = number of leading zeros of the alpha of the corner colour (8 bit); texels with alpha <= LIM[l] count as empty, because alpha * alpha rounds to 0 of 255
Writes sim/<name>_<rec>.bin and .arg for the simulator (-mem)."""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem')
from sprite import *
from boxes2 import table2
_a = sys.argv; sys.argv = ['trim3.py', 'x']; from trim3 import tohalf, vec; sys.argv = _a
K = 3.0; FOC = 400.0; FLAT = 0.0498046875
def lev(a): return min(7, 8 - a.bit_length()) if a else 7
def margin(U, V, D, F3, F):
    z = D @ F3; ud, vd = U @ F3, V @ F3; e = (abs(ud) + abs(vd)) / z; Wu = U - ud / z * D; Wv = V - vd / z * D; nu, nv, d = Wu @ Wu, Wv @ Wv, abs(Wu @ Wv); h2 = nu * nv * (1 - 2 ** -12) - d * d
    return F * z * (1 + e) * (1 + 2 * e) * np.sqrt((max(nu, nv) + d) / h2) if h2 > 0 else 1e6
if __name__ == '__main__':
    A = sys.argv[1:]; rec = A[0]; tilt = 'tilt' in A; alev = 'alev' in A; name = ([a[5:] for a in A if a.startswith('name=')] or ['trim4'])[0]
    m, D = draws(rec); TX = {}; W = {}; why = {}; px = {}
    for d in D:
        G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0); f8 = G.get(0x1760, 0)
        if f0 & 0xffff != 0x2842 or f8 & 0xffff != 0x2843 or o0 >> 31: continue
        t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; fm = G[0x1a04] >> 8 & 0x9f; mips = G[0x1a04] >> 16 & 15
        if fm not in (0x86, 0x88) or G.get(0x314, 0) & 0xffff != 0x302: continue
        I = d['I']; cam = vec(d['C'], 411); assert cam[3] == 1; F3 = np.array([vec(d['C'], i)[3] for i in (372, 373, 374)])
        if len(I) % 6: continue
        for k in range(0, len(I), 6):
            q = [I[k], I[k + 1], I[k + 2], I[k + 4]]
            if I[k + 3] != I[k + 2] or I[k + 5] != I[k] or q != list(range(q[0], q[0] + 4)): continue
            raw = m.b(0xc0000000 + o0 + 40 * q[0], 160)
            if raw is None: continue
            P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); H = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]; u0, v0, g0, k0 = H[1]; cw, ch = H[2][0] - u0, H[0][1] - v0
            def no(x): why[x] = why.get(x, 0) + 1
            if cw <= 0 or ch <= 0 or cw > 1.01 or ch > 1.01: no('odd coordinates'); continue
            nx, ny = round(1 / cw), round(1 / ch); near = lambda x: int(x + 0.01); a = near(u0 * nx) + nx * near(v0 * ny); b = near(g0 * nx) + nx * near(k0 * ny); key = (t0, w, h, nx, ny)
            if w // nx < 8 or h // ny < 8 or nx * ny > 64: no('small cells'); continue
            U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; c = (P[0] + P[2]) / 2; dep = (c - cam[:3]) @ F3; dl = abs(U @ F3) + abs(V @ F3); al = raw[19]
            flat = dl < FLAT and dep > 1; free = tilt and raw[38] == 0 and dep - dl > 20
            if not flat and not free: no('not parallel, soft edge' if raw[38] else 'not parallel, too near'); continue
            if key not in TX:
                TX[key] = table2(m, t0, w, h, fm == 0x88, mips, nx, ny)
            E, sh, L = TX[key]; l = min(lev(al), L - 1) if alev else 0; T = list(map(min, E[(a >> sh) * L + l], E[(b >> sh) * L + l])); r = max(w * ny, h * nx) / min(w * ny, h * nx); F = K * r * 128 / (2 * FOC)
            mg = int(min(margin(U, V, c - cam[:3], F3, F), 1e6)) + 1; T = [max(0, x - mg) for x in T]; X = [T[0] / 128, 1 - T[1] / 128, T[2] / 128, 1 - T[3] / 128]
            if not any(T): no('nothing to cut'); continue
            assert X[0] < X[1] and X[2] < X[3]
            tr = lambda x: float((np.array([x], np.float32).view(np.uint32) & np.uint32(0xffffe000)).view(np.float32)[0]); nr = lambda x: float(((np.array([x], np.float32).view(np.uint32) + np.uint32(0x1000)) & np.uint32(0xffffe000)).view(np.float32)[0])
            A0 = [u0, u0, v0, v0]; DA = [H[2][0] - u0] * 2 + [H[0][1] - v0] * 2; G0 = [g0, g0, k0, k0]; DG = [H[2][2] - g0] * 2 + [H[0][3] - k0] * 2
            N = [tr(q_ + x * e) for q_, x, e in zip(A0, X, DA)]; R = [(x - q_) / e for x, q_, e in zip(N, A0, DA)]; N2 = [nr(q_ + x * e) for q_, x, e in zip(G0, R, DG)]; no('cut' if flat else 'cut, not parallel')
            c = c + U * (R[0] + R[1] - 1) + V * (R[2] + R[3] - 1); U = U * (R[1] - R[0]); V = V * (R[3] - R[2]); new = bytearray(raw)
            for j, (p, u) in enumerate(((c - U + V, (N[0], N[3], N2[0], N2[3])), (c - U - V, (N[0], N[2], N2[0], N2[2])), (c + U - V, (N[1], N[2], N2[1], N2[2])), (c + U + V, (N[1], N[3], N2[1], N2[3])))):
                struct.pack_into('>3f', new, 40 * j, *p); struct.pack_into('>4H', new, 40 * j + 20, *[tohalf(x) for x in u])
            W[0xc0000000 + o0 + 40 * q[0]] = bytes(new)
    a0, a1 = min(W), max(W) + 160; buf = bytearray(m.b(a0, a1 - a0))
    for a, b in W.items(): buf[a - a0:a - a0 + 160] = b
    B = '@BO3@/build/wf2/mem/sim/%s_%s' % (name, rec); open(B + '.bin', 'wb').write(buf); open(B + '.arg', 'w', newline='\n').write('-mem %x=%s_%s.bin' % (a0, name, rec)); print(rec, name, why)
