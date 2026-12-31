"""ppejobs.py snap [kinds] [top]: what the PPE jobs of the scene cost by function (cost model of ppcrun, all accepted parts): own cycles, instructions, misses"""
import sys, os; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); AA = sys.argv[:]; sys.argv = ['x', 'fire', 'acc']; from tl3 import *; sys.argv = AA
import numpy as np
TOT = {}
class PS(Sched):
    def runppe(s, j, who):
        k = s.name(j)
        if s.nested or getattr(s, 'inside', 0): return Sched.runppe(s, j, who)
        s.inside = 1; s.m.clearprofile()
        try: ok = Sched.runppe(s, j, who)
        finally: s.inside = 0
        p = s.m.profile(); F = p.functions(); q = TOT.setdefault(k, [0, {}, {}]); q[0] += 1
        for f, n, c, m, calls, i, y in F: x = q[1].setdefault(f, np.zeros(11)); x += [n, c, *m[:7], calls, y]
        for (a, f), (c, l, y) in p.edges.items(): x = q[2].setdefault((a, f), np.zeros(3)); x += [c, l, y]
        s.names_ = s.m.name; q.append({f: s.m.name(f) for f, *_ in F}); return ok
import vari
def onep(snap, fs, **k):
    keep = vari.Sched; vari.Sched = PS
    try: return vari.one(snap, fs, **k)
    finally: vari.Sched = keep
if __name__ == '__main__':
    sn = AA[1]; kinds = AA[2].split(',') if len(AA) > 2 and AA[2] != '-' else None; top = int(AA[3]) if len(AA) > 3 else 14
    S = onep(sn, acc({})); line(sn, S)
    for k, (n, F, E, *nn) in sorted(TOT.items(), key=lambda x: -sum(y[1] for y in x[1][1].values())):
        c = sum(y[1] for y in F.values()); N = {}; [N.update(x) for x in nn]
        print('%-24s %4d runs %8.3f ms %9d instr' % (k, n, c / MS, sum(y[0] for y in F.values())))
        if kinds is None and c < 0.05 * MS or kinds and k not in kinds: continue
        for f, y in sorted(F.items(), key=lambda x: -x[1][1])[:top]: print('      %7.1f us own %7.1f us incl %7d instr  %5d calls  L1I %4d L1D %5d L2 %4d ERAT %4d br %4d LHS %4d TLB %3d  %s' % (y[1] / 3200, y[10] / 3200, y[0], y[9], *y[2:9], N.get(f, '%x' % f)[:60]))
