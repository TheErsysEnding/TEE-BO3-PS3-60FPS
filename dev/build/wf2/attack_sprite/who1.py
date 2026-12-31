"""who1.py: SPE jobs: every immediate offset 0xe4..0x11f (ai, il, ila, lqd/stqd with a not stack base) in the effect jobs; material word +20 against the real number of textures"""
import sys, re, glob, collections, struct; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for f in sorted(glob.glob('@BO3@/build/wf2/fx/spj/*.txt')):
    H = []; txt = [l for l in open(f, encoding='latin1')]
    for l in txt:
        m = re.match(r'\s*([0-9a-f]+):\t[0-9a-f ]+\t(\S+)\s*(.*)', l)
        if not m: continue
        a, o, x = int(m[1], 16), m[2], m[3].split('#')[0].strip()
        if o in ('ai', 'il', 'ila', 'ahi') :
            v = x.split(',')[-1]
            try: v = int(v, 0)
            except ValueError: continue
            if 0xe4 <= v <= 0x11f and not (o == 'ai' and x.split(',')[1] == '$1'): H.append('%x:%s %s' % (a, o, x))
        elif o in ('lqd', 'stqd'):
            m2 = re.search(r',(-?\d+)\(\$(\d+)\)', x)
            if m2 and 0xe0 <= int(m2[1]) <= 0x110 and m2[2] != '1': H.append('%x:%s %s' % (a, o, x))
    print(f.split('/')[-1].split('\\')[-1], len(txt), 'lines;', len(H), 'hits:', ' | '.join(H[:60]))
S = Snap('fire'); u = S.u32; PT = 0x14f2780; p, sz, n, a, b, q = [u(PT + 24 * 6 + 4 * k) for k in range(6)]; fr = set()
while p <= q < p + sz * n and q not in fr: fr.add(q); q = u(q)
C = collections.Counter(); im = u(PT + 24 * 10); ie = im + 0x38 * u(PT + 24 * 10 + 8)
for i in range(n):
    m = p + sz * i
    if m in fr: continue
    t, e = u(m + 28), u(m + 32); k = 0
    if not (S.ok(t, 4) and S.ok(e, 4)): C['pointer'] += 1; continue
    w = u(m + 20)
    while t + 24 * k < e and S.ok(t + 24 * k, 24) and im <= u(t + 24 * k + 12) < ie and (u(t + 24 * k + 12) - im) % 0x38 == 0: k += 1
    C['%08x' % w, 'real', k, 'by the end', (e - t) / 24] += 1
for x, c in C.most_common(30): print(c, x)
D = collections.Counter()
for x, c in C.items():
    if x != 'pointer':
        w = int(x[0], 16)
        for s in range(0, 28):
            for bits in (4, 5, 6): D[s, bits, (w >> s & (1 << bits) - 1) == x[2]] += c
print([k for k, c in D.items() if k[2] and D[k[0], k[1], False] == 0], D.most_common(6))
