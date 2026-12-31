"""pool6.py: materials that get the depth copy (code picture 14): their first words, to find the list they are drawn in; the lists of the recorded pictures by index"""
from pool4 import *
F = collections.defaultdict(set)
for ts, i, q in passes():
    w = u(q, 10); n = sum(rd(q + 12, 4))
    for k in range(n):
        a, b = u(w[9] + 8 * k, 2)
        if a >> 24 == 5 and a >> 16 & 255 == 1 and b == 0x14: F[ts].add(name(u(w[2])).split('#')[1][:8] if 'effect_simple' in name(u(w[2])) else name(u(w[2]))[:40])
G = pool(6)[0]; S = collections.defaultdict(list)
for g in G:
    if u(g + 24) in F: S[tuple(sorted(F[u(g + 24)]))].append(g)
for k, L in sorted(S.items()):
    print(k, len(L)); C = collections.Counter()
    for g in L: C[(rd(g + 4, 16).hex(' ', 4), )] += 0
    c = collections.Counter(rd(g + 4, 4).hex() + ' ' + rd(g + 16, 8).hex(' ', 4) for g in L)
    for x, y in c.most_common(6): print('     ', y, x, [name(u(g)) for g in L if rd(g + 4, 4).hex() + ' ' + rd(g + 16, 8).hex(' ', 4) == x][:3])
