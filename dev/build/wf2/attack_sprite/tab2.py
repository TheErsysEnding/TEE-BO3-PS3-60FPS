"""tab2.py: grids, textures inside the real count, programs with their techniques, picture records of the elements that take part"""
import sys, collections; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
S = Snap('fire'); u = S.u32; PT = 0x14f2780; ok = lambda a: 0x10000 <= a < 0x40000000 and S.ok(a, 4)
ep, sz, en, a, b, q = [u(PT + 24 * 39 + 4 * k) for k in range(6)]; fr = set()
while ep <= q < ep + sz * en and q not in fr: fr.add(q); q = u(q)
G = collections.Counter(); T = collections.Counter(); N = collections.Counter(); unk = {}; IM = set(); F = collections.Counter()
for i in range(en):
    x = ep + sz * i
    if x in fr: continue
    a = u(x + 0x1c); n = (u(x + 8) >> 16) + (u(x + 8) & 0xffff) + (u(x + 12) >> 16) + (u(x + 12) & 0xffff)
    if not ok(a) or n > 1024: continue
    for j in range(n):
        e = a + 0x21c * j; k = S.u8(e + 0xc8); v = S.u8(e + 0xc9)
        if k > 4 or not v: continue
        B = S.rd(e + 0xbc, 16); G[B[4], B[5]] += 1; F['%02x' % B[0]] += 1; o = u(e + 0xe0); ms = [o] if v == 1 else [u(o + 0x40 * z) for z in range(v)]
        for m in ms:
            if not S.ok(m, 40): continue
            t, c = u(m + 28), u(m + 20) & 15; hs = [u(t + 24 * z) for z in range(c)] if S.ok(t, 24 * c) else []; T[tuple('%08x' % h for h in hs)] += 1
            for z in range(c):
                if S.ok(t, 24 * c) and hs[z] == 0xa0ab1041: IM.add(u(t + 24 * z + 12))
            tab, ts, st = u(m + 16), u(m + 24), u(m + 36)
            for z in range(37):
                bb = S.u8(tab + z)
                if bb == 255: continue
                qq = u(ts + 12 + 4 * z)
                if not ok(qq): continue
                nm = S.cs(u(u(qq + 16)), 40); N[z, nm[:27]] += 1
                if '28b95ef2' in nm or 'd509bacb' in nm: unk.setdefault((S.cs(u(x), 60), j, k), set()).add((z, nm[19:27], '%08x' % u(st + 8 * bb)))
print('grids', G.most_common()); print('flag bytes', F.most_common(20)); print('textures', T.most_common(12))
for k, c in sorted(N.items()): print('   technique', k, c)
print('unproved programs:', *unk.items(), sep='\n   ')
for i in sorted(IM)[:6]: print('%x' % i, S.cs(u(i), 50), ' '.join('%08x' % w for w in S.words(i, 14)))
