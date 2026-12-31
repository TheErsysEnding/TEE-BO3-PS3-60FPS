"""classes.py snap: which figures and models go where (own list of the main thread, PPE jobs, SPE jobs), by type and reason"""
import sys, collections; from pic import *
s = sys.argv[1]; m = pic(s, nuge=0); C = collections.Counter(); D = collections.defaultdict(list); last = {}
def at(name, reg=30):
    def f(mm):
        c = mm.regs[31] if name[0] == 'b' else mm.regs[30]; r = mm.regs[3]; last[name] = (c, r); D[name].append((int(c), int(r))); return 'original'
    return f
for a, n in ((0xe4d2c, 'a1'), (0xe4d40, 'a2'), (0xe57bc, 'b1'), (0xe57d8, 'b2')): m.hook(a, py=at(n), log=False)
m.hook(0x16e7c8, stop=True); r = go(m); print(s, m.where(r)[:120])
for n in D: print(n, len(D[n]), collections.Counter(r for c, r in D[n]))
def ty(c): return m.r8(c + 951) if hasattr(m, 'r8') else m.read(c + 951, 1)[0]
for n in D: print(n, 'types by result', collections.Counter((r, ty(c)) for c, r in D[n]).most_common(20))
import pickle; pickle.dump({n: D[n] for n in D}, open('classes_%s.bin' % s, 'wb'))
own = [c for c, r in D.get('a1', []) if r == 0]; print('own list of figures', len(own), ['%x type %d' % (c, ty(c)) for c in own][:40])
own = [c for c, r in D.get('b1', []) if r == 0]; print('own list of models', len(own), ['%x type %d' % (c, ty(c)) for c in own][:40])
m.close()
