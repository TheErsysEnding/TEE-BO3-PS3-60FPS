"""kindcost.py snap: model cost of every figure of the own list by its kind (byte +951)"""
import sys, collections; from pic import *
s = sys.argv[1]; m = pic(s, nuge=1); m.hook(0xe506c, stop=True); r = go(m); m.unhook(0xe506c); m.keep(); R = r.regs.copy(); tab = m.r32(0xf373fc); T = []; st = {'c': 0}
m.costs('game'); m.option('mode', 2); m.option('coldcache')
def clock(): return sum(float(x) for x in m.profile().A['c'])
def ent(mm):
    rr = mm.regs.r; n = rr[4] & 0xffffffff; T.append((n, clock())); return 'original'
m.hook(0xe3484, py=ent, log=False); m.hook(0xe5088, stop=True); r = m.go(R, check=False); T.append((None, clock())); G = collections.defaultdict(list)
for (n, a), (q, b) in zip(T, T[1:]): c = tab + 1592 * n; G[m.read(c + 951, 1)[0]].append(((b - a) / 3192, n, m.r32(c + 592), m.r32(c + 1584)))
print(s, 'figures', len(T) - 1, 'sum %.3f ms' % (T[-1][1] / 3192e3))
for k, v in sorted(G.items(), key=lambda x: -sum(t[0] for t in x[1])): print('kind %3d: %2d figures, %.3f ms, each us: %s' % (k, len(v), sum(t[0] for t in v) / 1000, ' '.join('%.0f' % t[0] for t in sorted(v, reverse=True))))
json = __import__('json'); json.dump([(k, [t[1] for t in v]) for k, v in G.items()], open('kinds_%s.json' % s, 'w')); m.close()
