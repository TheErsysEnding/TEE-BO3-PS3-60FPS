"""Compares the switch modes of the test plugin: ab.py log [t1 t2]   (times in seconds, whole log if left out)"""
import sys, re
A = sys.argv; sys.argv = ['x', A[1]]
import ana
from statistics import mean, stdev
t1, t2 = (int(A[2]), int(A[3])) if len(A) > 3 else (0, 10**9)
W = []
for i, w in enumerate(ana.W):
    m = re.search(r'MODUS (\d) (\S+) \| je Bild: Warteschleifen\s+([\d.]+) schon fertig\s+([\d.]+) im Drehen fertig\s+([\d.]+) geschlafen\s+([\d.]+) 1ms-Pausen\s+([\d.]+)', w['raw'])
    if m and t1 <= w['t'] <= t2 and w['fps'] > 5: w['md'] = int(m[1]); w['mn'] = m[2]; w['c'] = [float(x) for x in m.groups()[2:]]; W.append(w)
p = lambda w, *s: sum(v[0] for v in w['P'].values() if v[4].lstrip('0') in s)
print('%-20s %3s %7s %7s %6s | %7s %7s | %5s %6s | %s' % ('Modus', 'n', 'ms/Bild', '+-', 'FPS', 'Haupt', 'Warten', 'SPE', 'frei%', 'Schleifen, schon fertig, gedreht, geschlafen, 1ms-Pausen je Bild'))
base = None
for k in sorted({w['md'] for w in W}):
    V = [w for w in W if w['md'] == k]; ms = [w['ms'] for w in V]; n = len(V); m = mean(ms); base = base or m
    print('%-20s %3d %7.2f %7.2f %6.1f | %7.2f %7.2f | %5.2f %6.1f | %s | %+.2f ms' % (V[0]['mn'], n, m, stdev(ms) / n**.5 if n > 1 else 0, 1000 / m, mean(p(w, '1e3cf4') for w in V), mean(p(w, '192ec') for w in V),
          mean(w['spe'] for w in V), mean(w['starve'] for w in V), ' '.join('%6.1f' % mean(w['c'][j] for w in V) for j in range(5)), m - base))
# neighbouring windows only: change from one window to the next, cancels slow drift of the scene
D = {}
for a, b in zip(W, W[1:]):
    if 0 < b['t'] - a['t'] < 9 and a['md'] != b['md']: D.setdefault((min(a['md'], b['md']), max(a['md'], b['md'])), []).append((b['ms'] - a['ms']) * (1 if b['md'] > a['md'] else -1))
for (a, b), v in sorted(D.items()): print('Nachbarn %d -> %d: %+.2f ms +- %.2f (n=%d)' % (a, b, mean(v), stdev(v) / len(v)**.5 if len(v) > 1 else 0, len(v)))
