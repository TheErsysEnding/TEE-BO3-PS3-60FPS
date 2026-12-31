"""cross.py snap..: which words does one job read through the lines that ANOTHER job of the picture writes?  (then the order of the jobs could decide what is read)"""
import sys, collections
from dma import read, fn
from patch_sites import SITES
from pol2 import PL
for s in sys.argv[1:]:
    J = read(s); R = []; W = []
    for n, h, L in J:
        r = {}; w = {}
        for c, l, ea, k, pc, r0, r1, cy in L:
            r0 &= 0x3ffff
            if c == 0x40 and r0 in SITES:
                for x in range(ea & ~3, ea + k, 4): r.setdefault(x, r0)
            elif c in (0x20, 0x21, 0x22):
                for x in range(ea & ~3, ea + k, 4): w.setdefault(x, r0)
            elif c == 0xb4:
                for x in range(ea & ~3, ea + max(k, 4) if k < 128 else ea + 4, 4): w.setdefault(x, fn(pc))
        R.append(r); W.append(w)
    # own write before own read is handled by the program itself; here only other jobs
    hit = collections.Counter(); ex = {}; p = collections.Counter(); jobs = collections.defaultdict(set)
    writer = collections.defaultdict(list)
    for j, w in enumerate(W):
        for x, r0 in w.items(): writer[x].append((j, r0))
    for j, r in enumerate(R):
        for x, r0 in r.items():
            for q, w0 in writer.get(x, ()):
                if q != j:
                    (p if r0 in PL else hit)[('%x' % r0, '%x' % w0)] += 1; ex.setdefault(('%x' % r0, '%x' % w0), set()).add(x); jobs[('%x' % r0, '%x' % w0)].add((j, q))
    print(s, 'jobs', len(J), 'words read through bank M', sum(len(r) for r in R), 'written by another job:', sum(hit.values()), '| bank P', sum(p.values()))
    for k, v in hit.most_common(40): print('   read at %s, written at %s: %d words,' % (k + (v,)), len(ex[k]), 'different', ['%x' % x for x in sorted(ex[k])[:6]], 'job pairs', len(jobs[k]), sorted(jobs[k])[:4])
