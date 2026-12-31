"""repgap.py rec: time between two reports of the depth step (chip's own time stamps in the recording) for draws of the same kind"""
import sys, os, json, numpy as np, collections
rec = sys.argv[1] if len(sys.argv) > 1 else 'frame2'
P = '@BO3@/build/wf2/sim/'; T = np.load(P + 'rec/%s_rep.npy' % rec); J = json.load(open(P + {'frame2': 'stat.json', 'frame3': 'stat3.json'}[rec])); C = J['cols']; ci = {c: i for i, c in enumerate(C)}
D = {d[ci['draw']]: d for d in J['draws'] if d[ci['step']] == 12}; X = T[T[:, 0] == 12]; R = []
for p, x in zip(X, X[1:]):
    if x[1] - p[1] == 1 and p[1] in D: R.append((x[5] - p[5], int(p[1])))
t = np.array([r[0] for r in R], float); g = lambda c: np.array([D[r[1]][ci[c]] for r in R], float)
print(rec, 'draws', len(t), 'sum %.3f ms' % (t.sum() / 1e6)); print('smallest gaps', np.sort(t)[:20].astype(int), 'steps between times', sorted(collections.Counter(np.diff(np.unique(t)).astype(int)).items())[:6])
v, tri, sh, ra, idx, cu, em = g('vert'), g('tri'), g('shadedq'), g('raster'), g('idx'), g('cull'), g('empty')
print('percentiles of the gap (ns) 5 25 50 75 95 for:')
def show(n, m): print('  %-52s %5d draws  %s  sum %.3f ms' % (n, m.sum(), np.percentile(t[m], [5, 25, 50, 75, 95]).astype(int) if m.sum() else '-', t[m].sum() / 1e6))
none = ra == 0; hid = (ra > 0) & (sh == 0); vis = sh > 0
for lo, hi in ((0, 6), (6, 12), (12, 24), (24, 48), (48, 96), (96, 300), (300, 1000), (1000, 1e9)):
    m = (idx > lo) & (idx <= hi); show('indices %d..%d no pixel at all' % (lo + 1, hi), m & none); show('          only hidden pixels', m & hid); show('          with written pixels', m & vis)
