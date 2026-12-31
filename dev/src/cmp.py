"""Compares two steady time ranges of one log: cmp.py log a1 a2 b1 b2"""
import sys, re
A = sys.argv; sys.argv = ['x', A[1]]
import ana
r = [int(x) for x in A[2:6]]; S = [[w for w in ana.W if r[i] <= w['t'] <= r[i+1]] for i in (0, 2)]
def m(W, f): v = [x for x in map(f, W) if x is not None]; return sum(v)/len(v) if v else 0
for k, n in (('fps', 'FPS'), ('ms', 'ms pro Bild'), ('spe', 'SPE belegt'), ('starve', 'warten %'), ('rsx', 'RSX leer %'), ('idle', 'PPE-Leerlauf %')): print('%-16s %7.2f -> %7.2f' % (n, m(S[0], lambda w: w[k]), m(S[1], lambda w: w[k])))
for i in (0, 1):
    h = {}
    for w in S[i]:
        for a, b in re.findall(r'(\d+):(\d+)', re.search(r'60stel: (.*)', w['raw'])[1]): h[int(a)] = h.get(int(a), 0) + int(b)
    t = sum(h.values()); print(len(S[i]), 'Abschnitte, Bilder nach 60steln:', ' '.join('%d:%.0f%%' % (a, 100*b/t) for a, b in sorted(h.items())), '| SPE', S[i][-1]['hist'])
K = {k for W in S for w in W for k in w['P']}; R = []
for k in K:
    a, b = [m(W, lambda w: w['P'].get(k, (0,))[0]) for W in S]; q = next(w['P'][k] for W in S for w in W if k in w['P'])
    if max(a, b) > .6: R.append((max(a, b), a, b, k, q))
for _, a, b, k, q in sorted(R, reverse=True): print('P %6.2f -> %6.2f %-7s %s %s %s' % (a, b, q[3], k, q[4], q[5]))
K = {k for W in S for w in W for k in w['J']}; R = []
for k in K:
    a, b = [m(W, lambda w: w['J'].get(k, (0,))[0]) for W in S]; R.append((max(a, b), a, b, k))
for _, a, b, k in sorted(R, reverse=True)[:16]: print('J %6.2f -> %6.2f %s' % (a, b, k))
