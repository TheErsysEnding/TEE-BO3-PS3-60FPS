"""PPE jobs: time below 18434 by job function, for main and helper (awake / asleep), fire and calm; and by who called 18434"""
import sys, collections; sys.stdout.reconfigure(encoding='utf8', errors='replace'); sys.argv = ['x']
import numpy as np; from csites import *
mods = {}
for l in open('@BO3@/build/agent_main/mods.txt', encoding='utf8', errors='replace'):
    q = l.split()
    if 'PPE' in q: mods[int(q[q.index('PPE') + 1], 16)] = q[0]
T = collections.defaultdict(dict)
for n in ('v20_1', 'v20_0'):
    for th in ('main', 'helper'):
        P, us = load(n, th); C = collections.Counter()
        for r in P:
            c = prof.chain(r)
            sl = r[0] >> 31
            r2 = [r[0] & 0x7fffffff] + list(r[1:]); c = prof.chain(r2)
            if 0x18434 in c:
                i = c.index(0x18434); j = c[i - 1] if i else 0x18434
                if j == 0x18c68 or j == 0x18320 or j == 0x18140: k = i - 1; j = c[k - 1] if k else j
                C[(j, sl)] += 1
        for (j, sl), k in C.items(): T[j][(n, th, sl)] = k * us
print('%-34s %28s   %28s' % ('job', 'fire: main (asleep) helper (asleep)', 'calm: main (asleep) helper (asleep)'))
for j, t in sorted(T.items(), key=lambda x: -sum(v for (n, th, s), v in x[1].items() if th == 'main' and not s)):
    v = [t.get((n, th, s), 0) for n in ('v20_1', 'v20_0') for th in ('main', 'helper') for s in (0, 1)]
    if max(v) > 0.01: print('%-34s %7.3f (%5.3f) %7.3f (%5.3f)   %7.3f (%5.3f) %7.3f (%5.3f)' % ('%x %s' % (j, mods.get(j, '')), *v))
