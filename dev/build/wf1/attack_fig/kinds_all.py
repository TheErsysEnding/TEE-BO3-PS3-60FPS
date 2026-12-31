"""how many kinds of figures (key of part fig) exist in a snapshot: over all entities a ray can ask for, server and client"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from rig import *
for snap in ('fire', 'r20c'):
    m = rig(snap, 'main'); K = {}; big = 0; hid = 0
    def key(o, hits):
        n = m.read(o + 154, 1)[0]; ml = m.r32(o + 8); mods = m.r32(ml, n) if n > 1 else (m.r32(ml),); at = m.read(ml + 4 * n, 2 * n)
        return n, m.r32(o + 152) >> 16, m.r32(o + 128) >> 16, m.r32(o + 132), mods, at, hits
    base, sz = m.r32(0x249d3d0), m.r32(0x249d3d4); sv = cl = 0
    def obj(ix):
        k = struct.unpack('>h', m.read(0x231f470 + 2 * ix, 2))[0]; return 0x22ce060 + 160 * k if k else 0
    for n in range(0, 1280):
        e = base + sz * n; f = struct.unpack('>H', m.read(e + 464, 2))[0]
        if m.r32(e) == n and f & 6 and m.r32(e + 404):
            o = obj(n)
            if not o: continue
            q = m.read(o + 154, 1)[0]
            if not 1 <= q <= 6: big += 1; continue
            if any(m.r32(o + 12, 6)): hid += 1; continue
            K.setdefault(key(o, f >> 1 & 1), []).append(('s', n, m.read(e + 506, 1)[0])); sv += 1
    cg = m.r32(0xf373fc)
    def cobj(n):
        k = struct.unpack('>h', m.read(0x231e868 + 2 * n, 2))[0]; return 0x22ce060 + 160 * k if k else 0
    for n in range(0, 1022):
        a = cg + 1592 * n
        if m.r32(a + 592) == n:
            o = cobj(n)
            if not o: continue
            q = m.read(o + 154, 1)[0]
            if not 1 <= q <= 6: big += 1; continue
            if any(m.r32(o + 12, 6)): hid += 1; continue
            K.setdefault(key(o, 1 if m.read(a + 2, 1)[0] == 18 else 0), []).append(('c', n, m.read(a + 2, 1)[0])); cl += 1
    z = {k: v for k, v in K.items() if any(x[0] == 's' and x[2] == 2 or x[0] == 'c' and x[2] == 18 for x in v)}
    print(snap, 'server objects', sv, 'client objects', cl, 'kinds', len(K), 'kinds of zombies', len(z), 'too many models', big, 'hidden bones', hid)
    print('   sizes of the kinds of zombies', sorted((len(v) for v in z.values()), reverse=True))
    m.close()
