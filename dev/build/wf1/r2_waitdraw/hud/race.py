"""race.py snap: which bytes do the HUD functions (53e8f8 53deb4 53d948) share with everything else that the main thread and the jobs do between 16f408 (jobs of the 2D drawing are issued) and 1e3ea4 (end of the HUD in the original order)"""
import sys; D0 = '@BO3@/build/wf1/r2_waitdraw/sim/'; sys.path.insert(0, D0 + 'pw'); import ppcrun as PW; assert 'pw' in PW.__file__
sys.path.insert(0, D0); import sim; from sim import *; sim.ppcrun = PW; PW.OUT = D + 'sim/out/'
sn = sys.argv[1]; S = Sim(sn, T35, order='lazy', skip=[]); m = S.m; st = {}; SEG = []; stack = ['main']; WT = [int(x, 16) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else []
def cut():
    if st.get('on'): SEG.append((stack[-1], m.wasread(), m.waswritten())); m.option('track', 2); m.option('mark', len(SEG))
run0 = S.run
def run(j):
    cut(); stack.append(S.name(j)); ok = run0(j); cut(); stack.pop(); return ok
S.run = run
def hud(n, fn):
    def h(m):
        if stack[-1].startswith('HUD') or 'on' not in st: return 'original'
        cut(); stack.append('HUD ' + n); keep = m.regs.copy(); r = m.call(fn, keep.r[3]); m.regs = keep; cut(); stack.pop(); st.setdefault('n', []).append((n, r.n)); return r.r3
    m.hook(fn, py=h)
hud('events', 0x53e8f8); hud('layout', 0x53deb4); hud('render', 0x53d948)
if WT: open(D + 'sim/out/watch.txt', 'w').close()
for a in WT: m.option('watch', a)
def begin(m):
    if 'on' in st: return 'original'
    m.keep(); st['on'] = 1; st['sp'] = m.regs.r[1] & 0xffffffff; m.option('track', 1); return 'original'
m.hook(0x16f408, py=begin)
def end(m): cut(); raise SystemExit
m.hook(0x1e3ea4, py=end)
try: S.picture()
except SystemExit: pass
import pickle; pickle.dump((SEG, st.get('sp')), open(D + 'sim/out/hud_%s.pkl' % sn, 'wb')); print(sn, len(SEG), 'segments', st.get('n'), 'sp %x' % st['sp'])
if WT:
    n = 0; o = collections.OrderedDict()
    for l in open(D + 'sim/out/watch.txt'):
        if l[0] == '-': n = int(l[3:]); continue
        if n >= len(SEG): continue
        w = l.split(); k = (n, SEG[n][0], w[0], w[1], w[2], w[4], w[6]); o[k] = o.get(k, 0) + 1
    for k, v in o.items(): print('  %4d %-26s %s %s %s bytes pc %s lr %s  *%d' % (k + (v,)))
    raise SystemExit
def join(L):
    L = sorted(L); o = []
    for a, b in L:
        if o and a <= o[-1][1]: o[-1][1] = max(o[-1][1], b)
        else: o.append([a, b])
    return o
def meet(A, B):
    i = j = 0; o = []
    while i < len(A) and j < len(B):
        a = max(A[i][0], B[j][0]); b = min(A[i][1], B[j][1])
        if a < b: o.append((a, b))
        if A[i][1] < B[j][1]: i += 1
        else: j += 1
    return o
P = {}
for n, r, w in SEG: q = P.setdefault(n, [[], []]); q[0] += r; q[1] += w
for n in P: P[n] = [join(x) for x in P[n]]
sp = st['sp']
def queue(a): return 0xe46400 <= a < 0xe46a00 or 0x38f38000 <= a < 0x38f80000 or 0x41000000 <= a < 0x41140000 or sp - 0x10000 <= a < sp + 0x1000
H = [n for n in P if n.startswith('HUD')]
for title, x, y in (('written by the others, READ by the HUD', 1, 0), ('read by the others, WRITTEN by the HUD', 0, 1), ('written by both', 1, 1)):
    print('=====', title)
    for a in P:
        if a in H: continue
        for b in H:
            L = [q for q in meet(P[a][x], P[b][y]) if not queue(q[0])]
            if L: print('  %-24s | %-12s %6d bytes in %4d pieces: %s' % (a, b, sum(v - u for u, v in L), len(L), ' '.join('%x..%x' % q for q in L[:40])))
