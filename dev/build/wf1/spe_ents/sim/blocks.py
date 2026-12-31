"""blocks.py prog prof.txt [n]: cycles by basic block"""
import sys, re, bisect
s = open('@BO3@/build/wf1/r2_waitdraw/spe/%s.s' % sys.argv[1]).read().splitlines(); T = {}; B = {0x4000}
for l in s:
    a, t = l.split(': ', 1); a = int(a, 16); T[a] = t
    if t.startswith(('br', 'bi')):
        B.add(a + 4); q = re.match(r'br\S*\s+(?:\$\d+,)?0x([0-9a-f]+)', t)
        if q: B.add(int(q[1], 16))
B = sorted(B); P = [l.split() for l in open(sys.argv[2])]; tot = sum(int(x[2]) for x in P); C = {}
for a, n, c in P:
    a = int(a, 16); f = B[bisect.bisect_right(B, a) - 1]; q = C.setdefault(f, [0, 0, 0]); q[0] += int(c); q[1] = max(q[1], int(n)); q[2] += 1
print('total %.3f ms' % (tot / 3.2e6))
for f, q in sorted(C.items(), key=lambda x: -x[1][0])[:int(sys.argv[3]) if len(sys.argv) > 3 else 30]: print('%6x..  %7.1f us %5.1f %%  runs %6d  instr %4d  cycles/run %.1f' % (f, q[0] / 3200, 100 * q[0] / tot, q[1], q[2], q[0] / q[1]))
