"""all small read sites: count fire / r20c, address range, words written by jobs (any, and by which put site) and by the main thread (phase, pc) in the recorded pictures"""
import sys, collections, numpy as np, json
from dma import read, fn
RD = {0x1f518: 'u8', 0x1f5a0: 'u16', 0x1f640: 'u32b', 0x1f6d8: 'u32', 0x1f770: 'u64'}
S = {}; out = {}
for s in ('fire', 'r20c'):
    J = read(s); WJ = {}; L = np.load('p1_%s.npy' % s); w = L[L['mw'] != 0]; WM = collections.defaultdict(list)
    for a, p, pc in zip(w['a'].tolist(), w['ph'].tolist(), w['pw'].tolist()): WM[a].append((p - 1, pc))
    for n, h, T in J:
        for c, l, ea, k, pc, r0, r1, cy in T:
            if c in (0x20, 0x21, 0xb4):
                if c == 0xb4: ea &= ~3; k = 4
                for x in range(ea >> 2, (ea + k + 3) >> 2): WJ.setdefault(x, (n, '%x<%x' % (fn(pc), r0 & 0x3ffff)))
    for n, h, T in J:
        for c, l, ea, k, pc, r0, r1, cy in T:
            if c == 0x40 and fn(pc) in RD:
                q = S.setdefault((r0 & 0x3ffff), dict(t=RD[fn(pc)], n={'fire': 0, 'r20c': 0}, lo=ea, hi=ea, A=set(), wj=collections.Counter(), wm=collections.Counter(), h=set()))
                q['n'][s] += 1; q['lo'] = min(q['lo'], ea); q['hi'] = max(q['hi'], ea); q['A'].add(ea); q['h'].add(h)
                if ea >> 2 in WJ: q['wj'][WJ[ea >> 2][1]] += 1
                for p, pc2 in WM.get(ea >> 2, ()): q['wm'][(p, '%x' % pc2)] += 1
t = 0
for k, q in sorted(S.items(), key=lambda x: -x[1]['n']['fire']):
    t += q['n']['fire']; print('%5x in %5x %-4s %5d %5d sum %5d | %d addresses %x..%x half %s | jobs write %s | main writes (phase, pc) %s' % (k, fn(k), q['t'], q['n']['fire'], q['n']['r20c'], t, len(q['A']), q['lo'], q['hi'], ''.join(map(str, sorted(q['h']))), dict(q['wj'].most_common(2)), q['wm'].most_common(3)))
json.dump({'%x' % k: [q['t'], q['n']['fire'], len(q['A']), '%x' % q['lo'], '%x' % q['hi']] for k, q in S.items()}, open('sites.json', 'w', newline='\n'))
