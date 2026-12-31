"""prof.py file [n] : cycles per function of filt.bin (file = PROF output of spu/jobsim), then the n most expensive blocks"""
import sys, bisect, re
SY = sorted((int(l.split()[0], 16), l.split()[2]) for l in open('@BO3@/build/wf2/models/v2/filt/filt.sym') if len(l.split()) == 3 and l.split()[1] in 'tT'); A = [a for a, n in SY]
P = [(int(a, 16), int(c), int(h)) for a, c, h in (l.split() for l in open(sys.argv[1]))]; F = {}; tot = sum(c for a, c, h in P)
for a, c, h in P:
    n = SY[bisect.bisect_right(A, a) - 1][1]; f = F.setdefault(n, [0, 0, 0]); f[0] += c; f[1] += h
    if a in A: f[2] = h
print('total %.3f ms' % (tot / 3.192e6))
for n, f in sorted(F.items(), key=lambda x: -x[1][0])[:16]: print('%-14s %9d cycles %5.1f %%  %9d instructions  %7d calls  CPI %.2f' % (n, f[0], 100 * f[0] / tot, f[1], f[2], f[0] / max(f[1], 1)))
if len(sys.argv) > 2:
    # blocks: runs of instructions with the same number of hits
    B = []; last = None
    for a, c, h in P:
        if last and a == last[1] + 4 and h == last[3]: last[1] = a; last[2] += c
        else: last = [a, a, c, h]; B.append(last)
    for b in sorted(B, key=lambda b: -b[2])[:int(sys.argv[2])]: print('%x..%x %4d instr %9d cycles %8d times  %.1f cycles each  %s' % (b[0], b[1], (b[1] - b[0]) // 4 + 1, b[2], b[3], b[2] / b[3], SY[bisect.bisect_right(A, b[0]) - 1][1]))
