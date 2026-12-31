"""how concentrated is the time: static instructions that make 50..99 % of the cycles"""
import sys
for k in ('phys', 'coll'):
    P = [l.split() for l in open('prof_%s.txt' % k)]; P = [(int(a, 16), int(h), int(c), int(t)) for a, h, c, t in P]; T = sum(p[2] for p in P); L = sorted(P, key=lambda p: -p[1]); s = 0; n = 0; m = [50, 70, 80, 90, 95, 98, 99, 99.9]
    print(k, 'executed static instructions', len(P), 'dynamic', sum(p[1] for p in P), 'cycles', T)
    for a, h, c, t in L:
        s += c; n += 1
        while m and s >= T * m[0] / 100: print('  %5.1f %% of the cycles in %5d instructions (those executed at least %d times)' % (m[0], n, h)); m.pop(0)
