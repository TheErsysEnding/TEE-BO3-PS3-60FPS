"""uncut.py rec: the sprites that the box rule leaves alone: why (depth of the four corners), which picture, program, element type"""
import sys; REC = sys.argv[1]; sys.argv = ['trim3.py', REC]
from trim3 import *
m, D = draws(REC); FX, FY = 565.0, 754.0; n = 0
for d in D:
    G = d['G']; o0 = G.get(0x1680, 0); f0 = G.get(0x1740, 0)
    if f0 & 0xffff != 0x2842 or o0 >> 31 or len(d['I']) % 6: continue
    t0 = G[0x1a00] & 0x0fffffff; w, h = G[0x1a18] >> 16, G[0x1a18] & 0xffff; fm = G[0x1a04] >> 8 & 0x9f; C = d['C']; cam = vec(C, 411)[:3]; VP = np.array([vec(C, i) for i in (372, 373, 374, 375)]); I = d['I']; L = []
    for k in range(0, len(I), 6):
        raw = m.b(0xc0000000 + o0 + 40 * I[k], 160)
        if raw is None: continue
        P = np.array([struct.unpack_from('>3f', raw, 40 * j) for j in range(4)], float); H = [[half(x) for x in struct.unpack_from('>4H', raw, 40 * j + 20)] for j in range(4)]; u0, v0, g0, k0 = H[1]; cw, ch = H[2][0] - u0, H[0][1] - v0
        F3 = VP[:3, 3]; U = (P[2] - P[1]) / 2; V = (P[0] - P[1]) / 2; z = [(p - cam) @ F3 for p in P]; dl = abs(U @ F3) + abs(V @ F3); dep = sum(z) / 4
        if np.linalg.norm(U) == 0 or (dl <= .05 and dep >= 1 and cw > 0 and ch > 0 and w * cw >= 8 and h * ch >= 8): continue
        L.append((np.linalg.norm(U), np.linalg.norm(V), dl, dep, min(z), cw, ch, U @ V / np.linalg.norm(U) / max(1e-9, np.linalg.norm(V)), P, u0, v0, raw))
    if L:
        print('draw %d pic %x %dx%d fmt %x  sprites left alone %d of %d  blend %x %x' % (d['n'], t0, w, h, fm, len(L), len(I) // 6, G.get(0x314, 0), G.get(0x318, 0)))
        for q in L[:5]: print('     half sides %.2f %.2f  depth %.1f +- %.2f (least %.1f)  cell %.3f x %.3f at %.3f %.3f  cos %.3f  colour %s' % (q[0], q[1], q[3], q[2], q[4], q[5], q[6], q[9], q[10], q[7], ' '.join(q[11][40 * j + 12:40 * j + 20].hex() for j in range(2))))
