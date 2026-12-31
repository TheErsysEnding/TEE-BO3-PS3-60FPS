"""sens.py snap: value of each kind of PPE job for the main thread: all accepted parts, one kind of job at half its time"""
import sys, os; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); A = sys.argv[:]; from tl3 import *; sys.argv = A; import time
F = {}; old = Sched.runppe
def runppe(s, j, who):
    t0 = s.t; r = old(s, j, who); f = F.get(s.name(j), F.get('*', 1)); s.t = t0 + (s.t - t0) * f; return r
Sched.runppe = runppe
KIND = A[2].split(',') if len(A) > 2 else ['', 'Draw2D', 'fx_post_update', 'r_dpvs_sceneent', 'r_dpvs_dynbrush', 'r_sceneents_dobj', 'fx_marks_draw', '*']
for sn in A[1].split(','):
    for k in KIND:
        F.clear(); k, _, v = k.partition('=')
        if k: F[k] = float(v or .5)
        t = time.time(); S = one(sn, acc({}), helper=2.5); line('%s %s x %s' % (sn, k, v or .5), S); print('      %.0f s, PPE jobs: ' % (time.time() - t) + ' '.join('%s %.2f' % (n, sum(y - x for q, a, x, y in S.lines if q == n) / MS) for n in sorted({q for q, *_ in S.lines if '@' in q})), flush=True)
