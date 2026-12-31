"""figlines.py snap: which memory lines does each figure of the own list touch, which of them belong to it alone, and from which pointer can they be known early"""
import sys, collections; from phase import *
s = sys.argv[1]; m = pic(s, nuge=1); m.hook(0xe506c, stop=True); r = go(m); m.unhook(0xe506c); m.keep(); R = r.regs.copy(); m.option('track', 1); m.option('log', 1); F = []
def ent(mm):
    rr = mm.regs.r; F.append((rr[3] & 0xffffffff, rr[4] & 0xffffffff)); mm.option('phase', len(F)); return 'original'
m.hook(0xe3484, py=ent, log=False); m.hook(0xe5088, stop=True); r = m.go(R, check=False); L = m.log(); print(s, len(F), 'figures', r.n, 'instructions', len(L), 'records'); print(L.dtype.names)
a = L['a'].astype(np.int64) * 4; ph = L['ph'].astype(int); ok = ~((a >= 0xd0000000) & (a < 0xe0000000)); a, ph = a[ok], ph[ok]
rd, wr = L['rb'][ok] != 0, L['mw'][ok] != 0
ln = collections.defaultdict(set); W = collections.defaultdict(set)
for x, p, w in zip(a >> 7, ph, wr): ln[int(x)].add(int(p) - 1); w and W[int(x)].add(int(p) - 1)
tab = m.r32(0xf373fc); cent = lambda n: tab + 1592 * n
print('table of the clients objects %x' % tab, 'lines touched', len(ln)); H = collections.Counter(min(len(v), 20) for v in ln.values()); print('lines by number of figures that touch them:', sorted(H.items()))
np.save('figlines_%s.npy' % s, np.array([(l, p, l in W and p in W[l]) for l, v in ln.items() for p in v], dtype=np.int64)); import json; json.dump({'F': F, 'tab': tab}, open('figlines_%s.json' % s, 'w'))
# lines per figure, own object
O = collections.Counter(); N = collections.Counter()
for l, v in ln.items():
    for p in v:
        if p < 1 or p > len(F): continue
        n = F[p - 1][1]; d = (l << 7) - cent(n)
        if -128 < d < 1592: O[d // 128] += 1; N['own object'] += 1
        elif len(v) == 1: N['only this figure'] += 1
        elif len(v) <= 3: N['two or three'] += 1
        else: N['shared'] += 1
print('touches', N); print('lines of the own object', sorted(O.items())); print('kinds', collections.Counter(m.read(cent(n) + 951, 1)[0] for _, n in F))
m.close()
