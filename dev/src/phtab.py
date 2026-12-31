"""One line per phase of one or more runs: phtab.py name [name2 ...]   (mean of all windows, FPS and frame time, difference to 'base' or 'stand')"""
import sys, re
D = '@BO3@/logs/zm6/'; names = sys.argv[1:]; R = {}; O = []
import importlib
for n in names:
    sys.argv = ['x', D + n + '.txt']; import ana; ana = importlib.reload(ana)
    M = [(m[1], int(m[2]) / 1000) for m in re.finditer(r'mark (\S+) (?:n=\d+ )?t=(\d+)ms', open(D + n + '_marks.txt').read())]
    for i in range(0, len(M) - 1, 2):
        p, a, b = M[i][0], M[i][1], M[i+1][1]; W = [w for w in ana.W if w['phase'] == p and a - 1.05 <= w['t'] <= b + 1.5]
        if p not in O: O.append(p)
        R.setdefault(p, []).extend(W)
def m(W, k): v = [w[k] for w in W if w.get(k) is not None]; return sum(v) / len(v) if v else 0
b = m(R.get('base') or R.get('stand') or [], 'ms')
for p in O: W = R[p]; print('%-12s %5.1f FPS  %6.2f ms (%+.2f)  RSX leer %5.1f %%  je Fenster: %s' % (p, m(W, 'fps'), m(W, 'ms'), m(W, 'ms') - b, m(W, 'rsx'), ' '.join('%.1f' % w['fps'] for w in W)))
