import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from vari import *
for sn in ('fire', 'r20c'):
    S = one(sn, []); t0 = S.marks['fx_update']; print(sn)
    for n, a, x, y in sorted(S.lines, key=lambda q: q[2]):
        if '@' in n and t0 - 0.5 * MS < x < t0 + 7.5 * MS: print('   %-30s issued %7.3f  %7.3f .. %7.3f  %6.3f' % (n, ((a or 0) - t0) / MS, (x - t0) / MS, (y - t0) / MS, (y - x) / MS))
