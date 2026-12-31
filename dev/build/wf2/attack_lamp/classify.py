"""classify.py snap list: the words that change a lamp list (dep/dep_*.txt), sorted by the transfer of the job that loads them (author's log sim/lamp/out/*.txt)"""
import sys, re, collections, os
sn, t = sys.argv[1], int(sys.argv[2]); FB = {'r20': 0x1997400, 'fire': 0x1a8ac80}[sn]
D = {}
for l in open('dep/dep_%s_%d.txt' % (sn, t)):
    q = l.split()
    if len(q) == 5: D[int(q[0], 16)] = (int(q[3]), int(q[1], 16), int(q[2], 16))
T = []
for l in open('@BO3@/build/wf2/sim/lamp/out/%s_%d.txt' % (sn, t)):
    q = re.match(r'(0x[0-9a-f]+): MFC ([0-9a-f]+) ls ([0-9a-f]+) ea ([0-9a-f]+) n ([0-9a-f]+)', l)
    if q: pc, c, ls, ea, n = (int(x, 16) for x in q.groups()); T.append((pc, c, ls, ea, n))
G = collections.OrderedDict(); done = set()
for pc, c, ls, ea, n in T:
    if c & 0xf0 != 0x40 or not n: continue
    reg = 'P' if FB <= ea < FB + 0xf3880 else 'E' if ea < 0x3000000 else 'A'
    first = (ea, n) not in done; done.add((ea, n))
    k = (reg, pc, n if n <= 160 or n in (464, 512, 528, 1536, 2048, 4208) else 0); g = G.setdefault(k, [0, 0, collections.Counter(), collections.Counter(), [], 0]); g[0] += 1
    if not first: continue
    g[1] += 1
    if len(g[4]) < 5: g[4].append('%x' % (ea - FB if reg == 'P' else ea))
    for a in range(ea & ~3, ea + n, 4):
        if a in D and D[a][0]: g[2 + (D[a][0] == 2)][a - ea] += 1
        if a not in D: g[5] += 1
for (reg, pc, n), g in G.items():
    print('%s pc %5x n %4d: %3d transfers, %3d different, not tested yet %d words, at %s' % ({'P': 'picture', 'E': 'exe    ', 'A': 'assets '}[reg], pc, n, g[0], g[1], g[5], ' '.join(g[4])))
    for nm, c in (('changes', g[2]), ('ends   ', g[3])):
        if c: print('        %s at offsets: %s' % (nm, ' '.join('%x%s' % (o, '' if m == g[1] else ':%d' % m) for o, m in sorted(c.items()))[:1500]))
