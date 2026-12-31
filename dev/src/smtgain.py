"""How much faster does the main thread run while the second hardware thread has nothing to do?  smtgain.py k0  (recorded samples: picture time against the share of time the others sleep)"""
import sys, json; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
import numpy as np, prof
for k in A:
    J = json.load(open(prof.D + k + '.prj')); TH = J['threads']; nt = len(TH); R = prof.load(k, nt, 26).astype(np.int64); sl = np.stack([R[:, 4 + 26 * i] >> 31 == 1 for i in range(nt)]); m = TH.index('main'); t = R[:, 0] / 79800.0; fr = R[:, 3]
    oth = np.all(np.stack([sl[i] for i in range(nt) if i != m]), 0); srv = sl[TH.index('server')]; hlp = sl[TH.index('helper')] if 'helper' in TH else sl[m] * 0
    # pictures: state 'late' (renderer) -> first sample of the early steps of the next scene
    P = R[:, 4 + 26 * m:4 + 26 * m + 26]; EA = {0x418dec, 0x1538a0, 0x6753ac, 0x16b87c}; LA = {0xd1e70, 0x41d668, 0x417d00}; st = 0; b = []
    for i, r in enumerate(P):
        c = {prof.fstart(int(x)) for x in r[2:20] if 0x10000 <= int(x) < 0xdd0000}
        if st == 1 and c & EA: b.append(i); st = 0
        elif c & LA: st = 1
    b = np.array(b); T0 = t[b]; n = len(b) - 1; ok = np.ones(n + 1, bool); Y = []; X = []
    for i in range(n):
        if not (ok[i] and ok[i + 1]): continue
        s = slice(b[i], b[i + 1]); c = b[i + 1] - b[i]
        if c < 5: continue
        aw = ~sl[m][s]; Y.append([T0[i + 1] - T0[i], aw.mean() * (T0[i + 1] - T0[i])]); X.append([(oth[s] & aw).sum() / max(1, aw.sum()), (srv[s] & aw).sum() / max(1, aw.sum()), (hlp[s] & aw).sum() / max(1, aw.sum())])
    Y = np.array(Y); X = np.array(X); lo = Y[:, 0] < np.percentile(Y[:, 0], 97); Y = Y[lo]; X = X[lo]
    print(k, len(Y), 'Bilder, Mittel %.2f ms, Hauptthread wach %.2f ms; Anteil der wachen Zeit ohne jeden anderen: %.1f %%, ohne Server %.1f %%, ohne Helfer %.1f %%' % (Y[:, 0].mean(), Y[:, 1].mean(), *(100 * X.mean(0))))
    for j, w in enumerate(('alle anderen schlafen', 'Server schlaeft', 'Helfer schlaeft')):
        q = np.quantile(X[:, j], [0, .25, .5, .75, 1]); g = [(X[:, j] >= q[i]) & (X[:, j] <= q[i + 1]) for i in range(4)]; print('  %-22s' % w, '  '.join('%.0f %%: %.2f/%.2f ms' % (100 * X[a, j].mean(), Y[a, 0].mean(), Y[a, 1].mean()) for a in g))
    M = np.column_stack([np.ones(len(Y)), X[:, 1], X[:, 2]]); c, *_ = np.linalg.lstsq(M, Y[:, 1], rcond=None); res = Y[:, 1] - M @ c; se = np.sqrt(np.diag(np.linalg.inv(M.T @ M)) * res.var()); print('  Hauptthread wach = %.2f %+.2f*(Server schlaeft) %+.2f*(Helfer schlaeft)  Fehler %s' % (*c, np.round(se, 2)))
