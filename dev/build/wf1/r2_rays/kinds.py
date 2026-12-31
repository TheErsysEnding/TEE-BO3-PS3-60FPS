"""kinds.py snap: for every kind of figure asked for in a server frame / main picture / crosshair ray: hit location bones, geometry bones per mask, number of real spheres, models"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); snap = sys.argv[1]; from look1 import *
M = [0x280a893, 0x2280e803, 0x280e813, 0x280b001, 0x2806831]
pc = lambda w: sum(bin(x).count('1') for x in w)
A = {}
def one(who, call=None):
    m = rig(snap, 'main' if who != 'server' else 'server'); own(m); L = rec(m, 'main' if who != 'server' else 'server', call); show(L, who)
    for o, mk, k, c in L: A.setdefault(k, (who, o, set()))[2].add(mk)
    out = 0x7d000000; m.map(out, 0x1000); m.keep()
    for k in {k for o, mk, k, c in L}:
        o = A[k][1] if A[k][0] == who else next(x[0] for x in L if x[2] == k); n, bones, dup, off, hide, ml, at = k
        m.call(0x630100, o, out); hit = m.r32(out, 6); g = {}
        for mk in M: m.call(0x630d74, o, mk, out); g[mk] = m.r32(out, 6)
        tot = big = 0; b0 = 0; sph = []
        for i, a in enumerate(ml):
            nb = m.read(a + 188, 1)[0]; bi = m.r32(a + 88)
            for j in range(nb):
                r2 = m.rf(bi + 44 * j + 36)[0] if False else m.rf(bi + 44 * j + 36); on = not (off >> i & 1) and r2 >= 4.0
                if on: sph.append((b0 + j, round(r2 ** .5, 1), round(sum(x * x for x in m.rf(bi + 44 * j + 24, 3)) ** .5, 1)))
            b0 += nb
        print('%s obj %x models %d bones %d off %x hide %s | hit bones+parents %d, spheres %d, largest r %s, r+offset %s | geometry %s' % (who, o, n, bones, off, ['%x' % x for x in hide], pc(hit), len(sph), max(x[1] for x in sph) if sph else 0, max(x[1] + x[2] for x in sph) if sph else 0, {'%x' % mk: (pc(g[mk]), '%08x %08x %08x' % g[mk][:3]) for mk in M}))
    m.close()
one('server'); one('main'); 
