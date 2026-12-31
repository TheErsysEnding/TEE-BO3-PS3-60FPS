"""Nested costs of one thread from a measuring log: tree.py name phase thread [min ms]   (children found by the call sites inside each function)"""
import sys, re; sys.path.insert(0, '@BO3@/src'); n, ph, th = sys.argv[1:4]; lim = float(sys.argv[4]) if len(sys.argv) > 4 else .3
sys.argv = ['x', '@BO3@/logs/zm6/' + n + '.txt']; import ana; from strref import e, own
W = [w for w in ana.W if w['phase'] == ph]; K = {}
if not W:                                                 # older logs: windows that lie completely inside a phase
    M = [(m[1], int(m[2]) / 1000) for m in re.finditer(r'mark (\S+) (?:n=\d+ )?t=(\d+)ms', open('@BO3@/logs/zm6/' + n + '_marks.txt').read())]
    R = [(M[i][1], M[i + 1][1]) for i in range(0, len(M) - 1, 2) if M[i][0] == ph]; W = [w for w in ana.W if any(a + 5.2 <= w['t'] + .99 and w['t'] <= b + .3 for a, b in R)]
for w in W:
    for k, q in w['P'].items():
        if q[3] == th or q[3] == 'Warten': K.setdefault(int(k, 16), []).append(q)
A = {k: (sum(q[0] for q in v) / len(W), sum(q[1] for q in v) / len(W), max(q[2] for q in v), int(v[0][4], 16), v[0][5], v[0][3]) for k, v in K.items()}
import json, os                                           # calls that go through my own routines: show the function behind them
MAP = {}
try:
    sys.path.insert(0, '@BO3@/src/patch'); from mkpatch import MAIN; Y = json.load(open('@BO3@/build/patch/zm_all.patch.json'))['sym']
    for at, old, lab, link in MAIN:
        if old >> 26 == 18: MAP.setdefault(Y.get(lab), (at + ((old & 0x3fffffc ^ 0x2000000) - 0x2000000)) & 0xffffffff)
except Exception as x: print('ohne eigene Stellen', x)
A = {k: v[:3] + (MAP.get(v[3], v[3]),) + v[4:] for k, v in A.items()}
kids = {}
for k in A: kids.setdefault(own(k), []).append(k)
def show(k, d, seen):
    a = A[k]; c = kids.get(a[3], []); s = sum(A[x][0] for x in c)
    if a[0] < lim: return
    print('%s%6.2f ms %6.2f mal max %5.1f  %x -> %x %s%s%s' % ('  ' * d, a[0], a[1], a[2], k, a[3], a[4], ' [Warten]' if a[5] == 'Warten' else '', '   (selbst %.2f)' % (a[0] - s) if c else ''))
    if a[3] not in seen:
        for x in sorted(c, key=lambda x: -A[x][0]): show(x, d + 1, seen | {a[3]})
print(len(W), 'Fenster, FPS %.1f' % (sum(w['fps'] for w in W) / len(W)))
T = {A[k][3] for k in A}
for k in sorted((k for k in A if own(k) not in T and A[k][5] == th), key=lambda k: -A[k][0]): show(k, 0, set())
