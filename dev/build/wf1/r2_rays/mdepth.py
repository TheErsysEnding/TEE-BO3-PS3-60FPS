"""mdepth.py snap number seed: how often the stack of the part map is full for several sizes (random ways of mrand.py), and how deep the stack pointer is when 5999c8 / 595974 / 599f18 / 59a510 are called: old and new program"""
import sys; NN = sys.argv[1:]; sys.argv = [sys.argv[0], *NN[:3]]; from mrand import *
import collections
V = [ray() for _ in range(N)]; FNS = (0x5999c8, 0x595974, 0x599f18, 0x59a510)
def deep(on, W2=None):
    lo = [1 << 32]; top = [0]
    def h(mm): lo[0] = min(lo[0], mm.regs.r[1] & 0xffffffff); return 'original'
    def t(mm): top[0] = mm.regs.r[1] & 0xffffffff; return 'original'
    m.hook(FN, py=t)
    for f in FNS: m.hook(f, py=h)
    w = [0]
    for v in V: lo[0] = 1 << 32; one(v, on); m.reset(); w.append(top[0] - lo[0] if lo[0] < 1 << 32 else 0)
    for f in (FN, *FNS): m.unhook(f)
    w.sort(); return 'stack below 59b560: most %d, 99 %% %d, half %d bytes' % (w[-1], w[len(w) * 99 // 100], w[len(w) // 2])
print('original', deep(0), flush=True)
for nst in (4, 6, 8, 12, 16, 40):
    b, y = mk.build('map', AT, (), regen=False, NST=nst); m.write(AT, b); W[:] = [(a, mk.old(a), w) for a, w in mk.places('map', y)]; m.keep(); K = collections.Counter(); q = set()
    for s in ('tfull', 'bful1'): m.hook(y[s], py=lambda mm, s=s: (K.update([s]), 'original')[1])
    for i, v in enumerate(V):
        k = sum(K.values()); one(v, 1); m.reset()
        if sum(K.values()) > k: q.add(i)
    for s in ('tfull', 'bful1'): m.unhook(y[s])
    print(nst, 'entries: stack full in', len(q), 'of', len(V), 'ways;', dict(K), deep(1), flush=True)
m.close()
