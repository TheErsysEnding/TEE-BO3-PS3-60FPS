"""parmany.py snap n seeds yd [break]: many random orders, short output"""
import sys, time; from partest import *
s, n, k, yd = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); brk = int(sys.argv[5]) if len(sys.argv) > 5 else 0; tot = collections.Counter(); t0 = time.time()
for seed in range(1, k + 1):
    m, w, l, t = par(s, n, seed, 1, brk, yd); J, a = table(l); tot['runs'] += 1; tot['stale'] += sum(sum(j[7:13]) for j in J); tot['whole pictures'] += 'fffffff0' in w; tot['jobs'] += len(J)
    x = re.findall(r'all done, (\d+) changes of the SPE, (\d+) lost', l); tot['changes'] += int(x[-1][0]) if x else 0; tot['lost reservations'] += int(x[-1][1]) if x else 0; tot['reads out of the lines'] += sum(int(q) for q in re.findall(r'hits (\d+) fills', l)); m.close()
    print(s, 'seed', seed, '%.0f s' % t, dict(tot), flush=True)
    if time.time() - t0 > 240: break
