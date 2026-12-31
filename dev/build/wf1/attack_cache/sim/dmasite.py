"""call sites of the small reads: how often, how many different lines per job, how often is the same address read again in the same job; and the atomics: site, address"""
import sys, collections
from dma import read, fn
s = sys.argv[1]; J = read(s); S = collections.defaultdict(lambda: [0, set(), 0, collections.Counter()]); A = collections.Counter(); LN = collections.Counter(); jobs = collections.defaultdict(set)
for n, h, L in J:
    seen = set()
    for c, l, ea, k, pc, r0, r1, cy in L:
        if c == 0x40 and k <= 16:
            q = S[(fn(pc), r0)]; q[0] += 1; q[1].add((n, ea >> 7)); q[2] += (ea in seen); seen.add(ea); q[3][ea] += 1; LN[ea >> 7] += 1; jobs[ea >> 7].add(n)
        if c == 0xb4: A[(hex(fn(pc)), hex(r0 & 0x3ffff), hex(ea >> 16))] += 1
print('sites (helper, return address): reads, different lines, read again in the job, different addresses')
for k, q in sorted(S.items(), key=lambda x: -x[1][0])[:int(sys.argv[2])]: print('%5x <- %5x in %5x: %5d %5d %5d %5d   top %s' % (k[0], k[1], fn(k[1]), q[0], len(q[1]), q[2], len(q[3]), ' '.join('%x x%d' % x for x in q[3].most_common(3))))
print('atomics', A.most_common(40))
print('lines read most', [('%x' % (a << 7), n, len(jobs[a])) for a, n in LN.most_common(60)])
reg = collections.Counter()
for a, n in LN.items(): reg[a >> 13] += n
print('by MB', [('%x' % (a << 20), n) for a, n in reg.most_common(40)])
