"""why.py snap: why are lines fetched again?  first time in the job / after a lock emptied everything / place taken by another line"""
import sys, collections; import numpy as np
s = sys.argv[1]; d = np.fromfile('dma2_%s.bin' % s, '<u4').reshape(-1, 8); D = np.fromfile('dma_%s.bin' % s, '<u4').reshape(-1, 8)
seen = {}; cache = {}; why = collections.Counter(); reg = collections.defaultdict(collections.Counter); ref = collections.Counter(); jobs = 0; firsts = []
def area(e):
    return 'assets 32..34' if 0x32000000 <= e < 0x35000000 else 'client 3698..369c' if 0x36980000 <= e < 0x369d0000 else 'client 36a1..36a3' if 0x36a10000 <= e < 0x36a40000 else 'client 36a5..36cd' if 0x36a50000 <= e < 0x36ce0000 else 'temp 38' if 0x38000000 <= e < 0x39000000 else 'DObj 27b/27c' if 0x27b0000 <= e < 0x27d0000 else 'strings 269/26a' if 0x2690000 <= e < 0x26b0000 else 'e6' if 0xe60000 <= e < 0xe70000 else 'pool f05..f11' if 0xf00000 <= e < 0xf20000 else '%x' % (e >> 16 << 16)
flush = 0
for c, l, ea, k, pc, r0, r1, cy in d.tolist():
    if c == 0xffff: seen = {}; cache = {}; jobs += 1; flush = 0; continue
    if c == 0xb4: 
        if 0x20498 <= pc < 0x20e00 and not 0x20958 <= pc < 0x20a18: flush += 1; cache = {}
        continue
    if c == 0x40 and 0x26080 <= pc < 0x27000 and k == 128:
        ln = ea >> 7
        if ln not in seen: w = 'first time in this job'
        elif seen[ln] != flush: w = 'again after a lock'
        else: w = 'place was taken / own write'
        why[w] += 1; reg[area(ea)][w] += 1; seen[ln] = flush
print(s, 'jobs', jobs, dict(why))
for a, c in sorted(reg.items(), key=lambda x: -sum(x[1].values())): print('   %-22s %6d  %s' % (a, sum(c.values()), dict(c)))
# distinct lines of all jobs together
print('distinct lines over all jobs', len({x[2] >> 7 for x in d.tolist() if x[0] == 0x40 and 0x26080 <= x[4] < 0x27000 and x[3] == 128}))
