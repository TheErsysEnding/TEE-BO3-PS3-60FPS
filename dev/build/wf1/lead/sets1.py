"""sets1.py snap: memory that 16b87c reads and writes against everything between the start of the physics and its call: no common place where one of them writes?"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/replay'); from run_sv import *
import real; real.SNAP = '@BO3@/logs/snap/' + sys.argv[1]
def new(ms=25): m = mainthread(ms=ms); seen = []; quiet(m, seen); m.write(0x1238f8c, b'\0'); m.skipjobs(); m.hook(0x5d7610, ret=1); m.option('tbstep', 0); return m
def rs(x): return [(a, a + n) for a, n in x]
def hit(A, B):
    A = sorted(A); B = sorted(B); o = []; j = 0
    for a, b in A:
        while j < len(B) and B[j][1] <= a: j += 1
        k = j
        while k < len(B) and B[k][0] < b: o.append((max(a, B[k][0]), min(b, B[k][1]))); k += 1
    return o
m = new(); m.hook(0x6753ac, stop=True); r = m.call(0x1e4de4, limit=2 * 10 ** 8, check=False); print(m.where(r)[:100]); m.unhook(0x6753ac); m.keep(); R0 = r.regs.copy()
m.option('track', 1); m.hook(0x16b87c, stop=True); r = m.go(R0, check=False); print(m.where(r)[:100]); R1 = m.wasread(); W1 = [(a, a + len(b)) for a, o, b in m.changed()]; m.unhook(0x16b87c); m.keep(); Rx = r.regs.copy()
m.option('track', 1); m.hook(0x16e7ac, stop=True); r = m.go(Rx, check=False); print(m.where(r)[:100]); R2 = m.wasread(); W2 = [(a, a + len(b)) for a, o, b in m.changed()]
print('sizes', sum(b - a for a, b in R1), sum(b - a for a, b in W1), sum(b - a for a, b in R2), sum(b - a for a, b in W2))
print('written in between, read by the animation', [('%x' % a, b - a) for a, b in hit(W1, R2)][:20]); print('written by the animation, read in between', [('%x' % a, b - a) for a, b in hit(W2, R1)][:20]); print('written by both', [('%x' % a, b - a) for a, b in hit(W1, W2)][:20])
m.close()
