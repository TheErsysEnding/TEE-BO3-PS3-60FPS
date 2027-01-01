import sys, collections
sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim')
from sim import Sim

snap = sys.argv[1] if len(sys.argv) > 1 else 'fire'
S = Sim(snap, '@BO3@/build/patch/zm_t42s.elf', order='lazy', skip=[])
r = S.picture()
print('picture:', r)
C = {}
for j in S.done:
    k = S.name(j)
    q = C.setdefault(k, [0, 0, 0, 0, 0, 0, 0, 0])
    q[0] += 1; q[7] += j.tries
    if len(j.res) > 1:
        for i in range(6): q[1 + i] += j.res[i]
    else:
        q[2] += j.res[0]

print('%-26s %4s %7s %7s %6s %5s %4s  (sorted by dma_ms)' % ('job', 'jobs', 'tot_ms', 'dma_ms', 'gets', 'puts', 'atom'))
for k, q in sorted(C.items(), key=lambda kv: -kv[1][3]):
    if q[1] == 0: continue
    print('%-26s %4d %7.3f %7.3f %6d %5d %4d' % (k, q[0], q[1]/3.2e6, q[3]/3.2e6, q[4], q[5], q[6]))
