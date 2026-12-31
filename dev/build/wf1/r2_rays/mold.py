"""mold.py snap: 59a8a8 called directly with real questions of the picture: 1. as they are, 2. begin and end not on a 16 byte border, 3. body with a negative size (both: way back into the original function), 4. half size of 0.125 less a little (smallest reserve that still takes the new way)"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; import collections
snap = A[0]; m = rig(snap, 'main'); m.option('cleanstack', 1); Q = []
def cap(mm):
    r = [x & 0xffffffff for x in mm.regs.r[3:9]]; Q.append((r[1], mm.read(r[0], 256), mm.read(r[2], 16), mm.read(r[3], 16), mm.read(r[4], 64), mm.read(r[5], 64))); return 'original'
m.hook(0x59a8a8, py=cap); run(m, 'main'); m.unhook(0x59a8a8); m.reset(); Q = [q for q in Q if struct.unpack_from('>I', q[5], 8)[0] == 0][:200]; m.keep()
b, y = mk.build('map', AT, (), regen=False); m.write(AT, b); W = [(a, mk.old(a), w) for a, w in mk.places('map', y)]; m.keep(); B = 0x2c9c000; C = collections.Counter(); bad = 0; T = m.fstarts
def one(q, kind, on):
    for a, o, w in W: m.w32(a, w if on else o)
    n, d, p1, p2, res, cx = q; d = bytearray(d); off = 0
    if kind == 1: off = 4
    if kind == 2: struct.pack_into('>3f', d, 64, -1.0, -2.0, -0.2); struct.pack_into('>3f', d, 112, -1.0, -2.0, -0.2)
    if kind == 3: struct.pack_into('>3f', d, 64, -0.12499, -0.12499, -0.12499); struct.pack_into('>f', d, 200, -0.1249)
    m.write(B, bytes(d)); m.write(B + 512 + off, p1); m.write(B + 640 + off, p2); m.write(B + 768, res); m.write(B + 896, cx); x = m.call(0x59a8a8, B, n, B + 512 + off, B + 640 + off, B + 768, B + 896, limit=10 ** 7, check=False)
    M = {a + i: z[i] for a, o, z in m.changed() for i in range(len(z))}
    for a, o, w in W:
        for i in range(4): M.pop(a + i, None)
    return x.stop, m.read(B + 768, 64), M, x.n
for q in Q:
    for k in range(4):
        a = one(q, k, 0); m.reset(); z = one(q, k, 1); m.reset(); C[k, a[3] == z[3] - (4 + (k == 2) * 0)] += 1
        if a[:3] != z[:3]: bad += 1; print('DIFFERENT', k, a[0], z[0], a[1].hex(' ', 4), z[1].hex(' ', 4))
        if k in (1, 2) and len(Q) and q is Q[0]: print('  kind', k, 'instructions', a[3], '->', z[3])
print(snap, len(Q), 'questions x 4 kinds,', bad, 'DIFFERENT'); m.close()
