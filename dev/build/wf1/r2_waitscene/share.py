"""share.py snap: lines (and bytes) which one figure job reads through the small readers and ANOTHER job of the same half writes; also what the same job writes itself and reads again"""
import sys, collections
from dma import read, fn
RD = (0x1f518, 0x1f5a0, 0x1f640, 0x1f6d8, 0x1f770)
for s in sys.argv[1:]:
    J = read(s)
    for half in (0, 1):
        rl = collections.defaultdict(set); wl = collections.defaultdict(set); rb = collections.defaultdict(set); wb = collections.defaultdict(set); site = collections.defaultdict(collections.Counter); ws = collections.defaultdict(collections.Counter)
        for n, h, L in J:
            if h != half: continue
            for c, l, ea, k, pc, r0, r1, cy in L:
                if c == 0x40 and fn(pc) in RD:
                    rl[ea >> 7].add(n); site[ea >> 7]['%x' % (r0 & 0x3ffff)] += 1
                    for x in range(ea, ea + k): rb[x].add(n)
                elif c in (0x20, 0x21) or c == 0xb4:
                    if c == 0xb4: ea &= ~3; k = 4
                    for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1): wl[x].add(n); ws[x][('at ' if c == 0xb4 else '') + '%x<%x' % (fn(pc), r0 & 0x3ffff)] += 1
                    for x in range(ea, ea + k): wb[x].add(n)
        d = [x for x in rl if x in wl and (len(rl[x] | wl[x]) > 1)]; e = [x for x in rl if x in wl]
        db = sorted(x for x in rb if x in wb and len(rb[x] | wb[x]) > 1)
        print('== %s half %d: lines read small %d, written %d, both %d, by different jobs %d; same BYTES by different jobs %d' % (s, half, len(rl), len(wl), len(e), len(d), len(db)))
        for x in sorted(d)[:45]: print('  %x read by jobs %s at %s | written by %s at %s' % (x << 7, len(rl[x]), site[x].most_common(3), len(wl[x]), ws[x].most_common(3)))
        g = []
        for x in db:
            if g and x - g[-1][1] <= 4: g[-1][1] = x
            else: g.append([x, x])
        print('  bytes', ['%x..%x' % (a, b) for a, b in g][:40])
