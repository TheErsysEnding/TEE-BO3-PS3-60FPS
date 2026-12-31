"""Compares the phases of a run: phcmp.py name phaseA phaseB  (only windows that lie completely inside a phase)"""
import sys, re
n, a, b = sys.argv[1:4]; D = '@BO3@/logs/zm6/'; sys.argv = ['x', D + n + '.txt']
import ana
M = [(m[1], int(m[2])) for m in re.finditer(r'mark (\S+) (?:n=\d+ )?t=(\d+)ms', open(D + n + '_marks.txt').read())]
R = [(M[i][0], M[i][1] / 1000, M[i+1][1] / 1000) for i in range(0, len(M) - 1, 2)]; LEN = 5.2
NEW = any(w['phase'] for w in ana.W)                      # new plugin: every window carries its phase, nothing has to be cut away
def win(p): return [[w for w in ana.W if (w['phase'] == p and t0 - 1.05 <= w['t'] <= t1 + 1.5 if NEW else t0 + LEN <= w['t'] + .99 and w['t'] <= t1 + .3)] for q, t0, t1 in R if q == p]
def m(W, f): v = [x for x in map(f, W) if x is not None]; return sum(v) / len(v) if v else 0
A, B = win(a), win(b)
for p, X in ((a, A), (b, B)): print('%-12s FPS je Durchgang: %s' % (p, '  '.join('/'.join('%.1f' % w['fps'] for w in x) or '-' for x in X)))
A = sum(A, []); B = sum(B, [])
for k, t in (('fps', 'FPS'), ('ms', 'ms je Bild'), ('spe', 'SPE belegt'), ('starve', 'warten %'), ('rsx', 'RSX leer %')): print('%-12s %7.2f -> %7.2f' % (t, m(A, lambda w: w[k]), m(B, lambda w: w[k])))
def tab(kind, lim, top):
    K = {k for w in A + B for k in w[kind]}; L = []
    for k in K:
        x, y = [m(W, lambda w: w[kind].get(k, (0,))[0]) for W in (A, B)]; L.append((abs(y - x), x, y, k))
    for d, x, y, k in sorted(L, reverse=True)[:top]:
        if d >= lim: q = next(w[kind][k] for w in A + B if k in w[kind]); print('%s %6.2f -> %6.2f (%+.2f) %s %s' % (kind, x, y, y - x, k, ' '.join(map(str, q[3:])) if kind == 'P' else ''))
tab('P', .12, 34); tab('J', .12, 24); tab('H', .08, 16)
