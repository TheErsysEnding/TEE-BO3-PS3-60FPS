"""blood.py name-part: elements that use a material: effect, element, kind, flags of the flipbook, fade distance, number of visuals"""
import sys, struct, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
S = Snap('fire'); u = S.u32; PT = 0x14f2780; ok = lambda a: 0x10000 <= a < 0x40000000 and S.ok(a, 4); W = sys.argv[1:]
ep, sz, en, a, b, q = [u(PT + 24 * 39 + 4 * k) for k in range(6)]; fr = set()
while ep <= q < ep + sz * en and q not in fr: fr.add(q); q = u(q)
C = collections.defaultdict(lambda: collections.Counter())
for i in range(en):
    x = ep + sz * i
    if x in fr: continue
    a = u(x + 0x1c); n = (u(x + 8) >> 16) + (u(x + 8) & 0xffff) + (u(x + 12) >> 16) + (u(x + 12) & 0xffff)
    if not ok(a) or n > 1024: continue
    for j in range(n):
        e = a + 0x21c * j; k = S.u8(e + 0xc8); v = S.u8(e + 0xc9)
        if k > 4 or not v: continue
        o = u(e + 0xe0); ms = [o] if v == 1 else [u(o + 0x40 * z) for z in range(v)]
        for m in ms:
            if not S.ok(m, 40): continue
            nm = S.cs(u(m), 60)
            if any(w in nm for w in W): f = S.u8(e + 0xbc); C[nm]['flipbook %s blend %s back %s grid %dx%d fade %g kind %d visuals %d' % (bool(f & 0x80), bool(f & 0x10), bool(f & 0x20), 1 << S.u8(e + 0xc0), 1 << S.u8(e + 0xc1), struct.unpack('>f', S.rd(e + 0x1f0, 4))[0], k, v)] += 1
for nm in sorted(C):
    print(nm)
    for k, v in C[nm].most_common(8): print('    %3d %s' % (v, k))
