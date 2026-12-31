"""sens36.py snap kinds: value of each kind of PPE job for the main thread, measuring build zm_t36s (all accepted parts really inside)"""
import sys, os; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); ARGS = sys.argv[:]; import vari, sched, sim; sys.argv = ['x', 'fire']; from tl3 import *; sys.argv = ARGS; import time
T36 = '@BO3@/build/patch/zm_t36s.elf'; vari.T35 = T36
F = {}; old = Sched.runppe
def runppe(s, j, who):
    t0 = s.t; r = old(s, j, who); f = F.get(s.name(j), F.get('*', 1)); s.t = t0 + (s.t - t0) * f; return r
Sched.runppe = runppe
if __name__ == '__main__':
    KIND = ARGS[2].split(',')
    for sn in ARGS[1].split(','):
        for k in KIND:
            F.clear(); k, _, v = k.partition('=')
            if k: F[k] = float(v or .5)
            t = time.time(); S = vari.one(sn, [], helper=2.5); line('%s %s x %s' % (sn, k, v or .5), S); print('      %.0f s, PPE jobs: ' % (time.time() - t) + ' '.join('%s %.2f' % (n, sum(y - x for q, a, x, y in S.lines if q == n) / MS) for n in sorted({q for q, *_ in S.lines if '@' in q})), flush=True)
