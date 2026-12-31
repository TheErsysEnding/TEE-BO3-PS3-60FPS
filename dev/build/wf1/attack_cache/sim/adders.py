import sys, collections; from pic import *
s = sys.argv[1]; m = pic(s, nuge=0); C = collections.Counter(); O = []
def f(mm):
    d = mm.regs[3]; C[('%x' % d, mm.where()[:140] if False else '%x' % mm.regs[33] if len(mm.regs) > 33 else '')] += 1; O.append((d, mm.regs[4])); return 'original'
m.hook(0x61e378, py=f, log=False)
for a in (0xe4a80, 0xe4ab8, 0xe5168, 0xe4c28, 0xe5714, 0xe506c, 0xe5404, 0xe5018, 0xe4b20, 0xe5630): m.hook(a, py=lambda mm, a=a: (C.update(['at %x' % a]), 'original')[1], log=False)
m.hook(0x16e7c8, stop=True); r = go(m); print(s, m.where(r)[:120]); print(C.most_common(40)); m.close()
