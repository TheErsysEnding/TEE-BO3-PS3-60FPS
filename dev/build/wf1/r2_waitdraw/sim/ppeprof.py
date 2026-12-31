"""ppeprof.py snap kind fn[,fn] [top]: one kind of PPE job: what the time of these functions is spent with, and their hot instructions"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); BB = sys.argv[:]; sys.argv = ['x', 'fire']; import ppejobs; from ppejobs import *; sys.argv = BB
import vari, collections
KIND = BB[2]; FN = [int(x, 16) for x in BB[3].split(',')]; TOP = int(BB[4]) if len(BB) > 4 else 40; AD = {}; WHY = {}; NR = [0]
class PQ(Sched):
    def runppe(s, j, who):
        if s.name(j) != KIND or getattr(s, 'inside', 0): return Sched.runppe(s, j, who)
        s.inside = 1; s.m.clearprofile()
        try: ok = Sched.runppe(s, j, who)
        finally: s.inside = 0
        p = s.m.profile(); NR[0] += 1; t = s.m.fstarts(); i = np.maximum(t.searchsorted(p.A['a'], 'right').astype(np.int64) - 1, 0); g = t[i]
        for f in FN:
            q = p.A[g == f]; w = WHY.setdefault(f, np.zeros(len(p.WHY))); w += q['w'].sum(0, dtype=np.float64) if len(q) else 0
            for x in q: y = AD.setdefault(int(x['a']), np.zeros(9)); y += [x['n'], x['c'], *x['m']]
        s.W_ = p.WHY; return ok
vari.Sched = PQ; S = vari.one(BB[1], acc({})); import subprocess
sys.path.insert(0, '@BO3@/src')
for f in FN:
    w = WHY[f]; print('%x: %.1f us in %d jobs: ' % (f, w.sum() / 3200, NR[0]) + ', '.join('%s %.1f' % (n, x / 3200) for x, n in sorted(zip(w, S.W_), reverse=True) if x > 32))
L = sorted(AD); run = []
print('hot places (us, times, L1D L2 LHS)')
for a in sorted(AD, key=lambda a: -AD[a][1])[:TOP]: y = AD[a]; print('   %x  %6.1f us %6d times  L1I %d L1D %d L2 %d ERAT %d br %d LHS %d' % (a, y[1] / 3200, *y[0:1], *y[2:8]))
