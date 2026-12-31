"""st1.py: state words of the materials the table maker accepts, with techniques and names of programs"""
import sys, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for sn in sys.argv[1:] or ['fire']:
    S = Snap(sn); u = S.u32; PT = 0x14f2780; ok = lambda a: 0x10000 <= a < 0x40000000 and S.ok(a, 4)
    p, sz, n, a, b, q = [u(PT + 24 * 6 + 4 * k) for k in range(6)]; fr = set()
    while p <= q < p + sz * n and q not in fr: fr.add(q); q = u(q)
    C = collections.Counter(); names = collections.defaultdict(set)
    for i in range(n):
        m = p + sz * i
        if m in fr or not S.ok(m, 40): continue
        tab, ts, st = u(m + 16), u(m + 24), u(m + 36)
        if not (ok(tab) and ok(ts) and ok(st)): continue
        L = []; good = True
        for z in range(37):
            bb = S.u8(tab + z)
            if bb == 255: continue
            qq = u(ts + 12 + 4 * z)
            if not ok(qq): continue
            s0, s1 = u(st + 8 * bb), u(st + 8 * bb + 4); nm = S.cs(u(u(qq + 16)), 40) if ok(u(qq + 16)) else '?'
            L.append((s0, s1, nm[:27], z)); good &= nm.startswith('effect_simple.hlsl#') and s0 & 0x7ff in (0x165, 0x125) and s0 >> 16 & 0x7ff == s0 & 0x7ff and s0 & 0x1800 == 0x800 and not s1 & 1
        if good and L:
            for s0, s1, nm, z in L: C['%08x %08x' % (s0, s1)] += 1; names['%08x %08x' % (s0, s1)].add((nm[19:], z))
    print(sn, 'state words of accepted materials:')
    for k, v in C.most_common(): print('  ', k, v, sorted(names[k])[:9])
