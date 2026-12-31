import pickle, sys, numpy as np; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); from sim import *
O = pickle.load(open(D + 'sim/fxone.pkl', 'rb'))
for sn in ('fire', 'r20c'):
    m = ppcrun.Machine(ppcrun.ORIG, snap='@BO3@/logs/snap/' + sn); names = {}
    def nm(d):
        if d not in names:
            p = m.r32(d); names[d] = m.read(p, 48).split(b'\0')[0].decode('latin1') if m.mapped(p, 48) else '?'
        return names[d]
    for n in ('fx_update_portalled', 'fx_update_remaining'):
        q = O[sn][n]; print(sn, n); base = 7.3
        for x in sorted(q, key=lambda x: -x[1])[:28]: print('  %5d %6.0f us (wait %4.0f) sprites %3d models %3d trails %3d gets %4d puts %3d atomics %3d  %s flags %x' % (x[0], x[1] / 3200, x[2] / 3200, x[3], x[4], x[5], x[6], x[7], x[8], nm(x[9]), m.r32(x[9] + 4)))
        t = np.array([x[1] / 3200 - base for x in q]); X = np.array([[1, x[3], x[4], x[5]] for x in q], float); c, *_ = np.linalg.lstsq(X, t, rcond=None); r = t - X @ c; print('   fit: %.2f + %.2f sprites + %.2f models + %.2f trails, rest rms %.1f, total %.0f' % (*c, r.std(), t.sum()))
        el = X[:, 1:].sum(1); print('   time in effects without elements %.0f of %.0f us, number %d; types by gets:' % (t[el == 0].sum(), t.sum(), (el == 0).sum()), collections.Counter(x[6] for x, e in zip(q, el) if e == 0).most_common(6))
    m.close()
