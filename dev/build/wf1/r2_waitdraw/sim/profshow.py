import sys, re, bisect
s = open('@BO3@/build/wf1/r2_waitdraw/spe/%s.s' % sys.argv[1]).read().splitlines(); T = {}
F = {0x4000}
for l in s:
    a, t = l.split(': ', 1); T[int(a, 16)] = t
    q = re.match(r'brsl\s+\S+?,(0x)?([0-9a-f]+)', t.replace('$', ''))
    if q: F.add(int(q[2], 16))
F = sorted(F); P = [l.split() for l in open(sys.argv[2])]; tot = sum(int(x[2]) for x in P); C = {}
for a, n, c in P:
    a = int(a, 16); f = F[bisect.bisect_right(F, a) - 1]; q = C.setdefault(f, [0, 0, 0]); q[0] += int(c); q[1] += int(n); q[2] = max(q[2], int(n) if a == f else 0)
print('total cycles', tot, '%.3f ms' % (tot / 3.2e6))
for f, q in sorted(C.items(), key=lambda x: -x[1][0])[:int(sys.argv[3]) if len(sys.argv) > 3 else 30]: print('%6x %7.1f us %5.1f %%  instr %7d  calls %5d' % (f, q[0] / 3200, 100 * q[0] / tot, q[1], q[2]))
print('hot places')
for a, n, c in sorted(P, key=lambda x: -int(x[2]))[:25]: print('%6s %7.1f us n %5s  %s' % (a, int(c) / 3200, n, T.get(int(a, 16))))
